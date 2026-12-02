import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { createRequire } from 'node:module';
import { allowedSchemaUrl, sameSchemaIdentity, decodeQuoted, extractSchemas, externalRefs,
  schemaTree, compileSchema, desktopSchemas, findCliPackage, collectDesktopSchemas,
  desktopDiscoveryCommand, warningSummary, cliPackageNear } from '../../scripts/validate-pbir.mjs';
import { spawnSync } from 'node:child_process';

const root = 'https://developer.microsoft.com/json-schemas/fabric/test/root/1.0.0/schema.json';
const child = 'https://developer.microsoft.com/json-schemas/fabric/test/child/1.0.0/schema.json';
const entry = schema => ({ schema, source: { kind: 'synthetic test only' } });
function bundle(schema) {
  return 'globalThis.untrustedBundleExecuted = true; module.exports=JSON.parse(' +
    "'" + JSON.stringify(schema).replaceAll('\\', '\\\\').replaceAll("'", "\\'") + "');";
}
function temporary(t) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'zc-pbir-schema-'));
  t.after(() => fs.rmSync(dir, { recursive: true, force: true }));
  return dir;
}

test('decodes escaped JSON strings without evaluating JavaScript', () => {
  const schema = { $id: root, description: "Owner's \\ path\nline", pattern: '^\\d+$' };
  const source = bundle(schema), start = source.indexOf('JSON.parse(') + 11;
  assert.deepEqual(JSON.parse(decodeQuoted(source, start).text), schema);
  assert.equal(globalThis.untrustedBundleExecuted, undefined);
});

test('extracts exact schema identities and source hashes without running the bundle', t => {
  const dir = temporary(t), schema = { $id: root, type: 'object' };
  fs.writeFileSync(path.join(dir, 'desktop.schema.json.1.min.js'), bundle(schema));
  const schemas = extractSchemas(dir, { packageVersion: 'synthetic' });
  assert.deepEqual(schemas.get(root).schema, schema);
  assert.match(schemas.get(root).source.sha256, /^[0-9a-f]{64}$/);
  assert.equal(globalThis.untrustedBundleExecuted, undefined);
});

test('conflicting schema definitions with one identity fail closed', t => {
  const dir = temporary(t);
  for (const [i, type] of ['object', 'string'].entries()) fs.writeFileSync(path.join(dir, `desktop.schema.json.${i}.min.js`), bundle({ $id: root, type }));
  assert.throws(() => extractSchemas(dir), /Conflicting schema identity/);
});

test('malformed or expression-based bundle data cannot establish schema coverage', () => {
  assert.throws(() => decodeQuoted("'unterminated", 0), /Unterminated/);
  assert.throws(() => decodeQuoted('getSchema()', 0), /quoted/);
  assert.throws(() => decodeQuoted("'\\q'", 0), /Unsupported/);
});

test('only exact-version embedded filename aliases are equivalent', () => {
  const url = root.replace('schema.json', 'schema-embedded.json');
  assert.equal(sameSchemaIdentity(url, url.replace('schema-', 'schema.')), true);
  assert.equal(sameSchemaIdentity(root, root.replace('1.0.0', '2.0.0')), false);
});

test('schema sources reject unrelated hosts, credentials and query strings', () => {
  assert.equal(allowedSchemaUrl(root), true);
  for (const url of [root.replace('developer.microsoft.com', 'example.com'), root+'?data=secret',
    root.replace('https://', 'https://user:pass@'), root.replace('https:', 'http:'), root+'#fragment']) assert.equal(allowedSchemaUrl(url), false);
});

test('external references honor nested base identities', () => {
  const refs = externalRefs({ $id: root, definitions: { a: { $id: child, $ref: '../2.0.0/schema.json#x' } } }, root);
  assert.deepEqual([...refs], [child.replace('1.0.0', '2.0.0')]);
});

test('local exact roots resolve every referenced dependency', async () => {
  const schemas = new Map([[root, entry({ $id: root, properties: { child: { $ref: child } } })], [child, entry({ $id: child, type: 'string' })]]);
  const tree = await schemaTree(root, schemas, () => { throw new Error('No network expected'); });
  assert.equal(tree.size, 2);
});

test('a missing dependency remains incomplete rather than becoming a pass', async () => {
  const schemas = new Map([[root, entry({ $id: root, $ref: child })]]);
  await assert.rejects(schemaTree(root, schemas, () => { throw new Error('Unavailable dependency'); }), /Unavailable dependency/);
});

test('a replacement from another schema version is rejected', async () => {
  await assert.rejects(schemaTree(root, new Map(), async () => entry({ $id: root.replace('1.0.0', '2.0.0') })), /mismatched exact schema/);
});

test('untrusted external references cannot be fetched', async () => {
  let fetched = false;
  const schemas = new Map([[root, entry({ $id: root, $ref: 'https://example.com/schema.json' })]]);
  await assert.rejects(schemaTree(root, schemas, () => { fetched = true; }), /Unapproved/);
  assert.equal(fetched, false);
});

test('JSON Schema validates nested types and unknown properties', async () => {
  const pkg = findCliPackage(process.env.ZC_PBIR_CLI_PACKAGE), require = createRequire(path.join(pkg, 'package.json'));
  const schema = { $id: root, type: 'object', required: ['position'], additionalProperties: false,
    properties: { position: { type: 'object', required: ['width'], properties: { width: { type: 'number' } }, additionalProperties: false } } };
  const check = compileSchema(root, new Map([[root, entry(schema)]]), require('ajv'), require('ajv-formats'));
  assert.equal(check({ position: { width: 640 } }), true);
  assert.equal(check({ position: { width: '640' } }), false);
  assert.equal(check({ position: { width: 640 }, invented: true }), false);
});

test('schema compilation failures cannot establish coverage', () => {
  const pkg = findCliPackage(process.env.ZC_PBIR_CLI_PACKAGE), require = createRequire(path.join(pkg, 'package.json'));
  assert.throws(() => compileSchema(root, new Map([[root, entry({ $id: root, $ref: child })]]), require('ajv'), require('ajv-formats')));
});

test('the registered Microsoft schema checks real visual container constraints', { skip: process.platform !== 'win32' }, async t => {
  const schemas = desktopSchemas();
  const ids = [...schemas.keys()].filter(id => /\/visualContainer\/2\.\d+\.\d+\/schema\.json$/.test(id));
  if (!ids.length) return t.skip('No verified Desktop visual-container schema is available on this machine.');
  const id = ids.sort((a,b) => a.localeCompare(b,undefined,{numeric:true})).at(-1);
  const tree = await schemaTree(id, schemas);
  const pkg = findCliPackage(process.env.ZC_PBIR_CLI_PACKAGE), require = createRequire(path.join(pkg, 'package.json'));
  const check = compileSchema(id, tree, require('ajv'), require('ajv-formats'));
  const visual = { $schema: id, name: 'test', position: { x: 0, y: 0, z: 0, width: 640, height: 400 }, visual: { visualType: 'tableEx' } };
  assert.equal(check(visual), true, JSON.stringify(check.errors));
  const badWidth = structuredClone(visual); badWidth.position.width = 'wide'; assert.equal(check(badWidth), false);
  const badNested = structuredClone(visual); badNested.visual.visualType = 123; assert.equal(check(badNested), false);
  const unknown = structuredClone(visual); unknown.invented = true; assert.equal(check(unknown), false);
});

function discovered(sources=[], warnings=[]) { return { status:0, stdout:JSON.stringify({sources,warnings}) }; }

test('non-Windows users can validate through official URLs without PowerShell', () => {
  const result=collectDesktopSchemas({platform:'linux',run:()=>{throw new Error('Must not run');}});
  assert.equal(result.schemas.size,0);assert.deepEqual(result.warnings,[]);
});

test('PowerShell discovery failures stay visible and do not stop URL validation', async () => {
  const result=collectDesktopSchemas({platform:'win32',run:()=>({status:1,stderr:'Discovery denied'})});
  assert.equal(result.schemas.size,0);assert.equal(result.warnings.length,1);
  const tree=await schemaTree(root,result.schemas,async url=>entry({$id:url,type:'object'}));
  assert.equal(tree.size,1);assert.match(result.warnings[0].message,/Discovery denied/);
});

test('MSI sources do not require an Appx package or a Store signature label', t => {
  const dir=temporary(t);fs.writeFileSync(path.join(dir,'desktop.schema.json.1.min.js'),bundle({$id:root,type:'object'}));
  const result=collectDesktopSchemas({platform:'win32',run:()=>discovered([{kind:'Microsoft-signed-executable',signatureKind:'Authenticode Valid',resources:dir}])});
  assert.equal(result.schemas.size,1);assert.deepEqual(result.warnings,[]);
});

test('missing or malformed resources keep discovery warnings and permit public schemas', async t => {
  const dir=temporary(t);fs.writeFileSync(path.join(dir,'desktop.schema.json.1.min.js'),'JSON.parse(notAString)');
  const result=collectDesktopSchemas({platform:'win32',run:()=>discovered([{kind:'Microsoft-signed-executable',resources:dir}])});
  assert.equal(result.schemas.size,0);assert.equal(result.warnings.length,1);
  assert.equal((await schemaTree(root,result.schemas,async url=>entry({$id:url,type:'object'}))).size,1);
});

test('multiple installations with identical schemas do not abort discovery', t => {
  const dir=temporary(t);fs.writeFileSync(path.join(dir,'desktop.schema.json.1.min.js'),bundle({$id:root,type:'object'}));
  const result=collectDesktopSchemas({platform:'win32',run:()=>discovered([{kind:'Store',resources:dir},{kind:'Microsoft-signed-executable',resources:dir}])});
  assert.equal(result.schemas.size,1);assert.equal(result.sources.length,2);assert.equal(result.warnings.length,0);
});

test('disagreeing installations do not silently replace one schema with another', t => {
  const dir=temporary(t);for(const [i,type] of ['object','string'].entries()){
    fs.mkdirSync(path.join(dir,String(i)));fs.writeFileSync(path.join(dir,String(i),'desktop.schema.json.1.min.js'),bundle({$id:root,type}));
  }
  const result=collectDesktopSchemas({platform:'win32',run:()=>discovered([0,1].map(i=>({resources:path.join(dir,String(i))})))});
  assert.equal(result.schemas.size,0);assert.equal(result.warnings.length,1);assert.match(result.warnings[0].message,/disagree/);
});

test('explicit executable paths are passed as data rather than interpolated commands', () => {
  const exe=path.resolve("custom install/Owner's folder/PBIDesktop.exe");let seen;
  collectDesktopSchemas({platform:'win32',desktopExe:exe,run:(command,args,options)=>{seen={command,args,options};return discovered();}});
  assert.equal(seen.options.env.ZC_PBIR_DESKTOP_EXE,exe);
  assert.equal(seen.args.at(-1).includes(exe),false);
});

test('resolved schema warnings and unrelated warnings all remain in the public total', () => {
  const original={message:'Original schema download warning',file:'test.json'};
  const upstream={warningCount:2,diagnostics:{PBIR_SCHEMA_UNREACHABLE:{severity:'warning',items:[original]},OTHER_WARNING:{severity:'warning',items:[{message:'Keep me'}]}}};
  const result=warningSummary(upstream,[{original}],[{level:'warning',code:'DISCOVERY',message:'Keep discovery warning'}]);
  assert.equal(result.warnings,3);assert.equal(result.warningDetails.length,3);
  assert.equal(result.warningDetails[0].message,original.message);assert.equal(result.warningDetails[0].exactSchemaCoverageResolved,true);
  assert.equal(result.warningDetails[1].exactSchemaCoverageResolved,false);
});

test('unexpected warning counts are never reduced because details are absent', () => {
  assert.equal(warningSummary({warningCount:3,diagnostics:{}},[],[]).warnings,3);
});

test('missing or invalid upstream warning counts cannot become a clean result', () => {
  for(const warningCount of [undefined,null,-1,'0',NaN])assert.throws(()=>warningSummary({warningCount},[],[]),/Invalid upstream CLI warning count/);
});

test('CLI package discovery supports a shim in a nested bin directory', t => {
  const dir=temporary(t),pkg=path.join(dir,'node_modules','@microsoft','powerbi-report-authoring-cli'),bin=path.join(dir,'tools','bin');
  fs.mkdirSync(path.join(pkg,'dist'),{recursive:true});fs.mkdirSync(bin,{recursive:true});
  fs.writeFileSync(path.join(pkg,'package.json'),JSON.stringify({name:'@microsoft/powerbi-report-authoring-cli'}));fs.writeFileSync(path.join(pkg,'dist','index.js'),'');
  const shim=path.join(bin,'powerbi-report-author.cmd');fs.writeFileSync(shim,'This test shim must never execute.');
  assert.equal(cliPackageNear(shim),pkg);
});

test('a newer local schema cannot satisfy a missing older schema', async () => {
  const newer=root.replace('1.0.0','2.0.0');
  const schemas=new Map([[newer,entry({$id:newer,type:'object'})]]);
  await assert.rejects(schemaTree(root,schemas,()=>{throw new Error('404 for exact older version');}),/404 for exact older/);
});

test('MSI registry discovery and signature verification run without Store registration', {skip:process.platform!=='win32'}, t => {
  const sources=collectDesktopSchemas().sources;
  const store=sources.find(source=>source.kind==='Store');
  if(!store)return t.skip('A real Microsoft Desktop executable is required for this registry-fixture test.');
  const installRoot=path.resolve(store.resources,'..','..','..','..');
  // Simulate only registry discovery in memory. File version, signature and
  // resource verification still use the real Microsoft installation. No registry writes.
  const prefix=String.raw`
function Get-AppxPackage { @() }
function Get-ItemProperty { param($Path,$ErrorAction) [pscustomobject]@{DisplayName='Microsoft Power BI Desktop';InstallLocation=$env:ZC_PBIR_TEST_INSTALL_ROOT} }
`;
  const result=collectDesktopSchemas({platform:'win32',run:(command,args,options)=>spawnSync(command,[...args.slice(0,-1),prefix+desktopDiscoveryCommand],{...options,env:{...options.env,ZC_PBIR_TEST_INSTALL_ROOT:installRoot}})});
  assert.ok(result.sources.some(source=>source.kind==='Microsoft-signed-executable'),JSON.stringify(result.warnings));
  assert.ok(result.schemas.size>0);assert.ok(!result.sources.some(source=>source.kind==='Store'));
});

test('an unsigned executable cannot supply local schemas', {skip:process.platform!=='win32'}, t => {
  const dir=path.join(temporary(t),'\u6e2c\u8a66');fs.mkdirSync(dir);
  const exe=path.join(dir,'PBIDesktop.exe');
  fs.writeFileSync(exe,'This fixture is data and must never be executed.');
  const result=collectDesktopSchemas({desktopExe:exe});
  assert.equal(result.schemas.size,0);assert.equal(result.sources.length,0);
  assert.ok(result.warnings.some(w=>/Unverified Desktop|verification failed/.test(w.message)));
  assert.ok(result.warnings.some(w=>w.message.includes(exe)),JSON.stringify(result.warnings));
});

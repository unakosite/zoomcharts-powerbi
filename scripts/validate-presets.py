#!/usr/bin/env python3
"""Check preset schemas, authoring intent and conditional styling scenarios."""
import argparse
import importlib.util
import json
import re
from pathlib import Path
import sys

SKILL=Path(__file__).resolve().parents[1]
sys.dont_write_bytecode=True
sys.path.insert(0,str(SKILL/'scripts'))
from preset_styling import setting, put, resolve_preset
spec=importlib.util.spec_from_file_location('filter_validator',SKILL/'scripts/validate-filter-visuals.py')
validator=importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)

def read(path):
    from metadata_store import read as read_metadata
    return read_metadata(path)

def validate_preset(preset,cap):
    findings=[]
    def emit(level,where,message):
        findings.append({'level':level,'path':str(where),'message':message})
    if preset.get('visualType')!=cap['visualGuid']:
        emit('error','visualType','Preset identity does not match its product snapshot.')
    if preset.get('verifiedPackageVersion')!=cap['sourcePackageVersion']:
        emit('error','verifiedPackageVersion','Preset provenance does not match its product snapshot.')
    objects=preset.get('objects')
    if not isinstance(objects,dict) or not objects:
        emit('error','objects','Preset requires nonempty formatting objects.')
        return findings
    for group,entries in objects.items():
        if not isinstance(entries,list) or not entries:
            emit('error',group,'Formatting group requires a nonempty entry list.')
            continue
        for entry in entries:
            if not isinstance(entry,dict) or not isinstance(entry.get('properties'),dict) or not entry['properties']:
                emit('error',group,'Formatting entry requires nonempty properties.')
            elif 'selector' in entry:
                emit('error',group,'Generic presets must not invent data-member selectors.')
            else:
                for prop,value in entry['properties'].items():
                    raw=value.get('expr',{}).get('Literal',{}).get('Value') if isinstance(value,dict) else None
                    if isinstance(raw,str) and re.fullmatch(r'-?\d+(?:\.\d+)?',raw):
                        emit('error',group+'.'+prop,'Numeric PBIR literals require an explicit type suffix, such as 18L or 0D; bare numbers may be ignored by Desktop.')
        if any(token in group.lower() for token in ['license','trial','paid']) or group=='general':
            emit('error',group,'Generic presets must not populate license/internal groups.')
    if not findings:
        validator.check_formatting({'objects':objects},cap,emit,cap['visualId'])
    for name,profile in preset.get('conditionalProfiles',{}).items():
        nested=dict(preset,objects=profile.get('objects',{}))
        nested.pop('conditionalProfiles',None)
        for item in validate_preset(nested,cap):
            findings.append(dict(item,path=f'conditionalProfiles.{name}.'+item['path']))
        templates=profile.get('boundSeriesProperties',{})
        if templates:
            expanded={}
            for index in range(1,26):
                for group,properties in templates.items():
                    put(expanded,group,**{key.format(n=index):value for key,value in properties.items()})
            validator.check_formatting({'objects':expanded},cap,emit,cap['visualId']+':'+name+':series-templates')
    return findings

def validate_intent(preset,cap,source):
    """Check design invariants from current defaults, independently of schema validity."""
    findings=[];slug=cap['visualId'];objects=preset['objects']
    def require(group,prop,expected,scope=objects,prefix='objects'):
        actual=setting(scope,group,prop)
        if type(actual) is not type(expected) or actual!=expected:
            findings.append({'level':'error','path':f'{prefix}.{group}.{prop}',
                'message':f'Styling intent requires {expected!r}; found {actual!r}.'})
    defaults={row['propertyKey']:row['defaultAfterNewSetup'] for row in source['properties']}
    require('advanced','fontSizeUnit',defaults['advanced.fontSizeUnit']['value'])
    require('advanced','responsiveFonts','on')
    if slug in ('donut','pie','combo','combo-bar','line','timeline','timeseries','waterfall'):
        for prop,value in [('show',True),('backBtn',False),('zoomOutBtn',True),('resetBtn',True)]:
            require('toolbar',prop,value)
        if slug!='combo-bar':require('toolbar','location','outside')
        if slug not in ('donut','pie'):require('toolbar','logScale',False)
    if slug in ('timeline','timeseries'):
        require('toolbar','displayPeriod',True);require('toolbar','displayUnit',True)
    if slug in ('combo','combo-bar','timeline','timeseries','waterfall'):
        label='Horizontal' if slug=='combo-bar' else 'Vertical'
        direction=next(e['value'] for e in cap['objects']['fillSettings']['gradientMode']['type']['enumeration'] if e['displayName']==label)
        for prop,value in [('gradient','derived'),('gradientMode',direction),('opacity',100),('gradientStep',30),
                           ('baseColorLightnessAdjustment',49),('baseColorHueAdjustment',52),('baseColorSaturationAdjustment',50)]:
            require('fillSettings',prop,value)
        for group in objects:
            if group.startswith('series') and 'cornerRadius' in cap['objects'].get(group,{}) and not any(t in group.lower() for t in ('label','total')):
                require(group,'cornerRadius',8)
    if slug in ('donut','pie'):
        require('fillSettings','gradient','derived')
        require('labels','show',True)
        require('labels','placementMode','wrap')
        require('labels','connectorType','strictAngled')
        for prefix in ('dataNameLabel','valueLabel','percentLabel'):
            require('labels',prefix+'Placement','outside')
        require('breadcrumb','show',False)
    if slug in ('combo','combo-bar','line','timeline'):
        require('seriesDefault','type','line' if slug=='line' else 'columns')
        require('seriesDefault','valueLabelsEnabled',True)
        require('seriesValueLabelsDefault','valueLabelPosition','aboveValue' if slug=='line' else 'outsideTop')
    if slug in ('graph','network'):
        require('outsideLabels','show',True)
    if slug in ('scatter','bubble','graph','network'):
        for group in ('insideLabels','outsideLabels'):
            require(group,'fontSizeMode','fixed')
            require(group,'fontSize',9 if slug in ('scatter','bubble') else 18)
    if slug in ('map','shape-map'):
        require('nodes','enableOutline',slug == 'shape-map')
        if slug == 'shape-map':
            require('nodes','outlineWidth',2)
            require('nodes','outlineOpacity',100)
        require('baseLayer','autoFocus','auto')
        require('nodes','valueLocation','outside')
        require('outsideNodeLabels','show',True)
        for group,specifications in cap['objects'].items():
            if group.startswith('shapeLayer') and 'treatEmptyShapesAsMin' in specifications:
                require(group,'treatEmptyShapesAsMin',False)
                require(group,'fillColorOpacity',100)
                require(group,'outlineColorOpacity',100)
                require(group,'outlineThickness',1)
    if slug=='waterfall':
        require('series1','valueLabelsEnabled',True)
        require('seriesValueLabels1','valueLabelPosition','outsideTop')
    if 'legend' in cap['objects']:
        require('legend','show',False)
        require('legend','displayMode','inline')
        require('legend','alignHorizontal','left')
        visible=preset.get('conditionalProfiles',{}).get('legend',{}).get('objects',{})
        require('legend','show',True,visible,'conditionalProfiles.legend.objects')
        policy=preset.get('legendPolicy',{})
        roles={role['name'] for role in cap['dataRoles']}
        expected_roles={role['name'] for role in cap['dataRoles']
            if role.get('displayName') in ('Legend','Data Point Group','Source Category Class','Target Category Class','Link Category Class')}
        if set(policy.get('autoShowRoles',[]))!=expected_roles:
            findings.append({'level':'error','path':'legendPolicy.autoShowRoles','message':'Categorical legend detection does not match the product field contract.'})
        comparable={f'Values{i}' for i in range(1,26)} & roles if slug in ('combo','combo-bar','line','timeline','timeseries') else {'Values1','Values2'} if slug=='waterfall' else set()
        if set(policy.get('comparableSeriesRoles',[]))!=comparable:
            findings.append({'level':'error','path':'legendPolicy.comparableSeriesRoles','message':'Legend series detection misses plotted measures or counts a nonplotted role such as Sequence.'})
        if bool(policy.get('explicitDecisionRequired'))!=(slug=='network'):
            findings.append({'level':'error','path':'legendPolicy.explicitDecisionRequired','message':'Network needs an explicit legend decision; do not infer encoding from node count.'})
    for group,prop in [('fillSettings','gradient'),('nodes','pieFillMode')]:
        enums=cap['objects'].get(group,{}).get(prop,{}).get('type',{}).get('enumeration',[])
        if any(e['value']=='derived' for e in enums):require(group,prop,'derived')
    if slug=='timeseries':
        for index in range(1,26):
            require(f'series{index}','type','line')
            require(f'series{index}','valueLabelsEnabled',True)
            require(f'seriesValueLabels{index}','valueLabelPosition','aboveValue')
    if slug in ('combo','combo-bar','line','timeline'):
        stack=preset.get('conditionalProfiles',{}).get('stacked',{}).get('objects',{})
        for key,value in [('display','stacked'),('valueLabelsEnabled',True),('totalValueLabelsEnabled',True),('includeInStackedValue',True)]:
            require('seriesDefault',key,value,stack,'conditionalProfiles.stacked.objects')
        require('seriesValueLabelsDefault','valueLabelPosition','aboveValue' if slug=='line' else 'insideCenter',stack,'conditionalProfiles.stacked.objects')
        require('seriesValueLabelsDefault','useStackedValue','false',stack,'conditionalProfiles.stacked.objects')
        require('seriesTotalValueLabelsDefault','fontStyleBold',True,stack,'conditionalProfiles.stacked.objects')
        require('seriesTotalValueLabelsDefault','valueLabelPosition','outsideTop',stack,'conditionalProfiles.stacked.objects')
        require('stacks','mode','normal',stack,'conditionalProfiles.stacked.objects')
        if slug in ('combo','combo-bar','timeline'):
            require('stacks','columnStackRadius',8,stack,'conditionalProfiles.stacked.objects')
            require('seriesDefault','cornerRadius',0,stack,'conditionalProfiles.stacked.objects')
            require('series1','cornerRadius',0,stack,'conditionalProfiles.stacked.objects')
    for prefix,scope in [('objects',objects),*[(f'conditionalProfiles.{name}.objects',profile['objects']) for name,profile in preset.get('conditionalProfiles',{}).items()]]:
        for group in scope:
            if group.startswith(('seriesValueLabels','seriesTotalValueLabels')) and setting(scope,group,'backgroundColorOpacity')==0:
                require(group,'backgroundLineWidth',0,scope,prefix)
    return findings

def validate_scenarios(root,preset,cap):
    """Exercise realistic binding contexts and verify resolved labels, totals and legends."""
    import copy
    findings=[];cases=[];slug=cap['visualId']
    template=read(root/f'assets/examples/{slug}/binding-template.json')
    def run(name,visual,profile='standard',legend='auto',expected_legend=None):
        before_count=len(findings)
        try:
            resolved=resolve_preset(preset,visual,profile,legend,
                label_series='all' if len(preset.get('legendPolicy',{}).get('comparableSeriesRoles',[]))==25 else 'auto')
            result=validate_preset(dict(resolved,conditionalProfiles={}),cap)
            for item in result:findings.append(dict(item,path=name+':'+item['path']))
            def emit(level,where,message):
                findings.append({'level':level,'path':name+':'+str(where),'message':message})
            display,counts=validator.check_bindings(visual,cap,emit,slug)
            validator.check_required(slug,display,counts,emit,slug,cap)
            actual=setting(resolved['objects'],'legend','show')
            if actual!=expected_legend:
                findings.append({'level':'error','path':name+':legend','message':f'Expected legend visibility {expected_legend!r}; got {actual!r}.'})
            if profile=='stacked':
                if slug in ('combo','combo-bar','timeline'):
                    if setting(resolved['objects'],'stacks','columnStackRadius')!=8:
                        findings.append({'level':'error','path':name+':stacks.columnStackRadius','message':'Round outer stack corners, not internal joins.'})
                for role in resolved['resolution']['boundComparableSeries']:
                    index=role.removeprefix('Values')
                    if slug in ('combo','combo-bar','timeline'):
                        for group,prop in [('series'+index,'cornerRadius'),('seriesDefault','cornerRadius'+index)]:
                            if setting(resolved['objects'],group,prop)!=0:
                                findings.append({'level':'error','path':name+':'+group+'.'+prop,'message':'Stack segment radius must remain zero after resolution.'})
                    for prop,value in [('display','stacked'),('stack','s1'),('valueLabelsEnabled',True),('totalValueLabelsEnabled',True),('includeInStackedValue',True)]:
                        if setting(resolved['objects'],'seriesDefault',prop+index)!=value:
                            findings.append({'level':'error','path':name+':'+prop+index,'message':'Bound stack series does not inherit the required resolved styling.'})
                    for group in ('seriesValueLabelsDefault','seriesTotalValueLabelsDefault'):
                        properties=resolved['objects'][group][0]['properties']
                        if setting(resolved['objects'],group,'useDefaults'+index) is not False:
                            findings.append({'level':'error','path':name+':'+group+'.useDefaults'+index,'message':'Stack label styling must be explicit for each used slot to survive Desktop save normalization.'})
                        for prop in ('valueLabelPosition','fontStyleBold','backgroundColorOpacity','backgroundLineWidth','fontColor'):
                            if prop in properties and properties.get(prop+index)!=properties[prop]:
                                findings.append({'level':'error','path':name+':'+group+'.'+prop+index,'message':'Bound label override differs from the resolved stack styling.'})
        except (KeyError,ValueError,TypeError) as exc:
            findings.append({'level':'error','path':name,'message':str(exc)})
        cases.append({'scenario':name,'status':'passed' if len(findings)==before_count else 'failed'})
    run('single-encoding',template,legend='hide' if slug=='network' else 'auto',expected_legend=False if 'legend' in preset['objects'] else None)
    policy=preset.get('legendPolicy',{})
    source_role=next(iter(template['query']['queryState']))
    projection=template['query']['queryState'][source_role]['projections'][0]
    measure_projection=next((entry['projections'][0] for role,entry in template['query']['queryState'].items()
        if any(r['name']==role and r.get('kind')=='Measure' for r in cap['dataRoles'])),projection)
    for role in policy.get('autoShowRoles',[]):
        visual=copy.deepcopy(template)
        kind=next(r['kind'] for r in cap['dataRoles'] if r['name']==role)
        category_projection={'field':{'Column':{'Expression':{'SourceRef':{'Entity':'ExampleModel'}},'Property':'Category'}},'queryRef':'ExampleModel.Category'}
        visual['query']['queryState'][role]={'projections':[copy.deepcopy(category_projection if kind=='Grouping' else projection)]}
        run('categorical-'+role,visual,expected_legend=True)
    comparable=policy.get('comparableSeriesRoles',[])
    if len(comparable)>1:
        visual=copy.deepcopy(template);state=visual['query']['queryState']
        for role in comparable:state.pop(role,None)
        for role in (comparable[0],comparable[-1]):state[role]={'projections':[copy.deepcopy(measure_projection)]}
        run('multiple-series',visual,expected_legend=True)
        if 'stacked' in preset.get('conditionalProfiles',{}):run('multiple-series-stack',visual,profile='stacked',expected_legend=True)
    if 'stacked' in preset.get('conditionalProfiles',{}):
        visual=copy.deepcopy(template)
        visual['query']['queryState']['Legend']={'projections':[copy.deepcopy(projection)]}
        run('categorical-stack',visual,profile='stacked',expected_legend=True)
    if slug=='network':run('explicit-category-legend',template,legend='show',expected_legend=True)
    return findings,cases

def validate_all(root=SKILL):
    registry=read(root/'references/catalog/filter-visuals.json')
    findings=[];checked=[];scenarios={}
    expected=set()
    for product in registry['visuals']:
        slug=product['id']
        relative=product.get('presetFile',f'assets/presets/{slug}-standard.json')
        expected.add(relative)
        try:
            preset=read(root/relative)
            cap=read(root/product['capabilitiesFile'])
            result=validate_preset(preset,cap)
            result.extend(validate_intent(preset,cap,read(root/product['defaultsFile'])))
            scenario_result,cases=validate_scenarios(root,preset,cap)
            result.extend(scenario_result);scenarios[slug]=cases
            findings.extend(dict(item,preset=slug) for item in result)
            checked.append(slug)
        except (OSError,ValueError,KeyError,TypeError,AttributeError) as exc:
            findings.append({'level':'error','preset':slug,'path':relative,'message':str(exc)})
    actual={p.relative_to(root).as_posix() for p in (root/'assets/presets').glob('*-standard.json')}
    for extra in sorted(actual-expected):
        findings.append({'level':'error','path':extra,'message':'Preset has no supported registry product.'})
    return {'status':'failed' if findings else 'passed','checked':checked,'findings':findings,
        'stylingScenarios':scenarios,'stylingScenarioCount':sum(len(cases) for cases in scenarios.values()),
        'limitations':'Declared base/profile schemas and static styling intent/scenarios only; no rendered appearance, selector effects, numerical model correctness or interaction acceptance.'}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--skill-root',type=Path,default=SKILL)
    args=parser.parse_args()
    result=validate_all(args.skill_root)
    print(json.dumps(result,indent=2))
    return 1 if result['findings'] else 0

if __name__=='__main__':
    raise SystemExit(main())

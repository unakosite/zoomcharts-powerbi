#!/usr/bin/env python3
"""Review plan fidelity and report geometry; warnings never prove rendered usability."""
import argparse
import json
import math
from pathlib import Path
from donut_checks import check_slice_labels


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))


def control_clearance(rows, page, gap, emit):
    """Flag candidate external crowding, never infer rendered control bounds."""
    def role(v):
        body = v.get('visual', {})
        if body.get('visualType') == 'slicer':
            return 'slicer'
        if body.get('visualType') == 'actionButton':
            texts = [e.get('properties', {}).get('text', {}).get('expr', {}).get('Literal', {}).get('Value', '')
                     for e in body.get('objects', {}).get('text', [])]
            if any('reset' in text.lower() for text in texts):
                return 'reset'
        if body.get('visualType') in ('cardVisual', 'card', 'multiRowCard'):
            return 'kpi'
    def distance(a, b):
        a, b = a['position'], b['position']
        dx = max(a['x'] - b['x'] - b['width'], b['x'] - a['x'] - a['width'])
        dy = max(a['y'] - b['y'] - b['height'], b['y'] - a['y'] - a['height'])
        return max(dx, dy), dx < 0 and dy < 0
    controls = [v for v in rows if role(v) in ('slicer', 'reset') and v['position']['y'] < page['height'] * .3]
    kpis = [v for v in rows if role(v) == 'kpi']
    # Native KPI composites can have transparent text cards on a larger shape.
    # Prefer the smallest containing shape, excluding page-sized backgrounds.
    shapes = [v for v in rows if v.get('visual', {}).get('visualType') == 'shape'
              and v['position']['width'] * v['position']['height'] <= page['width'] * page['height'] * .15]
    def contains(outer, inner):
        a, b = outer['position'], inner['position']
        return (a['x'] <= b['x'] and a['y'] <= b['y'] and
                a['x'] + a['width'] >= b['x'] + b['width'] and a['y'] + a['height'] >= b['y'] + b['height'])
    kpis = [min([v] + [s for s in shapes if contains(s, v)],
                key=lambda s: (s is v, s['position']['width'] * s['position']['height'])) for v in kpis]
    pairs = [(v, other) for i, v in enumerate(controls) for other in controls[:i]]
    # One nearest KPI per control avoids repeated warnings for a composite card.
    pairs += [(v, min(kpis, key=lambda other: distance(v, other)[0])) for v in controls] if kpis else []
    for a, b in pairs:
        clearance, overlap = distance(a, b)
        if overlap or clearance < gap:
            emit('warning', 'HEADER_CONTROL_OVERLAP' if overlap else 'HEADER_CONTROL_CLEARANCE',
                 f"{page.get('displayName', page['name'])}: {a['name']} / {b['name']} "
                 f"{'containers overlap' if overlap else f'container gap {clearance:g} is below review gap {gap:g}'}. "
                 'Inspect visible labels, dropdowns and slider handles against Reset and KPI surfaces at whole-page scale; geometry is not rendered acceptance.')


def legend_coordination(rows, emit):
    """Explicit settings only; inherited/runtime positions still need rendered review."""
    def value(objects, group, prop):
        raw=next((e.get('properties',{}).get(prop,{}).get('expr',{}).get('Literal',{}).get('Value')
                  for e in objects.get(group,[]) if prop in e.get('properties',{})),None)
        return raw.strip("'") if isinstance(raw,str) else raw
    positions={}
    for v in rows:
        body=v.get('visual',{});objects=body.get('objects',{})
        if not body.get('visualType','').startswith('ZoomCharts') or value(objects,'legend','show')!='true':continue
        position=value(objects,'legend','position')
        if value(objects,'breadcrumb','show')=='true' and position!='bottom':
            emit('warning','BREADCRUMB_LEGEND_POSITION',f"{v['name']}: breadcrumbs require a bottom legend; inspect explicit/inherited placement.")
        if position:positions.setdefault(position,[]).append(v['name'])
    if len(positions)>1:
        emit('warning','PAGE_LEGEND_INCONSISTENT',f'Legend positions differ on this page: {positions}; coordinate placement or record the user exception.')


def review(plan=None, report=None, acceptance=None, control_gap=None):
    if control_gap is not None and (isinstance(control_gap, bool) or not isinstance(control_gap, (int, float)) or not math.isfinite(control_gap) or control_gap < 0):
        raise ValueError('control_gap must be a finite nonnegative number in report canvas units')
    findings=[]
    def emit(level,code,message):findings.append(dict(level=level,code=code,message=message))
    if acceptance is not None:
        if not isinstance(acceptance, dict) or not isinstance(acceptance.get('checks'), list):
            raise ValueError('Acceptance evidence needs a checks list')
        for check in acceptance['checks']:
            if not isinstance(check, dict) or not check.get('id') or check.get('status') not in ('passed','failed','unverified'):
                raise ValueError('Acceptance checks need an id and passed/failed/unverified status')
            if check['status']=='failed':
                emit('error','ACCEPTANCE_FAILED',f"{check['id']}: {check.get('note','Observed requirement failed; correct and recheck before acceptance.')}")
            elif check['status']=='unverified':
                emit('warning','ACCEPTANCE_UNVERIFIED',str(check['id']))
            elif not isinstance(check.get('evidence'),str) or not check['evidence'].strip():
                emit('error','ACCEPTANCE_WITHOUT_EVIDENCE',f"{check['id']}: a declared pass needs a concrete observation or evidence reference")
    panels={}
    if plan:
        for page in plan['pages']:
            # Optional exact analytical identities; do not infer sameness from titles.
            analytical = [p for p in page['panels'] if p.get('analysis')]
            for i, panel in enumerate(analytical):
                a = panel['analysis']
                for other in analytical[:i]:
                    b = other['analysis']
                    same_measure = bool(a.get('measure_ids')) and set(a['measure_ids']) == set(b.get('measure_ids', []))
                    same_category = bool(a.get('category_ids')) and set(a['category_ids']) == set(b.get('category_ids', []))
                    repeated = (same_measure and a.get('category_ids') != b.get('category_ids') or
                                same_category and a.get('measure_ids') != b.get('measure_ids'))
                    shared_switch = panel.get('parameter_group') and panel.get('parameter_group') == other.get('parameter_group')
                    if repeated and not shared_switch and not (panel.get('simultaneous_comparison_reason') or other.get('simultaneous_comparison_reason')):
                        emit('warning', 'REPEATED_ANALYSIS', f"{panel['title']} / {other['title']}: combine with a category/measure parameter and reclaim space, or record the benefit of simultaneous views.")
            complete = all(all(k in p for k in ('x','y','w','h')) for p in page['panels'])
            if complete:
                area = plan['width'] * plan['height']
                charts = [p for p in page['panels'] if p['kind'] not in ('kpi','table')]
                if page.get('purpose', 'overview') == 'overview' and len(charts) < 3 and not page.get('composition_reason'):
                    emit('warning','SPARSE_OVERVIEW',f"{page['name']}: plan 3–5 complementary charts or record an analytical reason for fewer.")
                for p in charts:
                    if p['kind'] in ('bar','time','donut') and len(p.get('data', [])) <= 7 and p['w']*p['h']/area > .22 and not p.get('space_reason'):
                        emit('warning','OVERSIZED_SPARSE_PANEL',f"{p['title']}: sparse content occupies over 22% of the canvas; review compact alternatives or record content needs.")
                kpis = [p for p in page['panels'] if p['kind'] == 'kpi']
                if sum(p['w']*p['h'] for p in kpis)/area > .12:
                    emit('warning','DOMINANT_KPI_BAND',f"{page['name']}: KPIs occupy over 12% of the canvas; verify compact content-sized cards and approved proportions.")
                if charts and min(p['y'] for p in page['panels'])/plan['height'] > .2:
                    emit('warning','LARGE_HEADER_BAND',f"{page['name']}: content starts below 20% of the canvas; inspect unused header space and control grouping.")
            for p in page['panels']:
                if p.get('id') in panels:emit('error','DUPLICATE_PANEL_ID',str(p['id']))
                if p.get('id'):panels[p['id']]=p
                if p['kind']=='bar' and p['w']/plan['width']>.4 and not p.get('width_reason'):
                    emit('warning','WIDE_BAR',f"{p['title']}: exceeds 40% of page width; narrow it or record a content-based reason.")
        for choice in plan.get('selected_configurations',[]):
            for panel_id in choice['panel_ids']:
                p=panels.get(panel_id)
                if p is None:
                    emit('error','MISSING_SELECTED_PANEL',f"{choice['choice']}: {panel_id}");continue
                features=set(p.get('features',[]))
                if p.get('configuration'):features.add(p['configuration'])
                missing=set(choice['required_features'])-features
                if missing:emit('error','SELECTION_NOT_IN_WIREFRAME',f"{choice['choice']}: missing {sorted(missing)}")
    visuals={}
    if report:
        page_paths=list((Path(report)/'definition/pages').glob('*/page.json'))
        if not page_paths:raise ValueError('Report needs definition/pages/*/page.json; no review performed')
        for page_path in page_paths:
            page=read(page_path);rows=[]
            for path in (page_path.parent/'visuals').glob('*/visual.json'):
                v=read(path);visuals[v['name']]=v;rows.append(v)
                if v.get('visual',{}).get('visualType','').removesuffix('_OrgStore')=='ZoomChartsPieChartPaidE77E4ED357DC402ABA005987437CF500':
                    check_slice_labels(v['visual'],v['name'],lambda level,where,message:emit(level,'DONUT_LABEL_CONTRACT',f'{where}: {message}'))
                if v.get('visual',{}).get('visualType','').startswith('ZoomChartsDrillDownComboBar') and v['position']['width']/page['width']>.4:
                    emit('warning','WIDE_REPORT_BAR',f"{v['name']}: exceeds 40% of {page.get('displayName',page['name'])}; review the brief's exception reason.")
            control_clearance(rows, page, page['height'] * .012 if control_gap is None else control_gap, emit)
            legend_coordination(rows, emit)
            nav=[v for v in rows if v.get('visual',{}).get('visualType')=='pageNavigator']
            for v in rows:
                body=v.get('visual',{})
                if body.get('visualType')!='actionButton':continue
                texts=[entry.get('properties',{}).get('text',{}).get('expr',{}).get('Literal',{}).get('Value','') for entry in body.get('objects',{}).get('text',[])]
                if not any('reset' in t.lower() for t in texts):continue
                if not any(t.strip("'").strip().lower()=='reset filters' for t in texts):
                    emit('warning','RESET_LABEL_REVIEW',f"{v['name']}: new report Reset defaults to 'Reset Filters'; preserve an explicit requested/existing label and review the icon-left horizontal arrangement.")
                pos=v['position']
                top_nav=[n for n in nav if n['position']['width']>=n['position']['height']]
                header_y=min((n['position']['y'] for n in top_nav),default=0)
                if pos['x']+pos['width']<page['width']*.85 or pos['y']>header_y+max(pos['height'],page['height']*.04):
                    emit('warning','RESET_NOT_IN_HEADER',f"{v['name']}: place Reset at the top-right on the navigation row, apart from slicers, or verify the explicit layout exception.")
                icons=body.get('objects',{}).get('icon',[])
                def literal(entry,key):return entry.get('properties',{}).get(key,{}).get('expr',{}).get('Literal',{}).get('Value')
                visible=any(literal(e,'show')=='true' for e in icons)
                graphic=any(literal(e,'shapeType') not in (None,"'blank'") or e.get('properties',{}).get('image') for e in icons)
                if not (visible and graphic):
                    emit('warning','RESET_ICON_UNVERIFIED',f"{v['name']}: verify a visible reset icon alongside the label; separately drawn icons need visual review.")
                if any(literal(e,'placement') in ("'right'","'above'","'below'") for e in icons):
                    emit('warning','RESET_ICON_PLACEMENT',f"{v['name']}: place the reset arrow left of its label on one vertically centered row; verify gap and balanced padding in saved default/hover/focus states.")
            titles=[v for v in rows if v.get('visual',{}).get('visualType')=='textbox' and v['position']['y']<page['height']*.2]
            for n in nav:
                pos=n['position']
                if pos['width']>=pos['height']:
                    for t in titles:
                        if t['position']['y']+t['position']['height']<=pos['y']:
                            emit('warning','TITLE_ABOVE_NAVIGATION',f"{page.get('displayName',page['name'])}: title/text above horizontal navigation; visually confirm global navigation is topmost.")
        for choice in (plan or {}).get('selected_configurations',[]):
            checks=choice.get('runtime_checks',[])
            if not checks:emit('warning','RUNTIME_FIDELITY_UNVERIFIED',f"{choice['choice']}: add real visual IDs and supported role/property checks after build.")
            for check in checks:
                v=visuals.get(check['visual_id'],{}).get('visual',{})
                if not v:emit('error','MISSING_SELECTED_VISUAL',check['visual_id']);continue
                for role in check.get('roles',[]):
                    if not v.get('query',{}).get('queryState',{}).get(role,{}).get('projections'):
                        emit('error','MISSING_SELECTED_ROLE',f"{choice['choice']}: {role}")
                for setting in check.get('settings',[]):
                    entries=v.get('objects',{}).get(setting['object'],[])
                    values=[e.get('properties',{}).get(setting['property'],{}).get('expr',{}).get('Literal',{}).get('Value') for e in entries if not e.get('selector')]
                    if setting['literal'] not in values:
                        emit('error','SELECTED_SETTING_MISMATCH',f"{choice['choice']}: {setting['object']}.{setting['property']}")
    return dict(errors=sum(f['level']=='error' for f in findings),warnings=sum(f['level']=='warning' for f in findings),findings=findings,
                limits='Declared plan and PBIR checks only. Inspect saved renders and exercise only authorized interactions; model, schema, visual versions and licenses have separate checks.')


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--plan',type=Path);p.add_argument('--report',type=Path);p.add_argument('--acceptance',type=Path)
    p.add_argument('--control-gap',type=float,help='External header clearance review gap in canvas units; default heuristic is 1.2%% of page height, not an acceptance threshold');a=p.parse_args()
    if not a.plan and not a.report and not a.acceptance:p.error('Provide --plan, --report and/or --acceptance')
    try:
        result=review(read(a.plan) if a.plan else None,a.report,read(a.acceptance) if a.acceptance else None,a.control_gap);print(json.dumps(result,ensure_ascii=True,indent=2));return 1 if result['errors'] else 0
    except (ValueError,OSError,KeyError,TypeError) as exc:p.error(str(exc))


if __name__=='__main__':raise SystemExit(main())

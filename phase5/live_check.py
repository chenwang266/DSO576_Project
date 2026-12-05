"""Verify the real hosted Phase 5 dashboard and compare served JavaScript to local source.

Example: uv run --with playwright python phase5/live_check.py --wake-if-asleep
Uses an ephemeral browser context; saved QA views never modify server data.
"""
from __future__ import annotations
import argparse, csv, hashlib, io, json, os, re, shutil, sys, time, traceback
from datetime import datetime, timezone
from pathlib import Path
try:
    from playwright.sync_api import sync_playwright
except ImportError as exc:
    raise SystemExit('Missing Playwright. Run uv run --with playwright python phase5/live_check.py') from exc
ROOT=Path(__file__).resolve().parents[1]
REPORT=ROOT/'phase5/reports/live_check.json'
SCREENSHOT=ROOT/'phase5/reports/screenshots/live_phase5.png'
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--url',default='https://dso576project-final1.streamlit.app/')
parser.add_argument('--wait-seconds',type=float,default=120,help='Total bound waiting for matching deployment; each browser wait is at most 30 seconds')
parser.add_argument('--browser-executable',help='Chrome/Edge path; otherwise discover installed browser or use Playwright Chromium')
parser.add_argument('--wake-if-asleep',action='store_true',help='Click the ordinary public Streamlit wake control if displayed')
args=parser.parse_args()
if not 1<=args.wait_seconds<=600:parser.error('--wait-seconds must be between 1 and 600')
def normalized(value):return value.replace('\r\n','\n').replace('\r','\n')
def sha(value):return hashlib.sha256(value.encode('utf-8')).hexdigest()
app_raw=normalized((ROOT/'site/dist/app.js').read_text(encoding='utf-8'))
analysis_raw=normalized((ROOT/'site/dist/analysis.js').read_text(encoding='utf-8'))
app_expected,removed=re.subn(r"^import .*? from './analysis\.js';\s*",'',app_raw,count=1)
if removed!=1:raise SystemExit('Local app import changed; update the source comparison to match streamlit_visual.py.')
app_expected=app_expected.replace('await fetch(','await fetchAsset(')
analysis_expected=re.sub(r'\bexport (?=const |function )','',analysis_raw)
# Match streamlit_visual.script's script-tag protection, without hashing compressed JSON.
app_expected=re.sub(r'</script',r'<\\/script',app_expected,flags=re.I)
analysis_expected=re.sub(r'</script',r'<\\/script',analysis_expected,flags=re.I)
result={'checked_at_utc':datetime.now(timezone.utc).isoformat(),'hosted_url':args.url,'verification':'actual hosted app in an ephemeral browser context','checks':[], 'source':{'local_app_js_sha256_lf':sha(app_raw),'local_analysis_js_sha256_lf':sha(analysis_raw),'expected_embedded_app_sha256_lf':sha(app_expected),'expected_embedded_analysis_sha256_lf':sha(analysis_expected.strip('\n'))},'page_errors':[]}
REPORT.parent.mkdir(parents=True,exist_ok=True);SCREENSHOT.parent.mkdir(parents=True,exist_ok=True)
def write():REPORT.write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8')
def record(name,passed,details):
    result['checks'].append({'name':name,'passed':passed,'details':details});write();print(name,passed,json.dumps(details,ensure_ascii=True),flush=True)
def check(name,fn):
    try:record(name,True,fn());return True
    except Exception as exc:record(name,False,{'error':str(exc),'trace':traceback.format_exc()[-1600:]});return False

def browser_path():
    candidates=[args.browser_executable,shutil.which('google-chrome'),shutil.which('chromium'),shutil.which('chromium-browser'),shutil.which('msedge')]
    if os.name=='nt':
        for base in [os.environ.get('PROGRAMFILES',''),os.environ.get('PROGRAMFILES(X86)',''),os.environ.get('LOCALAPPDATA','')]:
            if base:candidates.extend(str(Path(base)/suffix) for suffix in ['Google/Chrome/Application/chrome.exe','Microsoft/Edge/Application/msedge.exe'])
    if args.browser_executable and not Path(args.browser_executable).is_file():raise ValueError('Browser executable does not exist: '+args.browser_executable)
    return next((str(Path(c)) for c in candidates if c and Path(c).is_file()),None)
def compare_source(frame):
    inline=frame.locator('script:not([src])').all_text_contents()
    source=next((normalized(s) for s in reversed(inline) if 'const bundledAssets =' in s),'')
    app_matches=source.endswith(app_expected)
    ai=source.find(analysis_expected[:80]);pi=source.find(app_expected[:80],max(0,ai))
    actual_analysis=source[ai:pi].strip('\n') if ai>=0 and pi>ai else ''
    actual_app=source[pi:] if pi>=0 else ''
    info={'served_embedded_app_sha256_lf':sha(actual_app),'served_embedded_analysis_sha256_lf':sha(actual_analysis),'app_source_matches':app_matches,'analysis_source_matches':actual_analysis==analysis_expected.strip('\n')}
    return info

def wait_ready(frame):
    frame.locator('#loading').wait_for(state='hidden',timeout=30000)
    assert not frame.locator('#error').is_visible(),frame.locator('#error').inner_text()
def setfield(frame,key,value):
    frame.locator('#'+key).evaluate('(el,v)=>{el.value=String(v);el.dispatchEvent(new Event("change",{bubbles:true}));}',value);wait_ready(frame)
def tab(frame,name):frame.locator('[data-tab="'+name+'"]').click(timeout=30000);wait_ready(frame)
def count(frame):return int(frame.locator('#shortlist .metrics strong').first.inner_text().replace(',',''))
def open_saves(frame):
    if not frame.locator('.saved-views').evaluate('(el)=>el.open'):frame.locator('.saved-views > summary').click(timeout=30000)
def save(frame,name):open_saves(frame);frame.locator('#view-name').fill(name);frame.locator('#save-view').click(timeout=30000)
def restore(frame,name):
    open_saves(frame);frame.locator('#saved-view').select_option(name);frame.locator('#restore-view').click(timeout=30000);wait_ready(frame)
def download(page,frame,selector):
    with page.expect_download(timeout=30000) as event:frame.locator(selector).click(timeout=30000)
    return Path(event.value.path()).read_bytes()
def settings(frame):
    return frame.evaluate('''()=>{const out=Object.fromEntries(['snapshot','neighborhood','room','bedroom','stay','source','minimum','coverage'].map(k=>[k,document.getElementById(k).value]));out.minimum=+out.minimum;out.coverage=+out.coverage;out.scope=document.getElementById('priority-scope').value;out.top=+document.getElementById('top').value;out.direction=document.querySelector('[data-direction].active').dataset.direction;out.tab=document.querySelector('[data-tab].active').dataset.tab;return out}''')

with sync_playwright() as p:
    path=browser_path()
    try:browser=p.chromium.launch(**({'executable_path':path} if path else {}),headless=True,args=['--no-sandbox'])
    except Exception as exc:raise SystemExit('Browser launch failed. Supply --browser-executable PATH or run playwright install chromium. '+str(exc)) from exc
    context=browser.new_context(viewport={'width':1440,'height':1200},accept_downloads=True)
    page=context.new_page();page.set_default_timeout(30000)
    page.on('pageerror',lambda exc:result['page_errors'].append(str(exc)))
    frame=None
    try:
        def locate_deployment():
            global frame
            deadline=time.monotonic()+args.wait_seconds;last_reload=0;last={};woken=False
            response=page.goto(args.url,wait_until='domcontentloaded',timeout=min(30000,int(args.wait_seconds*1000)))
            result['initial_http_status']=response.status if response else None
            while time.monotonic()<deadline:
                if args.wake_if_asleep and not woken:
                    wake=page.get_by_text('Yes, get this app back up!',exact=True)
                    if wake.count() and wake.is_visible():wake.click(timeout=10000);woken=True;result['wake_requested']=True
                for candidate in page.frames:
                    try:
                        if candidate.locator('#current-segment').count():
                            last=compare_source(candidate)
                            if last['app_source_matches'] and last['analysis_source_matches'] and candidate.locator('#save-view').count():
                                frame=candidate;wait_ready(frame);result['source'].update(last);result['final_url']=page.url;result['page_title']=page.title();return {'source_matches_local':True,'frame_url':frame.url,'wake_requested':woken}
                    except Exception as exc:last={'transient_error':str(exc)[:400]}
                if time.monotonic()-last_reload>18 and time.monotonic()<deadline-5:
                    page.reload(wait_until='domcontentloaded',timeout=min(30000,max(1000,int((deadline-time.monotonic())*1000))));last_reload=time.monotonic()
                page.wait_for_timeout(min(1500,max(1,int((deadline-time.monotonic())*1000))))
            result['source'].update(last);result['visible_page_excerpt']=page.locator('body').inner_text()[:1200]
            raise AssertionError('Matching Phase 5 source was not served within the configured wait: '+json.dumps(last))
        matched=check('hosted_source_matches_local_app_and_analysis',locate_deployment)
        if matched:
            def defaults():
                assert frame.locator('#save-view').count()==1
                assert frame.locator('#detail .js-plotly-plot:visible').count()==2
                assert not frame.locator('#detail-context').evaluate('(el)=>el.open')
                frame.locator('body').screenshot(path=str(SCREENSHOT),timeout=30000)
                return {'visible_charts':2,'detail_context_collapsed':True,'save_view_control':True,'screenshot':str(SCREENSHOT.relative_to(ROOT)).replace('\\','/')}
            check('hosted_default_readability',defaults)
            def segments():
                tab(frame,'shortlist');assert frame.locator('#priority-scope').input_value()=='selected'
                cases=[]
                for neighborhood,bedroom in [('Hollywood','1 bedroom'),('Manhattan Beach','3 bedroom')]:
                    setfield(frame,'neighborhood',neighborhood);setfield(frame,'bedroom',bedroom)
                    assert count(frame)<=1
                    assert neighborhood in frame.locator('#selected-review h3').inner_text()
                    data=frame.locator('#priority-bars').evaluate('(el)=>el.data[0].customdata') if count(frame) else []
                    assert all(r[0]==neighborhood and r[1]=='Entire home/apt' and r[2]==bedroom for r in data)
                    cases.append({'neighborhood':neighborhood,'bedrooms':bedroom,'ranked':count(frame),'bar_customdata':data})
                setfield(frame,'bedroom','1 bedroom');setfield(frame,'priority-scope','comparable');comparable=count(frame);assert comparable>1
                data=frame.locator('#priority-bars').evaluate('(el)=>el.data[0].customdata');assert all(r[1]=='Entire home/apt' and r[2]=='1 bedroom' for r in data)
                setfield(frame,'priority-scope','market');market=count(frame);assert market>comparable
                return {'selected_segments':cases,'comparable_ranked':comparable,'market_ranked':market,'scope_control':True}
            check('hosted_segments_and_three_scopes',segments)
            def csv_export():
                setfield(frame,'priority-scope','market');setfield(frame,'top',5)
                records=list(csv.DictReader(io.StringIO(download(page,frame,'#shortlist-export').decode('utf-8-sig'))))
                assert len(records)==5 and [int(r['rank']) for r in records]==[1,2,3,4,5]
                expected={'review_scope':'market','selected_neighborhood':'Manhattan Beach','selected_room':'Entire home/apt','selected_bedroom':'1 bedroom','view_snapshot':'june','direction_filter':'Both','visible_priority_limit':'5','minimum_priced':'20','coverage_warning_threshold':'0.8'}
                for key,value in expected.items():assert all(r[key]==value for r in records),(key,[r.get(key) for r in records])
                assert all(r['canonical_fingerprint'] for r in records)
                return {'downloaded_rows':5,'verified_settings_metadata':expected}
            check('hosted_actual_csv5_with_scope_and_settings',csv_export)
            def saved_views():
                stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ');name_a='QA A '+stamp;name_b='QA B '+stamp
                setfield(frame,'priority-scope','selected');setfield(frame,'neighborhood','Hollywood');save(frame,name_a);a=settings(frame)
                for key,value in [('snapshot','march'),('neighborhood','Manhattan Beach'),('bedroom','3 bedroom'),('stay','2'),('source','1'),('minimum',12),('coverage',75),('priority-scope','comparable'),('top',10)]:setfield(frame,key,value)
                frame.locator('[data-direction="Premium"]').click(timeout=30000);save(frame,name_b);b=settings(frame)
                restore(frame,name_a);assert settings(frame)==a
                restore(frame,name_b);assert settings(frame)==b
                data=download(page,frame,'#export-views');doc=json.loads(data);assert {v['name'] for v in doc['views']}=={name_a,name_b}
                assert next(v['settings'] for v in doc['views'] if v['name']==name_a)==a
                assert next(v['settings'] for v in doc['views'] if v['name']==name_b)==b
                for name in [name_a,name_b]:frame.locator('#saved-view').select_option(name);frame.locator('#delete-view').click(timeout=30000)
                assert frame.locator('#saved-view option').count()==1
                frame.locator('#import-views').set_input_files({'name':'qa_views.json','mimeType':'application/json','buffer':data})
                frame.wait_for_function('document.getElementById("saved-view").options.length===3',timeout=30000)
                restore(frame,name_b);assert settings(frame)==b
                status=frame.locator('#view-status').inner_text()
                for name in [name_a,name_b]:frame.locator('#saved-view').select_option(name);frame.locator('#delete-view').click(timeout=30000)
                return {'saved_names':[name_a,name_b],'a_settings':a,'b_settings':b,'restore_a_b':True,'json_download_delete_import_restore':True,'final_restore_status':status,'temporary_views_deleted':True}
            check('hosted_save_restore_json_roundtrip',saved_views)
            def high_threshold():
                frame.locator('#reset').click(timeout=30000);wait_ready(frame)
                setfield(frame,'priority-scope','market');setfield(frame,'minimum',10000)
                assert count(frame)==0 and frame.locator('#priority-bars').count()==0
                assert 'No persistent price gap qualifies' in frame.locator('#shortlist-body').inner_text()
                return {'minimum_priced':10000,'ranked':0,'explained_empty_result':True}
            check('hosted_empty_high_threshold',high_threshold)
            def reset():
                frame.locator('#reset').click(timeout=30000);wait_ready(frame);tab(frame,'detail')
                assert frame.locator('#neighborhood').input_value()=='Hollywood' and frame.locator('#minimum').input_value()=='20'
                return {'filters_reset':True,'final_tab':'detail','context_ephemeral':True}
            check('hosted_reset_after_verification',reset)
            check('hosted_no_javascript_page_errors',lambda: {} if not result['page_errors'] else (_ for _ in ()).throw(AssertionError(result['page_errors'])))
    except Exception as exc:
        record('unexpected_browser_failure',False,{'error':str(exc),'trace':traceback.format_exc()[-1600:]})
    finally:
        result['completed_at_utc']=datetime.now(timezone.utc).isoformat()
        result['all_live_checks_passed']=len(result['checks'])==8 and all(c['passed'] for c in result['checks'])
        write();context.close();browser.close()
print('REPORT',REPORT,flush=True)
if not result['all_live_checks_passed']:sys.exit(1)

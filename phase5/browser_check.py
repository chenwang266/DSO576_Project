"""Browser regression checks for local Phase 5 static and Streamlit builds."""
from __future__ import annotations
import argparse, csv, functools, importlib.util, io, json, os, shutil, subprocess, sys, threading, time, traceback
from datetime import datetime, timezone
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.request import urlopen
try:
    from playwright.sync_api import sync_playwright
except ImportError as exc:
    raise SystemExit('Install QA dependencies: uv run --with streamlit --with playwright python phase5/browser_check.py') from exc
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--browser-executable', help='Chrome/Edge executable; otherwise discover installed browser or use Playwright Chromium')
parser.add_argument('--skip-live',action='store_true',help='Skip optional read-only deployed-site observation')
args=parser.parse_args()
if importlib.util.find_spec('streamlit') is None:
    raise SystemExit('Missing streamlit. Run uv run --with streamlit --with playwright python phase5/browser_check.py')
ROOT=Path(__file__).resolve().parents[1]
REPORT=ROOT/'phase5/reports/browser_check.json'
SHOTS=REPORT.parent/'screenshots'
browser_candidates=[args.browser_executable,shutil.which('google-chrome'),shutil.which('chromium'),shutil.which('msedge')]
if os.name=='nt':
    browser_candidates.extend([str(Path(base)/suffix) for base in [os.environ.get('PROGRAMFILES',''),os.environ.get('PROGRAMFILES(X86)',''),os.environ.get('LOCALAPPDATA','')] for suffix in ['Google/Chrome/Application/chrome.exe','Microsoft/Edge/Application/msedge.exe'] if base])
CHROME=next((str(Path(candidate)) for candidate in browser_candidates if candidate and Path(candidate).is_file()),None)
if args.browser_executable and CHROME!=str(Path(args.browser_executable)):
    raise SystemExit('Browser executable does not exist: '+args.browser_executable)
STATIC='http://127.0.0.1:18502'
WRAPPER='http://127.0.0.1:18503'
results={'checked_at_utc':datetime.now(timezone.utc).isoformat(),'environment':'local only; not deployed verification','checks':[],'page_errors':{}}
SHOTS.mkdir(parents=True,exist_ok=True)
def record(name,passed,details):
    results['checks'].append({'name':name,'passed':passed,'details':details});print(name,passed,details,flush=True)
    REPORT.write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf-8')
def check(name,fn):
    try: record(name,True,fn())
    except Exception as exc: record(name,False,{'error':str(exc),'trace':traceback.format_exc()[-1800:]})
def ready(f):
    f.locator('#current-segment').wait_for(timeout=60000)
    f.locator('#loading').wait_for(state='hidden',timeout=60000)
    assert not f.locator('#error').is_visible(),f.locator('#error').inner_text()
def setfield(f,key,value):
    f.locator('#'+key).evaluate('(el,v)=>{el.value=String(v);el.dispatchEvent(new Event("change",{bubbles:true}));}',value)
    ready(f)
def tab(f,name):
    f.locator('[data-tab="'+name+'"]').click();ready(f)
def shown(f):
    return int(f.locator('#shortlist .metrics strong').first.inner_text().replace(',',''))
def open_saves(f):
    if not f.locator('.saved-views').evaluate('(el)=>el.open'):f.locator('.saved-views > summary').click()
def save(f,name):
    open_saves(f);f.locator('#view-name').fill(name);f.locator('#save-view').click()
def restore(f,name):
    open_saves(f);f.locator('#saved-view').select_option(name);f.locator('#restore-view').click();ready(f)
def download(page, f, selector):
    with page.expect_download(timeout=15000) as d:f.locator(selector).click()
    return Path(d.value.path()).read_bytes()
def getsettings(f):
    return f.evaluate('''()=>Object.fromEntries(['snapshot','neighborhood','room','bedroom','stay','source','minimum','coverage'].map(k=>[k,document.getElementById(k).value]).concat([['scope',document.getElementById('priority-scope')?.value],['top',document.getElementById('top')?.value],['direction',document.querySelector('[data-direction].active')?.dataset.direction],['tab',document.querySelector('[data-tab].active')?.dataset.tab]]))''')
def apply_config(f,settings):
    for key in ['snapshot','neighborhood','room','bedroom','stay','source','minimum','coverage']:setfield(f,key,settings[key])
    tab(f,'shortlist');setfield(f,'priority-scope',settings['scope']);setfield(f,'top',settings['top'])
    f.locator('[data-direction="'+settings['direction']+'"]').click();ready(f)
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
server=ThreadingHTTPServer(('127.0.0.1',18502),functools.partial(Quiet,directory=str(ROOT/'site/dist')))
threading.Thread(target=server.serve_forever,daemon=True).start()

proc=subprocess.Popen([sys.executable,'-m','streamlit','run',str(ROOT/'streamlit_visual.py'),'--server.port=18503','--server.headless=true','--browser.gatherUsageStats=false'],cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.STDOUT)
try:
 with sync_playwright() as p:
    try:
        browser=p.chromium.launch(**({'executable_path':CHROME} if CHROME else {}),headless=True,args=['--no-sandbox'])
    except Exception as exc:
        raise SystemExit('Could not launch browser. Supply --browser-executable PATH or run playwright install chromium. '+str(exc)) from exc
    ctx=browser.new_context(viewport={'width':1440,'height':1100},accept_downloads=True)
    page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(STATIC,wait_until='domcontentloaded');ready(page)
    def default_check():
        assert page.locator('#detail .js-plotly-plot:visible').count()==2
        assert not page.locator('#detail-context').evaluate('(el)=>el.open')
        page.screenshot(path=str(SHOTS/'desktop_detail.png'),full_page=True)
        return {'visible_charts':2,'supporting_context_collapsed':True}
    check('static_default_readability',default_check)
    def scope_checks():
        tab(page,'shortlist');assert page.locator('#priority-scope').input_value()=='selected'
        observed=[]
        for neighborhood,room,bedroom in [('Hollywood','Entire home/apt','1 bedroom'),('Manhattan Beach','Entire home/apt','1 bedroom'),('Manhattan Beach','Private room','1 bedroom'),('Manhattan Beach','Private room','3 bedroom')]:
            for key,v in [('neighborhood',neighborhood),('room',room),('bedroom',bedroom)]:setfield(page,key,v)
            assert shown(page)<=1
            title=page.locator('#selected-review').inner_text();assert neighborhood in title and room.replace('Entire home/apt','Entire home') in title
            if shown(page):
                labels=page.locator('#priority-bars').evaluate('(el)=>el.data[0].y');assert len(labels)==1 and neighborhood in labels[0]
            observed.append({'neighborhood':neighborhood,'room':room,'bedroom':bedroom,'priorities':shown(page),'selected_status':title.splitlines()[:3]})
        setfield(page,'room','Entire home/apt');setfield(page,'bedroom','1 bedroom');setfield(page,'priority-scope','comparable');comparable=shown(page);assert comparable>1
        page.locator('#priority-overview > summary').click();page.locator('#patterns').wait_for();page.wait_for_function('document.querySelector("#patterns")?.data?.length>0')
        counts=page.locator('#patterns').evaluate('(el)=>el.data[0].x.reduce((a,b)=>a+b,0)');assert counts>=comparable
        data=page.locator('#priority-bars').evaluate('(el)=>el.data[0].customdata');assert all(row[1]=='Entire home/apt' and row[2]=='1 bedroom' for row in data)
        setfield(page,'priority-scope','market');market=shown(page);assert market>comparable
        page.locator('#priority-overview > summary').click();page.wait_for_function('document.querySelector("#patterns")?.data?.length>0');market_count=page.locator('#patterns').evaluate('(el)=>el.data[0].x.reduce((a,b)=>a+b,0)');assert market_count==2233
        return {'selected_cases':observed,'comparable_ranked':comparable,'comparable_candidate_count':counts,'market_ranked':market,'market_candidate_count':market_count}
    check('static_segment_and_scope_response',scope_checks)
    def export_check():
        setfield(page,'priority-scope','market');setfield(page,'top',5)
        text=download(page,page,'#shortlist-export').decode('utf-8-sig');records=list(csv.DictReader(io.StringIO(text)))
        assert len(records)==5;assert [int(r['rank']) for r in records]==[1,2,3,4,5]
        assert all(r['canonical_fingerprint'] for r in records)
        return {'downloaded_data_rows':len(records),'ranks':[r['rank'] for r in records]}
    check('static_actual_visible_csv_export',export_check)
    exported={}
    def save_checks():
        a={'snapshot':'march','neighborhood':'Hollywood','room':'Entire home/apt','bedroom':'1 bedroom','stay':'2','source':'1','minimum':12,'coverage':75,'scope':'comparable','direction':'Both','top':5}
        b={'snapshot':'june','neighborhood':'Manhattan Beach','room':'Entire home/apt','bedroom':'3 bedroom','stay':'1','source':'2','minimum':25,'coverage':90,'scope':'selected','direction':'Premium','top':15}
        apply_config(page,a);save(page,'A');sa=getsettings(page)
        apply_config(page,b);save(page,'B');sb=getsettings(page)
        restore(page,'A');assert getsettings(page)==sa
        restore(page,'B');assert getsettings(page)==sb
        page.reload(wait_until='domcontentloaded');ready(page);restore(page,'A');assert getsettings(page)==sa
        exported['bytes']=download(page,page,'#export-views');doc=json.loads(exported['bytes']);assert [v['name'] for v in doc['views']]==['A','B']
        exported['a']=sa;exported['b']=sb
        fresh=browser.new_context(viewport={'width':1440,'height':1100},accept_downloads=True);new=fresh.new_page();new.goto(STATIC,wait_until='domcontentloaded');ready(new);open_saves(new)
        assert new.locator('#saved-view option').count()==1
        new.locator('#import-views').set_input_files({'name':'views.json','mimeType':'application/json','buffer':exported['bytes']});new.wait_for_function('document.getElementById("saved-view").options.length===3')
        restore(new,'B');assert getsettings(new)==sb
        before=new.locator('#saved-view').inner_html();beforestate=getsettings(new)
        bad=json.loads(exported['bytes']);bad['views'][1]['settings']['coverage']=101
        new.locator('#import-views').set_input_files({'name':'bad.json','mimeType':'application/json','buffer':json.dumps(bad).encode()});new.wait_for_function('document.getElementById("view-status").textContent.includes("coverage")')
        assert new.locator('#saved-view').inner_html()==before and getsettings(new)==beforestate
        fresh.close()
        return {'saved_names':['A','B'],'restored_settings':sa,'reload_restore':True,'fresh_context_import_restore':True,'invalid_import_atomic':True}
    check('static_full_views_roundtrip_and_invalid_import',save_checks)
    def empty_check():
        tab(page,'shortlist');setfield(page,'priority-scope','market');setfield(page,'minimum',10000)
        assert shown(page)==0 and page.locator('#priority-bars').count()==0
        assert 'No persistent price gap qualifies' in page.locator('#shortlist-body').inner_text()
        return {'ranked':0,'explained_empty_result':True}
    check('static_empty_high_threshold',empty_check)
    def failed_restore_check():
        c=browser.new_context(accept_downloads=True);q=c.new_page();q.goto(STATIC,wait_until='domcontentloaded');ready(q);open_saves(q)
        q.locator('#import-views').set_input_files({'name':'views.json','mimeType':'application/json','buffer':exported['bytes']})
        q.wait_for_function('document.getElementById("saved-view").options.length===3')
        q.route('**/assets/evidence-1-2.json',lambda route:route.abort())
        q.locator('#saved-view').select_option('B');q.locator('#restore-view').click()
        q.locator('#error').wait_for(state='visible',timeout=15000)
        status=q.locator('#view-status').inner_text();error=q.locator('#error').inner_text();c.close()
        assert not status.startswith('Restored'),{'status':status,'error':error}
        return {'status':status,'error':error,'false_success_avoided':True}
    check('static_failed_restore_does_not_claim_success',failed_restore_check)
    def blocked_storage():
        c=browser.new_context(accept_downloads=True);c.add_init_script('Object.defineProperty(window,"localStorage",{get(){throw new DOMException("Disabled for QA","SecurityError")}})')
        q=c.new_page();q.goto(STATIC,wait_until='domcontentloaded');ready(q);save(q,'Memory view')
        assert 'session only' in q.locator('#view-status').inner_text()
        setfield(q,'neighborhood','Venice');restore(q,'Memory view');assert q.locator('#neighborhood').input_value()=='Hollywood'
        doc=json.loads(download(q,q,'#export-views'));assert doc['views'][0]['name']=='Memory view'
        c.close();return {'memory_restore':True,'portable_export':True,'storage_unavailable_message':True}
    check('static_storage_disabled_fallback',blocked_storage)
    def mobile_check():
        c=browser.new_context(viewport={'width':390,'height':844},is_mobile=True,device_scale_factor=1)
        q=c.new_page();q.goto(STATIC,wait_until='domcontentloaded');ready(q)
        widths=q.evaluate('({viewport:innerWidth,body:document.body.scrollWidth,root:document.documentElement.scrollWidth})');assert widths['body']<=392 and widths['root']<=392,widths
        q.screenshot(path=str(SHOTS/'mobile_detail.png'),full_page=True)
        tab(q,'shortlist');setfield(q,'priority-scope','market');q.wait_for_timeout(300)
        widths2=q.evaluate('({viewport:innerWidth,body:document.body.scrollWidth,root:document.documentElement.scrollWidth})');assert widths2['body']<=392 and widths2['root']<=392,widths2
        q.screenshot(path=str(SHOTS/'mobile_priorities.png'),full_page=True);c.close()
        return {'detail':widths,'priorities':widths2}
    check('static_mobile_390_no_page_overflow',mobile_check)
    results['page_errors']['static']=errors
    def wrapper_check():
        for _ in range(120):
            try:
                if urlopen(WRAPPER+'/_stcore/health',timeout=1).read()==b'ok':break
            except Exception:time.sleep(.5)
        c=browser.new_context(viewport={'width':1440,'height':1200},accept_downloads=True);q=c.new_page();errs=[];q.on('pageerror',lambda e:errs.append(str(e)))
        q.goto(WRAPPER,wait_until='domcontentloaded');frame=None
        deadline=time.monotonic()+100
        while time.monotonic()<deadline:
            for f in q.frames:
                try:
                    if f.locator('#current-segment').count():frame=f;break
                except Exception:pass
            if frame:break
            if q.locator('[data-testid="stException"]').count():raise AssertionError(q.locator('[data-testid="stException"]').inner_text())
            time.sleep(.5)
        assert frame is not None,'No dashboard iframe; '+q.locator('body').inner_text()[:1500]
        ready(frame);assert frame.locator('#detail .js-plotly-plot:visible').count()==2
        save(frame,'Wrapper A');message=frame.locator('#view-status').inner_text()
        encoded=download(q,frame,'#export-views');doc=json.loads(encoded);assert doc['views'][0]['name']=='Wrapper A'
        frame.locator('#import-views').set_input_files({'name':'views.json','mimeType':'application/json','buffer':exported['bytes']});frame.wait_for_function('document.getElementById("saved-view").options.length>=3')
        restore(frame,'B');assert getsettings(frame)==exported['b']
        q.screenshot(path=str(SHOTS/'streamlit_wrapper.png'),full_page=True)
        results['page_errors']['streamlit']=errs
        c.close();return {'frontend_loaded':True,'save_status':message,'downloaded_names':[v['name'] for v in doc['views']],'import_restore_all_settings':True,'page_errors':errs}
    check('streamlit_actual_iframe_save_export_import',wrapper_check)
    def live_check():
        c=browser.new_context(viewport={'width':1280,'height':900});q=c.new_page()
        try:
            response=q.goto('https://dso576project-final1.streamlit.app/',wait_until='domcontentloaded',timeout=25000);q.wait_for_timeout(3500)
            observed={'final_url':q.url,'http_status':response.status if response else None,'page_title':q.title(),'visible_text_excerpt':q.locator('body').inner_text()[:2000],'frames':[f.url[:180] for f in q.frames]}
            results['live_read_only_observation']=observed
            return observed
        finally:c.close()
    if not args.skip_live:check('live_read_only_access_observation',live_check)
    browser.close()
finally:
    proc.terminate()
    try:proc.wait(timeout=10)
    except subprocess.TimeoutExpired:proc.kill()
    server.shutdown()
    results['all_local_checks_passed']=all(c['passed'] for c in results['checks'] if not c['name'].startswith('live_'))
    REPORT.write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf-8')
print('REPORT',REPORT,flush=True)
if not results.get('all_local_checks_passed'): raise SystemExit(1)

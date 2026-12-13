#!/usr/bin/env python3
"""Actual Chromium smoke and CLI parity, using only local snapshot assets."""
import argparse,functools,http.server,json,os,subprocess,threading,sys,mimetypes
from urllib.parse import urlsplit
from urllib.request import urlopen
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args):pass

def run(screenshot=None, executable=None, fixture=False,offline=False):
    server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(ROOT)))
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start();local=f'http://127.0.0.1:{server.server_port}/site/';url='https://registry.test/site/' if fixture else local
    with urlopen(local+'data.json',timeout=5) as response:assert json.load(response)['schema_version']==3
    try:
        with sync_playwright() as p:
            launch={'headless':True,'args':['--no-sandbox','--disable-dev-shm-usage']}
            if executable:launch['executable_path']=executable
            browser=p.chromium.launch(**launch);page=browser.new_page(viewport={'width':1440,'height':1050});errors=[];external=[]
            if fixture:
                def route_asset(route):
                    name=urlsplit(route.request.url).path.removeprefix('/site/') or 'index.html'
                    if name not in {'index.html','style.css','app.mjs','search.mjs','data.json','manifest.json'}:route.fulfill(status=404,body='not found');return
                    route.fulfill(status=200,content_type='text/javascript' if name.endswith('.mjs') else mimetypes.guess_type(name)[0],body=(ROOT/'site'/name).read_bytes())
                page.route('https://registry.test/site/**',route_asset)
            page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda req:external.append(req.url) if not req.url.startswith(url) and not req.url.startswith('data:') else None)
            if offline:page.set_content((ROOT/'site/catalog.html').read_text(encoding='utf-8'))
            else:page.goto(url)
            page.wait_for_selector('tbody tr[data-resource-id]');page.locator('#error').wait_for(state='attached')
            def rows():return page.locator('tbody tr[data-resource-id]').evaluate_all('(xs)=>xs.map(x=>x.dataset.resourceId)')
            first=rows();assert len(first)==25,first
            page.select_option('#sort','stars-desc');ids=rows();expected=json.loads(subprocess.check_output(['node',str(ROOT/'scripts/osu-index.mjs'),'search','--plan',json.dumps({'sort':'stars-desc','limit':25})],text=True))['ordered_ids'];assert ids==expected,(ids,expected)
            page.check('#zero');page.select_option('#unknown','exclude');ids=rows();assert all(page.locator(f'tr[data-resource-id="{rid}"] td:nth-child(2)').inner_text().splitlines()[0]=='0' for rid in ids)
            page.click('#reset');page.fill('#query','他の技能を固定して一つのスキルだけ違う譜面を検索');assert 'mapmatcher' in rows()[:10],rows()
            page.click('#reset');page.select_option('#capability','replay.decode');page.select_option('#target','lazer');page.select_option('#facet','file-read');page.select_option('#language','Rust');page.select_option('#unknown','exclude');assert 'osr-rs' in rows(),rows()
            page.locator('tr[data-resource-id="osr-rs"] details summary').click();assert page.get_by_text('lib.rs exports parse_replay',exact=False).count()>0
            page.fill('#version','2099.1.0');assert not rows();assert 'No matching records' in page.locator('#rows').inner_text()
            page.click('#reset');page.click('#next');second=rows();assert set(first).isdisjoint(second);page.click('#prev');assert rows()==first
            page.select_option('#sort','pushed-desc');assert rows();assert not errors,errors;assert not external,external
            if screenshot:page.screenshot(path=str(screenshot),full_page=False)
            # Small viewport can scroll horizontally inside the table, not the entire page.
            page.set_viewport_size({'width':390,'height':844});assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1');page.click('#reset');assert rows()
            result={'browser':browser.version,'transport':'self-contained offline HTML on about:blank; Python loopback GET checked separately' if offline else 'intercepted offline fixture' if fixture else 'real loopback HTTP','checks':['initial 25 rows','CLI sort parity','confirmed 0 stars','Japanese query','scoped filter','evidence expansion','version negative','pagination round trip','no page errors','no external requests','mobile overflow'],'passed':True};browser.close();print(json.dumps(result,indent=2));return result
    finally:server.shutdown();server.server_close();thread.join(timeout=3)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--screenshot',type=Path);p.add_argument('--chromium');p.add_argument('--report',type=Path);p.add_argument('--fixture',action='store_true',help='Offline asset interception, not a live network check');p.add_argument('--offline',action='store_true',help='Test self-contained HTML without navigation');a=p.parse_args();r=run(a.screenshot,a.chromium,a.fixture,a.offline)
 if a.report:a.report.write_text(json.dumps(r,indent=2)+'\n')

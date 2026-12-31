import argparse, hashlib, json
from pathlib import Path
from playwright.sync_api import sync_playwright
parser=argparse.ArgumentParser(description='Offline render of two fictional local HTML treatments; requires an existing Playwright and Chromium.')
parser.add_argument('--browser',required=True,type=Path);parser.add_argument('--source',required=True,type=Path);parser.add_argument('--output',required=True,type=Path)
args=parser.parse_args();root=args.source.resolve();out=args.output.resolve();out.mkdir(parents=True,exist_ok=False)
receipts=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=str(args.browser.resolve()),args=['--disable-dev-shm-usage'])
 for state in ('before','after'):
  for w,h in ((1280,900),(768,1024),(390,844),(320,700)):
   for motion in ('no-preference','reduce'):
    page=b.new_page(viewport={'width':w,'height':h},device_scale_factor=1,reduced_motion=motion,offline=True)
    errors=[]; requests=[]
    page.on('pageerror',lambda err:errors.append(str(err)))
    page.on('request',lambda request:requests.append(request.url))
    page.goto((root/f'{state}.html').as_uri());page.wait_for_load_state('load')
    label=f'{state}-{w}-{motion}'
    expected=['Revised route plan','Open question','Can the Central territory accommodate the pending visit without displacing a staffed commitment?','Planned visits','18','Currently staffed','17','Pending visit','1','Estimated additional drive time','35 min','North','6/6','Central','5/6','South','Estimate basis','Illustrative example only. No live dispatch.']
    body=page.locator('body').inner_text()
    checks={'all_facts':all(x in body for x in expected),'no_horizontal_overflow':page.evaluate('document.documentElement.scrollWidth<=innerWidth'),'no_console_error':not errors,'only_local_source':all(url==(root/f'{state}.html').as_uri() for url in requests),'closed_initially':not page.locator('details').evaluate('(e)=>e.open'),'page_title':page.title()==f'Field plan | {state.title()}','motion':page.evaluate('matchMedia("(prefers-reduced-motion: reduce)").matches')==(motion=='reduce')}
    text_norm=lambda v:" ".join(v.split())
    metrics=[text_norm(v) for v in page.locator('.grid .card' if state=='before' else '.metrics .metric').all_inner_texts()]
    territories=[text_norm(v) for v in page.locator('.territories .card' if state=='before' else '.territories .row').all_inner_texts()]
    checks['exact_label_value_association']=metrics==['Planned visits 18','Currently staffed 17','Pending visit 1','Estimated additional drive time 35 min']
    checks['exact_territory_value_association']=territories==['North 6/6 staffed visits','Central 5/6 staffed visits','South 6/6 staffed visits']
    checks['not_color_only']=state=='before' or page.locator('.segments[aria-hidden="true"]').count()==3 and page.locator('.central .segments .open').count()==1
    checks['bounded_text_contrast']=page.evaluate(r"""() => {
      const rgb=x=>x.match(/\d+(?:\.\d+)?/g).map(Number);
      const lin=v=>{v/=255;return v<=.04045?v/12.92:((v+.055)/1.055)**2.4};
      const lum=v=>[.2126,.7152,.0722].reduce((s,w,i)=>s+w*lin(v[i]),0);
      const nodes=[...document.querySelectorAll('h1,h2,small,summary,footer,.hero p,.metric span,.metric strong,.row strong,.row span:last-child,.card,.card strong')];
      return nodes.every(e=>{
        let bg=e;while(bg && getComputedStyle(bg).backgroundColor==='rgba(0, 0, 0, 0)')bg=bg.parentElement;
        const color=rgb(getComputedStyle(e).color),back=bg?rgb(getComputedStyle(bg).backgroundColor):[255,255,255];
        const a=lum(color),b=lum(back);return (Math.max(a,b)+.05)/(Math.min(a,b)+.05)>=4.5;
      });
    }""")
    page.screenshot(path=str(out/f'{label}-closed.png'),full_page=True,animations='disabled')
    page.keyboard.press('Tab');checks['keyboard_focus']=page.locator('summary').evaluate('(e)=>e===document.activeElement')
    checks['focus_outline']=page.locator('summary').evaluate('(e)=>getComputedStyle(e).outlineStyle!="none" && parseFloat(getComputedStyle(e).outlineWidth)>0')
    page.keyboard.press('Enter');checks['keyboard_opens']=page.locator('details').evaluate('(e)=>e.open')
    checks['exposes_qualification']=page.get_by_text('Fictional planning counts',exact=False).is_visible()
    checks['no_overflow_open']=page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    page.screenshot(path=str(out/f'{label}-open.png'),full_page=True,animations='disabled')
    page.keyboard.press('Enter');checks['keyboard_closes']=not page.locator('details').evaluate('(e)=>e.open')
    page.locator('summary').click();checks['pointer_opens']=page.locator('details').evaluate('(e)=>e.open')
    page.locator('summary').click();checks['pointer_closes']=not page.locator('details').evaluate('(e)=>e.open')
    page.keyboard.press('Tab');checks['focus_not_trapped']=not page.locator('summary').evaluate('(e)=>e===document.activeElement')
    receipts.append({'treatment':state,'width':w,'height':h,'motion':motion,'browser':b.version,'source_sha256':hashlib.sha256((root/f'{state}.html').read_bytes()).hexdigest(),'checks':checks,'errors':errors,'capture_sha256':{f'{label}-{kind}.png':hashlib.sha256((out/f'{label}-{kind}.png').read_bytes()).hexdigest() for kind in ('closed','open')}})
    print(label, sum(checks.values()),len(checks), [k for k,v in checks.items() if not v])
    page.close()
 b.close()
(out/'receipt.json').write_text(json.dumps(receipts,indent=2)+'\n')
assert all(all(r['checks'].values()) for r in receipts)

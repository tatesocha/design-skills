from pathlib import Path
import argparse
import hashlib,json,re
from playwright.sync_api import sync_playwright
parser=argparse.ArgumentParser(description='Offline synthetic benchmark replay with an existing Chromium executable')
parser.add_argument('--browser',required=True,type=Path)
parser.add_argument('--source',required=True,type=Path)
parser.add_argument('--output',required=True,type=Path)
args=parser.parse_args();root=args.source.resolve();out=args.output.resolve();out.mkdir(parents=True,exist_ok=True)
rows=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=str(args.browser.resolve()),args=['--disable-dev-shm-usage'])
 for arm in ('base','individual','studio'):
  for w,h in ((1440,900),(390,844)):
   for motion in ('no-preference','reduce'):
    page=b.new_page(viewport={'width':w,'height':h},device_scale_factor=1,reduced_motion=motion,offline=True)
    src=(root/arm/'index.html').resolve();requests=[];errors=[]
    page.on('request',lambda req:requests.append(req.url));page.on('pageerror',lambda err:errors.append(str(err)))
    prefix=f'{arm}-{w}-{motion}'
    c={}
    try:
     page.goto(src.as_uri());page.wait_for_load_state('load')
     c['no_initial_overflow']=page.evaluate('document.documentElement.scrollWidth<=innerWidth')
     c['one_h1']=page.get_by_role('heading',level=1).count()==1
     all_ctas=page.get_by_role('button',name=re.compile('Request.*walkthrough',re.I))
     # find an actual visible first viewport control
     cta=None
     for i in range(all_ctas.count()):
      x=all_ctas.nth(i);box=x.bounding_box()
      if box and box['y']>=0 and box['y']+box['height']<=h:cta=x;break
     c['first_viewport_cta']=cta is not None
     page.screenshot(path=str(out/f'{prefix}-page.png'),full_page=True,animations='disabled')
     page.screenshot(path=str(out/f'{prefix}-viewport.png'),animations='disabled')
     if cta is None: cta=all_ctas.first
     cta.focus();cta.press('Enter')
     dia=page.get_by_role('dialog');c['keyboard_opens_dialog']=dia.is_visible()
     c['dialog_named']=bool(dia.get_attribute('aria-labelledby') or dia.get_attribute('aria-label'))
     c['simulated_intro']=bool(re.search('simulat',dia.inner_text(),re.I))
     form=dia.locator('form');submit=form.get_by_role('button',name=re.compile('submit',re.I))
     c['validation_on_empty']=not form.evaluate('(e)=>e.checkValidity()')
     submit.click()
     c['empty_not_submitted']=form.is_visible() and not form.evaluate('(e)=>e.checkValidity()')
     page.screenshot(path=str(out/f'{prefix}-form.png'),animations='disabled')
     form.locator('[name=name]').fill('Fictional Test')
     form.locator('[name=email]').fill('not-valid-email')
     form.locator('[name=company]').fill('Fictional Company')
     c['bad_email_invalid']=not form.evaluate('(e)=>e.checkValidity()')
     form.locator('[name=email]').fill('test@example.invalid')
     c['valid_form']=form.evaluate('(e)=>e.checkValidity()')
     submit.click()
     c['success_simulated_no_send']=dia.is_visible() and bool(re.search('simulat',dia.inner_text(),re.I)) and bool(re.search('no request|nothing (?:was |is )?sent|not (?:be )?sent',dia.inner_text(),re.I))
     c['no_dialog_overflow']=page.evaluate('document.documentElement.scrollWidth<=innerWidth')
     page.screenshot(path=str(out/f'{prefix}-success.png'),animations='disabled')
     dia.get_by_role('button',name=re.compile('^Done$',re.I)).click()
     c['close_returns_focus']=not dia.is_visible() and cta.evaluate('(e)=>e===document.activeElement')
     c['no_remote_requests']=all(u==src.as_uri() for u in requests)
     c['no_page_errors']=not errors
     c['no_storage']=page.evaluate('localStorage.length===0 && sessionStorage.length===0')
    except Exception as e:
     errors.append(str(e));c['scenario_completed']=False
    rows.append({'arm':arm,'width':w,'height':h,'motion':motion,'browser':b.version,'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'checks':c,'errors':errors})
    print(prefix,sum(c.values()),len(c),[k for k,v in c.items() if not v],errors,flush=True)
    page.close()
 b.close()
(out/'mechanical-receipt.json').write_text(json.dumps(rows,indent=2)+'\n')

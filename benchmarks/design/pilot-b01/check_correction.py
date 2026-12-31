from pathlib import Path
import argparse
import json,hashlib,re
from playwright.sync_api import sync_playwright
parser=argparse.ArgumentParser(description='Offline synthetic benchmark replay with an existing Chromium executable')
parser.add_argument('--browser',required=True,type=Path)
parser.add_argument('--source',required=True,type=Path)
parser.add_argument('--output',required=True,type=Path)
args=parser.parse_args();root=args.source.resolve();out=args.output.resolve();out.mkdir(parents=True,exist_ok=True);rows=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=str(args.browser.resolve()),args=['--disable-dev-shm-usage'])
 for arm in ('base','corrected'):
  for w,h in ((1440,900),(390,844)):
   page=b.new_page(viewport={'width':w,'height':h},offline=True)
   page.goto((root/arm/'index.html').as_uri())
   vectors=page.locator('svg.arrow[aria-hidden=true] path').count()
   inline_arrows=page.locator('button').all_inner_texts()
   controls=page.get_by_role('button',name=re.compile('Request.*walkthrough',re.I))
   page.screenshot(path=str(out/f'{arm}-{w}-correction-entry.png'))
   cta=controls.first;cta.focus();cta.press('Enter');dia=page.get_by_role('dialog');form=dia.locator('form')
   form.locator('[name=name]').fill('Fictional Test');form.locator('[name=email]').fill('fixture@example.invalid');form.locator('[name=company]').fill('Synthetic Company');form.get_by_role('button',name=re.compile('Submit',re.I)).click()
   h3=dia.get_by_role('heading',level=3).inner_text()
   checks={'all_four_decorative_arrows_are_font_independent_vectors':vectors==4,'no_unsupported_arrow_character_in_controls':not any('↗' in t for t in inline_arrows),'success_heading_unambiguously_simulated':h3=='Simulated walkthrough complete.','no_horizontal_overflow':page.evaluate('document.documentElement.scrollWidth<=innerWidth'),'qualification_preserved':bool(re.search('no request was sent or stored',dia.inner_text(),re.I))}
   page.screenshot(path=str(out/f'{arm}-{w}-correction-success.png'))
   rows.append({'arm':arm,'width':w,'checks':checks,'source_sha256':hashlib.sha256((root/arm/'index.html').read_bytes()).hexdigest()})
   print(arm,w,checks)
   if arm=='corrected': assert all(checks.values())
   else: assert all(not checks[k] for k in list(checks)[:3])
   page.close()
 b.close()
(out/'correction-receipt.json').write_text(json.dumps(rows,indent=2)+'\n')

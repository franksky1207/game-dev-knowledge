#!/usr/bin/env python3
"""Project-owned sandbox prototype, browser verification (not a real device or screen reader)."""
from pathlib import Path
import argparse,json
from playwright.sync_api import sync_playwright
VIEWPORTS=[(1280,900),(1440,900),(390,844),(320,720),(844,390),(1024,360)]
p=argparse.ArgumentParser();p.add_argument('--chrome',required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--screenshots',type=Path);a=p.parse_args()
url=Path(__file__).with_name('geometry-view.html').resolve().as_uri()
rows=[]
with sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path=a.chrome,args=['--no-sandbox'])
  version=browser.version
  for size in VIEWPORTS:
    for fit in ['stretch','equal']:
      context=browser.new_context(viewport={'width':size[0],'height':size[1]},device_scale_factor=1,has_touch=True)
      page=context.new_page()
      errors=[]
      page.on('pageerror',lambda exc:errors.append(str(exc)))
      page.goto(url+'?fit='+fit)
      page.wait_for_function("window.evidence && window.evidence().transform.w > 10")
      baseline=page.evaluate('window.evidence()')
      assert baseline['bodyWidth']==size[0]
      # Native keyboard button: B begins (2,2); three downward moves solve.
      down=page.locator('[data-move="0,-1"]')
      down.focus()
      for i in range(3):down.press('Enter')
      page.locator('#check').click()
      assert page.locator('#feedback').inner_text()=='正確'
      keyboard=page.evaluate('window.evidence()')
      assert keyboard['model']['b']=={'x':2,'y':-1}
      assert 'B 點（2, -1）' in keyboard['visibleDescription']
      page.locator('#reset').click()
      page.locator('#by').fill('-1')
      page.locator('#by').press('Tab')
      page.locator('#check').click()
      assert page.locator('#feedback').inner_text()=='正確'
      page.locator('#reset').click()
      current=page.evaluate('window.evidence()')
      # Drag from B to exact domain point (2,-1) using board transform.
      b=page.locator('#handleHit').bounding_box();tr=current['transform'];board=current['board']
      tx=board['x']+tr['cx']+2*tr['sx'];ty=board['y']+tr['cy']+tr['sy']
      page.mouse.move(b['x']+b['width']/2,b['y']+b['height']/2)
      page.mouse.down();page.mouse.move(tx,ty,steps=8);page.mouse.up()
      page.locator('#check').click()
      assert page.locator('#feedback').inner_text()=='正確'
      after=page.evaluate('window.evidence()')
      assert after['model']['b']=={'x':2,'y':-1}
      page.locator('#reset').click()
      current=page.evaluate('window.evidence()')
      box=page.locator('#handleHit').bounding_box();tr=current['transform'];board=current['board']
      tx=board['x']+tr['cx']+2*tr['sx'];ty=board['y']+tr['cy']+tr['sy']
      cdp=context.new_cdp_session(page)
      def touch(kind,points):cdp.send('Input.dispatchTouchEvent',{'type':kind,'touchPoints':points})
      cx=box['x']+box['width']/2;cy=box['y']+box['height']/2
      touch('touchStart',[{'x':cx,'y':cy}])
      for n in range(1,9):touch('touchMove',[{'x':cx+(tx-cx)*n/8,'y':cy+(ty-cy)*n/8}])
      touch('touchEnd',[])
      page.locator('#check').click()
      assert page.locator('#feedback').inner_text()=='正確'
      assert page.evaluate('window.evidence().model.b')=={'x':2,'y':-1}
      cdp.detach()
      # Resize/rotate should not rewrite model or alter answer.
      page.set_viewport_size({'width':size[1],'height':size[0]})
      page.wait_for_function("window.evidence().transform.w === document.querySelector('#board').getBoundingClientRect().width")
      page.locator('#check').click()
      assert page.locator('#feedback').inner_text()=='正確'
      rotated=page.evaluate('window.evidence()')
      assert rotated['model']==after['model']
      for state in [baseline,keyboard,after,rotated]:
        b=state['board']
        assert all(label['x']>=b['x'] and label['y']>=b['y'] and label['right']<=b['right'] and label['bottom']<=b['bottom'] for label in state['labels'])
        ratio=state['circle']['width']/state['circle']['height']
        if fit=='equal':assert abs(ratio-1)<1e-5
      if a.screenshots and size in [(390,844),(844,390)]:
        page.set_viewport_size({'width':size[0],'height':size[1]})
        page.wait_for_timeout(100)
        a.screenshots.mkdir(parents=True,exist_ok=True)
        page.screenshot(path=str(a.screenshots/f"{size[0]}x{size[1]}-{fit}.png"),full_page=True)
      assert not errors
      rows.append({'viewport':size,'layout':fit,'circleRatio':round(baseline['circle']['width']/baseline['circle']['height'],6),
                   'rotationRatio':round(rotated['circle']['width']/rotated['circle']['height'],6),
                   'bodyOverflow':0,'labelBoundsOK':True,'keyboardAnswer':'correct','numericInputAnswer':'correct','pointerAnswer':'correct','syntheticTouchAnswer':'correct','rotationPreserved':True,
                   'descriptionMatches':True,'pageErrors':errors})
      context.close()
  browser.close()
a.output.write_text(json.dumps({'browserVersion':version,'tests':rows},ensure_ascii=False,indent=2)+'\n')

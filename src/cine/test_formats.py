from playwright.sync_api import sync_playwright
from pathlib import Path
from PIL import Image
import sys, os
file=Path(__file__).resolve().parents[2]/'index.html'
out=Path(sys.argv[1]).resolve()
out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(channel=os.getenv('TEST_BROWSER','chrome'),headless=True)
 page=b.new_page(offline=True,accept_downloads=True,viewport={'width':1366,'height':800})
 errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.on('console',lambda m: print(m.text[:220]) if m.type=='warning' else None)
 page.goto(file.as_uri())
 def save(btn,name):
  with page.expect_download(timeout=100000) as dl:page.click('#'+btn)
  d=dl.value
  if not page.is_checked('#showTo'):assert '小满' not in d.suggested_filename
  d.save_as(out/name)
  print(name,d.suggested_filename,flush=True)
 page.fill('#recipient','小满')
 page.fill('#author','阿云')
 page.screenshot(path=out/'portrait.png',full_page=True)
 page.click('#last')
 page.wait_for_function("movie.currentTime>16.3")
 page.click('#horizontal')
 page.wait_for_function("movie.videoWidth==1280 && movie.currentTime>16.4 && !movie.paused")
 page.click('#play')
 time=page.evaluate("movie.currentTime")
 page.click('#vertical')
 page.wait_for_function("movie.videoWidth==720 && !movie.seeking")
 assert abs(page.evaluate("movie.currentTime")-time)<.1
 for mode in ['horizontal','vertical']:
  page.click('#'+mode)
  for i in [3,1,2,0]:
   page.set_checked('#showTo',bool(i&1))
   page.set_checked('#showBy',bool(i&2))
   assert page.input_value('#recipient')=='小满' and page.input_value('#author')=='阿云'
   base=mode+str(i)
   save('jpg',base+'.jpg')
   save('gif',base+'.gif')
   for ext in ['jpg','gif']:
    im=Image.open(out/(base+'.'+ext))
    assert (im.width>im.height)==(mode=='horizontal')
    if ext=='gif':assert im.n_frames==80
   if i==1:page.screenshot(path=out/(mode+'.png'),full_page=True)
  for width,height in [(320,660),(390,844),(768,1024),(1280,720)]:
   page.set_viewport_size({'width':width,'height':height})
   assert page.evaluate('document.documentElement.scrollWidth')<=width
   if width==390:page.screenshot(path=out/(mode+'m.png'),full_page=True)
  page.set_checked('#showBy',mode=='horizontal')
  page.set_checked('#showTo',mode=='vertical')
  save('mp4',mode+'.mp4')
 assert not errors,errors
 b.close()


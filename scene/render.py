import os
from playwright.sync_api import sync_playwright
from pathlib import Path
import shutil
p=Path(__file__).resolve().parent
html='<!doctype html><meta charset="utf-8"><title>Microwave and dinnerware | drag to rotate, scroll to zoom, double-click to reset</title><style>body{margin:0}canvas{touch-action:none;cursor:grab}</style><canvas></canvas>'
for f in ['three.min.js','scene.js']:html+='<script>'+ (p/f).read_text()+'</script>'
(p/'Microwave.html').write_text(html)
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=os.getenv('CHROME_BIN'),args=['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader'])
 page=b.new_page(viewport={'width':1500,'height':1110},device_scale_factor=2)
 page.on('pageerror',lambda err:print(err,flush=True))
 page.goto((p/'Microwave.html').as_uri());page.wait_for_function('window.ready',timeout=15000)
 page.screenshot(path=str(p.parent/'fig/microwave.png'))
 b.close()

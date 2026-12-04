"""Run against local built pages with external requests blocked."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright, expect


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args):
        pass


root=Path(__file__).resolve().parents[1]
with ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=root/'dist')) as server, sync_playwright() as p:
    Thread(target=server.serve_forever,daemon=True).start()
    url=f'http://127.0.0.1:{server.server_port}/'
    browser=p.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH') or None)
    for width in (390,1440):
        page=browser.new_page(viewport={'width':width,'height':960})
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.route('https://**',lambda r:r.abort())
        page.goto(url+'#2ABCB-RPI5')
        detail=page.locator('#detail')
        expect(detail).to_be_focused()
        expect(detail).to_contain_text('6862345')
        expect(detail).to_contain_text('6862346')
        assert detail.bounding_box()['y']<150
        page.goto(url)
        page.evaluate('window.scrollTo(0,0)')
        page.screenshot(path=f'/tmp/gear-{width}.png')
        for a in page.locator('.pick').all():
            key=a.get_attribute('href')[1:]
            a.click()
            expect(detail).to_contain_text(key)
            expect(detail).to_be_focused()
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        for a in page.locator('#discover .chip').all():
            count=int(a.locator('b').inner_text())
            a.click()
            expect(page.locator('.result')).to_have_count(count)
        page.locator('#surprise').click()
        expect(detail).to_be_focused()
        page.locator('#reset').click()
        for q,expected in [('FCC ID: 2ABCB RPI5','Raspberry Pi 5'),('6862345','Raspberry Pi 5'),('Kobo Clara Colour','NOIKBN367'),('Passport','L6ARGY180LW')]:
            page.locator('#query').fill(q)
            expect(detail).to_contain_text(expected)
        page.locator('#type').select_option('ID label')
        with page.expect_download() as download:
            page.locator('#export').click()
        csv=Path(download.value.path()).read_text()
        assert 'ID label' in csv and 'Internal photos' not in csv
        page.locator('#query').fill('unknown-99999')
        expect(page.locator('#export')).to_be_disabled()
        page.locator('.pick').first.click()
        expect(detail).to_contain_text('6862345')
        page.locator('.pick').nth(1).click()
        page.go_back()
        expect(detail).to_contain_text('6862345')
        page.get_by_text('Permanent filing page',exact=True).click()
        expect(page.locator('h1')).to_contain_text('Raspberry Pi 5')
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        page.goto(url+'browse.html')
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert not errors,errors
        page.close()
    browser.close()
    server.shutdown()
print('Desktop and mobile checks passed')

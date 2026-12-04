from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import threading
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(ROOT/'dist')))
threading.Thread(target=server.serve_forever,daemon=True).start()
try:
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or None)
        page=browser.new_page(viewport={'width':390,'height':844}); errors=[]
        page.on('pageerror',lambda exc:errors.append(str(exc)))
        page.goto('http://127.0.0.1:'+str(server.server_port))
        expect(page.locator('#rows li').first).to_be_visible(timeout=20000)
        page.locator('#query').fill('zzzz-nonexistent-example')
        page.get_by_role('button',name='Search',exact=True).click()
        expect(page.locator('#status')).to_contain_text('No matches')
        page.get_by_role('button',name='Clear',exact=True).click()
        expect(page.locator('#rows li').first).to_be_visible()
        page.locator('#rows summary').first.click()
        expect(page.locator('#rows details a').first).to_be_visible()
        page.locator('#region').select_option('Nunavut')
        expect(page.locator('#rows li').first).to_contain_text('Nunavut')
        assert 'region=Nunavut' in page.url
        page.reload()
        expect(page.locator('#region')).to_have_value('Nunavut')
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        (ROOT/'browser-checks').mkdir(exist_ok=True)
        page.screenshot(path=str(ROOT/'browser-checks/mobile.png'))
        base='http://127.0.0.1:'+str(server.server_port)
        for width in (320,1200):
            page.set_viewport_size({'width':width,'height':840})
            page.goto(base)
            page.locator('.examples a').first.click()
            expect(page.locator('#rows li').first).to_contain_text('Killer Whale')
            page.locator('#statuses button').first.click()
            expect(page.locator('#group')).not_to_have_value('')
            page.locator('#statuses [aria-pressed=true]').click()
            expect(page.locator('#group')).to_have_value('')
            page.locator('#clear').click()
            page.locator('#next').click()
            assert 'page=2' in page.url
            page.reload()
            expect(page.locator('#status')).to_contain_text('21–')
            page.locator('#surprise').click()
            expect(page.locator('#rows li').first).to_be_visible()
            page.goto(base+'/results/regions/')
            page.locator('#kind').select_option('Birds')
            first=page.locator('.ranking li').first
            total=first.locator('b').inner_text()
            place=first.get_attribute('data-place')
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            first.locator('.place').click()
            expect(page.locator('#facet')).to_have_value('Birds')
            expect(page.locator('#region')).to_have_value(place)
            expect(page.locator('#status')).to_contain_text(total+' matching')
            page.goto(base+'/results/regions/')
            first.locator('summary').click()
            first.locator('nav a').first.click()
            expect(page.locator('#group')).to_have_value('Endangered')
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        assert not errors,errors
        browser.close()
finally:server.shutdown()

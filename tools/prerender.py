"""Write each page's live numbers into its HTML, so search engines and link previews see them without JavaScript.

How: serve the site locally, open every page in headless Chromium with the HATZOL feed answered from today's
data/*.json (no visit counted, no load on HATZOL), wait for the page scripts, then copy the filled-in content of
every element with an id (innermost ones only) back into the page file. The page scripts still run for visitors
and overwrite the same elements, so nothing changes for them; they just no longer start from dashes.
Run after tools/sync_data.py by .github/workflows/daily-data.yml. Usage: python tools/prerender.py [page ...]
"""
import functools, http.server, json, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
PAGES = ['', 'nad-al-sheba-gardens', 'the-acres', 'opal-gardens', 'tilal-al-ghaf', 'the-valley', 'dubai-hills',
         'dubai-hills-villas', 'jvc', 'arabian-ranches', 'arabian-ranches-2', 'arabian-ranches-3']
MAX_BLOCK = 60000  # skip anything bigger than this (keeps pages small)

# Runs inside the rendered page: rebuilds the original file with the rendered content of innermost id elements.
COPY_JS = r"""async () => {
  const src = await fetch(location.pathname, {cache: 'no-store'}).then(r => r.text());
  const doc = new DOMParser().parseFromString(src, 'text/html');
  let n = 0;
  for (const el of document.body.querySelectorAll('[id]')) {
    if (el.querySelector('[id]') || el.closest('script,style,noscript,template')) continue;
    if (/^(INPUT|TEXTAREA|SCRIPT|STYLE)$/.test(el.tagName)) continue;
    const t = doc.getElementById(el.id);
    if (!t || el.innerHTML.length > %d || t.innerHTML === el.innerHTML) continue;
    t.innerHTML = el.innerHTML; n++;
  }
  return {n, html: doc.documentElement.outerHTML + '\n'};
}""" % MAX_BLOCK


def serve():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    handler = functools.partial(Quiet, directory=str(ROOT))
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def feed_route(route):
    slug = route.request.url.split('c=')[-1].split('&')[0]
    f = ROOT / 'data' / f'{slug}.json'
    if f.exists():
        route.fulfill(status=200, content_type='application/json', body=f.read_bytes())
    else:
        route.abort()


def main(pages):
    srv = serve()
    base = f'http://127.0.0.1:{srv.server_address[1]}/'
    failed = []
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch()
        except Exception:  # local run without Playwright's own browser: use installed Chrome
            browser = p.chromium.launch(channel='chrome')
        for page_name in pages:
            path = ROOT / page_name / 'index.html'
            before = path.read_text(encoding='utf-8')
            pg = browser.new_page(viewport={'width': 1280, 'height': 900})
            errors = []
            pg.on('pageerror', lambda e: errors.append(str(e)))
            served = []
            pg.route('**/community-feed.php*', lambda r: (served.append(1), feed_route(r)))
            pg.route('**/site-hit.php*', lambda r: r.abort())          # never count the build as a visit
            pg.route('**/stats.js', lambda r: r.fulfill(status=200, body=''))
            pg.route('**/lead.js', lambda r: r.fulfill(status=200, body=''))   # the form is built in the visitor's browser, never saved into the page
            pg.goto(base + (page_name + '/' if page_name else ''), wait_until='networkidle')
            pg.wait_for_timeout(1500)
            if errors:
                failed.append(f'{page_name or "home"}: script error {errors[0]}')
                pg.close(); continue
            res = pg.evaluate(COPY_JS)
            pg.close()
            # keep everything before <html> as it was (doctype and the file's header comment)
            html = before[:before.lower().index('<html')] + res['html']
            # guard: a broken render must never replace a good page
            # guard: a broken render must never replace a good page. The feed must have been read, enough
            # blocks filled (a page that saw no data fills almost none), and the page must not shrink much.
            if not served or res['n'] < 5 or len(html) < len(before) * 0.9:
                failed.append(f'{page_name or "home"}: feed read {served}, {res["n"]} blocks, size {len(before)}->{len(html)}; kept the old page')
                continue
            if html != before:
                path.write_bytes(html.encode('utf-8'))
            print(f'{page_name or "home"}: {res["n"]} blocks filled')
        browser.close()
    srv.shutdown()
    for f in failed:
        print('NOT UPDATED ->', f)
    if len(failed) == len(pages):
        sys.exit(1)


if __name__ == '__main__':
    main(sys.argv[1:] or PAGES)

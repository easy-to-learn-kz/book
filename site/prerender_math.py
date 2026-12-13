"""Typeset all formulas at build time (TG 8929: pages opened slowly because MathJax typeset every formula in the
reader's browser, ~4.5-5 s on a throttled phone). Each page of _site that loads MathJax is opened in headless Chromium
(Playwright), MathJax 3 renders it to CHTML exactly as it did in the browser, and the result is saved back as static
HTML: the MathJax <script> tags are removed, the page keeps one <style> with the CHTML rules it uses, and the math fonts
come from site/assets/mathjax/ (self-hosted, font-display: swap). The page needs no math JavaScript at runtime.
A page whose typesetting fails keeps the runtime MathJax (the build prints it).
Run: python3 site/prerender_math.py  (build.py calls it at the end)."""
import functools
import http.server
import os
import re
import sys
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '_site')
CDN_FONTS = 'https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/output/chtml/fonts/woff-v2'

CLEAN_JS = r"""() => {
  const css = document.getElementById('MJX-CHTML-styles');
  if (!css || !window.MathJax || !MathJax.startup || !MathJax.startup.document) return null;
  // context-menu hooks and the screen-reader copy stay out: no menu without the script; the assistive MathML is kept
  document.querySelectorAll('mjx-container').forEach(c => {
    c.removeAttribute('tabindex'); c.removeAttribute('ctxtmenu_counter');
    c.classList.remove('CtxtMenu_Attached_0'); if (!c.className) c.removeAttribute('class');
  });
  document.querySelectorAll('script').forEach(s => {
    if ((s.src && s.src.indexOf('mathjax') >= 0) || /window\.MathJax\s*=/.test(s.textContent)) s.remove();
  });
  document.querySelectorAll('head style').forEach(s => { if (s !== css) s.remove(); });   // context-menu styles
  css.removeAttribute('id'); css.id = 'mjx-static';
  return css.textContent.length;
}"""


def serve():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    handler = functools.partial(Quiet, directory=OUT)
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def main():
    from playwright.sync_api import sync_playwright
    pages = []
    for root, _, files in os.walk(OUT):
        for f in files:
            if f.endswith('.html'):
                p = os.path.join(root, f)
                if 'cdn.jsdelivr.net/npm/mathjax' in open(p, encoding='utf-8').read():
                    pages.append(p)
    srv = serve()
    port = srv.server_address[1]
    done, failed = 0, []
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        ctx = b.new_context(viewport={'width': 1366, 'height': 900})
        ctx.route('**/assets/app.js*', lambda r: r.abort())          # the page must be saved untouched by app.js
        # typesetting waits until the text fonts are loaded: CHTML matchFontHeight scales formulas to the ex-height of
        # the surrounding font, so measuring against a fallback font would bake a wrong size into the page
        def hold_typeset(route):
            resp = route.fetch()
            body = resp.text().replace('window.MathJax = {', 'window.MathJax = {"startup": {"typeset": false}, ', 1)
            route.fulfill(response=resp, body=body)
        ctx.route(re.compile(r'.*(/|\.html)$'), hold_typeset)
        pg = ctx.new_page()
        for p in sorted(pages):
            rel = os.path.relpath(p, OUT).replace(os.sep, '/')
            url = 'http://127.0.0.1:%d/%s' % (port, rel[:-len('index.html')] if rel.endswith('index.html') else rel)
            try:
                pg.goto(url, wait_until='load', timeout=60000)
                pg.evaluate('''Promise.all(['1em "PT Serif"', 'italic 1em "PT Serif"', 'bold 1em "PT Serif"', '1em Manrope']
                               .map(f => document.fonts.load(f))).then(() => document.fonts.ready)''')
                pg.wait_for_function('window.MathJax && MathJax.startup && MathJax.startup.promise && MathJax.typesetPromise',
                                     timeout=60000)
                pg.evaluate('MathJax.startup.promise.then(() => MathJax.typesetPromise())')
                if pg.evaluate("document.querySelectorAll('mjx-merror, [data-mjx-error]').length"):
                    print('  math errors on', rel)
                if pg.evaluate(CLEAN_JS) is None:
                    raise RuntimeError('no CHTML output')
                html = '<!doctype html>\n' + pg.evaluate('document.documentElement.outerHTML')
            except Exception as e:                                       # keep runtime MathJax for this page
                failed.append('%s (%s)' % (rel, str(e).splitlines()[0][:120]))
                continue
            depth = rel.count('/')
            fonts = '../' * depth + 'assets/mathjax'
            html = html.replace(CDN_FONTS, fonts)
            html = re.sub(r'(@font-face[^{]*\{)', r'\1 font-display: swap;', html)
            with open(p, 'w', encoding='utf-8') as fh:
                fh.write(html)
            done += 1
        b.close()
    srv.shutdown()
    print('math pre-rendered: %d pages%s' % (done, (', FAILED (runtime MathJax kept): ' + '; '.join(failed)) if failed else ''))
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())

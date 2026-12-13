#!/usr/bin/env python3
"""Build the static site easytolearn.kz into site/_site.

Sources (nothing is changed in them):
  book/order.yaml                 chapter order, levels, sections, interlude order
  <section>/<chapter>/ru/*.tex    chapters (converted by tex2html.py; Asymptote figures are the
                                  committed <tex>-N.pdf files, turned into SVG with pdftocairo)
  translations/ru/NN_*.md         intro and interlude pages (md2html.py), their pictures in translations/ru/img/
  book/EasyToLearn-ru.pdf         the whole book (download button), chapter PDFs next to sources
  book/covers/front.png, back.png covers

usage: python3 site/build.py            full build (GitHub Actions runs it on every push and pull request)
       python3 site/build.py --serve    build, then serve _site on http://localhost:8000
"""
import html
import json
import os
import re
import shutil
import subprocess
import sys

SITE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(SITE)                  # repository root
OUT = os.path.join(SITE, '_site')
MD = os.path.join(ROOT, 'translations', 'ru')
COVERS = os.path.join(ROOT, 'book', 'covers')
CACHE = os.path.join(SITE, '_cache')          # converted figures (pdftocairo is slow)

sys.path.insert(0, SITE)
import importlib.util                         # noqa: E402
_spec = importlib.util.spec_from_file_location('bookbuild', os.path.join(ROOT, 'book', 'build.py'))
bookbuild = importlib.util.module_from_spec(_spec)   # book/build.py: read_order, chap_fields
_spec.loader.exec_module(bookbuild)
import md2html                                # noqa: E402
import tex2html                               # noqa: E402

DOMAIN = 'easytolearn.kz'
REPO = 'https://github.com/easy-to-learn-kz/book'
SITE_REPO = 'https://github.com/easy-to-learn-kz/easytolearn.kz'
AUTHOR = 'Өтеу Қуаныш'   # the book's author (TG 8889); chapters he wrote carry no author line (TG 8885)
SECTIONS = {'combinatorics': 'Комбинаторика', 'algebra': 'Алгебра', 'number-theory': 'Теория чисел'}
EDITORS = [('Ведущий редактор и вёрстка', 'Лим Эрик'),
           ('Комбинаторика', 'Лим Эрик, Абдиров Омар'),
           ('Алгебра', 'Ким Денис'),
           ('Теория чисел', 'Курманкулов Султан, Уалихан Альнур')]
ESC = html.escape
# Source files that must not be published (TG 8791: photo of a real teenager in graph-walks).
# The converter shows a placeholder instead. PDFs that still contain them are withheld below.
REDACT = {}   # e.g. {'graph-walks': {'Graph-3.png'}}; the photo was replaced in the sources (d6247d9)
HOLD_PDFS = []   # empty this list once the PDFs are rebuilt
HOLD_TEXT = 'PDF обновляется, будет через час'


def form_url(template, **fields):
    """New issue from a .github/ISSUE_TEMPLATE form in the book repo; fields prefill inputs by id."""
    from urllib.parse import urlencode
    return '%s/issues/new?%s' % (REPO, urlencode(dict(template=template, **fields)))


def book_version():
    """v2026.12: YYYY.MM of the last commit in the repository."""
    r = subprocess.run(['git', 'log', '-1', '--format=%cd', '--date=format:%Y.%m'], cwd=ROOT, capture_output=True, text=True)
    return r.stdout.strip() or '0'


# Human list for /changes/ (written by hand from git log, newest first).
CHANGES = [
    ('13.12.2026', [
        'Главы идут по возрастанию сложности, от первых шагов до международного уровня.',
        'Новые главы о том, как устроены олимпиады и как писать решения, переведены на русский и вошли в книгу.',
        'Единое оформление всех глав: те же цвета, заголовки, рамки и ссылки.',
        'Поля страниц и типографика: новые поля, кавычки-ёлочки и тире, исправлены рамки и таблицы, которые наезжали на текст.',
        'Новые страницы в начале книги: оборот титула с выходными данными и список авторов.',
        'Иллюстрации: портрет Дирихле и новый рисунок в главе "Прогулка по графу"; убраны пустые места под картинки и черновые пометки.',
    ]),
    ('12.12.2026', [
        'Новая обложка.',
        'Около 30 исправлений в условиях, решениях и ответах: делимость, многочлены, теорема Безу, функциональные уравнения, тождества, неравенства, треугольник Паскаля.',
        'Эпиграфы вместо заглушек цитат, источники задач в главе про тождества и факториалы.',
        'Новый рисунок к числам Каталана.',
    ]),
]


def issue_url(title, body=''):
    from urllib.parse import quote
    return '%s/issues/new?title=%s&body=%s' % (REPO, quote(title), quote(body))


# ---------------------------------------------------------------- page shell

NAV = [('', 'Главная'), ('chapters/', 'Читать'), ('authors/', 'Авторы'), ('#download', 'Скачать')]   # TG 8869: one reading order, no separate Статьи


def page(rel, title, body, active='', desc='', extra_head='', math=False, body_class='', fonts='all'):
    """rel: path prefix back to the site root ('' for /, '../' for /chapters/ ...)."""
    nav = []
    for href, label in NAV:
        h = rel + (href if not href.startswith('#') else '' + href)
        if href == '#download':
            h = rel + 'files/EasyToLearn-ru.pdf'
            nav.append('<a class="nav-dl" href="%s" download>%s</a>' % (h, label))
            continue
        cls = ' class="active"' if active == href else ''
        nav.append('<a href="%s"%s>%s</a>' % (h or './', cls, label))
    nav.append('<a class="nav-gh" href="%s" rel="noopener">%s<span>GitHub</span></a>' % (REPO, GH_ICON))
    mathjs = MATHJAX if math else ''
    full_title = title + (' · Easy to Learn' if title != 'Easy to Learn' else '')
    # TG 8929: fonts are self-hosted (assets/fonts, Cyrillic + Latin woff2, @font-face at the top of style.css); the
    # faces the first screen needs are preloaded instead of a render-blocking round trip to Google Fonts
    fu = ''.join('<link rel="preload" as="font" type="font/woff2" href="%sassets/fonts/%s" crossorigin>\n' % (rel, f) for f in
                 ['manrope-cyrillic-normal-var.woff2'] + (['ptserif-cyrillic-normal-400.woff2'] if fonts == 'all' else []))
    return '''<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t}</title>
<meta name="description" content="{d}">
<meta name="author" content="{author}">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:image" content="https://{dom}/img/og.jpg">
<meta property="og:image" content="https://{dom}/img/logo-512.png">
<meta name="theme-color" content="#363C7C">
<meta name="build" content="{build}">
<link rel="icon" href="{r}img/logo.svg" type="image/svg+xml">
<link rel="icon" href="{r}img/logo-32.png" sizes="32x32" type="image/png">
<link rel="icon" href="{r}img/logo-16.png" sizes="16x16" type="image/png">
<link rel="apple-touch-icon" href="{r}img/logo-180.png">
{fu}<link rel="stylesheet" href="{r}assets/style.css?v={v}">
<script>try{{localStorage.removeItem('etol-theme')}}catch(e){{}}</script>
{mj}{eh}
</head>
<body class="{bc}">
<div class="pl" aria-hidden="true"></div>
<a class="skip" href="#main">К содержанию</a>
<header class="top">
  <div class="top-in">
    <a class="logo" href="{r}./">{logo}<span>Easy&nbsp;to&nbsp;Learn</span></a>
    <button class="burger" aria-expanded="false" aria-controls="nav"><span class="bars" aria-hidden="true"><span></span><span></span><span></span></span><span class="burger-t">Меню</span></button>
    <nav class="nav" id="nav">{nav}</nav>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="foot">
  <div class="wrap foot-in">
    <div class="foot-brand">{logo}<b>Easy to Learn</b></div>
    <div class="foot-cols">
      <div><b>Книга</b><a href="{r}chapters/">Оглавление</a><a href="{r}authors/">Авторы</a><a href="{r}files/EasyToLearn-ru.pdf" download>Скачать PDF</a></div>
      <div><b>Вместе</b><a href="{repo}">Репозиторий</a><a href="{repo}/issues">Ошибки и идеи</a><a href="{repo}/blob/main/CONTRIBUTING.md">Как помочь</a></div>
    </div>
    <p class="lic"><a href="https://creativecommons.org/licenses/by-sa/4.0/deed.ru" rel="license">CC BY-SA 4.0</a> · © 2026 {author} и авторы глав</p>
  </div>
</footer>
<script src="{r}assets/app.js?v={v}" defer></script>
<style>.pl{{display:none}}</style>
</body>
</html>
'''.format(t=ESC(full_title), d=ESC(desc or 'Easy to Learn: открытая книга по олимпиадной математике. Бесплатно, CC BY-SA 4.0.'),
           dom=DOMAIN, r=rel, v=VERSION, fu=fu, mj=mathjs, eh=extra_head, bc=body_class, logo=LOGO % rel, nav=''.join(nav),
           repo=REPO, author=AUTHOR, body=body, build=BUILD)


LOGO = '<img class="hexlogo" src="%simg/logo.svg" width="36" height="36" alt="">'   # mascot in a hexagon, site/brand/
BOOK_SIZE = (375, 562)   # CSS px of site/brand/book.* (2x image), set in build_assets()
GH_ICON = ('<svg viewBox="0 0 16 16" width="18" height="18" aria-hidden="true"><path fill="currentColor" d="M8 0C3.58 0 0 3.58 0 8c0 '
           '3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13'
           '-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 '
           '0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 '
           '2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 '
           '1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"/></svg>')
MJ_CONF = {   # MathJax 3 config, inlined on pages with math (chapters, interludes); the landing has no MathJax (TG 8907)
    'loader': {'load': ['[tex]/textmacros', '[tex]/color', '[tex]/cancel']},
    'tex': {
        'inlineMath': [[r'\(', r'\)']], 'displayMath': [[r'\[', r'\]']],
        'processEscapes': False, 'processEnvironments': True,
        'packages': {'[+]': ['textmacros', 'color', 'cancel']},
        'macros': {
            'floor': [r'\left\lfloor #1 \right\rfloor', 1],
            'ceil': [r'\left\lceil #1 \right\rceil', 1],
            'medcap': r'\mathbin{\large\cap}', 'medcup': r'\mathbin{\large\cup}',
            'Contradiction': r'\Rightarrow\!\Leftarrow',
            'tenge': r'\unicode{x20B8}', 'Tenge': r'\unicode{x20B8}',
            'ang': [r'{#1}^{\circ}', 1], 'dots': r'\ldots',
        },
    },
    'chtml': {'scale': 1.0, 'matchFontHeight': True},
    'options': {'skipHtmlTags': ['script', 'noscript', 'style', 'textarea', 'pre', 'code']},
}
MATHJAX_SRC = 'https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/tex-chtml.js'
MATHJAX = ('<script>\nwindow.MathJax = %s;\n</script>\n<script defer src="%s"></script>'
           % (json.dumps(MJ_CONF, ensure_ascii=False), MATHJAX_SRC))

VERSION = '2'
BUILD = ''


def write(path, text):
    p = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f:
        f.write(text)


# ---------------------------------------------------------------- data

def load_chapters():
    chapters, seq = bookbuild.read_order()
    for i, ch in enumerate(chapters):
        src = os.path.join(ROOT, ch['path'], 'ru', ch['tex'] + '.tex')
        body = open(src, encoding='utf-8').read().split('\\begin{document}', 1)[1]
        t, a = bookbuild.chap_fields(body)
        ch['title'] = tex2html.plain(t)
        ch['authors'] = tex2html.plain(a)
        ch['n'] = i + 1
        ch['level'] = int(ch['level'])
        ch['problems'] = len(re.findall(r'\\begin\{problem\}', body))
        ch['src'] = src
        ch['srcdir'] = os.path.dirname(src)
        ch['pdf'] = src[:-4] + '.pdf'
        ch['repo_path'] = os.path.relpath(src, ROOT)
        ch['updated'] = git_date(os.path.join(ch['path'], 'ru'))
        ch['langs'] = [lg for lg in ('kk', 'en') if os.path.isdir(os.path.join(ROOT, ch['path'], lg)) and
                       any(f.endswith('.tex') for f in os.listdir(os.path.join(ROOT, ch['path'], lg)))]
    return chapters, seq


def git_date(path):
    """DD.MM.YYYY of the last commit touching path (relative to the repository root), '' if none."""
    r = subprocess.run(['git', 'log', '-1', '--format=%cd', '--date=format:%d.%m.%Y', '--', path],
                       cwd=ROOT, capture_output=True, text=True)
    return r.stdout.strip()


def load_articles(seq):
    """Intro and interlude pages in book order (order.yaml entries "- interlude: NN")."""
    files = {}
    for f in sorted(os.listdir(MD)):
        m = re.match(r'^(\d\d)_(.*)\.md$', f)
        if m:
            files[m.group(1)] = (f, m.group(2).replace('_', '-'))
    arts = []
    for kind, num in seq:
        if kind != 'int':
            continue
        f, slug = files[num]
        md = open(os.path.join(MD, f), encoding='utf-8').read()
        title, body_html, text = md2html.convert(md, img_prefix='../../img/articles/')
        arts.append({'num': num, 'slug': slug, 'title': title, 'html': body_html,
                     'lead': md2html.lead(text), 'file': f,
                     'math': '\\(' in body_html or '\\[' in body_html})
    return arts


# ---------------------------------------------------------------- assets

def img_resize(src, dst, width, fmt='WEBP', quality=82):
    from PIL import Image
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    im = Image.open(src)
    if im.mode in ('P', 'LA') or (im.mode == 'RGBA' and fmt == 'JPEG'):
        im = im.convert('RGBA')
        if fmt == 'JPEG':
            bg = Image.new('RGB', im.size, 'white'); bg.paste(im, mask=im.split()[3]); im = bg
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(dst, fmt, quality=quality)
    return im.size


def build_assets():
    shutil.copytree(os.path.join(SITE, 'assets'), os.path.join(OUT, 'assets'))
    os.makedirs(os.path.join(OUT, 'img'), exist_ok=True)
    img_resize(os.path.join(COVERS, 'front.png'), os.path.join(OUT, 'img', 'cover.webp'), 760)
    img_resize(os.path.join(COVERS, 'back.png'), os.path.join(OUT, 'img', 'back.webp'), 760)
    img_resize(os.path.join(COVERS, 'front.png'), os.path.join(OUT, 'img', 'og.jpg'), 600, 'JPEG', 80)
    # TG 8895: hero = book photo 1 cut out of its background (brand/cutout_book.py), logo = three stepping hexagons (PNGs from brand/make_logo_opt1.py)
    for src, f in (('book_cutout.webp', 'book.webp'), ('book_cutout.png', 'book.png'), ('logo_opt1.svg', 'logo.svg'),
                   ('logo-16.png', 'logo-16.png'), ('logo-32.png', 'logo-32.png'), ('logo-180.png', 'logo-180.png'),
                   ('logo-512.png', 'logo-512.png')):
        shutil.copy(os.path.join(SITE, 'brand', src), os.path.join(OUT, 'img', f))
    shutil.copy(os.path.join(SITE, 'brand', 'favicon.ico'), os.path.join(OUT, 'favicon.ico'))
    global BOOK_SIZE
    from PIL import Image
    bw, bh = Image.open(os.path.join(SITE, 'brand', 'book_cutout.png')).size
    BOOK_SIZE = (bw // 2, bh // 2)   # PNG body; browsers accept it
    os.makedirs(os.path.join(OUT, 'files', 'chapters'), exist_ok=True)
    shutil.copy(os.path.join(ROOT, 'book', 'EasyToLearn-ru.pdf'), os.path.join(OUT, 'files', 'EasyToLearn-ru.pdf'))
    adir = os.path.join(OUT, 'img', 'articles')
    os.makedirs(adir, exist_ok=True)
    for f in os.listdir(os.path.join(MD, 'img')):
        s = os.path.join(MD, 'img', f)
        if f.endswith('.svg'):
            shutil.copy(s, adir)
        elif f.lower().endswith(('.png', '.jpg', '.jpeg')):
            img_resize(s, os.path.join(adir, os.path.splitext(f)[0] + '.webp'), 1000)


def size_mb(path):
    return '%.1f МБ' % (os.path.getsize(path) / 1e6)


# ---------------------------------------------------------------- pages

def level_badge(lv):
    return '<span class="lvl lvl-%d" title="Уровень сложности %d из 10">ур. %d</span>' % (lv, lv, lv)


def chapter_card(ch, rel):
    return ('<a class="ch-card sec-{sec}" href="{r}chapters/{id}/"><span class="ch-num">{n:02d}</span>'
            '<span class="ch-body"><span class="ch-meta">{secname} {badge}</span><b>{t}</b>'
            '{a}</span><span class="ch-prob">{p}</span></a>').format(
        sec=ch['section'], r=rel, id=ch['id'], n=ch['no'], secname=SECTIONS[ch['section']],
        badge=level_badge(ch['level']), t=ESC(ch['title']),
        a=('<span class="ch-auth">%s</span>' % ESC(ch['authors'])) if ch['authors'] else '',
        p=('%d&nbsp;задач' % ch['problems'] + plural(ch['problems'], ('а', 'и', ''))) if ch['problems'] else 'теория')


def plural(n, forms):
    n = abs(n) % 100
    if 10 < n < 20:
        return forms[2]
    n %= 10
    return forms[0] if n == 1 else forms[1] if 2 <= n <= 4 else forms[2]


def all_authors(chapters):
    seen = [AUTHOR]   # the book's author first
    for ch in chapters:
        for a in re.split(r'\s*,\s*', ch['authors']):
            if a and a not in seen:
                seen.append(a)
    for _, names in EDITORS:
        for a in re.split(r'\s*,\s*', names):
            if a not in seen:
                seen.append(a)
    return seen


def build_home(chapters, arts):
    pdf = os.path.join(OUT, 'files', 'EasyToLearn-ru.pdf')
    nprob = sum(c['problems'] for c in chapters)
    authors = all_authors(chapters)
    by_level = {}
    for ch in chapters:
        by_level.setdefault(ch['level'], []).append(ch)
    rows = []
    for lv in sorted(by_level):
        links = ''.join('<a href="chapters/%s/">%s</a>' % (c['id'], ESC(c['title'])) for c in by_level[lv])
        rows.append('<div class="lvl-line"><span class="hexnum sm">%d</span><div class="lvl-links">%s</div></div>' % (lv, links))
    body = '''
<section class="hero2">
  <div class="wrap hero2-in">
    <div class="hero2-text">
      <h1>Бесплатная книга по олимпиадной математике</h1>
      <p class="hero2-sub">{nch} {gl}, {nprob} {zd} с решениями</p>
      <div class="cta">
        <a class="btn btn-primary big" href="files/EasyToLearn-ru.pdf" download>{dl}Скачать PDF</a>
        <a class="btn btn-ghost big" href="chapters/">Читать онлайн</a>
      </div>
      <p class="hero2-note">v{ver} · {size} · <a href="changes/">Что нового</a></p>
      <p class="hero2-trust"><a href="authors/">{nauth} авторов</a> · <a href="translate/">переводы</a> на казахский и английский</p>
    </div>
    <div class="bookshot" aria-hidden="true"><picture><source srcset="img/book.webp" type="image/webp">
      <img src="img/book.png" width="{bw}" height="{bh}" alt="" fetchpriority="high"></picture></div>
  </div>
</section>

<section class="together2" id="together">
  <div class="wrap">
    <h2>Дописать вместе</h2>
    <div class="tg3">
      <a href="{issue_err}" rel="noopener"><span class="help-ico">!</span><b>Нашёл ошибку</b><span>Напиши, что исправить</span></a>
      <a href="{issue_prob}" rel="noopener"><span class="help-ico">+</span><b>Добавь задачу</b><span>Условие, решение, источник</span></a>
      <a href="translate/"><span class="help-ico">Қ</span><b>Переведи главу</b><span>На казахский или английский</span></a>
    </div>
    <p class="cta center"><a class="btn btn-ghost" href="{repo}/blob/main/CONTRIBUTING.md">Как помочь</a> <a class="btn btn-dark" href="{repo}">{gh}GitHub</a></p>
  </div>
</section>

<section class="free-end">
  <div class="wrap narrow center">
    <p class="free-line">Бесплатно навсегда · <a href="https://creativecommons.org/licenses/by-sa/4.0/deed.ru" rel="license">CC BY-SA 4.0</a></p>
    <p class="cta center"><a class="btn btn-primary big" href="files/EasyToLearn-ru.pdf" download>{dl}Скачать PDF</a></p>
  </div>
</section>

'''.format(nch=len(chapters), nprob=nprob, gl='глав' + plural(len(chapters), ('а', 'ы', '')), zd='задач' + plural(nprob, ('а', 'и', '')),
           nart=len(arts), nauth=len(authors), nkk=sum('kk' in c['langs'] for c in chapters),
           nen=sum('en' in c['langs'] for c in chapters), size=size_mb(pdf), dl=DL_ICON, gh=GH_ICON,
           rows=''.join(rows), repo=REPO,
           ver=book_version(), bw=BOOK_SIZE[0], bh=BOOK_SIZE[1], issue_err=form_url('oshibka.yml'), issue_prob=form_url('zadacha.yml'))
    write('index.html', page('', 'Easy to Learn', body, active='',
                             desc='Бесплатная книга для подготовки к олимпиадам по математике: %d %s, %d %s с решениями. Скачать PDF или читать онлайн.' % (
                                 len(chapters), 'глав' + plural(len(chapters), ('а', 'ы', '')), nprob, 'задач' + plural(nprob, ('а', 'и', ''))),
                             body_class='home', fonts='ui'))
    build_authors(chapters, authors)
    build_changes()
    build_translate(chapters)


def build_changes():
    days = ''.join('<section class="chg-day"><h2>%s</h2><ul>%s</ul></section>' % (d, ''.join('<li>%s</li>' % ESC(x) for x in items))
                   for d, items in CHANGES)
    body = '''<section class="pagehead"><div class="wrap narrow"><h1>Что нового</h1>
<p class="sub">Последние изменения в книге. Текущая версия PDF: v{ver}.</p></div></section>
<section class="wrap narrow chg">{days}
<p class="cta"><a class="btn btn-primary" href="../files/EasyToLearn-ru.pdf" download>{dl}Скачать книгу (PDF)</a></p>
<p class="sub">Все правки по строчкам: <a href="{repo}/commits/main">история репозитория</a>.</p></section>'''.format(
        ver=book_version(), days=days, dl=DL_ICON, repo=REPO)
    write('changes/index.html', page('../', 'Что нового', body, fonts='ui',
                                     desc='Что нового в книге Easy to Learn: последние изменения по датам.'))


LANGS = (('kk', 'казахский'), ('en', 'английский'))


def build_translate(chapters):
    rows = []
    for ch in chapters:
        cells = '<td class="ok">✓</td>'
        acts = []
        for lg, name in LANGS:
            done = lg in ch['langs']
            cells += '<td class="%s">%s</td>' % ('ok' if done else 'no', '✓' if done else '—')
            if not done:
                acts.append('<a class="btn btn-ghost sm" href="%s" rel="noopener">→ %s</a>' % (
                    ESC(form_url('perevod.yml', title='Перевод главы "%s" на %s' % (ch['title'], name), glava=ch['title'])), lg))
        rows.append('<tr><td class="n">%d</td><td><a href="../chapters/%s/">%s</a></td>%s<td class="act">%s</td></tr>'
                    % (ch['n'], ch['id'], ESC(ch['title']), cells, ''.join(acts)))
    nkk = sum('kk' in c['langs'] for c in chapters)
    nen = sum('en' in c['langs'] for c in chapters)
    body = '''<section class="pagehead"><div class="wrap"><h1>Переведи главу</h1>
<p class="sub">Книга написана на русском. Готово на казахском {nkk} из {n} глав, на английском {nen} из {n}. Выбери главу и нажми кнопку: откроется заявка на GitHub, чтобы двое не переводили одно и то же.</p></div></section>
<section class="wrap"><div class="tr-wrap"><table class="tr-table">
<thead><tr><th>№</th><th>Глава</th><th>ru</th><th>kk</th><th>en</th><th>Взять</th></tr></thead>
<tbody>{rows}</tbody></table></div></section>'''.format(n=len(chapters), nkk=nkk, nen=nen, rows=''.join(rows))
    write('translate/index.html', page('../', 'Переведи главу', body, fonts='ui',
                                       desc='Переводы книги Easy to Learn на казахский и английский: статус по главам.'))


def build_authors(chapters, authors):
    contrib = {}
    for ch in chapters:
        for a in re.split(r'\s*,\s*', ch['authors']):
            contrib.setdefault(a, []).append(ch)
    people = []
    for a in authors:
        chs = contrib.get(a, [])
        roles = [r for r, names in EDITORS if a in names]
        what = ', '.join('<a href="../chapters/%s/">%s</a>' % (c['id'], ESC(c['title'])) for c in chs)
        if a == AUTHOR:
            what = 'автор книги' + (', ' + what if what else '')
        if roles:
            what += ('<br>' if what else '') + '<i>редакция: %s</i>' % ESC(', '.join(r.lower() for r in roles))
        initials = ''.join(w[0] for w in a.split()[:2])
        people.append('<li><span class="ava">%s</span><span><b>%s</b><small>%s</small></span></li>' % (ESC(initials), ESC(a), what))
    body = '''<section class="pagehead"><div class="wrap"><h1>Авторы</h1>
<p class="sub">Автор книги, авторы глав и редакторы разделов. Обложка и иллюстрации: Адина Цой.</p></div></section>
<section class="wrap"><ul class="people-list">{p}</ul>
<p class="sub">Хочешь в этот список? <a href="../#together">Дописать вместе →</a></p></section>'''.format(p=''.join(people))
    write('authors/index.html', page('../', 'Авторы', body, active='authors/', fonts='ui'))


DL_ICON = ('<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="currentColor" d="M12 3a1 1 0 011 1v9.6l3.3-3.3'
           'a1 1 0 111.4 1.4l-5 5a1 1 0 01-1.4 0l-5-5a1 1 0 111.4-1.4L11 13.6V4a1 1 0 011-1zM5 19h14a1 1 0 110 2H5a1 1 0 110-2z"/></svg>')


def slug_of(arts, num):
    for a in arts:
        if a['num'] == num:
            return a['slug']
    return ''


def reading_order(arts, chapters):
    """The book's order from order.yaml: math chapters and interludes mixed, all of them chapters of the
    book (TG 8869, 8877, 8902). -> [(path from site root, title)]"""
    return [(it['path'], it['title']) for it in book_items(arts, chapters)]


def book_items(arts, chapters):
    """All 40 items in book order (order.yaml, TG 8902: interludes mixed among the math chapters)
    as dicts with path, title, kind ('ch' or 'art') and the object."""
    by_num = {a['num']: a for a in arts}
    by_id = {c['id']: c for c in chapters}
    out = []
    for kind, it in bookbuild.read_order()[1]:
        if kind == 'int':
            a = by_num[it]
            out.append({'path': 'articles/%s/' % a['slug'], 'title': a['title'], 'kind': 'art', 'obj': a})
        else:
            c = by_id[it['id']]
            out.append({'path': 'chapters/%s/' % c['id'], 'title': c['title'], 'kind': 'ch', 'obj': c})
    return out


def number_items(arts, chapters):
    """'no' = the item's number in the book (1..40), shown in the contents and on its page."""
    for i, it in enumerate(book_items(arts, chapters)):
        it['obj']['no'] = i + 1


def art_card(a, rel):
    """An intro/interlude chapter in the contents: the same card as a chapter, without section and level."""
    return ('<a class="ch-card sec-none" href="{r}articles/{slug}/"><span class="ch-num">{n:02d}</span>'
            '<span class="ch-body"><b>{t}</b></span></a>').format(r=rel, slug=a['slug'], n=a['no'], t=ESC(a['title']))


def seq_pager(seq, path):
    """prev/next along the book order for a page two levels deep (chapters/x/, articles/x/)."""
    i = [p for p, _ in seq].index(path)
    prev = ('../../' + seq[i - 1][0], seq[i - 1][1]) if i else None
    nxt = ('../../' + seq[i + 1][0], seq[i + 1][1]) if i + 1 < len(seq) else None
    return pager(prev, nxt)


def build_chapter_index(chapters, arts):
    # TG 8877: one flat list in book order, intro and interludes are chapters like the others
    cards = ''.join(chapter_card(it['obj'], '../') if it['kind'] == 'ch' else art_card(it['obj'], '../')
                    for it in book_items(arts, chapters))
    n = len(chapters) + len(arts)
    body = '''<section class="pagehead"><div class="wrap">
<p class="kicker">Читать онлайн</p><h1>Оглавление</h1>
<p class="sub">{n} {gl} в порядке книги.</p>
</div></section>
<section class="wrap ch-list" id="chlist">{cards}</section>'''.format(n=n, gl='глав' + plural(n, ('а', 'ы', '')), cards=cards)
    write('chapters/index.html', page('../', 'Оглавление', body, active='chapters/',
                                      desc='Easy to Learn онлайн: все главы книги в её порядке, от первых шагов до олимпиадного уровня.'))


def build_articles(arts, chapters):
    seq = reading_order(arts, chapters)
    # the old Статьи list now lives in the book's table of contents; keep the URL working
    write('articles/index.html', '<!doctype html><html lang="ru"><head><meta charset="utf-8"><title>Оглавление · Easy to Learn</title>'
          '<link rel="canonical" href="https://%s/chapters/"><meta http-equiv="refresh" content="0; url=../chapters/">'
          '<meta name="robots" content="noindex"></head><body><a href="../chapters/">Оглавление</a></body></html>\n' % DOMAIN)
    for i, a in enumerate(arts):
        pn = seq_pager(seq, 'articles/%s/' % a['slug'])
        h, toc = heading_ids(link_chapter_titles(a['html'], chapters, '../../'))
        body = '''<div class="chapter-wrap wrap">
{aside}
<article class="chapter" data-ch="{slug}">
<nav class="crumbs"><a href="../../">Главная</a> / <a href="../../chapters/">Оглавление</a></nav>
<header class="ch-head">
  <div class="ch-tags"><span class="ch-no">Глава {n}</span></div>
  <h1>{t}</h1>
  <div class="ch-actions">
    <a class="btn btn-err sm" href="{err}" rel="noopener"><span class="err-ico" aria-hidden="true">!</span>Сообщить об ошибке</a>
    <a class="btn btn-ghost sm" href="{src}">Исходник</a>
  </div>
</header>
<div class="prose">{h}</div>
{pn}
</article></div>'''.format(t=ESC(a['title']), slug=a['slug'], n=a['no'], h=h, pn=pn,
                           aside=('<aside class="toc"><div class="toc-in"><b>В главе</b>%s</div></aside>' % toc) if toc else '<aside class="toc"></aside>',
                           err=issue_url('Ошибка в главе "%s"' % a['title'], 'Глава: %s\nРаздел:\nЧто не так:\nКак правильно:\n' % a['title']),
                           src='%s/blob/main/translations/ru/%s' % (REPO, quote_path(a['file'])))
        write('articles/%s/index.html' % a['slug'], page('../../', a['title'], body, active='chapters/', math=a['math'],
                                                         body_class='chpage', desc=a['lead']))


def heading_ids(h):
    """ids on the top-level headings of an intro/interlude page -> (html, links for the "В главе" sidebar)."""
    toc, used = [], set()

    def rep(m):
        t = re.sub(r'<[^>]+>', '', m.group(2))
        a = 's-' + (re.sub(r'[^0-9a-zа-яёәғқңөұүһі]+', '-', t.lower()).strip('-')[:40] or 'x')
        while a in used:
            a += '-'
        used.add(a)
        toc.append('<a href="#%s">%s</a>' % (a, ESC(html.unescape(t))))
        return '<h%s id="%s">%s</h%s>' % (m.group(1), a, m.group(2), m.group(1))
    lv = '2' if '<h2>' in h else '3'      # the top heading level the page uses
    return re.sub(r'<h(%s)>(.*?)</h%s>' % (lv, lv), rep, h), ''.join(toc)


def link_chapter_titles(h, chapters, rel):
    # 'в главе "Индукция в ТЧ"' -> link to the chapter page
    def rep(m):
        t = m.group(2)
        for ch in chapters:
            if ch['title'].lower() == t.lower():
                return '%s<a href="%schapters/%s/">"%s"</a>' % (m.group(1), rel, ch['id'], t)
        return m.group(0)
    return re.sub(r'(глав[аеуы] )"([^"<]{3,60})"', rep, h)


def pager(prev, nxt):
    out = '<nav class="pager">'
    out += ('<a class="prev" href="%s"><small>← Назад</small>%s</a>' % (prev[0], ESC(prev[1]))) if prev else '<span></span>'
    out += ('<a class="next" href="%s"><small>Дальше →</small>%s</a>' % (nxt[0], ESC(nxt[1]))) if nxt else '<span></span>'
    return out + '</nav>'


def build_chapters(chapters, report, arts):
    seq = reading_order(arts, chapters)
    os.makedirs(CACHE, exist_ok=True)
    conv = tex2html.Converter(cache=CACHE)
    conv.redact = REDACT
    for ch in chapters:                 # \\hyperlink{<chapter tex name>} -> chapter page
        conv.aliases[ch['tex']] = ch['id']
        conv.aliases[re.sub(r',.*', '', ch['tex'])] = ch['id']
    conv.aliases.update({'Algebraic Identities': 'algebraic-identities-factorials', 'Binomial Theorem': 'binomial-coefficients',
                         'Polynomial': 'polynomials', 'Numeral System': 'numeral-systems', 'Counting': 'counting'})
    docs = []
    for ch in chapters:
        imgdir = os.path.join(OUT, 'chapters', ch['id'])
        os.makedirs(imgdir, exist_ok=True)
        shutil.copy(ch['pdf'], os.path.join(OUT, 'files', 'chapters', ch['id'] + '.pdf'))
        try:
            doc = conv.convert_chapter(ch, imgdir)
        except Exception as e:                      # keep the site building; report the chapter
            import traceback
            traceback.print_exc()
            doc = None
            report.append('%s: conversion failed (%s), page links to the PDF' % (ch['id'], e))
        docs.append(doc)
    targets = conv.targets  # noqa: F841
    for i, ch in enumerate(chapters):
        doc = docs[i]
        pn = seq_pager(seq, 'chapters/%s/' % ch['id'])
        pdfrel = '../../files/chapters/%s.pdf' % ch['id']
        if doc:
            content = conv.resolve_links(doc['html'], ch['id'], '../')
            content = re.sub('[\x01-\x03]', '', content)   # a block marker left inside a table cell showed as a box glyph (TG 8926)
            toc = ''.join('<a href="#%s">%s</a>' % (a, ESC(t)) for a, t in doc['toc'])
            for w in doc['warnings']:
                report.append('%s: %s' % (ch['id'], w))
        else:
            content = '<p class="sub">HTML-версия этой главы пока не готова. <a href="%s">Открыть PDF главы</a>.</p>' % pdfrel
            toc = ''
        if doc and doc['nsol']:
            content = add_sol_tools(content)
        body = '''<div class="chapter-wrap wrap">
<aside class="toc"><div class="toc-in"><b>В главе</b>{toc}<a class="toc-pdf" href="{pdf}">PDF главы</a></div></aside>
<article class="chapter" data-ch="{id}">
<nav class="crumbs"><a href="../../">Главная</a> / <a href="../">Оглавление</a> / {sec}</nav>
<header class="ch-head">
  <div class="ch-tags"><span class="ch-no">Глава {n}</span>{badge}<span class="sec-tag sec-{seckey}">{sec}</span></div>
  <h1>{t}</h1>
  {byline}
  <div class="ch-actions">
    <a class="btn btn-err sm" href="{err}" rel="noopener"><span class="err-ico" aria-hidden="true">!</span>Сообщить об ошибке</a>
    <a class="btn btn-ghost sm" href="{pdf}" download>{dl}PDF главы <small>{size}</small></a>
    <a class="btn btn-ghost sm" href="{src}">Исходник</a>
  </div>
</header>
<div class="prose tex">{c}</div>
{pn}
</article></div>'''.format(toc=toc, pdf=pdfrel, id=ch['id'], sec=SECTIONS[ch['section']], seckey=ch['section'], n=ch['no'],
                           badge=level_badge(ch['level']), t=ESC(ch['title']), a=ESC(ch['authors']), dl=DL_ICON,
                           byline=('<p class="byline">%s: %s%s</p>' % ('Авторы' if ',' in ch['authors'] else 'Автор', ESC(ch['authors']),
                                   (' <span class="upd">· обновлено %s</span>' % ch['updated']) if ch['updated'] else ''))
                                  if ch['authors'] else
                                  (('<p class="byline"><span class="upd">Обновлено %s</span></p>' % ch['updated']) if ch['updated'] else ''),
                           size=size_mb(ch['pdf']),
                           err=issue_url('Ошибка в главе "%s"' % ch['title'], 'Глава: %s\nНомер задачи или раздел:\nЧто не так:\nКак правильно:\n' % ch['title']),
                           src='%s/blob/main/%s' % (REPO, '/'.join(map(quote_path, ch['repo_path'].split('/')))),
                           c=content, pn=pn)
        for name in sorted(conv.missing.pop(ch['id'], ())):
            report.append('%s: \\hyperlink{%s} has no \\hypertarget in any chapter (shown as plain text)' % (ch['id'], name))
        write('chapters/%s/index.html' % ch['id'],
              page('../../', ch['title'], body, active='chapters/', math=True, body_class='chpage',
                   desc='%s: глава книги Easy to Learn (%s, уровень %d). Теория, примеры и задачи с решениями.'
                        % (ch['title'], SECTIONS[ch['section']], ch['level'])))


def add_sol_tools(h):
    """TG 8923: "show / hide all solutions" buttons sit right under each "Задачи" heading that has solutions and act on
    that problems block only (they used to be a sticky bar under the site header with the short labels
    "Показать все / Скрыть все", which read as unexplained header buttons)."""
    parts = re.split(r'(<h2 class="block-h" id="problems-\d+">Задачи</h2>)', h)
    first = True
    for j in range(1, len(parts), 2):
        block = re.split(r'<h2[ >]', parts[j + 1], 1)[0]
        if 'class="sol"' not in block:
            continue
        note = '<p class="sol-note">Решения скрыты, чтобы сначала подумать самому.</p>' if first else ''
        first = False
        parts[j] += ('<div class="sol-tools">%s<button class="btn btn-ghost sm" data-all="open">Показать все решения</button>'
                     '<button class="btn btn-ghost sm" data-all="close">Скрыть все решения</button></div>' % note)
    return ''.join(parts)


def quote_path(s):
    from urllib.parse import quote
    return quote(s)


def build_404():
    body = '''<section class="pagehead center"><div class="wrap"><h1>Страница не найдена</h1>
<p class="sub">Такой страницы нет. Возможно, глава переехала.</p>
<p class="cta center"><a class="btn btn-primary" href="/">На главную</a><a class="btn btn-ghost" href="/chapters/">Оглавление</a></p></div></section>'''
    write('404.html', page('/', 'Страница не найдена', body))


def hold_pdfs():
    """Withhold PDFs listed in HOLD_PDFS: delete them from _site, turn their links into a notice."""
    if not HOLD_PDFS:
        return
    for f in HOLD_PDFS:
        p = os.path.join(OUT, 'files', f)
        if os.path.exists(p):
            os.remove(p)
    pat = re.compile(r'<a ([^>]*?)href="[^"]*files/(%s)"[^>]*>.*?</a>' % '|'.join(re.escape(f) for f in HOLD_PDFS), re.S)

    def rep(m):
        cls = re.search(r'class="([^"]*)"', m.group(1))
        if cls and 'nav-dl' in cls.group(1):
            return '<span class="nav-dl pdf-hold" title="%s">PDF скоро</span>' % HOLD_TEXT
        return '<span class="%s pdf-hold" title="%s">%s</span>' % (cls.group(1) if cls else 'pdf-hold-link', HOLD_TEXT, HOLD_TEXT)
    for d, _, fs in os.walk(OUT):
        for f in fs:
            if f.endswith('.html'):
                p = os.path.join(d, f)
                s = open(p, encoding='utf-8').read()
                n = pat.sub(rep, s)
                if n != s:
                    open(p, 'w', encoding='utf-8').write(n)


def main():
    global VERSION
    VERSION = subprocess.run(['date', '+%y%m%d%H%M'], capture_output=True, text=True).stdout.strip()
    global BUILD   # build stamp in every page: <meta name="build" content="UTC time, commit">
    sha = subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    BUILD = '%s %s' % (subprocess.run(['date', '-u', '+%Y-%m-%dT%H:%MZ'], capture_output=True, text=True).stdout.strip(), sha)
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(OUT)
    chapters, seq = load_chapters()
    arts = load_articles(seq)
    number_items(arts, chapters)
    build_assets()
    report = []
    build_home(chapters, arts)
    build_chapter_index(chapters, arts)
    build_articles(arts, chapters)
    build_chapters(chapters, report, arts)
    build_404()
    hold_pdfs()
    write('CNAME', DOMAIN + '\n')
    write('.nojekyll', '')
    write('robots.txt', 'User-agent: *\nAllow: /\nSitemap: https://%s/sitemap.xml\n' % DOMAIN)
    urls = ['', 'changes/', 'translate/'] + ['chapters/'] + ['chapters/%s/' % c['id'] for c in chapters] + \
           ['articles/%s/' % a['slug'] for a in arts]
    write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
          ''.join('<url><loc>https://%s/%s</loc></url>\n' % (DOMAIN, u) for u in urls) + '</urlset>\n')
    with open(os.path.join(SITE, 'conversion_report.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(report) + '\n')
    print('built', OUT, '| warnings:', len(report))
    if '--no-prerender' not in sys.argv:     # formulas typeset at build time, no MathJax in the reader's browser (TG 8929)
        subprocess.run([sys.executable, os.path.join(SITE, 'prerender_math.py')])
    if '--serve' in sys.argv:
        subprocess.run([sys.executable, '-m', 'http.server', '8000', '-d', OUT])


if __name__ == '__main__':
    main()

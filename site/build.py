#!/usr/bin/env python3
"""Build the static site easytolearn.kz into site/_site.

Sources (nothing is changed in them):
  book/order.yaml                 chapter order, levels, sections, interlude order
  <section>/<chapter>/ru/*.tex    chapters (converted by tex2html.py; Asymptote figures are the
                                  committed <tex>-N.pdf files, turned into SVG with pdftocairo)
  <section>/<chapter>/{kk,en}/*.tex   translated chapters, picked up automatically when the folder has a .tex
  translations/ru/NN_*.md         intro and interlude pages (md2html.py), their pictures in translations/ru/img/
  translations/{kk,en}/NN_*.md    translated interludes, matched to the Russian page by the number NN
  book/EasyToLearn-<lang>.pdf     the whole book (download button; a language without its own PDF links the
                                  Russian one), chapter PDFs next to sources
  book/covers/front.png, back.png covers

Languages (TG 9788 "Сайт должен быть на 3 языках"): Russian at the site root (the URLs as before), Kazakh under /kk/,
English under /en/. Every page exists in all three; a chapter or interlude not yet translated shows the Russian text
with a notice in the page language (and a canonical link to the Russian page, no hreflang for it).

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

# ---------------------------------------------------------------- languages

LANGS_ALL = ('ru', 'kk', 'en')                 # ru is the default and lives at the site root
TR_LANGS = ('kk', 'en')
PREFIX = {'ru': '', 'kk': 'kk/', 'en': 'en/'}
RT = '\x07'                                   # in page bodies: the path back to the site root (assets, img, files), see page()
LANG = 'ru'                                    # language of the pages being written now (set in main)

T = {
    'ru': {
        'nav_home': 'Главная', 'nav_read': 'Читать', 'nav_authors': 'Авторы', 'nav_dl': 'Скачать',
        'skip': 'К содержанию', 'menu': 'Меню', 'close': 'Закрыть', 'lang_label': 'Язык',
        'f_book': 'Книга', 'f_toc': 'Оглавление', 'f_pdf': 'Скачать PDF', 'f_together': 'Вместе', 'f_repo': 'Репозиторий',
        'f_issues': 'Ошибки и идеи', 'f_help': 'Как помочь', 'f_lic': 'и авторы глав',
        'desc': 'Easy to Learn: открытая книга по олимпиадной математике. Бесплатно, CC BY-SA 4.0.',
        'cc': 'https://creativecommons.org/licenses/by-sa/4.0/deed.ru',
        'sections': {'combinatorics': 'Комбинаторика', 'algebra': 'Алгебра', 'number-theory': 'Теория чисел'},
        'roles': ['Ведущий редактор и вёрстка', 'Комбинаторика', 'Алгебра', 'Теория чисел'],
        'lvl': 'ур. %d', 'lvl_t': 'Уровень сложности %d из 10', 'theory': 'теория', 'mb': 'МБ',
        'h1': 'Бесплатная книга по олимпиадной математике', 'read_online': 'Читать онлайн', 'whats_new': 'Что нового',
        'pdf_lang': '', 'together': 'Дописать вместе', 'c_err': ('Нашёл ошибку', 'Напиши, что исправить'),
        'c_prob': ('Добавь задачу', 'Условие, решение, источник'), 'c_tr': ('Переведи главу', 'На казахский или английский'),
        'how_help': 'Как помочь', 'free': 'Бесплатно навсегда',
        'trust': '<a href="authors/">{n} авторов</a> · <a href="translate/">переводы</a> на казахский и английский',
        'home_desc': 'Бесплатная книга для подготовки к олимпиадам по математике: {ch}, {pr} с решениями. Скачать PDF или читать онлайн.',
        'toc_sub': '{n} в порядке книги.',
        'toc_desc': 'Easy to Learn онлайн: все главы книги в её порядке, от первых шагов до олимпиадного уровня.',
        'ch_no': 'Глава %d', 'report': 'Сообщить об ошибке', 'ch_pdf': 'PDF главы', 'source': 'Исходник', 'in_ch': 'В главе',
        'author1': 'Автор', 'authorN': 'Авторы', 'updated': 'обновлено %s', 'Updated': 'Обновлено %s',
        'prev': '← Назад', 'next': 'Дальше →', 'sol_note': 'Решения скрыты, чтобы сначала подумать самому.',
        'sol_all_open': 'Показать все решения', 'sol_all_close': 'Скрыть все решения',
        'no_html': 'HTML-версия этой главы пока не готова. <a href="%s">Открыть PDF главы</a>.',
        'ch_desc': '{t}: глава книги Easy to Learn ({sec}, уровень {lv}). Теория, примеры и задачи с решениями.',
        'not_tr': '', 'in_ru': '',
        'auth_h1': 'Авторы', 'auth_sub': 'Автор книги, авторы глав и редакторы разделов. Обложка и иллюстрации: Адина Цой.',
        'auth_book': 'автор книги', 'auth_ed': 'редакция: %s', 'auth_join': 'Хочешь в этот список? <a href="../#together">Дописать вместе →</a>',
        'chg_h1': 'Что нового', 'chg_sub': 'Последние изменения в книге. Текущая версия PDF: v{ver}.',
        'chg_dl': 'Скачать книгу (PDF)', 'chg_all': 'Все правки по строчкам: <a href="{repo}/commits/main">история репозитория</a>.',
        'chg_desc': 'Что нового в книге Easy to Learn: последние изменения по датам.',
        'tr_h1': 'Переведи главу',
        'tr_sub': 'Книга написана на русском. Готово на казахском {nkk} из {n} глав, на английском {nen} из {n}. Выбери главу и нажми кнопку: откроется заявка на GitHub, чтобы двое не переводили одно и то же.',
        'tr_cols': ('№', 'Глава', 'Взять'), 'tr_desc': 'Переводы книги Easy to Learn на казахский и английский: статус по главам.',
        'nf_h1': 'Страница не найдена', 'nf_sub': 'Такой страницы нет. Возможно, глава переехала.', 'nf_home': 'На главную',
    },
    'kk': {
        'nav_home': 'Басты бет', 'nav_read': 'Оқу', 'nav_authors': 'Авторлар', 'nav_dl': 'Жүктеу',
        'skip': 'Мазмұнға өту', 'menu': 'Мәзір', 'close': 'Жабу', 'lang_label': 'Тіл',
        'f_book': 'Кітап', 'f_toc': 'Мазмұны', 'f_pdf': 'PDF жүктеу', 'f_together': 'Бірге', 'f_repo': 'Репозиторий',
        'f_issues': 'Қателер мен идеялар', 'f_help': 'Қалай көмектесуге болады', 'f_lic': 'және тарау авторлары',
        'desc': 'Easy to Learn: олимпиадалық математикадан ашық кітап. Тегін, CC BY-SA 4.0.',
        'cc': 'https://creativecommons.org/licenses/by-sa/4.0/deed.ru',
        'sections': {'combinatorics': 'Комбинаторика', 'algebra': 'Алгебра', 'number-theory': 'Сандар теориясы'},
        'roles': ['Жетекші редактор және беттеу', 'Комбинаторика', 'Алгебра', 'Сандар теориясы'],
        'lvl': '%d-деңгей', 'lvl_t': 'Күрделілік деңгейі: 10-нан %d', 'theory': 'теория', 'mb': 'МБ',
        'h1': 'Олимпиадалық математикадан тегін кітап', 'read_online': 'Онлайн оқу', 'whats_new': 'Не жаңалық',
        'pdf_lang': 'орыс тілінде', 'together': 'Бірге жазайық', 'c_err': ('Қате таптым', 'Нені түзету керек екенін жаз'),
        'c_prob': ('Есеп қос', 'Шарты, шешімі, дереккөзі'), 'c_tr': ('Тарауды аудар', 'Қазақ немесе ағылшын тіліне'),
        'how_help': 'Қалай көмектесуге болады', 'free': 'Мәңгі тегін',
        'trust': '<a href="authors/">{n} автор</a> · қазақ және ағылшын тілдеріне <a href="translate/">аудармалар</a>',
        'home_desc': 'Математикалық олимпиадаларға дайындалуға арналған тегін кітап: {ch}, шешімдері бар {pr}. PDF жүктеу немесе онлайн оқу.',
        'toc_sub': 'Кітаптағы ретімен {n}.',
        'toc_desc': 'Easy to Learn онлайн: кітаптың барлық тарауы өз ретімен, алғашқы қадамдардан олимпиада деңгейіне дейін.',
        'ch_no': '%d-тарау', 'report': 'Қате туралы хабарлау', 'ch_pdf': 'Тарау PDF-і', 'source': 'Бастапқы мәтін', 'in_ch': 'Тарауда',
        'author1': 'Авторы', 'authorN': 'Авторлары', 'updated': 'жаңартылды: %s', 'Updated': 'Жаңартылды: %s',
        'prev': '← Артқа', 'next': 'Әрі қарай →', 'sol_note': 'Алдымен өзің ойлануың үшін шешімдер жасырылған.',
        'sol_all_open': 'Барлық шешімді көрсету', 'sol_all_close': 'Барлық шешімді жасыру',
        'no_html': 'Бұл тараудың HTML нұсқасы әлі дайын емес. <a href="%s">Тарау PDF-ін ашу</a>.',
        'ch_desc': '{t}: Easy to Learn кітабының тарауы ({sec}, {lv}-деңгей). Теория, мысалдар және шешімдері бар есептер.',
        'not_tr': 'Бұл тарау әлі қазақ тіліне аударылмаған, төменде орысша мәтін. <a href="{tr}">Аударуға көмектес</a>',
        'in_ru': 'әзірге орысша',
        'auth_h1': 'Авторлар', 'auth_sub': 'Кітап авторы, тарау авторлары және бөлім редакторлары. Мұқаба мен суреттер: Адина Цой.',
        'auth_book': 'кітап авторы', 'auth_ed': 'редакциялау: %s', 'auth_join': 'Бұл тізімге енгің келе ме? <a href="../#together">Бірге жазайық →</a>',
        'chg_h1': 'Не жаңалық', 'chg_sub': 'Кітаптағы соңғы өзгерістер. PDF-тің қазіргі нұсқасы: v{ver}.',
        'chg_dl': 'Кітапты жүктеу (PDF, орыс тілінде)', 'chg_all': 'Барлық түзету жол-жолымен: <a href="{repo}/commits/main">репозиторий тарихы</a>.',
        'chg_desc': 'Easy to Learn кітабындағы жаңалықтар: соңғы өзгерістер күн бойынша.',
        'tr_h1': 'Тарауды аудар',
        'tr_sub': 'Кітап орыс тілінде жазылған. Қазақ тілінде {n} тараудың {nkk}-і дайын, ағылшын тілінде {nen}-і. Тарауды таңдап, батырманы бас: GitHub-та өтінім ашылады, сонда бір тарауды екі адам қатар аудармайды.',
        'tr_cols': ('№', 'Тарау', 'Алу'), 'tr_desc': 'Easy to Learn кітабының қазақ және ағылшын тілдеріне аудармалары: тараулар бойынша күйі.',
        'nf_h1': 'Бет табылмады', 'nf_sub': 'Мұндай бет жоқ. Мүмкін, тарау басқа мекенжайға көшкен.', 'nf_home': 'Басты бетке',
    },
    'en': {
        'nav_home': 'Home', 'nav_read': 'Read', 'nav_authors': 'Authors', 'nav_dl': 'Download',
        'skip': 'Skip to content', 'menu': 'Menu', 'close': 'Close', 'lang_label': 'Language',
        'f_book': 'Book', 'f_toc': 'Contents', 'f_pdf': 'Download PDF', 'f_together': 'Together', 'f_repo': 'Repository',
        'f_issues': 'Mistakes and ideas', 'f_help': 'How to help', 'f_lic': 'and the chapter authors',
        'desc': 'Easy to Learn: an open book on olympiad mathematics. Free, CC BY-SA 4.0.',
        'cc': 'https://creativecommons.org/licenses/by-sa/4.0/deed.en',
        'sections': {'combinatorics': 'Combinatorics', 'algebra': 'Algebra', 'number-theory': 'Number theory'},
        'roles': ['Lead editor and layout', 'Combinatorics', 'Algebra', 'Number theory'],
        'lvl': 'level %d', 'lvl_t': 'Difficulty level %d of 10', 'theory': 'theory', 'mb': 'MB',
        'h1': 'A free book on olympiad mathematics', 'read_online': 'Read online', 'whats_new': 'What\'s new',
        'pdf_lang': 'in Russian', 'together': 'Write it together', 'c_err': ('Found a mistake', 'Tell us what to fix'),
        'c_prob': ('Add a problem', 'Statement, solution, source'), 'c_tr': ('Translate a chapter', 'Into Kazakh or English'),
        'how_help': 'How to help', 'free': 'Free forever',
        'trust': '<a href="authors/">{n} authors</a> · <a href="translate/">translations</a> into Kazakh and English',
        'home_desc': 'A free book for math olympiad preparation: {ch}, {pr} with solutions. Download the PDF or read online.',
        'toc_sub': '{n} in book order.',
        'toc_desc': 'Easy to Learn online: all chapters in book order, from first steps to olympiad level.',
        'ch_no': 'Chapter %d', 'report': 'Report a mistake', 'ch_pdf': 'Chapter PDF', 'source': 'Source', 'in_ch': 'In this chapter',
        'author1': 'Author', 'authorN': 'Authors', 'updated': 'updated %s', 'Updated': 'Updated %s',
        'prev': '← Previous', 'next': 'Next →', 'sol_note': 'Solutions are hidden so that you think it over first.',
        'sol_all_open': 'Show all solutions', 'sol_all_close': 'Hide all solutions',
        'no_html': 'The HTML version of this chapter is not ready yet. <a href="%s">Open the chapter PDF</a>.',
        'ch_desc': '{t}: a chapter of the book Easy to Learn ({sec}, level {lv}). Theory, examples and problems with solutions.',
        'not_tr': 'This chapter is not yet available in English, showing the Russian text. <a href="{tr}">Help translate it</a>',
        'in_ru': 'in Russian for now',
        'auth_h1': 'Authors', 'auth_sub': 'The author of the book, chapter authors and section editors. Cover and illustrations: Адина Цой.',
        'auth_book': 'author of the book', 'auth_ed': 'editing: %s', 'auth_join': 'Want to be on this list? <a href="../#together">Write it together →</a>',
        'chg_h1': 'What\'s new', 'chg_sub': 'Latest changes to the book. Current PDF version: v{ver}.',
        'chg_dl': 'Download the book (PDF, in Russian)', 'chg_dl_own': 'Download the book (PDF)', 'chg_all': 'Every edit line by line: <a href="{repo}/commits/main">repository history</a>.',
        'chg_desc': 'What is new in the book Easy to Learn: latest changes by date.',
        'tr_h1': 'Translate a chapter',
        'tr_sub': 'The book is written in Russian. Ready in Kazakh: {nkk} of {n} chapters, in English: {nen} of {n}. Pick a chapter and press the button: a request opens on GitHub, so that two people do not translate the same chapter.',
        'tr_cols': ('No.', 'Chapter', 'Take'), 'tr_desc': 'Translations of the book Easy to Learn into Kazakh and English: status by chapter.',
        'nf_h1': 'Page not found', 'nf_sub': 'There is no such page. The chapter may have moved.', 'nf_home': 'Home page',
    },
}
LANG_NAME = {'ru': 'Русский', 'kk': 'Қазақша', 'en': 'English'}
OG_LOCALE = {'ru': 'ru_RU', 'kk': 'kk_KZ', 'en': 'en_US'}


def t(key):
    return T[LANG][key]


def n_chapters(n):
    if LANG == 'kk':
        return '%d тарау' % n
    if LANG == 'en':
        return '%d chapter%s' % (n, '' if n == 1 else 's')
    return '%d глав%s' % (n, plural(n, ('а', 'ы', '')))


def n_problems(n):
    if LANG == 'kk':
        return '%d есеп' % n
    if LANG == 'en':
        return '%d problem%s' % (n, '' if n == 1 else 's')
    return '%d задач%s' % (n, plural(n, ('а', 'и', '')))


def form_url(template, **fields):
    """New issue from a .github/ISSUE_TEMPLATE form in the book repo; fields prefill inputs by id."""
    from urllib.parse import urlencode
    return '%s/issues/new?%s' % (REPO, urlencode(dict(template=template, **fields)))


def book_version():
    """v2026.12: YYYY.MM of the last commit in the repository."""
    r = subprocess.run(['git', 'log', '-1', '--format=%cd', '--date=format:%Y.%m'], cwd=ROOT, capture_output=True, text=True)
    return r.stdout.strip() or '0'


# Human list for /changes/ (written by hand from git log, newest first), one text per language.
CHANGES = [
    ('13.12.2026', [
        {'ru': 'Главы идут по возрастанию сложности, от первых шагов до международного уровня.',
         'kk': 'Тараулар күрделілігі бойынша орналасқан: алғашқы қадамдардан халықаралық деңгейге дейін.',
         'en': 'Chapters go in order of difficulty, from first steps to the international level.'},
        {'ru': 'Новые главы о том, как устроены олимпиады и как писать решения, переведены на русский и вошли в книгу.',
         'kk': 'Олимпиадалардың қалай құрылғаны және шешімді қалай жазу керегі туралы жаңа тараулар орыс тіліне аударылып, кітапқа енді.',
         'en': 'New chapters on how olympiads work and how to write solutions were translated into Russian and added to the book.'},
        {'ru': 'Единое оформление всех глав: те же цвета, заголовки, рамки и ссылки.',
         'kk': 'Барлық тараудың бірыңғай безендірілуі: бірдей түстер, тақырыптар, жақтаулар мен сілтемелер.',
         'en': 'One design for all chapters: the same colours, headings, boxes and links.'},
        {'ru': 'Поля страниц и типографика: новые поля, кавычки-ёлочки и тире, исправлены рамки и таблицы, которые наезжали на текст.',
         'kk': 'Бет жиектері мен типографика: жаңа жиектер, тырнақшалар мен сызықшалар, мәтінге шығып тұрған жақтаулар мен кестелер түзетілді.',
         'en': 'Margins and typography: new margins, quotation marks and dashes; boxes and tables that ran into the text were fixed.'},
        {'ru': 'Новые страницы в начале книги: оборот титула с выходными данными и список авторов.',
         'kk': 'Кітап басындағы жаңа беттер: шығу деректері бар титул беттің арты және авторлар тізімі.',
         'en': 'New pages at the start of the book: the imprint page and the list of authors.'},
        {'ru': 'Иллюстрации: портрет Дирихле и новый рисунок в главе "Прогулка по графу"; убраны пустые места под картинки и черновые пометки.',
         'kk': 'Суреттер: Дирихле портреті және "Граф бойымен серуен" тарауындағы жаңа сурет; суретке арналған бос орындар мен қаралама белгілер алынды.',
         'en': 'Illustrations: a portrait of Dirichlet and a new picture in the chapter on graph walks; empty picture placeholders and draft notes removed.'},
    ]),
    ('12.12.2026', [
        {'ru': 'Новая обложка.', 'kk': 'Жаңа мұқаба.', 'en': 'A new cover.'},
        {'ru': 'Около 30 исправлений в условиях, решениях и ответах: делимость, многочлены, теорема Безу, функциональные уравнения, тождества, неравенства, треугольник Паскаля.',
         'kk': 'Шарттарда, шешімдерде және жауаптарда 30-ға жуық түзету: бөлінгіштік, көпмүшелер, Безу теоремасы, функционалдық теңдеулер, тепе-теңдіктер, теңсіздіктер, Паскаль үшбұрышы.',
         'en': 'About 30 fixes in statements, solutions and answers: divisibility, polynomials, Bézout\'s theorem, functional equations, identities, inequalities, Pascal\'s triangle.'},
        {'ru': 'Эпиграфы вместо заглушек цитат, источники задач в главе про тождества и факториалы.',
         'kk': 'Дәйексөз орнындағы бос белгілердің орнына эпиграфтар, тепе-теңдіктер мен факториалдар тарауында есептердің дереккөздері.',
         'en': 'Epigraphs instead of quote placeholders, problem sources in the chapter on identities and factorials.'},
        {'ru': 'Новый рисунок к числам Каталана.', 'kk': 'Каталан сандарына жаңа сурет.', 'en': 'A new picture for the Catalan numbers.'},
    ]),
]


def issue_url(title, body=''):
    from urllib.parse import quote
    return '%s/issues/new?title=%s&body=%s' % (REPO, quote(title), quote(body))


def lang_tag():
    """' (kk)' in issue titles from the Kazakh and English pages, so editors see which text is meant."""
    return '' if LANG == 'ru' else ' (%s)' % LANG


# ---------------------------------------------------------------- page shell

NAV = [('', 'nav_home'), ('chapters/', 'nav_read'), ('authors/', 'nav_authors'), ('#download', 'nav_dl')]   # TG 8869


def page(path, title, body, active='', desc='', extra_head='', math=False, body_class='', fonts='all', alts=LANGS_ALL,
         canonical_ru=False, absolute=False):
    """path: the page's path inside its language tree ('' for the home page, 'chapters/x/' ...); the file is written to
    PREFIX[LANG] + path. Bodies link to other pages of the same language with paths relative to the page, and to shared
    files (assets, img, files) with RT, the prefix back to the site root. alts: languages in which this page's text
    really exists (hreflang); canonical_ru: the page shows the Russian text (not translated yet), canonical = Russian page.
    absolute: links from the site root (404 page, served at any depth)."""
    full = PREFIX[LANG] + path
    R = '/' if absolute else '../' * full.count('/')     # back to the site root
    LR = R + PREFIX[LANG]                                 # back to this language's home
    nav = []
    for href, key in NAV:
        if href == '#download':
            nav.append('<a class="nav-dl" href="%sfiles/%s" download>%s</a>' % (R, book_pdf(), t(key)))
            continue
        cls = ' class="active"' if active == href else ''
        nav.append('<a href="%s"%s>%s</a>' % ((LR + href) or './', cls, t(key)))
    nav.append('<a class="nav-gh" href="%s" rel="noopener">%s<span>GitHub</span></a>' % (REPO, GH_ICON))
    switch = ''.join('<a href="%s" hreflang="%s" lang="%s" title="%s"%s>%s</a>' % (
        (R + PREFIX[lg] + path) or './', lg, lg, LANG_NAME[lg], ' aria-current="true"' if lg == LANG else '', lg)
        for lg in LANGS_ALL)
    alt = ''.join('<link rel="alternate" hreflang="%s" href="https://%s/%s%s">\n' % (lg, DOMAIN, PREFIX[lg], path)
                  for lg in LANGS_ALL if lg in alts)
    if 'ru' in alts and len(alts) > 1:
        alt += '<link rel="alternate" hreflang="x-default" href="https://%s/%s">\n' % (DOMAIN, path)
    canon = 'https://%s/%s' % (DOMAIN, path if canonical_ru else full)
    head = '' if absolute else alt + '<link rel="canonical" href="%s">\n' % canon
    mathjs = MATHJAX if math else ''
    full_title = title + (' · Easy to Learn' if title != 'Easy to Learn' else '')
    # TG 8929: fonts are self-hosted (assets/fonts, Cyrillic + Latin woff2, @font-face at the top of style.css); the
    # faces the first screen needs are preloaded instead of a render-blocking round trip to Google Fonts
    fu = ''.join('<link rel="preload" as="font" type="font/woff2" href="%sassets/fonts/%s" crossorigin>\n' % (R, f) for f in
                 ['manrope-cyrillic-normal-var.woff2'] + (['ptserif-cyrillic-normal-400.woff2'] if fonts == 'all' else []))
    body = body.replace(RT, R)
    return '''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t}</title>
<meta name="description" content="{d}">
<meta name="author" content="{author}">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:locale" content="{loc}">
<meta property="og:image" content="https://{dom}/img/og.jpg">
<meta property="og:image" content="https://{dom}/img/logo-512.png">
<meta name="theme-color" content="#363C7C">
<meta name="build" content="{build}">
{head}<link rel="icon" href="{r}img/logo.svg" type="image/svg+xml">
<link rel="icon" href="{r}img/logo-32.png" sizes="32x32" type="image/png">
<link rel="icon" href="{r}img/logo-16.png" sizes="16x16" type="image/png">
<link rel="apple-touch-icon" href="{r}img/logo-180.png">
{fu}<link rel="stylesheet" href="{r}assets/style.css?v={v}">
<script>try{{localStorage.removeItem('etol-theme')}}catch(e){{}}</script>
{mj}{eh}{ym}</head>
<body class="{bc}">
<div class="pl" aria-hidden="true"></div>
<a class="skip" href="#main">{skip}</a>
<header class="top">
  <div class="top-in">
    <a class="logo" href="{lr}./">{logo}<span>Easy&nbsp;to&nbsp;Learn</span></a>
    <nav class="langs" aria-label="{langlabel}">{switch}</nav>
    <button class="burger" aria-expanded="false" aria-controls="nav" data-open="{menu}" data-close="{close}"><span class="bars" aria-hidden="true"><span></span><span></span><span></span></span><span class="burger-t">{menu}</span></button>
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
      <div><b>{f_book}</b><a href="{lr}chapters/">{f_toc}</a><a href="{lr}authors/">{f_authors}</a><a href="{r}files/{bookpdf}" download>{f_pdf}</a></div>
      <div><b>{f_together}</b><a href="{repo}">{f_repo}</a><a href="{repo}/issues">{f_issues}</a><a href="{repo}/blob/main/CONTRIBUTING.md">{f_help}</a></div>
    </div>
    <p class="lic"><a href="{cc}" rel="license">CC BY-SA 4.0</a> · © 2026 {author} {f_lic}</p>
  </div>
</footer>
<script src="{r}assets/app.js?v={v}" defer></script>
<style>.pl{{display:none}}</style>
</body>
</html>
'''.format(t=ESC(full_title), d=ESC(desc or t('desc')), lang=LANG, loc=OG_LOCALE[LANG], head=head,
           dom=DOMAIN, r=R, lr=LR, v=VERSION, fu=fu, mj=mathjs, eh=extra_head, ym=YM, bc=body_class, logo=LOGO % R, nav=''.join(nav),
           switch=switch, langlabel=t('lang_label'), skip=t('skip'), menu=t('menu'), close=t('close'),
           f_book=t('f_book'), f_toc=t('f_toc'), f_authors=t('nav_authors'), f_pdf=t('f_pdf'), bookpdf=book_pdf(), f_together=t('f_together'),
           f_repo=t('f_repo'), f_issues=t('f_issues'), f_help=t('f_help'), f_lic=t('f_lic'), cc=t('cc'),
           repo=REPO, author=AUTHOR, body=body, build=BUILD)


LOGO = '<img class="hexlogo" src="%simg/logo.svg" width="36" height="36" alt="">'   # mascot in a hexagon, site/brand/
BOOK_SIZE = (375, 562)   # CSS px of site/brand/book.* (2x image), set in build_assets()
GH_ICON = ('<svg viewBox="0 0 16 16" width="18" height="18" aria-hidden="true"><path fill="currentColor" d="M8 0C3.58 0 0 3.58 0 8c0 '
           '3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13'
           '-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 '
           '0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 '
           '2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 '
           '1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"/></svg>')
YM = (  # Yandex Metrika 115142903, private: no informer on the page; trackLinks counts PDF downloads (TG 9864, 10055)
    '<script>(function(m,e,t,r,i,k,a){m[i]=m[i]||function(){(m[i].a=m[i].a||[]).push(arguments)};'
    'm[i].l=1*new Date();for(var j=0;j<document.scripts.length;j++){if(document.scripts[j].src===r){return;}}'
    'k=e.createElement(t),a=e.getElementsByTagName(t)[0],k.async=1,k.src=r,a.parentNode.insertBefore(k,a)})'
    '(window,document,"script","https://mc.yandex.ru/metrika/tag.js?id=115142903","ym");'
    'ym(115142903,"init",{ssr:true,webvisor:true,clickmap:true,accurateTrackBounce:true,trackLinks:true});</script>\n'
    '<noscript><div><img src="https://mc.yandex.ru/watch/115142903" style="position:absolute;left:-9999px;" alt=""></div></noscript>\n')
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


def book_pdf():
    """File name of the whole-book PDF the current language links: its own EasyToLearn-<lang>.pdf, else the Russian one."""
    own = 'EasyToLearn-%s.pdf' % LANG
    return own if os.path.exists(os.path.join(ROOT, 'book', own)) else 'EasyToLearn-ru.pdf'


def write(path, text):
    """path inside the current language's tree."""
    p = os.path.join(OUT, PREFIX[LANG] + path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f:
        f.write(text)


# ---------------------------------------------------------------- data

def load_chapters():
    chapters, seq = bookbuild.read_order()
    for i, ch in enumerate(chapters):
        src = os.path.join(ROOT, ch['path'], 'ru', ch['tex'] + '.tex')
        body = open(src, encoding='utf-8').read().split('\\begin{document}', 1)[1]
        t_, a = bookbuild.chap_fields(body)
        ch['title'] = tex2html.plain(t_)
        ch['authors'] = tex2html.plain(a)
        ch['n'] = i + 1
        ch['level'] = int(ch['level'])
        ch['problems'] = len(re.findall(r'\\begin\{problem\}', body))
        ch['src'] = src
        ch['srcdir'] = os.path.dirname(src)
        ch['pdf'] = src[:-4] + '.pdf'
        ch['repo_path'] = os.path.relpath(src, ROOT)
        ch['updated'] = git_date(os.path.join(ch['path'], 'ru'))
        ch['lang'] = 'ru'
        ch['tr'] = {}
        for lg in TR_LANGS:
            tr = load_translation(ch, lg)
            if tr:
                ch['tr'][lg] = tr
        ch['langs'] = list(ch['tr'])
    return chapters, seq


def load_translation(ch, lg):
    """<section>/<chapter>/<lg>/*.tex -> fields that replace the Russian ones on the <lg> pages, or None.
    The .tex is <tex>.tex if it is there, else main.tex, else the only .tex in the folder."""
    d = os.path.join(ROOT, ch['path'], lg)
    if not os.path.isdir(d):
        return None
    texs = sorted(f for f in os.listdir(d) if f.endswith('.tex'))
    if not texs:
        return None
    name = ch['tex'] + '.tex' if ch['tex'] + '.tex' in texs else 'main.tex' if 'main.tex' in texs else texs[0]
    src = os.path.join(d, name)
    text = open(src, encoding='utf-8').read()
    if '\\begin{document}' not in text:
        return None
    body = text.split('\\begin{document}', 1)[1]
    try:
        t_, a = bookbuild.chap_fields(body)
    except (ValueError, IndexError):
        t_, a = ch['title'], ch['authors']
    stem = name[:-4]
    pdfs = [f for f in os.listdir(d) if f.endswith('.pdf') and not re.search(r'-\d+\.pdf$', f)]
    pdf = os.path.join(d, stem + '.pdf') if stem + '.pdf' in pdfs else os.path.join(d, ch['tex'] + '.pdf') \
        if ch['tex'] + '.pdf' in pdfs else os.path.join(d, pdfs[0]) if len(pdfs) == 1 else None
    return {'title': tex2html.plain(t_) or ch['title'], 'authors': tex2html.plain(a), 'tex': stem, 'src': src, 'srcdir': d,
            'tr_pdf': pdf, 'problems': len(re.findall(r'\\begin\{problem\}', body)),
            'repo_path': os.path.relpath(src, ROOT), 'updated': git_date(os.path.join(ch['path'], lg)), 'lang': lg}


def cv(ch):
    """The chapter as the current language shows it: translated fields, or the Russian ones with fallback=True."""
    d = dict(ch)
    d['fallback'] = False
    if LANG != 'ru':
        if LANG in ch['tr']:
            d.update(ch['tr'][LANG])
        else:
            d['fallback'] = True
    return d


def git_date(path):
    """DD.MM.YYYY of the last commit touching path (relative to the repository root), '' if none."""
    r = subprocess.run(['git', 'log', '-1', '--format=%cd', '--date=format:%d.%m.%Y', '--', path],
                       cwd=ROOT, capture_output=True, text=True)
    return r.stdout.strip()


IMG_MARK = '\x06'   # md2html image prefix placeholder, replaced per page (depth and language of the picture folder)


def md_files(lang):
    d = os.path.join(ROOT, 'translations', lang)
    files = {}
    if os.path.isdir(d):
        for f in sorted(os.listdir(d)):
            m = re.match(r'^(\d\d)_(.*)\.md$', f)
            if m:
                files[m.group(1)] = (f, m.group(2).replace('_', '-'))
    return files


def load_article(lang, f):
    md = open(os.path.join(ROOT, 'translations', lang, f), encoding='utf-8').read()
    title, body_html, text = md2html.convert(md, img_prefix=IMG_MARK)
    return {'title': title, 'html': body_html, 'lead': md2html.lead(text), 'file': f, 'lang': lang,
            'math': '\\(' in body_html or '\\[' in body_html}


def load_articles(seq):
    """Intro and interlude pages in book order (order.yaml entries "- interlude: NN"). The URL slug comes from the
    Russian file name in every language; translations/<lg>/NN_*.md are matched by NN."""
    files = md_files('ru')
    tr_files = {lg: md_files(lg) for lg in TR_LANGS}
    arts = []
    for kind, num in seq:
        if kind != 'int':
            continue
        f, slug = files[num]
        a = load_article('ru', f)
        a.update(num=num, slug=slug, tr={})
        for lg in TR_LANGS:
            if num in tr_files[lg]:
                tr = load_article(lg, tr_files[lg][num][0])
                if tr['title']:
                    a['tr'][lg] = tr
        arts.append(a)
    return arts


def av(a):
    d = dict(a)
    d['fallback'] = False
    if LANG != 'ru':
        if LANG in a['tr']:
            d.update(a['tr'][LANG])
        else:
            d['fallback'] = True
    return d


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


def article_imgs(src_dir, adir):
    os.makedirs(adir, exist_ok=True)
    for f in os.listdir(src_dir):
        s = os.path.join(src_dir, f)
        if f.endswith('.svg'):
            shutil.copy(s, adir)
        elif f.lower().endswith(('.png', '.jpg', '.jpeg')):
            img_resize(s, os.path.join(adir, os.path.splitext(f)[0] + '.webp'), 1000)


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
    for f in sorted(os.listdir(os.path.join(ROOT, 'book'))):   # EasyToLearn-ru.pdf and the translated books
        if re.fullmatch(r'EasyToLearn-[a-z]{2}\.pdf', f):
            shutil.copy(os.path.join(ROOT, 'book', f), os.path.join(OUT, 'files', f))
    article_imgs(os.path.join(MD, 'img'), os.path.join(OUT, 'img', 'articles'))
    for lg in TR_LANGS:              # pictures of translated interludes: img/articles/<lg>/, missing ones from the Russian folder
        d = os.path.join(ROOT, 'translations', lg, 'img')
        if os.path.isdir(d):
            article_imgs(d, os.path.join(OUT, 'img', 'articles', lg))


def size_mb(path):
    s = '%.1f %s' % (os.path.getsize(path) / 1e6, t('mb'))
    return s if LANG == 'en' else s.replace('.', ',', 1) if LANG == 'kk' else s


# ---------------------------------------------------------------- pages

def sec_name(key):
    return t('sections')[key]


def level_badge(lv):
    return '<span class="lvl lvl-%d" title="%s">%s</span>' % (lv, t('lvl_t') % lv, t('lvl') % lv)


def ru_tag(x):
    return ('<span class="ru-tag" lang="%s">%s</span>' % (LANG, t('in_ru'))) if x['fallback'] else ''


def chapter_card(ch, rel):
    ch = cv(ch)
    return ('<a class="ch-card sec-{sec}" href="{r}chapters/{id}/"><span class="ch-num">{n:02d}</span>'
            '<span class="ch-body"><span class="ch-meta">{secname} {badge}{ru}</span><b{tl}>{t}</b>'
            '{a}</span><span class="ch-prob">{p}</span></a>').format(
        sec=ch['section'], r=rel, id=ch['id'], n=ch['no'], secname=sec_name(ch['section']),
        badge=level_badge(ch['level']), t=ESC(ch['title']), ru=ru_tag(ch), tl=' lang="ru"' if ch['fallback'] else '',
        a=('<span class="ch-auth">%s</span>' % ESC(ch['authors'])) if ch['authors'] else '',
        p=n_problems(ch['problems']).replace(' ', '&nbsp;', 1) if ch['problems'] else t('theory'))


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
    pdf = os.path.join(OUT, 'files', book_pdf())
    nprob = sum(c['problems'] for c in chapters)
    authors = all_authors(chapters)
    note = size_mb(pdf) + ((', ' + t('pdf_lang')) if t('pdf_lang') and book_pdf() == 'EasyToLearn-ru.pdf' else '')
    body = '''
<section class="hero2">
  <div class="wrap hero2-in">
    <div class="hero2-text">
      <h1>{h1}</h1>
      <p class="hero2-sub">{sub}</p>
      <div class="cta">
        <a class="btn btn-primary big" href="\x07files/{bookpdf}" download>{dl}{dlt}</a>
        <a class="btn btn-ghost big" href="chapters/">{ro}</a>
      </div>
      <p class="hero2-note">v{ver} · {note} · <a href="changes/">{wn}</a></p>
      <p class="hero2-trust">{trust}</p>
    </div>
    <div class="bookshot" aria-hidden="true"><picture><source srcset="\x07img/book.webp" type="image/webp">
      <img src="\x07img/book.png" width="{bw}" height="{bh}" alt="" fetchpriority="high"></picture></div>
  </div>
</section>

<section class="together2" id="together">
  <div class="wrap">
    <h2>{tog}</h2>
    <div class="tg3">
      <a href="{issue_err}" rel="noopener"><span class="help-ico">!</span><b>{ce[0]}</b><span>{ce[1]}</span></a>
      <a href="{issue_prob}" rel="noopener"><span class="help-ico">+</span><b>{cp[0]}</b><span>{cp[1]}</span></a>
      <a href="translate/"><span class="help-ico">Қ</span><b>{ct[0]}</b><span>{ct[1]}</span></a>
    </div>
    <p class="cta center"><a class="btn btn-ghost" href="{repo}/blob/main/CONTRIBUTING.md">{hh}</a> <a class="btn btn-dark" href="{repo}">{gh}GitHub</a></p>
  </div>
</section>

<section class="free-end">
  <div class="wrap narrow center">
    <p class="free-line">{free} · <a href="{cc}" rel="license">CC BY-SA 4.0</a></p>
    <p class="cta center"><a class="btn btn-primary big" href="\x07files/{bookpdf}" download>{dl}{dlt}</a></p>
  </div>
</section>

'''.format(h1=t('h1'), sub=(n_chapters(len(chapters)) + ', ' + n_problems(nprob) + ' с решениями') if LANG == 'ru' else
           (n_chapters(len(chapters)) + ', шешімдері бар ' + n_problems(nprob)) if LANG == 'kk' else
           (n_chapters(len(chapters)) + ', ' + n_problems(nprob) + ' with solutions'),
           dlt=t('f_pdf'), bookpdf=book_pdf(), ro=t('read_online'), note=note, wn=t('whats_new'), trust=t('trust').format(n=len(authors)),
           tog=t('together'), ce=t('c_err'), cp=t('c_prob'), ct=t('c_tr'), hh=t('how_help'), free=t('free'), cc=t('cc'),
           dl=DL_ICON, gh=GH_ICON, repo=REPO,
           ver=book_version(), bw=BOOK_SIZE[0], bh=BOOK_SIZE[1], issue_err=form_url('oshibka.yml'), issue_prob=form_url('zadacha.yml'))
    write('index.html', page('', 'Easy to Learn', body, active='',
                             desc=t('home_desc').format(ch=n_chapters(len(chapters)), pr=n_problems(nprob)),
                             body_class='home', fonts='ui'))
    build_authors(chapters, authors)
    build_changes()
    build_translate(chapters)


def build_changes():
    days = ''.join('<section class="chg-day"><h2>%s</h2><ul>%s</ul></section>' % (d, ''.join('<li>%s</li>' % ESC(x[LANG]) for x in items))
                   for d, items in CHANGES)
    body = '''<section class="pagehead"><div class="wrap narrow"><h1>{h1}</h1>
<p class="sub">{sub}</p></div></section>
<section class="wrap narrow chg">{days}
<p class="cta"><a class="btn btn-primary" href="\x07files/{bookpdf}" download>{dl}{dlt}</a></p>
<p class="sub">{all}</p></section>'''.format(
        h1=t('chg_h1'), sub=t('chg_sub').format(ver=book_version()), days=days, dl=DL_ICON, dlt=t('chg_dl') if book_pdf() == 'EasyToLearn-ru.pdf' else t('chg_dl_own'), bookpdf=book_pdf(),
        all=t('chg_all').format(repo=REPO))
    write('changes/index.html', page('changes/', t('chg_h1'), body, fonts='ui', desc=t('chg_desc')))


LANGS = (('kk', 'казахский'), ('en', 'английский'))   # names in the (Russian) GitHub issue form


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
        c = cv(ch)
        rows.append('<tr><td class="n">%d</td><td><a href="../chapters/%s/"%s>%s</a></td>%s<td class="act">%s</td></tr>'
                    % (ch['n'], ch['id'], ' lang="ru"' if c['fallback'] else '', ESC(c['title']), cells, ''.join(acts)))
    nkk = sum('kk' in c['langs'] for c in chapters)
    nen = sum('en' in c['langs'] for c in chapters)
    cols = t('tr_cols')
    body = '''<section class="pagehead"><div class="wrap"><h1>{h1}</h1>
<p class="sub">{sub}</p></div></section>
<section class="wrap"><div class="tr-wrap"><table class="tr-table">
<thead><tr><th>{c0}</th><th>{c1}</th><th>ru</th><th>kk</th><th>en</th><th>{c2}</th></tr></thead>
<tbody>{rows}</tbody></table></div></section>'''.format(h1=t('tr_h1'), sub=t('tr_sub').format(n=len(chapters), nkk=nkk, nen=nen),
                                                        c0=cols[0], c1=cols[1], c2=cols[2], rows=''.join(rows))
    write('translate/index.html', page('translate/', t('tr_h1'), body, fonts='ui', desc=t('tr_desc')))


def build_authors(chapters, authors):
    contrib = {}
    for ch in chapters:
        for a in re.split(r'\s*,\s*', ch['authors']):
            contrib.setdefault(a, []).append(cv(ch))
    roles_l = dict(zip(T['ru']['roles'], t('roles')))
    people = []
    for a in authors:
        chs = contrib.get(a, [])
        roles = [roles_l.get(r, r) for r, names in EDITORS if a in names]
        what = ', '.join('<a href="../chapters/%s/"%s>%s</a>' % (c['id'], ' lang="ru"' if c['fallback'] else '', ESC(c['title']))
                         for c in chs)
        if a == AUTHOR:
            what = t('auth_book') + (', ' + what if what else '')
        if roles:
            what += ('<br>' if what else '') + '<i>%s</i>' % (t('auth_ed') % ESC(', '.join(r.lower() for r in roles)))
        initials = ''.join(w[0] for w in a.split()[:2])
        people.append('<li><span class="ava">%s</span><span><b>%s</b><small>%s</small></span></li>' % (ESC(initials), ESC(a), what))
    body = '''<section class="pagehead"><div class="wrap"><h1>{h1}</h1>
<p class="sub">{sub}</p></div></section>
<section class="wrap"><ul class="people-list">{p}</ul>
<p class="sub">{join}</p></section>'''.format(h1=t('auth_h1'), sub=t('auth_sub'), p=''.join(people), join=t('auth_join'))
    write('authors/index.html', page('authors/', t('auth_h1'), body, active='authors/', fonts='ui'))


DL_ICON = ('<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="currentColor" d="M12 3a1 1 0 011 1v9.6l3.3-3.3'
           'a1 1 0 111.4 1.4l-5 5a1 1 0 01-1.4 0l-5-5a1 1 0 111.4-1.4L11 13.6V4a1 1 0 011-1zM5 19h14a1 1 0 110 2H5a1 1 0 110-2z"/></svg>')


def slug_of(arts, num):
    for a in arts:
        if a['num'] == num:
            return a['slug']
    return ''


def reading_order(arts, chapters):
    """The book's order from order.yaml: math chapters and interludes mixed, all of them chapters of the
    book (TG 8869, 8877, 8902). -> [(path from the language root, title in the current language)]"""
    return [(it['path'], it['title']) for it in book_items(arts, chapters)]


def book_items(arts, chapters):
    """All 40 items in book order (order.yaml, TG 8902: interludes mixed among the math chapters)
    as dicts with path, title (current language), kind ('ch' or 'art') and the object."""
    by_num = {a['num']: a for a in arts}
    by_id = {c['id']: c for c in chapters}
    out = []
    for kind, it in bookbuild.read_order()[1]:
        if kind == 'int':
            a = by_num[it]
            out.append({'path': 'articles/%s/' % a['slug'], 'title': av(a)['title'], 'kind': 'art', 'obj': a})
        else:
            c = by_id[it['id']]
            out.append({'path': 'chapters/%s/' % c['id'], 'title': cv(c)['title'], 'kind': 'ch', 'obj': c})
    return out


def number_items(arts, chapters):
    """'no' = the item's number in the book (1..40), shown in the contents and on its page."""
    for i, it in enumerate(book_items(arts, chapters)):
        it['obj']['no'] = i + 1


def art_card(a, rel):
    """An intro/interlude chapter in the contents: the same card as a chapter, without section and level."""
    a = av(a)
    meta = '<span class="ch-meta">%s</span>' % ru_tag(a) if a['fallback'] else ''
    return ('<a class="ch-card sec-none" href="{r}articles/{slug}/"><span class="ch-num">{n:02d}</span>'
            '<span class="ch-body">{meta}<b{tl}>{t}</b></span></a>').format(
        r=rel, slug=a['slug'], n=a['no'], t=ESC(a['title']), meta=meta, tl=' lang="ru"' if a['fallback'] else '')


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
<p class="kicker">{k}</p><h1>{h1}</h1>
<p class="sub">{sub}</p>
</div></section>
<section class="wrap ch-list" id="chlist">{cards}</section>'''.format(k=t('read_online'), h1=t('f_toc'),
                                                                     sub=t('toc_sub').format(n=n_chapters(n)), cards=cards)
    write('chapters/index.html', page('chapters/', t('f_toc'), body, active='chapters/', desc=t('toc_desc')))


def not_translated_note():
    return '<p class="tr-note">%s</p>' % t('not_tr').format(tr='../../translate/')


def build_articles(arts, chapters):
    seq = reading_order(arts, chapters)
    # the old Статьи list now lives in the book's table of contents; keep the URL working
    write('articles/index.html', '<!doctype html><html lang="%s"><head><meta charset="utf-8"><title>%s · Easy to Learn</title>'
          '<link rel="canonical" href="https://%s/%schapters/"><meta http-equiv="refresh" content="0; url=../chapters/">'
          '<meta name="robots" content="noindex"></head><body><a href="../chapters/">%s</a></body></html>\n'
          % (LANG, t('f_toc'), DOMAIN, PREFIX[LANG], t('f_toc')))
    lchs = [cv(c) for c in chapters]
    for a0 in arts:
        a = av(a0)
        path = 'articles/%s/' % a['slug']
        pn = seq_pager(seq, path)
        R = '../' * (PREFIX[LANG] + path).count('/')
        imgdir = os.path.join(OUT, 'img', 'articles', a['lang'])

        def img_src(m):
            f = m.group(1)
            if a['lang'] != 'ru' and os.path.exists(os.path.join(imgdir, f)):
                return 'src="%simg/articles/%s/%s"' % (R, a['lang'], f)
            return 'src="%simg/articles/%s"' % (R, f)
        h = re.sub('src="%s([^"]+)"' % IMG_MARK, img_src, a['html'])
        h, toc = heading_ids(link_chapter_titles(h, lchs, '../../') if a['lang'] == 'ru' else h)
        fb = ' lang="ru"' if a['fallback'] else ''
        body = '''<div class="chapter-wrap wrap">
{aside}
<article class="chapter" data-ch="{slug}">
<nav class="crumbs"><a href="../../">{home}</a> / <a href="../../chapters/">{toc_t}</a></nav>
<header class="ch-head">
  <div class="ch-tags"><span class="ch-no">{no}</span></div>
  <h1{fb}>{t}</h1>
  <div class="ch-actions">
    <a class="btn btn-err sm" href="{err}" rel="noopener"><span class="err-ico" aria-hidden="true">!</span>{report}</a>
    <a class="btn btn-ghost sm" href="{src}">{source}</a>
  </div>
</header>
{note}<div class="prose"{fb}>{h}</div>
{pn}
</article></div>'''.format(t=ESC(a['title']), slug=a['slug'], no=t('ch_no') % a['no'], h=h, pn=pn, fb=fb,
                           home=t('nav_home'), toc_t=t('f_toc'), report=t('report'), source=t('source'),
                           note=not_translated_note() if a['fallback'] else '',
                           aside=('<aside class="toc"><div class="toc-in"><b>%s</b>%s</div></aside>' % (t('in_ch'), toc)) if toc else '<aside class="toc"></aside>',
                           err=issue_url('Ошибка в главе "%s"%s' % (a['title'], lang_tag()), 'Глава: %s\nРаздел:\nЧто не так:\nКак правильно:\n' % a['title']),
                           src='%s/blob/main/translations/%s/%s' % (REPO, a['lang'], quote_path(a['file'])))
        write(path + 'index.html', page(path, a['title'], body, active='chapters/', math=a['math'], body_class='chpage',
                                        desc=a['lead'], alts=['ru'] + list(a['tr']), canonical_ru=a['fallback']))


def heading_ids(h):
    """ids on the top-level headings of an intro/interlude page -> (html, links for the "В главе" sidebar)."""
    toc, used = [], set()

    def rep(m):
        t_ = re.sub(r'<[^>]+>', '', m.group(2))
        a = 's-' + (re.sub(r'[^0-9a-zа-яёәғқңөұүһі]+', '-', t_.lower()).strip('-')[:40] or 'x')
        while a in used:
            a += '-'
        used.add(a)
        toc.append('<a href="#%s">%s</a>' % (a, ESC(html.unescape(t_))))
        return '<h%s id="%s">%s</h%s>' % (m.group(1), a, m.group(2), m.group(1))
    lv = '2' if '<h2>' in h else '3'      # the top heading level the page uses
    return re.sub(r'<h(%s)>(.*?)</h%s>' % (lv, lv), rep, h), ''.join(toc)


def link_chapter_titles(h, chapters, rel):
    # 'в главе "Индукция в ТЧ"' -> link to the chapter page (Russian titles: only on pages with Russian text)
    def rep(m):
        t_ = m.group(2)
        for ch in chapters:
            if ch['title'].lower() == t_.lower():
                return '%s<a href="%schapters/%s/">"%s"</a>' % (m.group(1), rel, ch['id'], t_)
        return m.group(0)
    return re.sub(r'(глав[аеуы] )"([^"<]{3,60})"', rep, h)


def pager(prev, nxt):
    out = '<nav class="pager">'
    out += ('<a class="prev" href="%s"><small>%s</small>%s</a>' % (prev[0], t('prev'), ESC(prev[1]))) if prev else '<span></span>'
    out += ('<a class="next" href="%s"><small>%s</small>%s</a>' % (nxt[0], t('next'), ESC(nxt[1]))) if nxt else '<span></span>'
    return out + '</nav>'


def convert_all(chapters, report):
    """Russian chapters first (they define the cross-chapter link targets), then the translations.
    -> (conv, {(lang, id): doc or None})"""
    os.makedirs(CACHE, exist_ok=True)
    conv = tex2html.Converter(cache=CACHE)
    conv.redact = REDACT
    for ch in chapters:                 # \\hyperlink{<chapter tex name>} -> chapter page
        conv.aliases[ch['tex']] = ch['id']
        conv.aliases[re.sub(r',.*', '', ch['tex'])] = ch['id']
        for tr in ch['tr'].values():
            conv.aliases.setdefault(tr['tex'], ch['id'])
    conv.aliases.update({'Algebraic Identities': 'algebraic-identities-factorials', 'Binomial Theorem': 'binomial-coefficients',
                         'Polynomial': 'polynomials', 'Numeral System': 'numeral-systems', 'Counting': 'counting'})
    docs = {}
    jobs = [('ru', ch, ch) for ch in chapters] + [(lg, ch, dict(ch, **ch['tr'][lg])) for lg in TR_LANGS for ch in chapters
                                                  if lg in ch['tr']]
    for lg, ch, src in jobs:
        imgdir = os.path.join(OUT, PREFIX[lg] + 'chapters', ch['id'])
        os.makedirs(imgdir, exist_ok=True)
        conv.lang = lg
        conv.fallback_dir = ch['srcdir'] if lg != 'ru' else None
        try:
            doc = conv.convert_chapter(src, imgdir)
        except Exception as e:                      # keep the site building; report the chapter
            import traceback
            traceback.print_exc()
            doc = None
            report.append('%s%s: conversion failed (%s), %s' % (
                ch['id'], '' if lg == 'ru' else ' [%s]' % lg, e, 'page links to the PDF' if lg == 'ru' else 'Russian text shown'))
        docs[(lg, ch['id'])] = doc
    conv.lang, conv.fallback_dir = 'ru', None
    return conv, docs


def build_chapters(chapters, report, arts, conv, docs):
    seq = reading_order(arts, chapters)
    for ch0 in chapters:
        ch = cv(ch0)
        doc = None if ch['fallback'] else docs.get((LANG, ch['id']))
        if LANG != 'ru' and not ch['fallback'] and doc is None:       # translation failed to convert: show Russian
            ch = dict(cv(ch0), **{k: ch0[k] for k in ('title', 'authors', 'updated', 'repo_path', 'problems')})
            ch['fallback'], ch['lang'] = True, 'ru'
        if ch['fallback']:
            doc = docs.get(('ru', ch['id']))
        clang = ch['lang']                                              # language of the text on this page
        path = 'chapters/%s/' % ch['id']
        R = '../' * (PREFIX[LANG] + path).count('/')
        pn = seq_pager(seq, path)
        if ch.get('tr_pdf') and not ch['fallback']:
            pdf_src, pdfrel = ch['tr_pdf'], '%sfiles/chapters/%s/%s.pdf' % (R, LANG, ch['id'])
            os.makedirs(os.path.join(OUT, 'files', 'chapters', LANG), exist_ok=True)
            shutil.copy(pdf_src, os.path.join(OUT, 'files', 'chapters', LANG, ch['id'] + '.pdf'))
        else:
            pdf_src, pdfrel = ch0['pdf'], '%sfiles/chapters/%s.pdf' % (R, ch['id'])
            if LANG == 'ru':
                shutil.copy(ch0['pdf'], os.path.join(OUT, 'files', 'chapters', ch['id'] + '.pdf'))
        if doc:
            content = conv.resolve_links(doc['html'], ch['id'], '../')
            content = re.sub('[\x01-\x03]', '', content)   # a block marker left inside a table cell showed as a box glyph (TG 8926)
            if clang != LANG:            # Russian text on a /kk/ or /en/ page: its pictures live in the Russian page's folder
                content = re.sub(r'(<img [^>]*?src=")(f\d\d+-[0-9a-f]{6}\.(?:svg|webp))"', r'\g<1>%schapters/%s/\2"' % (R, ch['id']), content)
            toc = ''.join('<a href="#%s">%s</a>' % (a, ESC(t_)) for a, t_ in doc['toc'])
            if LANG == clang:
                for w in doc['warnings']:
                    report.append('%s%s: %s' % (ch['id'], '' if LANG == 'ru' else ' [%s]' % LANG, w))
        else:
            content = '<p class="sub">%s</p>' % (t('no_html') % pdfrel)
            toc = ''
        if doc and doc['nsol']:
            content = add_sol_tools(content, clang)
        fb = ' lang="ru"' if ch['fallback'] else ''
        if ch['authors']:
            byline = '<p class="byline">%s: %s%s</p>' % (
                t('authorN') if ',' in ch['authors'] else t('author1'),
                ('<span lang="ru">%s</span>' if ch['fallback'] else '%s') % ESC(ch['authors']),
                (' <span class="upd">· %s</span>' % (t('updated') % ch['updated'])) if ch['updated'] else '')
        else:
            byline = ('<p class="byline"><span class="upd">%s</span></p>' % (t('Updated') % ch['updated'])) if ch['updated'] else ''
        body = '''<div class="chapter-wrap wrap">
<aside class="toc"><div class="toc-in"><b>{in_ch}</b>{toc}<a class="toc-pdf" href="{pdf}">{ch_pdf}</a></div></aside>
<article class="chapter" data-ch="{id}">
<nav class="crumbs"><a href="../../">{home}</a> / <a href="../">{toc_t}</a> / {sec}</nav>
<header class="ch-head">
  <div class="ch-tags"><span class="ch-no">{no}</span>{badge}<span class="sec-tag sec-{seckey}">{sec}</span></div>
  <h1{fb}>{t}</h1>
  {byline}
  <div class="ch-actions">
    <a class="btn btn-err sm" href="{err}" rel="noopener"><span class="err-ico" aria-hidden="true">!</span>{report}</a>
    <a class="btn btn-ghost sm" href="{pdf}" download>{dl}{ch_pdf} <small>{size}</small></a>
    <a class="btn btn-ghost sm" href="{src}">{source}</a>
  </div>
</header>
{note}<div class="prose tex"{fb}>{c}</div>
{pn}
</article></div>'''.format(toc=toc, pdf=pdfrel, id=ch['id'], sec=sec_name(ch['section']), seckey=ch['section'], no=t('ch_no') % ch['no'],
                           badge=level_badge(ch['level']), t=ESC(ch['title']), dl=DL_ICON, byline=byline, fb=fb,
                           in_ch=t('in_ch'), ch_pdf=t('ch_pdf'), home=t('nav_home'), toc_t=t('f_toc'), report=t('report'),
                           source=t('source'), note=not_translated_note() if ch['fallback'] else '',
                           size=size_mb(pdf_src),
                           err=issue_url('Ошибка в главе "%s"%s' % (ch['title'], lang_tag()), 'Глава: %s\nНомер задачи или раздел:\nЧто не так:\nКак правильно:\n' % ch['title']),
                           src='%s/blob/main/%s' % (REPO, '/'.join(map(quote_path, ch['repo_path'].split('/')))),
                           c=content, pn=pn)
        for name in sorted(conv.missing.pop(ch['id'], ())):
            report.append('%s%s: \\hyperlink{%s} has no \\hypertarget in any chapter (shown as plain text)'
                          % (ch['id'], '' if LANG == 'ru' else ' [%s]' % LANG, name))
        write(path + 'index.html',
              page(path, ch['title'], body, active='chapters/', math=True, body_class='chpage',
                   desc=t('ch_desc').format(t=ch['title'], sec=sec_name(ch['section']), lv=ch['level']),
                   alts=['ru'] + ch0['langs'], canonical_ru=ch['fallback']))


def add_sol_tools(h, lang):
    """TG 8923: "show / hide all solutions" buttons sit right under each "Задачи" heading that has solutions and act on
    that problems block only (they used to be a sticky bar under the site header with the short labels
    "Показать все / Скрыть все", which read as unexplained header buttons). Written in the language of the text."""
    L = T[lang]
    parts = re.split(r'(<h2 class="block-h" id="problems-\d+">%s</h2>)' % re.escape(tex2html.LABELS[lang]['problems']), h)
    first = True
    for j in range(1, len(parts), 2):
        block = re.split(r'<h2[ >]', parts[j + 1], 1)[0]
        if 'class="sol"' not in block:
            continue
        note = '<p class="sol-note">%s</p>' % L['sol_note'] if first else ''
        first = False
        parts[j] += ('<div class="sol-tools">%s<button class="btn btn-ghost sm" data-all="open">%s</button>'
                     '<button class="btn btn-ghost sm" data-all="close">%s</button></div>' % (note, L['sol_all_open'], L['sol_all_close']))
    return ''.join(parts)


def quote_path(s):
    from urllib.parse import quote
    return quote(s)


def build_404():
    """GitHub Pages serves the root 404.html for every language; Russian text, the switcher leads to /kk/ and /en/."""
    body = '''<section class="pagehead center"><div class="wrap"><h1>{h1}</h1>
<p class="sub">{sub}</p>
<p class="cta center"><a class="btn btn-primary" href="/{p}">{home}</a><a class="btn btn-ghost" href="/{p}chapters/">{toc}</a></p></div></section>'''.format(
        h1=t('nf_h1'), sub=t('nf_sub'), home=t('nf_home'), toc=t('f_toc'), p=PREFIX[LANG])
    write('404.html', page('', t('nf_h1'), body, absolute=True))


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
    global VERSION, LANG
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
    conv, docs = convert_all(chapters, report)
    urls = []
    for LANG in LANGS_ALL:
        build_home(chapters, arts)
        build_chapter_index(chapters, arts)
        build_articles(arts, chapters)
        build_chapters(chapters, report, arts, conv, docs)
        p = PREFIX[LANG]
        urls += [p + u for u in ('', 'changes/', 'translate/', 'chapters/', 'authors/')]
        urls += [p + 'chapters/%s/' % c['id'] for c in chapters if LANG == 'ru' or LANG in c['tr']]
        urls += [p + 'articles/%s/' % a['slug'] for a in arts if LANG == 'ru' or LANG in a['tr']]
    LANG = 'ru'
    build_404()
    hold_pdfs()
    write('CNAME', DOMAIN + '\n')
    write('.nojekyll', '')
    # site ownership files for Yandex Webmaster / Google Search Console (TG 9864, 9868)
    write('yandex_f7b117af5e394161.html', '<html>\n    <head>\n        <meta http-equiv="Content-Type" content="text/html; charset=UTF-8">\n    </head>\n    <body>Verification: f7b117af5e394161</body>\n</html>\n')
    write('google7f2b57d07cd26679.html', 'google-site-verification: google7f2b57d07cd26679.html')
    write('robots.txt', 'User-agent: *\nAllow: /\nSitemap: https://%s/sitemap.xml\n' % DOMAIN)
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

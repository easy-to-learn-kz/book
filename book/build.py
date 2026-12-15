#!/usr/bin/env python3
"""Build the whole book: structured/book/EasyToLearn-ru.pdf (default) or, with --lang en,
the English book structured/book/EasyToLearn-en.pdf (chapters from <chapter>/en/, interludes
from translations/en, main file main-en.tex, working folder _build-en/).

Chapters stay standalone documents (each still builds on its own). This script copies every
chapter listed in order.yaml into _build/ch/<id>/, splits its .tex into preamble and body
(chapter sources are not changed), collects the chapter .bib files (filecontents and
sources.bib) and writes _build/book-preamble.tex, _build/book-chapters.tex (the whole book in order.yaml order,
interludes included) and
_build/book-authors.tex (rows of the "Авторы" page from the \\chap{title}{authors} fields),
which main-ru.tex reads. Asymptote figures are the chapter's committed <tex>-N.pdf files
(main-ru.tex points the asymptote package at them); --asy re-renders them first from the
committed <tex>-N.asy.

Interludes: interludes/ru/*.tex are generated from translations/ru/*.md by md2tex.py when
that folder exists (--no-md keeps the committed .tex).

usage: python3 book/build.py [--lang ru|en] [--asy] [--no-md]
TeX: tectonic (path in $TECTONIC, default: tectonic from PATH).
"""
import os
import re
import shutil
import subprocess
import sys

BOOK = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BOOK)                      # structured/
PROJ = os.path.dirname(ROOT)                      # easy_to_learn/
LANG = 'ru'
B = os.path.join(BOOK, '_build')
TECTONIC = os.environ.get('TECTONIC', shutil.which('tectonic') or 'tectonic')
COVERS = os.path.join(BOOK, 'covers')
MD = os.path.join(ROOT, 'translations', 'ru')


def set_lang(lang):
    """Point the build at one language: chapter folders <path>/<lang>/, translations/<lang>, main-<lang>.tex."""
    global LANG, B, MD
    LANG = lang
    B = os.path.join(BOOK, '_build' if lang == 'ru' else '_build-' + lang)
    MD = os.path.join(ROOT, 'translations', lang)

# preamble lines of chapters that repeat what EtoL.sty already does at \begin{document}
DROP = re.compile(r'^\s*(\\definecolor\{[VO]\}|\\pagestyle\{fancy\}|\\fancyhead|\\fancyfoot|'
                  r'\\parindent=0pt|\\documentclass|\\usepackage(\[[^]]*\])?\{(babel|EtoL)\}|'
                  r'\\usepackage\[T2A\]\{fontenc\}|\\usepackage\[utf8\]\{inputenc\})')


def read_order():
    """order.yaml -> (chapters, seq). seq is the whole book in order (TG 8902): ('ch', chapter dict)
    for a math chapter, ('int', 'NN') for interlude book/interludes/ru/NN.tex; chapters are the
    math chapters in the same order."""
    chapters, seq = [], []
    cur = None
    for line in open(os.path.join(BOOK, 'order.yaml'), encoding='utf-8'):
        line = line.split(' #')[0].rstrip() if not line.lstrip().startswith('level_source') else line.rstrip()
        m = re.match(r'^\s*- interlude:\s*"?(\d+)"?', line)
        if m:
            cur = None; seq.append(('int', m.group(1))); continue
        m = re.match(r'^\s*- id:\s*(\S+)', line)
        if m:
            cur = {'id': m.group(1)}; chapters.append(cur); seq.append(('ch', cur)); continue
        m = re.match(r'^\s+(path|tex|level|section):\s*(.+)$', line)
        if m and cur is not None:
            cur[m.group(1)] = m.group(2).strip(); continue
    return chapters, seq


def brace_group(s, i):
    """s[i] == '{': return (content, index after the closing brace)."""
    depth = 0
    for j in range(i, len(s)):
        if s[j] == '{':
            depth += 1
        elif s[j] == '}':
            depth -= 1
            if depth == 0:
                return s[i + 1:j], j + 1
    raise ValueError('unbalanced braces')


def chap_fields(body):
    """Title and authors from the first \\chap{title}{authors} of a chapter body."""
    i = body.index('\\chap{') + len('\\chap')
    title, i = brace_group(body, i)
    while body[i].isspace():
        i += 1
    authors, _ = brace_group(body, i)
    return title.strip(), authors.strip()


def split_chapter(ch, dst):
    tex_path = os.path.join(dst, ch['tex'] + '.tex')
    src = open(tex_path, encoding='utf-8').read()
    pre, rest = src.split('\\begin{document}', 1)
    body = rest.rsplit('\\end{document}', 1)[0]
    jobname = ch['tex']
    bibs, packages, keep = [], [], []
    # filecontents blocks -> files (\jobname = chapter tex name, as in a standalone build)
    def fc(m):
        name = m.group(1).replace('\\jobname', jobname)
        with open(os.path.join(dst, name), 'w', encoding='utf-8') as f:
            f.write(m.group(2).strip('\n') + '\n')
        return ''
    pre = re.sub(r'\\begin\{filecontents\*?\}(?:\[[^]]*\])?\{([^}]*)\}\n(.*?)\\end\{filecontents\*?\}',
                 fc, pre, flags=re.S)
    for line in pre.split('\n'):
        s = line.strip()
        if not s or s.startswith('%') or DROP.match(s):
            continue
        m = re.match(r'^\\addbibresource\{([^}]*)\}', s)
        if m:
            name = m.group(1).replace('\\jobname', jobname)
            if os.path.exists(os.path.join(dst, name)):
                bibs.append('ch/%s/%s' % (ch['id'], name))
            else:
                print('WARN %s: bib resource %s not found' % (ch['id'], name))
            continue
        if re.match(r'^\\usepackage', s):
            packages.append(s); continue
        keep.append(line)
    with open(os.path.join(dst, 'book-body.tex'), 'w', encoding='utf-8') as f:
        f.write(body)
    ch['title'], ch['authors'] = chap_fields(body)
    return bibs, packages, keep


# bibtex (the biblatex backend under tectonic; tectonic has no biber) is 8-bit: for a name
# that starts with a non-ASCII letter it takes the first byte as the initial and writes broken
# UTF-8 into the .bbl (hash, familyi, giveni). Wrapping that letter as {\relax X} makes bibtex
# treat it as one "special character"; the printed name does not change. Only the build copies
# of the .bib files are changed. tex/biblatex.bst (patched) handles sortinit and long URLs.
NAMEFIELDS = re.compile(r'^(\s*(?:author|editor|translator|bookauthor|editora|editorb|editorc|'
                        r'commentator|annotator|introduction|foreword|afterword|holder)\s*=\s*)',
                        re.I | re.M)


def fix_bib_names(path):
    src = open(path, encoding='utf-8').read()
    out, pos = [], 0
    for m in NAMEFIELDS.finditer(src):
        i = m.end()
        if i >= len(src) or src[i] not in '{"':
            continue
        close = '}' if src[i] == '{' else '"'
        out.append(src[pos:i + 1])
        j, depth, prev = i + 1, 0, ' '
        while j < len(src) and not (depth == 0 and src[j] == close):
            c = src[j]
            if c == '{':
                depth += 1
            elif c == '}':
                depth -= 1
            if depth == 0 and ord(c) > 127 and c.isalpha() and prev in ' \t\n~-,':
                out.append('{\\relax %s}' % c)
            else:
                out.append(c)
            prev = c if depth == 0 or c == '{' else '{'
            j += 1
        pos = j
    out.append(src[pos:])
    new = ''.join(out)
    if new != src:
        open(path, 'w', encoding='utf-8').write(new)


def main():
    args = sys.argv[1:]
    if '--lang' in args:
        set_lang(args[args.index('--lang') + 1])
    chapters, seq = read_order()
    if os.path.isdir(MD) and '--no-md' not in args:
        sys.path.insert(0, BOOK)
        import md2tex
        for f in sorted(os.listdir(MD)):
            m = re.match(r'^(\d\d)_.*\.md$', f)
            if m:
                tex = md2tex.convert(open(os.path.join(MD, f), encoding='utf-8').read(), '', LANG)   # no author line on intro/interlude pages (TG 8883)
                os.makedirs(os.path.join(BOOK, 'interludes', LANG), exist_ok=True)
                open(os.path.join(BOOK, 'interludes', LANG, m.group(1) + '.tex'), 'w', encoding='utf-8').write(tex)
    shutil.rmtree(B, ignore_errors=True)
    os.makedirs(os.path.join(B, 'ch'))
    shutil.copy(os.path.join(ROOT, 'tex', 'EtoL.sty'), B)
    shutil.copy(os.path.join(ROOT, 'tex', 'biblatex.bst'), B)   # patched, see fix_bib_names
    # tectonic's bundle has no asymptote.sty: take the system one (as the chapter build does)
    asy_sty = subprocess.run(['kpsewhich', 'asymptote.sty'], capture_output=True, text=True).stdout.strip()
    if asy_sty:
        shutil.copy(asy_sty, B)
    shutil.copytree(os.path.join(BOOK, 'interludes'), os.path.join(B, 'interludes'))
    os.makedirs(os.path.join(B, 'covers'))
    for side in ('front', 'back'):   # covers/<side>-<lang>.pdf when the language has its own cover
        own = os.path.join(COVERS, '%s-%s.pdf' % (side, LANG))
        shutil.copy(own if os.path.exists(own) else os.path.join(COVERS, side + '.pdf'),
                    os.path.join(B, 'covers', side + '.pdf'))
    main_tex = 'main-%s.tex' % LANG
    shutil.copy(os.path.join(BOOK, main_tex), B)
    allbibs, allpk, pre_lines, chap_lines = [], [], [], []
    for ch in chapters:
        dst = os.path.join(B, 'ch', ch['id'])
        shutil.copytree(os.path.join(ROOT, ch['path'], LANG), dst,
                        ignore=shutil.ignore_patterns('_replaced', '_versions', '*.orig.*'))
        if '--asy' in args:
            for a in sorted(os.listdir(dst)):
                if re.match(re.escape(ch['tex']) + r'-\d+\.asy$', a):
                    r = subprocess.run(['asy', a], cwd=dst, capture_output=True, text=True)
                    if r.returncode:
                        print('ASYFAIL', ch['id'], a, r.stderr[-300:])
        bibs, pk, keep = split_chapter(ch, dst)
        for b in bibs:
            fix_bib_names(os.path.join(B, b))
        allbibs += bibs
        allpk += [p for p in pk if p not in allpk]
        if keep:
            pre_lines.append('%% from %s/%s/%s.tex' % (ch['path'], LANG, ch['tex']))
            pre_lines.append('\\graphicspath{{ch/%s/}}' % ch['id'])
            pre_lines += keep
        ch['lines'] = ['\\EtoLbookchapter{ch/%s/}{%s}' % (ch['id'], ch['tex']),
                       '\\input{ch/%s/book-body.tex}' % ch['id'], '\\EtoLbookendchapter']
    # the whole book in order.yaml order: math chapters and interludes mixed (TG 8902)
    for kind, it in seq:
        chap_lines += it['lines'] if kind == 'ch' else ['\\input{interludes/%s/%s.tex}' % (LANG, it)]
    with open(os.path.join(B, 'book-preamble.tex'), 'w', encoding='utf-8') as f:
        f.write('% generated by build.py\n' + '\n'.join(allpk) + '\n')
        f.write('\n'.join('\\addbibresource{%s}' % b for b in allbibs) + '\n')
        f.write('\n'.join(pre_lines) + '\n\\graphicspath{}\n')
    with open(os.path.join(B, 'book-chapters.tex'), 'w', encoding='utf-8') as f:
        f.write('% generated by build.py from order.yaml\n' + '\n'.join(chap_lines) + '\n')
    # "Авторы" page (main-ru.tex): one row per chapter in book order, from the \chap{}{} fields,
    # so it always matches the chapter headings; chapters without a named author (and the intro and
    # interludes) have no row (TG 8883).
    with open(os.path.join(B, 'book-authors.tex'), 'w', encoding='utf-8') as f:
        f.write('% generated by build.py from order.yaml and the \\chap{}{} fields of the chapters\n')
        for ch in chapters:
            if ch['authors'].strip():
                f.write('%s & %s\\\\\n' % (ch['title'], ch['authors']))
    env = dict(os.environ, LANG='C')
    r = subprocess.run([TECTONIC, '--keep-intermediates', '--keep-logs', main_tex],
                       cwd=B, env=env, capture_output=True, text=True, timeout=3600)
    open(os.path.join(B, 'build.out'), 'w').write(r.stdout + r.stderr)
    print('tectonic exit', r.returncode)
    pdf = os.path.join(B, main_tex[:-4] + '.pdf')
    out = os.path.join(BOOK, 'EasyToLearn-%s.pdf' % LANG)
    if r.returncode == 0 and os.path.exists(pdf):
        shutil.copy(pdf, out)
        print('ok', out)
    else:
        print((r.stdout + r.stderr)[-3000:])
        sys.exit(1)


if __name__ == '__main__':
    main()

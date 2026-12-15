#!/usr/bin/env python3
"""Markdown of the intro/interlude pages (translations/<lang>/*.md) -> LaTeX in EtoL style.

Covers only what those pages use: # / ## / ### headings, paragraphs, **bold**, *italic*,
$math$ and $$display$$, "> " quotes (nested, also inside list items), numbered and
bulleted lists with indented continuation, --- rules, <img src=... style="width:N%">.
The "## Заметки переводчика" section and everything after it is dropped.

usage: md2tex.py <in.md> <out.tex> [author]
"""
import os
import re
import sys

IMG_DIR = 'interludes/ru/img/'   # pictures of all languages: translated pages use the Russian ones (../ru/img/)
LANG = 'ru'                      # convert(..., lang=...) sets it: 'ru' gives «», 'en' gives ``''


def esc_text(s):
    s = s.replace('\\', r'\textbackslash{}')
    for a, b in [('&', r'\&'), ('%', r'\%'), ('#', r'\#'), ('_', r'\_'),
                 ('{', r'\{'), ('}', r'\}'), ('~', r'\textasciitilde{}'),
                 ('^', r'\textasciicircum{}')]:
        s = s.replace(a, b)
    s = s.replace(r'\textbackslash\{\}', r'\textbackslash{}')
    s = s.replace(r'\textasciitilde\{\}', r'\textasciitilde{}')
    s = s.replace(r'\textasciicircum\{\}', r'\textasciicircum{}')
    return s


def quotes(s):
    # "..." -> «...» (babel-russian makes " active; Russian typography uses «»); English: ``...''
    lq, rq = ('``', "''") if LANG == 'en' else ('«', '»')
    out, open_ = [], True
    for i, ch in enumerate(s):
        if ch == '"':
            prev = s[i - 1] if i else ' '
            if open_ and (prev.isspace() or prev in '([{«-—/' or i == 0):
                out.append(lq); open_ = False
            elif not open_:
                out.append(rq); open_ = True
            else:
                out.append(lq); open_ = False
        else:
            out.append(ch)
    return ''.join(out)


def inline(s):
    s = re.sub(r'\\([*_\\`#\[\]()>-])', lambda m: '\x01%d\x01' % ord(m.group(1)), s)
    s = s.replace('✅', '\x02')
    # split off math first so nothing inside $...$ is touched
    s = quotes(s)
    parts = re.split(r'(\$\$.+?\$\$|\$[^$]+?\$)', s)
    res = []
    for p in parts:
        if p.startswith('$$') and p.endswith('$$') and len(p) > 4:
            res.append(r'\(\displaystyle ' + p[2:-2] + r'\)')
        elif p.startswith('$') and p.endswith('$') and len(p) > 1:
            res.append(r'\(' + p[1:-1] + r'\)')
        else:
            urls = []
            def keep_url(m):
                urls.append(m.group(0))
                return '\x00%d\x00' % (len(urls) - 1)
            p = re.sub(r'https?://[^\s)]+', keep_url, p)
            p = esc_text(p)
            p = re.sub(r'\*\*(.+?)\*\*', r'\\textbf{\1}', p)
            p = re.sub(r'(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])', r'\\textit{\1}', p)
            p = re.sub(r'\x00(\d+)\x00', lambda m: r'\url{' + urls[int(m.group(1))] + '}', p)
            p = re.sub(r'\x01(\d+)\x01', lambda m: esc_text(chr(int(m.group(1)))), p)
            p = p.replace('\x02', r'\etolcheck{}')
            res.append(p)
    return ''.join(res)


def img(line):
    src = re.search(r'src="([^"]+)"', line).group(1)
    w = re.search(r'width:\s*(\d+)%', line)
    w = int(w.group(1)) / 100 if w else 0.8
    name = src.split('/')[-1]
    if name.endswith('.svg'):
        name = name[:-4] + '.pdf'
    d = IMG_DIR
    own = 'interludes/%s/img/' % LANG   # a translation's own picture (English labels), else the Russian one
    if LANG != 'ru' and os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), own, name)):
        d = own
    return ('\\begin{center}\n\\includegraphics[width=%.2f\\linewidth]{%s%s}\n\\end{center}'
            % (w, d, name))


def blocks(lines):
    out = []
    i, n = 0, len(lines)
    while i < n:
        l = lines[i]
        s = l.strip()
        if not s:
            i += 1; continue
        if s.startswith('>'):
            q = []
            while i < n and lines[i].strip().startswith('>'):
                q.append(re.sub(r'^\s*>\s?', '', lines[i])); i += 1
            out.append('\\begin{etolquote}\n' + blocks(q) + '\n\\end{etolquote}')
            continue
        if re.fullmatch(r'-{3,}|\*{3,}', s):
            out.append('\\etolrule'); i += 1; continue
        m = re.match(r'^(#{1,6})\s+(.*)$', s)
        if m:
            lvl = len(m.group(1))
            out.append(('\\etolhead{%s}' if lvl >= 2 else '\\etolhead{%s}') % inline(m.group(2)))
            i += 1; continue
        if s.startswith('<img'):
            out.append(img(s)); i += 1; continue
        pm = re.fullmatch(r'\*\[(Иллюстрация.*)\]\*', s)
        if pm:
            out.append('\\etolplaceholder{%s}' % inline(pm.group(1))); i += 1; continue
        if s.startswith('$$') and s.endswith('$$') and len(s) > 4:
            out.append('\\[' + s[2:-2] + '\\]'); i += 1; continue
        lm = re.match(r'^(\d+)\.\s+(.*)$|^[-*]\s+(.*)$', l)
        if lm and not l.startswith(' '):
            kind = 'enumerate' if lm.group(1) else 'itemize'
            items = []
            while i < n:
                l = lines[i]
                lm = re.match(r'^(\d+)\.\s+(.*)$|^[-*]\s+(.*)$', l)
                if lm and not l.startswith(' ') and ((lm.group(1) is not None) == (kind == 'enumerate')):
                    cur = [lm.group(2) if lm.group(1) else lm.group(3)]
                    i += 1
                    while i < n:
                        l = lines[i]
                        if l.startswith('  '):
                            cur.append(re.sub(r'^ {2,4}', '', l)); i += 1
                        elif not l.strip():
                            # blank: continue only if next nonblank is indented
                            j = i
                            while j < n and not lines[j].strip():
                                j += 1
                            if j < n and lines[j].startswith('  '):
                                cur.append(''); i += 1
                            else:
                                break
                        else:
                            break
                    items.append(cur)
                    while i < n and not lines[i].strip():
                        j = i
                        while j < n and not lines[j].strip():
                            j += 1
                        if j < n and re.match(r'^(\d+)\.\s|^[-*]\s', lines[j]):
                            i = j
                        break
                else:
                    break
            body = '\n'.join('\\item ' + blocks(it) for it in items)
            out.append('\\begin{%s}\n%s\n\\end{%s}' % (kind, body, kind))
            continue
        para = []
        while i < n:
            l = lines[i]; s = l.strip()
            if (not s or s.startswith('>') or re.fullmatch(r'\*\[Иллюстрация.*\]\*', s) or s.startswith('#') or s.startswith('<img')
                    or re.fullmatch(r'-{3,}', s) or (s.startswith('$$') and s.endswith('$$') and len(s) > 4)
                    or (re.match(r'^(\d+)\.\s|^[-*]\s', l) and para)):
                break
            para.append(s); i += 1
        out.append(inline(' '.join(para)))
    return '\n\n'.join(out)


def convert(md, author='', lang='ru'):
    global LANG
    LANG = lang
    md = md.split('\n## Заметки переводчика')[0].split("\n## Translator's notes")[0]
    lines = md.rstrip().split('\n')
    # trailing rule before the notes section
    while lines and (not lines[-1].strip() or re.fullmatch(r'-{3,}', lines[-1].strip())):
        lines.pop()
    title = None
    for k, l in enumerate(lines):
        if l.startswith('# '):
            title = l[2:].strip(); del lines[k]; break
    head = '\\interlude{%s}{%s}\n\n' % (inline(title), author)
    return '%% generated by md2tex.py from translations/%s; edit the .md, not this file\n' % lang + head + blocks(lines) + '\n'


if __name__ == '__main__':
    src, dst = sys.argv[1], sys.argv[2]
    author = sys.argv[3] if len(sys.argv) > 3 else ''
    with open(src, encoding='utf-8') as f:
        tex = convert(f.read(), author)
    with open(dst, 'w', encoding='utf-8') as f:
        f.write(tex)

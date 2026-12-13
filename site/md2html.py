"""Markdown of the intro/interlude pages (translations/ru/*.md) -> HTML.

Same subset as book/md2tex.py: # / ## / ### headings, paragraphs, **bold**, *italic*, $math$ and
$$display$$, "> " quotes (nested, also inside list items), numbered and bulleted lists, --- rules,
<img src=... style="width:N%">, bare URLs. The "## Заметки переводчика" section and everything
after it is dropped; *[Иллюстрация...]* placeholders are dropped (no picture yet).
Math stays as TeX between \\( \\) / \\[ \\] for MathJax.
"""
import html
import re

ESC = html.escape


def inline(s):
    keep = []

    def stash(x):
        keep.append(x)
        return '\x00%d\x00' % (len(keep) - 1)
    s = re.sub(r'\\([*_\\`#\[\]()>$-])', lambda m: stash(ESC(m.group(1))), s)
    s = re.sub(r'\$\$(.+?)\$\$', lambda m: stash('\\[' + ESC(m.group(1)) + '\\]'), s)
    s = re.sub(r'\$([^$]+?)\$', lambda m: stash('\\(' + ESC(m.group(1)) + '\\)'), s)
    s = re.sub(r'`([^`]+)`', lambda m: stash('<code>' + ESC(m.group(1)) + '</code>'), s)
    s = re.sub(r'\[([^\]]+)\]\((https?://[^)\s]+)\)',
               lambda m: stash('<a href="%s" rel="noopener">%s</a>' % (ESC(m.group(2)), ESC(m.group(1)))), s)
    s = re.sub(r'\(?(https?://[^\s)]+)\)?',
               lambda m: stash('(<a href="%s" rel="noopener">%s</a>)' % (ESC(m.group(1)), ESC(re.sub(r'^https?://(www\.)?', '', m.group(1)).split('/')[0]))
                               if m.group(0).startswith('(') else '<a href="%s" rel="noopener">%s</a>' % (ESC(m.group(1)), ESC(m.group(1)))), s)
    s = ESC(s, quote=False)
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])', r'<em>\1</em>', s)
    s = re.sub(r'(?<![\w])_(?!\s)(.+?)(?<!\s)_(?![\w])', r'<em>\1</em>', s)
    s = s.replace('✅', '<span class="tick">✓</span>')
    for _ in range(3):
        s = re.sub('\x00(\\d+)\x00', lambda m: keep[int(m.group(1))], s)
    return s


def img(line, prefix):
    m = re.search(r'src="([^"]+)"', line)
    w = re.search(r'width:\s*(\d+)%', line)
    src = m.group(1).split('/')[-1]
    if not src.endswith('.svg'):
        src = re.sub(r'\.(png|jpe?g)$', '.webp', src, flags=re.I)
    style = ' style="max-width:%s%%"' % w.group(1) if w else ''
    return '<figure class="fig"><img src="%s%s" alt="" loading="lazy" decoding="async"%s></figure>' % (prefix, src, style)


def blocks(lines, prefix):
    out, i, para = [], 0, []

    def flush():
        if para:
            out.append('<p>' + inline(' '.join(x.strip() for x in para)) + '</p>')
            para.clear()
    while i < len(lines):
        ln = lines[i]
        s = ln.strip()
        if not s:
            flush(); i += 1; continue
        if re.fullmatch(r'\*\[(Иллюстрация.*)\]\*', s) or re.fullmatch(r'\[(Иллюстрация.*)\]', s):
            flush(); i += 1; continue
        if s.startswith('<img'):
            flush(); out.append(img(s, prefix)); i += 1; continue
        if re.fullmatch(r'-{3,}|\*{3,}', s):
            flush(); out.append('<hr>'); i += 1; continue
        m = re.match(r'^(#{1,4})\s+(.*)$', s)
        if m:
            flush()
            lv = min(len(m.group(1)) + 0, 4)
            out.append('<h%d>%s</h%d>' % (lv, inline(m.group(2)), lv)); i += 1; continue
        if s.startswith('$$') and s.endswith('$$') and len(s) > 4:
            flush(); out.append('<div class="mathblock">\\[' + ESC(s[2:-2]) + '\\]</div>'); i += 1; continue
        if s.startswith('>'):
            flush()
            q = []
            while i < len(lines) and lines[i].strip().startswith('>'):
                q.append(re.sub(r'^\s*>\s?', '', lines[i])); i += 1
            out.append('<blockquote>' + blocks(q, prefix) + '</blockquote>'); continue
        m = re.match(r'^(\s*)([-*+]|\d+[.)])\s+(.*)$', ln)
        if m:
            flush()
            ordered = m.group(2)[0].isdigit()
            base = len(m.group(1))
            items = []
            while i < len(lines):
                mm = re.match(r'^(\s*)([-*+]|\d+[.)])\s+(.*)$', lines[i])
                if mm and len(mm.group(1)) == base and (mm.group(2)[0].isdigit()) == ordered:
                    items.append([mm.group(3)]); i += 1; continue
                if lines[i].strip() and (len(lines[i]) - len(lines[i].lstrip())) > base and items:
                    items[-1].append(lines[i][base + 2:] if len(lines[i]) > base + 2 else lines[i].strip()); i += 1; continue
                if not lines[i].strip() and i + 1 < len(lines) and items and \
                        ((len(lines[i + 1]) - len(lines[i + 1].lstrip())) > base or
                         re.match(r'^\s{%d}([-*+]|\d+[.)])\s' % base, lines[i + 1])):
                    items[-1].append(''); i += 1; continue
                break
            start = ''
            if ordered:
                n0 = int(re.match(r'\s*(\d+)', ln).group(1))
                if n0 != 1:
                    start = ' start="%d"' % n0
            tag = 'ol' if ordered else 'ul'
            lis = []
            for it in items:
                inner = blocks(it, prefix)
                if inner.count('<p>') == 1 and inner.startswith('<p>') and inner.endswith('</p>'):
                    inner = inner[3:-4]
                lis.append('<li>' + inner + '</li>')
            out.append('<%s%s>%s</%s>' % (tag, start, ''.join(lis), tag)); continue
        if s.startswith('|'):
            flush()
            rows = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                rows.append([c.strip() for c in lines[i].strip().strip('|').split('|')]); i += 1
            rows = [r for r in rows if not all(re.fullmatch(r':?-+:?', c) for c in r)]
            t = '<div class="tblwrap"><table>'
            for k, r in enumerate(rows):
                tg = 'th' if k == 0 else 'td'
                t += '<tr>' + ''.join('<%s>%s</%s>' % (tg, inline(c), tg) for c in r) + '</tr>'
            out.append(t + '</table></div>'); continue
        para.append(ln); i += 1
    flush()
    return '\n'.join(out)


def convert(md, img_prefix=''):
    md = md.split('\n## Заметки переводчика')[0]
    lines = md.split('\n')
    title = ''
    for k, ln in enumerate(lines):
        if ln.startswith('# '):
            title = ln[2:].strip(); lines = lines[k + 1:]; break
    text = '\n'.join(lines)
    h = blocks(lines, img_prefix)
    h = re.sub(r'(<hr>\s*)+$', '', h.strip())
    return title, h, text


def lead(text):
    for para in re.split(r'\n\s*\n', text):
        p = para.strip()
        if p and not p.startswith(('#', '<img', '*[', '>', '-', '|')) and len(p) > 40:
            p = re.sub(r'\$+[^$]*\$+', '', p)
            p = re.sub(r'[*_`]', '', p)
            p = re.sub(r'\s+', ' ', p)
            if len(p) > 150:
                p = p[:150].rsplit(' ', 1)[0] + '…'
            return p
    return ''

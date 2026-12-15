"""EtoL chapter LaTeX -> HTML for the site (no pandoc, no TeX run).

Covers the macro subset the chapters use (EtoL.sty + standard LaTeX): \\chap, \\sect, \\example,
\\problems / \\hints / \\solutions with problem / hint / solution environments, fact / note / idea /
reminder / theorem boxes, quote epigraphs, itemize / enumerate, tabular(x), minipage, wrapfigure,
figure / table, center, \\includegraphics, \\EtoLcover, asy (the committed <tex>-N.pdf figures are
turned into SVG), \\hypertarget / \\hyperlink (also across chapters), \\footnote, \\href / \\file,
\\printbibliography (from the chapter's .bib files by keyword), simple \\newcommand.
Math is passed to MathJax untouched except for a few text-only commands.

Each solution / hint is placed under its problem (matched by problems-block and number, as EtoL
numbers them) inside a collapsed <details>.
"""
import hashlib
import html
import os
import re
import shutil
import subprocess

ESC = html.escape
PARA, BO, BC = '\x01', '\x02', '\x03'          # paragraph break, block open/close markers
COLORS = {'V': '54,60,124', 'O': '238,123,96', 'srcgray': '128,128,128', 'red': '204,0,0',
          'blue': '0,0,204', 'gray': '128,128,128', 'green': '0,140,0', 'cyan': '163,168,204', 'Yd': '179,134,0'}
SECTION_WORDS = {'problems': 'Задачи', 'hints': 'Подсказки', 'solutions': 'Решения'}
# Words the converter writes into a chapter page, per language of the chapter (site/build.py sets Converter.lang).
LABELS = {
    'ru': {'problems': 'Задачи', 'solutions': 'Решения', 'hint': 'Подсказка', 'hint_close': 'Скрыть подсказку',
           'sol_open': 'Показать решение', 'sol_close': 'Скрыть решение', 'solution_n': 'Решение %d.', 'example_n': 'Пример %d',
           'fact': 'Интересный факт', 'note': 'Примечание', 'idea': 'Идея', 'reminder': 'Напоминание',
           'ph': 'иллюстрация обновляется', 'sources': 'Источники'},
    'kk': {'problems': 'Есептер', 'solutions': 'Шешімдер', 'hint': 'Кеңес', 'hint_close': 'Кеңесті жасыру',
           'sol_open': 'Шешімді көрсету', 'sol_close': 'Шешімді жасыру', 'solution_n': '%d-шешім.', 'example_n': '%d-мысал',
           'fact': 'Қызықты дерек', 'note': 'Ескерту', 'idea': 'Идея', 'reminder': 'Еске салу',
           'ph': 'сурет жаңартылуда', 'sources': 'Дереккөздер'},
    'en': {'problems': 'Problems', 'solutions': 'Solutions', 'hint': 'Hint', 'hint_close': 'Hide hint',
           'sol_open': 'Show solution', 'sol_close': 'Hide solution', 'solution_n': 'Solution %d.', 'example_n': 'Example %d',
           'fact': 'Fun fact', 'note': 'Note', 'idea': 'Idea', 'reminder': 'Reminder',
           'ph': 'illustration is being updated', 'sources': 'Sources'},
}

IGNORE0 = set('''newpage clearpage medskip bigskip smallskip noindent centering hfill vfill hfil allowbreak leavevmode
Square relax protect sloppy raggedright raggedleft selectfont normalsize begingroup endgroup WFclear onecolumn
twocolumn indent linebreak newline nolinebreak pagebreak nopagebreak strut displaystyle textstyle null quad qquad
enspace thinspace hline nointerlineskip ignorespaces unskip break filbreak FloatBarrier'''.split())
IGNORE1 = set('''vspace vspace* hspace* needspace enlargethispage label nocite AddToShipoutPictureBG AddToShipoutPictureBG*
newsavebox phantom vphantom hphantom fancyhead fancyfoot thispagestyle pagestyle pagenumbering graphicspath
linespread bibliographystyle captionsetup'''.split())
IGNORE2 = set('setlength addcontentsline_ setcounter_ renewcommand_ sbox_'.split())
DECL = {'bfseries': ('<strong>', '</strong>'), 'itshape': ('<em>', '</em>'), 'em': ('<em>', '</em>'),
        'sffamily': ('', ''), 'ttfamily': ('<code>', '</code>'), 'scshape': ('<span class="sc">', '</span>'),
        'large': ('<span style="font-size:1.15em">', '</span>'), 'Large': ('<span style="font-size:1.3em">', '</span>'),
        'LARGE': ('<span style="font-size:1.5em">', '</span>'), 'huge': ('<span style="font-size:1.7em">', '</span>'),
        'Huge': ('<span style="font-size:1.9em">', '</span>'), 'small': ('<span style="font-size:.92em">', '</span>'),
        'footnotesize': ('<span style="font-size:.85em">', '</span>'), 'scriptsize': ('<span style="font-size:.75em">', '</span>'),
        'tiny': ('<span style="font-size:.65em">', '</span>'), 'upshape': ('', ''), 'mdseries': ('', ''),
        'normalfont': ('', ''), 'rmfamily': ('', '')}
WRAP = {'textbf': ('<strong>', '</strong>'), 'textit': ('<em>', '</em>'), 'emph': ('<em>', '</em>'),
        'textsl': ('<em>', '</em>'), 'underline': ('<span class="ul">', '</span>'), 'uline': ('<span class="ul">', '</span>'),
        'texttt': ('<code>', '</code>'), 'textsc': ('<span class="sc">', '</span>'), 'textsf': ('', ''),
        'textup': ('', ''), 'textrm': ('', ''), 'textnormal': ('', ''), 'mbox': ('<span class="nobr">', '</span>'),
        'makebox': ('', ''), 'fbox': ('<span class="boxed-text">', '</span>'), 'framebox': ('<span class="boxed-text">', '</span>'),
        'text': ('', ''), 'textmd': ('', '')}
SYMBOLS = {'ldots': '…', 'dots': '…', 'cdots': '⋯', 'textendash': '–', 'textemdash': '—', 'guillemotleft': '«',
           'guillemotright': '»', 'S': '§', 'textdegree': '°', 'copyright': '©', 'textbackslash': '\\', 'LaTeX': 'LaTeX',
           'TeX': 'TeX', 'textquotedblleft': '“', 'textquotedblright': '”', 'checkmark': '✓', 'tenge': '₸', 'Tenge': '₸',
           'i': 'i', 'textasciitilde': '~', 'textunderscore': '_', 'textbar': '|', 'No': '№', 'textnumero': '№',
           'slash': '/', 'textless': '&lt;', 'textgreater': '&gt;', 'square': '□'}


def plain(s):
    """TeX fragment -> plain text (titles, authors)."""
    s = re.sub(r'\\(textbf|textit|emph|text)\{([^{}]*)\}', r'\2', s)
    s = re.sub(r'\\[a-zA-Z]+\*?', '', s)
    s = s.replace('{', '').replace('}', '').replace('~', ' ').replace('---', '—').replace('--', '–')
    return re.sub(r'\s+', ' ', s).strip()


def slug(s):
    s = re.sub(r'[^0-9A-Za-zА-Яа-яЁё]+', '-', s).strip('-').lower()
    return s or 'x'


def strip_comments(s):
    out = []
    for line in s.split('\n'):
        m = re.search(r'(?<!\\)%', line)
        if m:
            line = line[:m.start()]
            out.append(line + '\x00')        # "%" also eats the newline
        else:
            out.append(line + '\n')
    s = ''.join(out)
    s = re.sub(r'\x00\s*', lambda m: '' if '\n\n' not in m.group(0) else '\n\n', s)
    return s


class TexError(Exception):
    pass


class Converter:
    def __init__(self, cache):
        self.cache = cache
        self.targets = {}            # hypertarget name -> (chapter id, anchor id)
        self.aliases = {}            # chapter-level link names (tex file names) -> chapter id
        self.missing = {}            # chapter id -> hyperlink names without a target
        self.redact = {}             # chapter id -> source file names never to publish (placeholder instead)
        self.lang = 'ru'             # language of the chapter being converted (LABELS)
        self.fallback_dir = None     # translated chapter: files missing next to it are taken from the Russian folder

    # ------------------------------------------------------------ chapter driver
    def convert_chapter(self, ch, outdir):
        self.ch = ch
        self.dir = ch['srcdir']
        self.L = LABELS.get(self.lang, LABELS['ru'])
        self.outdir = outdir
        self.job = ch['tex']
        src = open(ch['src'], encoding='utf-8').read()
        pre, body = src.split('\\begin{document}', 1)
        body = body.rsplit('\\end{document}', 1)[0]
        self.bib = self.load_bib(pre)
        self.warnings = []
        self.macros = {}
        self.boxes = {}
        self.asy = 0
        self.example = 0
        self.blk = 0                 # current \problems block
        self.mode = 'text'
        self.pcount = 0              # problem/hint/solution counter (EtoL "problem")
        self.problems = []           # (blk, n)
        self.sols, self.hints = {}, {}
        self.sol_order = []
        self.pending = ''
        self.toc = []
        self.ids = set()
        self.footnotes = []
        self.imgs = 0
        self.cover_done = False
        body = strip_comments(body)
        raw = self.render(body, top=True)
        self.end_section()
        h = self.finalize(raw)
        # solutions under problems
        nsol = 0

        def put(m):
            nonlocal nsol
            key = (int(m.group(1)), int(m.group(2)))
            out = ''
            if key in self.hints:
                out += ('<details class="hint"><summary><span class="t-open">%s</span><span class="t-close">'
                        '%s</span></summary><div class="sol-c">%s</div></details>' % (self.L['hint'], self.L['hint_close'], self.hints.pop(key)))
            if key in self.sols:
                nsol += 1
                out += ('<details class="sol" id="s%d-%d"><summary><span class="t-open">%s</span><span class="t-close">'
                        '%s</span></summary><div class="sol-c">%s</div></details>' % (key[0], key[1], self.L['sol_open'], self.L['sol_close'], self.sols.pop(key)))
            return out
        h = re.sub('\x04SOL:(\\d+)-(\\d+)\x04', put, h)
        for key in list(self.sols):
            self.warnings.append('solution %d (block %d) has no matching problem; shown at the end' % (key[1], key[0]))
        if self.sols:
            h += '<h2 class="block-h">%s</h2>' % self.L['solutions'] + ''.join(
                '<div class="problem"><span class="pno">%s</span><div class="pbody">%s</div></div>' % (self.L['solution_n'] % k[1], v)
                for k, v in sorted(self.sols.items()))
        if self.footnotes:
            h += '<ol class="fn-list fn">' + ''.join('<li id="fn%d">%s</li>' % (i + 1, f) for i, f in enumerate(self.footnotes)) + '</ol>'
        nasy_pdf = len([f for f in os.listdir(self.dir) if re.fullmatch(re.escape(self.job) + r'-[1-9]\d*\.pdf', f)])
        if nasy_pdf != self.asy:
            self.warnings.append('asy figures: %d environments, %d committed PDFs' % (self.asy, nasy_pdf))
        h = self.group_minipages(h)
        return {'html': h, 'toc': self.toc, 'warnings': self.warnings, 'nsol': nsol}

    def warn(self, msg):
        if msg not in self.warnings:
            self.warnings.append(msg)

    def anchor(self, name):
        a = 't-' + slug(name)
        k = 2
        base = a
        while a in self.ids:
            a = '%s-%d' % (base, k); k += 1
        self.ids.add(a)
        if name not in self.targets:
            self.targets[name] = (self.ch['id'], a)
        return a

    def new_id(self, base):
        a, k = base, 2
        while a in self.ids:
            a = '%s-%d' % (base, k); k += 1
        self.ids.add(a)
        return a

    # ------------------------------------------------------------ low-level reading
    @staticmethod
    def skip_ws(s, i, newlines=True):
        while i < len(s) and s[i] in ' \t\n\r' and (newlines or s[i] != '\n'):
            i += 1
        return i

    def group(self, s, i):
        """Mandatory argument at s[i:] (after spaces): (content, end)."""
        i = self.skip_ws(s, i)
        if i >= len(s):
            return '', i
        if s[i] == '{':
            depth = 0
            j = i
            while j < len(s):
                c = s[j]
                if c == '\\':
                    j += 2; continue
                if c == '{':
                    depth += 1
                elif c == '}':
                    depth -= 1
                    if depth == 0:
                        return s[i + 1:j], j + 1
                j += 1
            raise TexError('unbalanced { at %d: %r' % (i, s[i:i + 60]))
        if s[i] == '\\':
            m = re.match(r'\\([A-Za-z]+\*?|.)', s[i:])
            return m.group(0), i + len(m.group(0))
        return s[i], i + 1

    def opt(self, s, i):
        j = self.skip_ws(s, i, newlines=False)
        if j < len(s) and s[j] == '[':
            depth = 0
            k = j
            while k < len(s):
                if s[k] == '{':
                    depth += 1
                elif s[k] == '}':
                    depth -= 1
                elif s[k] == ']' and depth == 0:
                    return s[j + 1:k], k + 1
                k += 1
        return None, i

    def env_end(self, s, i, name):
        """i is after \\begin{name}...; return (content end, position after \\end{name})."""
        b, e = '\\begin{%s}' % name, '\\end{%s}' % name
        depth = 1
        k = i
        while True:
            nb = s.find(b, k)
            ne = s.find(e, k)
            if ne < 0:
                raise TexError('no \\end{%s}' % name)
            if 0 <= nb < ne:
                depth += 1; k = nb + len(b)
            else:
                depth -= 1
                if depth == 0:
                    return ne, ne + len(e)
                k = ne + len(e)

    def math_end(self, s, i, close):
        j = i
        while True:
            k = s.find(close, j)
            if k < 0:
                raise TexError('unclosed math %s' % close)
            if close == '$' and k > 0 and s[k - 1] == '\\':
                j = k + 1; continue
            return k

    # ------------------------------------------------------------ math
    def fix_math(self, m):
        # \[\begin{tabularx}{w}{CCC} ... \end{tabularx}\] (cells in math mode) -> array
        m = re.sub(r'\\begin\{tabularx\}\{[^{}]*\}\{([^{}]*)\}', lambda x: '\\begin{array}{%s}' % x.group(1).lower(), m)
        m = re.sub(r'\\begin\{tabular\}\{([^{}]*)\}', lambda x: '\\begin{array}{%s}' % x.group(1).lower(), m)
        m = re.sub(r'\\end\{tabularx?\}', r'\\end{array}', m)
        m = m.replace('\\theproblem', str(self.pcount))
        m = re.sub(r'\\(textcolor|color)\{(V|O|srcgray|red|blue|gray|green|cyan|Yd)\}',
                   lambda x: '\\%s[RGB]{%s}' % (x.group(1), COLORS[x.group(2)]), m)
        m = re.sub(r'\\hyperlink\{[^{}]*\}', '', m)
        m = re.sub(r'\\hypertarget\{[^{}]*\}', '', m)
        m = re.sub(r'\\(vspace|enlargethispage)\*?\{[^{}]*\}', '', m)
        m = re.sub(r'\\(allowbreak|linebreak|newline|medskip|smallskip|bigskip|noindent|centering|par)(?![A-Za-z])', '', m)
        m = re.sub(r'\\scalebox\{[^{}]*\}', '', m)
        m = re.sub(r'\\raisebox\{[^{}]*\}(\[[^]]*\])?', '', m)
        m = re.sub(r'\\resizebox\{[^{}]*\}\{[^{}]*\}', '', m)
        m = re.sub(r'\\cline\{[^{}]*\}', '', m)
        m = re.sub(r'\\(thickmuskip|medmuskip|thinmuskip|arraycolsep|multlinegap)\s*=?\s*[-0-9.]+\s*[a-z]{2}(\s*plus\s*[-0-9.]+\s*[a-z]{2})?', '', m)
        m = re.sub(r'\\setlength\{?\\[a-z]+\}?\{[^{}]*\}', '', m)
        m = m.replace('\\guillemotleft', '«').replace('\\guillemotright', '»')
        m = re.sub(r'\\No(?![A-Za-z])', '№', m)
        for name, (args, body) in self.macros.items():
            if args == 0:
                m = re.sub(r'\\%s(?![A-Za-z])' % re.escape(name), lambda _: body, m)
        return ESC(m, quote=False)

    def math_block(self, tex):
        return BO + '<div class="mathblock">%s</div>' % tex + BC

    # ------------------------------------------------------------ main renderer
    def render(self, s, top=False):
        out = []
        closers = []
        i = 0
        n = len(s)
        while i < n:
            c = s[i]
            mark = len(self.sol_order)
            start_len = len(out)
            if c == '\\':
                if s.startswith('\\(', i):
                    k = self.math_end(s, i + 2, '\\)')
                    out.append('\\(' + self.fix_math(s[i + 2:k]) + '\\)'); i = k + 2
                elif s.startswith('\\[', i):
                    k = self.math_end(s, i + 2, '\\]')
                    out.append(self.math_block('\\[' + self.fix_math(s[i + 2:k]) + '\\]')); i = k + 2
                elif s.startswith('\\\\', i):
                    j = i + 2
                    if j < n and s[j] == '*':
                        j += 1
                    o, j2 = self.opt(s, j)
                    out.append('<br>'); i = j2 if o is not None else j
                else:
                    m = re.match(r'\\([A-Za-z]+\*?|.)', s[i:])
                    name = m.group(1)
                    i += len(m.group(0))
                    if name.endswith('*') and name not in ('vspace*', 'hspace*', 'AddToShipoutPictureBG*', 'section*',
                                                          'subsection*', 'chapter*'):
                        name = name[:-1]; i -= 1
                    res, i = self.command(name, s, i, closers)
                    out.append(res)
            elif c == '$':
                if s.startswith('$$', i):
                    k = self.math_end(s, i + 2, '$$')
                    out.append(self.math_block('\\[' + self.fix_math(s[i + 2:k]) + '\\]')); i = k + 2
                else:
                    k = self.math_end(s, i + 1, '$')
                    out.append('\\(' + self.fix_math(s[i + 1:k]) + '\\)'); i = k + 1
            elif c == '{':
                try:
                    g, i = self.group(s, i)
                    out.append(self.render(g))
                except TexError:
                    self.warn('unclosed "{" in the source: %r' % s[i:i + 50].replace('\n', ' '))
                    i += 1
            elif c == '}':
                i += 1
            elif c == '~':
                out.append('&nbsp;'); i += 1
            elif c == '\n':
                j = i
                while j < n and s[j] in ' \t\r\n':
                    j += 1
                out.append(PARA if s[i:j].count('\n') >= 2 else ' '); i = j
            elif c == '-':
                if s.startswith('---', i):
                    out.append('—'); i += 3
                elif s.startswith('--', i):
                    out.append('–'); i += 2
                else:
                    out.append('-'); i += 1
            elif c == '`' and s.startswith('``', i):
                out.append('“'); i += 2
            elif c == "'" and s.startswith("''", i):
                out.append('”'); i += 2
            elif c == '<' and s.startswith('<<', i):
                out.append('«'); i += 2
            elif c == '>' and s.startswith('>>', i):
                out.append('»'); i += 2
            elif c == '&':
                out.append(' '); i += 1
            else:
                j = i
                while j < n and s[j] not in '\\${}~\n-`\'<>&':
                    j += 1
                if j == i:
                    j = i + 1
                out.append(ESC(s[i:j], quote=False)); i = j
            if top and self.mode in ('solutions', 'hints'):
                piece = ''.join(out[start_len:])
                del out[start_len:]
                self.stray(piece, mark)
        out.extend(reversed(closers))
        return ''.join(out)

    def stray(self, piece, mark):
        """Output at the top level of a solutions section that is not inside a solution env."""
        txt = re.sub(r'<br>|&nbsp;|[\s%s]' % PARA, '', piece)
        if not txt:
            return
        new = self.sol_order[mark:]
        store = self.sols if self.mode == 'solutions' else self.hints
        if new and new[0] in store:
            store[new[0]] = self.finalize(piece) + store[new[0]]
        else:
            self.pending += piece

    def end_section(self):
        if self.mode in ('solutions', 'hints') and self.pending:
            store = self.sols if self.mode == 'solutions' else self.hints
            order = [k for k in self.sol_order if k in store]
            plain_txt = re.sub(r'<[^>]+>', '', self.pending)
            if order:
                store[order[-1]] += self.finalize(self.pending)
                if len(plain_txt.strip()) > 300:
                    self.warn('text after the last solution of block %d attached to that solution (%d chars)' % (self.blk, len(plain_txt)))
            else:
                self.warn('text in a solutions section without solutions dropped')
        self.pending = ''
        self.mode = 'text'

    def finalize(self, raw):
        """Paragraphs from PARA markers; BO..BC blocks stay as they are."""
        parts = re.split('(%s[^%s]*%s)' % (BO, BC, BC), raw)
        out = []
        for p in parts:
            if p.startswith(BO):
                out.append(p[1:-1])
                continue
            for para in p.split(PARA):
                t = para.strip()
                if t and re.sub(r'<br>|&nbsp;|\s', '', t):
                    t = re.sub(r'^(<br>\s*)+|(\s*<br>)+$', '', t)
                    if re.fullmatch(r'(<a id="[^"]*" class="anchor"></a>\s*)+', t):
                        out.append(t)
                    else:
                        out.append('<p>%s</p>' % t)
        return '\n'.join(out)

    def conv(self, s):
        return self.finalize(self.render(s))

    def inline(self, s):
        """Inline rendering; if it contains blocks, the caller gets them unwrapped."""
        return self.render(s)

    # ------------------------------------------------------------ commands
    def command(self, name, s, i, closers):
        if name in self.macros:
            nargs, body = self.macros[name]
            args = []
            for _ in range(nargs):
                a, i = self.group(s, i); args.append(a)
            for k, a in enumerate(args):
                body = body.replace('#%d' % (k + 1), a)
            return self.render(body), i
        if name in (' ', ',', ';', ':', '!', '/', '@', '-'):
            return {' ': ' ', ',': '&#8239;', ';': ' ', ':': ' ', '!': '', '/': '', '@': '', '-': ''}[name], i
        if name in ('%', '&', '#', '_', '$', '{', '}'):
            return ESC(name), i
        if name in ("'", '"', '^', '`', '~', '='):
            g, i = self.group(s, i)
            return g, i
        if name in SYMBOLS:
            if i < len(s) and s[i] == '{' and s[i:i + 2] == '{}':
                i += 2
            return SYMBOLS[name], i
        if name in IGNORE0:
            return ('' if name not in ('quad', 'qquad', 'enspace') else ' '), i
        if name in IGNORE1:
            if name in ('vspace*', 'hspace*') or name.startswith('AddToShipout'):
                pass
            _, i = self.opt(s, i)
            _, i = self.group(s, i)
            return '', i
        if name == 'par':
            return PARA, i
        if name in ('hspace',):
            _, i = self.group(s, i)
            return ' ', i
        if name == 'setbox':
            m = re.match(r'\s*\d+\s*=\s*\\[vh]box\s*', s[i:])
            if m:
                i += len(m.group(0))
                g, i = self.group(s, i)
                self.render(g)          # keeps asy numbering; the box itself is not shown
            return '', i
        if name == 'addcontentsline':
            for _ in range(3):
                _, i = self.group(s, i)
            return '', i
        if name in ('setlength', 'addtolength', 'sbox', 'savebox'):
            a, i = self.group(s, i)
            b, i = self.group(s, i)
            if name == 'sbox':
                self.boxes[a] = b
            return '', i
        if name in ('renewcommand', 'providecommand') :
            a, i = self.group(s, i)
            _, i = self.opt(s, i)
            b, i = self.group(s, i)
            return '', i
        if name in ('newcommand', 'def'):
            if name == 'def':
                m = re.match(r'\\([A-Za-z]+)((?:#\d)*)', s[i:])
                i += len(m.group(0))
                body, i = self.group(s, i)
                self.macros[m.group(1)] = (len(m.group(2)) // 2, body)
                return '', i
            a, i = self.group(s, i)
            na, i = self.opt(s, i)
            body, i = self.group(s, i)
            self.macros[a.lstrip('\\')] = (int(na) if na else 0, body)
            return '', i
        if name in ('usebox',):
            a, i = self.group(s, i)
            return self.render(self.boxes.get(a, '')), i
        if name in ('emergencystretch', 'tabcolsep', 'fboxsep', 'arraycolsep', 'parindent', 'parskip', 'baselineskip',
                    'thickmuskip', 'medmuskip', 'arraystretch', 'linewidth', 'textwidth', 'columnsep', 'fboxrule'):
            m = re.match(r'\s*=?\s*-?[0-9.]*\s*(\\?[a-z]+)?(\s*plus\s*[0-9.]+\s*[a-z]+)?', s[i:])
            if m and ('=' in m.group(0) or re.match(r'\s*-?[0-9]', s[i:])):
                i += len(m.group(0))
            return '', i
        if name in ('addtocounter', 'setcounter', 'stepcounter'):
            a, i = self.group(s, i)
            v = '1'
            if name != 'stepcounter':
                v, i = self.group(s, i)
            if a == 'problem':
                try:
                    self.pcount = self.pcount + int(v) if name != 'setcounter' else int(v)
                except ValueError:
                    pass
            return '', i
        if name == 'theproblem':
            return str(self.pcount), i
        if name in DECL:
            o, cl = DECL[name]
            if o:
                closers.append(cl)
            return o, i
        if name == 'color':
            c, i = self.group(s, i)
            closers.append('</span>')
            return '<span class="c-%s">' % slug(c), i
        if name in WRAP:
            _, i = self.opt(s, i)
            if name in ('makebox', 'framebox'):
                _, i = self.opt(s, i)
            g, i = self.group(s, i)
            inner = self.inline(g)
            o, cl = WRAP[name]
            if BO in inner:
                return inner, i
            return o + inner + cl, i
        if name == 'textcolor':
            c, i = self.group(s, i)
            g, i = self.group(s, i)
            inner = self.inline(g)
            return (inner if BO in inner else '<span class="c-%s">%s</span>' % (slug(c), inner)), i
        if name in ('raisebox',):
            _, i = self.group(s, i)
            _, i = self.opt(s, i)
            _, i = self.opt(s, i)
            g, i = self.group(s, i)
            return self.inline(g), i
        if name in ('resizebox', 'scalebox', 'rotatebox'):
            _, i = self.group(s, i)
            if name == 'resizebox':
                _, i = self.group(s, i)
            g, i = self.group(s, i)
            return self.inline(g), i
        if name in ('href', 'file'):
            u, i = self.group(s, i)
            t, i = self.group(s, i)
            return '<a href="%s" rel="noopener">%s</a>' % (ESC(u.replace('\\%', '%').replace('\\#', '#')), self.inline(t)), i
        if name == 'url':
            u, i = self.group(s, i)
            return '<a href="%s" rel="noopener">%s</a>' % (ESC(u), ESC(u)), i
        if name == 'hyperlink':
            t, i = self.group(s, i)
            g, i = self.group(s, i)
            inner = self.inline(g)
            if BO in inner:
                return inner, i
            return '<a href="\x05%s\x05">%s</a>' % (ESC(t), inner), i
        if name == 'hypertarget':
            t, i = self.group(s, i)
            g, i = self.group(s, i)
            a = self.anchor(t)
            return '<a id="%s" class="anchor"></a>' % a + self.render(g), i
        if name == 'footnote':
            _, i = self.opt(s, i)
            g, i = self.group(s, i)
            self.footnotes.append(self.inline(g))
            k = len(self.footnotes)
            return '<sup class="fnref"><a href="#fn%d" id="fnr%d">%d</a></sup>' % (k, k, k), i
        if name == 'chap':
            _, i = self.group(s, i)
            _, i = self.group(s, i)
            return '', i
        if name in ('sect', 'section', 'subsection', 'subsubsection', 'section*', 'subsection*'):
            g, i = self.group(s, i)
            self.end_section()
            t = self.inline(g)
            a = self.new_id('s-' + slug(plain(g))[:40])
            if name in ('sect', 'section', 'section*'):
                self.toc.append((a, plain(g)))
                return BO + '<h2 class="sect" id="%s">%s</h2>' % (a, t) + BC, i
            return BO + '<h3 id="%s">%s</h3>' % (a, t) + BC, i
        if name == 'example':
            self.example += 1
            return BO + '<div class="example-h">%s</div>' % (self.L['example_n'] % self.example) + BC, i
        if name in ('problems', 'hints', 'solutions'):
            self.end_section()
            self.pcount = 0
            if name == 'problems':
                self.blk += 1
                a = self.new_id('problems-%d' % self.blk)
                self.toc.append((a, self.L['problems']))
                self.mode = 'problems'
                return BO + '<h2 class="block-h" id="%s">%s</h2>' % (a, self.L['problems']) + BC, i
            self.mode = name
            return '', i
        if name == 'printbibliography':
            o, i = self.opt(s, i)
            self.end_section()
            kw = re.search(r'keyword=\{?([^},\]]+)', o or '')
            return self.bibliography(kw.group(1) if kw else None), i
        if name in ('includegraphics',):
            o, i = self.opt(s, i)
            f, i = self.group(s, i)
            return self.image(f, o), i
        if name == 'EtoLcover':
            f, i = self.group(s, i)
            return BO + '<figure class="chcover">%s</figure>' % self.image(f, None, cls='cover-img') + BC, i
        if name in ('caption', 'captionof'):
            if name == 'captionof':
                _, i = self.group(s, i)
            _, i = self.opt(s, i)
            g, i = self.group(s, i)
            return BO + '<figcaption>%s</figcaption>' % self.inline(g) + BC, i
        if name == 'multicolumn':
            _, i = self.group(s, i); _, i = self.group(s, i)
            g, i = self.group(s, i)
            return self.inline(g), i
        if name == 'begin':
            env, i = self.group(s, i)
            return self.environment(env, s, i)
        if name == 'end':
            env, i = self.group(s, i)
            self.warn('stray \\end{%s}' % env)
            return '', i
        if name == 'item':
            o, i = self.opt(s, i)
            return ('<b>%s</b> ' % self.inline(o)) if o else '', i
        if name in ('ensuremath',):
            g, i = self.group(s, i)
            return '\\(' + self.fix_math(g) + '\\)', i
        if name in ('ht', 'wd', 'dp'):
            _, i = self.group(s, i)
            return '', i
        if name in ('widthof', 'heightof'):
            _, i = self.group(s, i)
            return '', i
        if name in ('foreach', 'node', 'draw', 'fill', 'path', 'coordinate'):
            self.warn('TikZ command \\%s outside a picture skipped' % name)
            j = s.find(';', i)
            return '', (j + 1 if j > 0 else i)
        if name in ('cell', 'mr', 'mc', 'red'):
            g, i = self.group(s, i)
            return self.inline(g), i
        self.warn('unknown command \\%s' % name)
        return '', i

    # ------------------------------------------------------------ environments
    def environment(self, env, s, i):
        name = env
        ce, after = self.env_end(s, i, name)
        body = s[i:ce]
        base = name.rstrip('*')
        if base in ('align', 'gather', 'multline', 'equation', 'eqnarray', 'flalign', 'alignat'):
            return self.math_block('\\begin{%s}%s\\end{%s}' % (name, self.fix_math(body), name)), after
        if base in ('aligned', 'gathered', 'cases', 'split'):
            return self.math_block('\\[\\begin{%s}%s\\end{%s}\\]' % (name, self.fix_math(body), name)), after
        if name == 'asy':
            self.asy += 1
            return self.figure_file('%s-%d.pdf' % (self.job, self.asy), None, cls='asy'), after
        if name == 'tikzpicture':
            return self.tikz(s[s.rfind('\\begin{tikzpicture}', 0, i):after]), after
        if name in ('scope', 'pspicture'):
            self.warn('%s outside a picture skipped' % name)
            return '', after
        if name in ('filecontents', 'filecontents*', 'comment'):
            return '', after
        if name == 'center':
            return BO + '<div class="center">%s</div>' % self.conv(body) + BC, after
        if name in ('flushright', 'flushleft'):
            al = 'right' if name == 'flushright' else 'left'
            return BO + '<div style="text-align:%s">%s</div>' % (al, self.conv(body)) + BC, after
        if name == 'minipage':
            o, j = self.opt(s, i)
            w, j = self.group(s, j)
            inner = self.conv(s[j:ce])
            pct = self.width_pct(w)
            if pct and pct < 95:
                return BO + '<div class="mp" style="flex-basis:%d%%">%s</div>' % (pct, inner) + BC, after
            return BO + '<div class="mpf">%s</div>' % inner + BC, after
        if name == 'wrapfigure':
            j = i
            o, j = self.opt(s, j)
            pos, j = self.group(s, j)
            o2, j = self.opt(s, j)
            w, j = self.group(s, j)
            pct = self.width_pct(w) or 30
            return BO + '<figure class="wrapfig" style="max-width:%d%%">%s</figure>' % (max(pct, 22), self.conv(s[j:ce])) + BC, after
        if name in ('figure', 'table', 'figure*', 'table*'):
            o, j = self.opt(s, i)
            return BO + '<figure class="fig">%s</figure>' % self.conv(s[j:ce]) + BC, after
        if name == 'adjustbox':
            g, j = self.group(s, i)
            return self.render(s[j:ce]), after
        if name in ('itemize', 'enumerate', 'description'):
            return self.listing(name, s, i, ce), after
        if name == 'quote' or name == 'quotation':
            o, j = self.opt(s, i)
            who = '<span class="who">— %s</span>' % self.inline(o) if o else ''
            return BO + '<blockquote class="epigraph">%s%s</blockquote>' % (self.conv(s[j:ce]), who) + BC, after
        if name in ('fact', 'note', 'idea'):
            t = self.L[name]
            return BO + '<div class="box %s"><div class="box-t">%s</div><div class="box-c">%s</div></div>' % (
                name, t, self.conv(body)) + BC, after
        if name == 'reminder':
            tgt, j = self.group(s, i)
            return BO + ('<div class="box reminder"><div class="box-t"><a href="\x05%s\x05">%s</a></div>'
                         '<div class="box-c">%s</div></div>' % (ESC(tgt), self.L['reminder'], self.conv(s[j:ce]))) + BC, after
        if name == 'theorem':
            tid, j = self.group(s, i)
            title, j = self.group(s, j)
            a = self.anchor(tid)
            return BO + ('<div class="box theorem" id="%s"><div class="box-t">%s</div><div class="box-c">%s</div></div>'
                         % (a, self.inline(title), self.conv(s[j:ce]))) + BC, after
        if name == 'EtoLcoverbox':
            return BO + '<figure class="chcover">%s</figure>' % self.conv(body) + BC, after
        if name == 'example':
            self.example += 1
            return BO + '<div class="example-h">%s</div>' % (self.L['example_n'] % self.example) + BC + self.render(body), after
        if name in ('tabular', 'tabularx', 'tabular*', 'array'):
            return self.table(name, s, i, ce), after
        if name == 'problem':
            src, j = self.opt(s, i)
            if self.mode != 'problems' and self.blk == 0:
                self.blk = 1
                self.mode = 'problems'
            self.pcount += 1
            key = (self.blk, self.pcount)
            self.problems.append(key)
            pid = self.new_id('p%d-%d' % key)
            b = self.conv(s[j:ce])
            no = '<span class="pno">№%d.</span> ' % self.pcount
            if b.startswith('<p>'):
                b = '<p>' + no + b[3:]
            else:
                b = '<p>' + no + '</p>' + b
            srch = '<span class="src">%s</span>' % self.inline(src) if src else ''
            return BO + '<div class="problem" id="%s"><div class="pbody">%s</div>%s\x04SOL:%d-%d\x04</div>' % (
                pid, b, srch, key[0], key[1]) + BC, after
        if name in ('solution', 'hint'):
            self.pcount += 1
            key = (self.blk, self.pcount)
            b = self.conv(body)
            store = self.sols if name == 'solution' else self.hints
            if self.pending and self.mode in ('solutions', 'hints'):
                b = self.finalize(self.pending) + b
                self.pending = ''
            if key in store:
                self.warn('duplicate %s %d in block %d' % (name, key[1], key[0]))
                store[key] += b
            else:
                store[key] = b
            self.sol_order.append(key)
            return '', after
        self.warn('unknown environment %s' % name)
        return self.render(body), after

    def width_pct(self, w):
        m = re.match(r'\s*([0-9.]*)\s*\\(linewidth|textwidth|columnwidth|hsize)', w or '')
        if m:
            return int(round(float(m.group(1) or 1) * 100))
        m = re.match(r'\s*([0-9.]+)\s*(cm|mm|pt|em|in)', w or '')
        if m:
            v = float(m.group(1)) * {'cm': 28.45, 'mm': 2.845, 'pt': 1, 'em': 10, 'in': 72.27}[m.group(2)]
            return int(min(100, round(v / 312 * 100)))       # A5 text width ~ 312pt
        return None

    def listing(self, name, s, i, ce):
        o, j = self.opt(s, i)
        body = s[j:ce]
        # split at top-level \item
        items, depth, k, last = [], 0, 0, None
        while k < len(body):
            if body.startswith('\\begin{', k):
                depth += 1; k += 7; continue
            if body.startswith('\\end{', k):
                depth -= 1; k += 5; continue
            if depth == 0 and body.startswith('\\item', k) and not body[k + 5:k + 6].isalpha():
                if last is not None:
                    items.append(body[last:k])
                last = k + 5
                k += 5; continue
            if body[k] == '{':
                try:
                    _, k = self.group(body, k)
                except TexError:
                    k += 1
                continue
            if body.startswith('\\(', k):
                k = self.math_end(body, k + 2, '\\)') + 2; continue
            if body.startswith('\\[', k):
                k = self.math_end(body, k + 2, '\\]') + 2; continue
            k += 1
        if last is not None:
            items.append(body[last:])
        lis = []
        labeled = False
        for it in items:
            lab, rest = self.opt(it, 0)
            inner = self.conv(it[rest:] if lab is not None else it)
            if inner.count('<p>') == 1 and inner.startswith('<p>') and inner.endswith('</p>'):
                inner = inner[3:-4]
            if lab is not None:
                labeled = True
                lis.append('<li><span class="lab">%s</span>%s</li>' % (self.inline(lab), inner))
            else:
                lis.append('<li>%s</li>' % inner)
        tag = 'ol' if name == 'enumerate' else 'ul'
        attrs = ''
        if name == 'enumerate' and o:
            if 'alph' in o:
                attrs = ' type="a"'
            elif 'roman' in o:
                attrs = ' type="i"'
        cls = ' class="lab"' if labeled else ''
        if labeled and tag == 'ul':
            tag = 'ol'
        return BO + '<%s%s%s>%s</%s>' % (tag, cls, attrs, ''.join(lis), tag) + BC

    def table(self, name, s, i, ce):
        j = i
        if name == 'tabular*' or name == 'tabularx':
            _, j = self.group(s, j)
        _, j = self.opt(s, j)
        spec, j = self.group(s, j)
        body = s[j:ce]
        # column borders from the spec
        cols = re.sub(r'[@!>]\{[^{}]*(\{[^{}]*\}[^{}]*)*\}|<\{[^{}]*\}', '', spec)
        cols = re.sub(r'(p|m|b|w[lcr]?)\{[^{}]*(\{[^{}]*\}[^{}]*)*\}', 'l', cols)
        cols = re.sub(r'wc\{.*?\}\}', 'c', cols)
        m = re.findall(r'\*\{(\d+)\}\{([^{}]*)\}', cols)
        for cnt, pat in m:
            cols = cols.replace('*{%s}{%s}' % (cnt, pat), pat * int(cnt), 1)
        aligns, left_border = [], []
        bar = False
        for ch_ in cols:
            if ch_ == '|':
                bar = True
            elif ch_ in 'lcrXLCR':
                aligns.append(({'l': 'left', 'r': 'right'}.get(ch_.lower(), 'center'), bar)); bar = False
        right_last = cols.rstrip().endswith('|')
        # rows
        rows, depth, k, last = [], 0, 0, 0
        while k < len(body):
            if body.startswith('\\begin{', k):
                depth += 1
            elif body.startswith('\\end{', k):
                depth -= 1
            if body[k] == '{':
                try:
                    _, k = self.group(body, k)
                except TexError:
                    k += 1
                continue
            if body.startswith('\\(', k):
                k = self.math_end(body, k + 2, '\\)') + 2; continue
            if body.startswith('\\[', k):
                k = self.math_end(body, k + 2, '\\]') + 2; continue
            if body[k] == '$':
                k = self.math_end(body, k + 1, '$') + 1; continue
            if depth == 0 and body.startswith('\\\\', k):
                rows.append(body[last:k]); k += 2
                o, k2 = self.opt(body, k)
                if o is not None:
                    k = k2
                last = k; continue
            k += 1
        rows.append(body[last:])
        trs = []
        top_border = False
        for r in rows:
            r2 = r
            hl = 0
            while True:
                m = re.match(r'\s*(\\hline|\\cline\{[^}]*\}|\\toprule|\\midrule|\\bottomrule)', r2)
                if not m:
                    break
                hl += 1; r2 = r2[m.end():]
            if hl and trs:
                trs[-1][1] = True
            if not r2.strip():
                if hl and not trs:
                    top_border = True
                continue
            cells = self.split_cells(r2)
            tds = []
            col = 0
            for cell in cells:
                span = 1
                cm = re.match(r'\s*\\multicolumn\{(\d+)\}', cell)
                if cm:
                    span = int(cm.group(1))
                content = self.inline(cell.strip()).strip()
                al, lb = aligns[col] if col < len(aligns) else ('center', False)
                cls = []
                if lb:
                    cls.append('bl')
                if col + span >= len(aligns) and right_last:
                    cls.append('br')
                attr = (' colspan="%d"' % span if span > 1 else '') + (' class="%s"' % ' '.join(cls) if cls else '')
                tds.append('<td%s style="text-align:%s">%s</td>' % (attr, al, content))
                col += span
            trs.append(['<tr%s>' % (' class="bt"' if (top_border and not trs) else ''), False, ''.join(tds)])
        html_rows = []
        for k, (o, bb, tds) in enumerate(trs):
            if bb:
                o = o.replace('<tr', '<tr class="bb"', 1) if 'class=' not in o else o.replace('class="bt"', 'class="bt bb"')
            html_rows.append(o + tds + '</tr>')
        t = '<table class="tt">%s</table>' % ''.join(html_rows)
        t = t.replace(PARA, ' ')
        return BO + '<div class="tblwrap">%s</div>' % t + BC

    def split_cells(self, r):
        cells, depth, k, last = [], 0, 0, 0
        while k < len(r):
            c = r[k]
            if c == '\\' and k + 1 < len(r) and r[k + 1] in '&%$':
                k += 2; continue
            if r.startswith('\\begin{', k):
                depth += 1
            elif r.startswith('\\end{', k):
                depth -= 1
            if c == '{':
                try:
                    _, k = self.group(r, k)
                except TexError:
                    k += 1
                continue
            if r.startswith('\\(', k):
                k = self.math_end(r, k + 2, '\\)') + 2; continue
            if c == '$':
                k = self.math_end(r, k + 1, '$') + 1; continue
            if c == '&' and depth == 0:
                cells.append(r[last:k]); last = k + 1
            k += 1
        cells.append(r[last:])
        return cells

    # ------------------------------------------------------------ figures
    def find_file(self, f):
        f = f.strip()
        cands = [f] if os.path.splitext(f)[1] else [f + e for e in ('.pdf', '.png', '.jpg', '.jpeg', '.svg')]
        for d in self.src_dirs():
            for c in cands:
                p = os.path.join(d, c)
                if os.path.exists(p):
                    return p
        return None

    def src_dirs(self):
        return [self.dir] + ([self.fallback_dir] if self.fallback_dir else [])

    def src_file(self, fname):
        for d in self.src_dirs():
            p = os.path.join(d, fname)
            if os.path.exists(p):
                return p
        return os.path.join(self.dir, fname)

    def image(self, f, opts, cls=''):
        p = self.find_file(f)
        if not p:
            self.warn('image not found: %s' % f)
            return ''
        style = ''
        if opts:
            m = re.search(r'width\s*=\s*([^,]+)', opts)
            pct = self.width_pct(m.group(1)) if m else None
            if pct:
                style = 'width:%d%%' % min(pct, 100)
        return self.figure_file(os.path.basename(p), style, cls=cls, inline=True)

    def figure_file(self, fname, style, cls='', inline=False):
        if fname in self.redact.get(self.ch['id'], ()):
            ph = '<span class="ph">%s</span>' % self.L['ph']
            return ph if inline else BO + '<div class="fig">%s</div>' % ph + BC
        p = self.src_file(fname)
        if not os.path.exists(p):
            self.warn('figure file missing: %s' % fname)
            return ''
        ext = os.path.splitext(fname)[1].lower()
        h = hashlib.md5(open(p, 'rb').read()).hexdigest()[:10]
        self.imgs += 1
        if ext == '.pdf':
            out = 'f%02d-%s.svg' % (self.imgs, h[:6])
            cached = os.path.join(self.cache, h + '.svg')
            if not os.path.exists(cached):
                r = subprocess.run(['pdftocairo', '-svg', '-f', '1', '-l', '1', p, cached], capture_output=True, text=True)
                if r.returncode:
                    self.warn('pdftocairo failed for %s' % fname)
                    return ''
            shutil.copy(cached, os.path.join(self.outdir, out))
            w = self.svg_width(cached)
            st = style or ('width:%dpx' % w if w else '')
            img = '<img class="asy%s" src="%s" alt="" loading="lazy" decoding="async"%s style="max-width:100%%;%s">' % (
                ' ' + cls if cls and cls != 'asy' else '', out, self.svg_size(cached, w), st)
        else:
            out = 'f%02d-%s.webp' % (self.imgs, h[:6])
            cached = os.path.join(self.cache, h + '.webp')
            if not os.path.exists(cached):
                from PIL import Image
                im = Image.open(p)
                if im.mode not in ('RGB', 'RGBA'):
                    im = im.convert('RGBA')
                if im.width > 1100:
                    im = im.resize((1100, round(im.height * 1100 / im.width)), Image.LANCZOS)
                im.save(cached, 'WEBP', quality=82)
            shutil.copy(cached, os.path.join(self.outdir, out))
            lazy = 'fetchpriority="high"' if cls == 'cover-img' and not self.cover_done else 'loading="lazy"'
            if cls == 'cover-img':
                self.cover_done = True
            from PIL import Image
            nw, nh = Image.open(cached).size
            # never upscale a raster past its pixels (TG 8926); width/height reserve the box before it loads
            style = ('%s;max-width:min(100%%,%dpx)' % (style, nw)) if style else 'max-width:min(100%%,%dpx)' % nw
            img = '<img class="%s" src="%s" alt="" %s decoding="async" width="%d" height="%d" style="%s">' % (
                cls or 'pic', out, lazy, nw, nh, style)
        if inline:
            return img
        return BO + '<div class="fig">%s</div>' % img + BC

    def tikz(self, snippet):
        """Compile a TikZ picture alone (EtoL preamble, tectonic), crop, convert to SVG."""
        h = hashlib.md5((self.job + snippet).encode()).hexdigest()[:12]
        cached = os.path.join(self.cache, 'tikz-' + h + '.svg')
        if not os.path.exists(cached):
            root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            tmp = os.path.join(self.cache, 'tikz-' + h)
            shutil.rmtree(tmp, ignore_errors=True)
            shutil.copytree(self.dir, tmp, ignore=shutil.ignore_patterns('_versions', '_replaced', '*.pdf'))
            shutil.copy(os.path.join(root, 'tex', 'EtoL.sty'), tmp)
            asy = subprocess.run(['kpsewhich', 'asymptote.sty'], capture_output=True, text=True).stdout.strip()
            if asy:
                shutil.copy(asy, tmp)
            doc = ('\\documentclass[10pt]{book}\n\\usepackage[english, russian]{babel}\n\\usepackage[russian]{EtoL}\n'
                   '\\begin{document}\\thispagestyle{empty}\\pagestyle{empty}\\noindent\n%s\n\\end{document}\n' % snippet)
            open(os.path.join(tmp, 'tikzfig.tex'), 'w', encoding='utf-8').write(doc)
            tect = os.environ.get('TECTONIC', shutil.which('tectonic') or 'tectonic')
            try:
                r = subprocess.run([tect, 'tikzfig.tex'], cwd=tmp, capture_output=True, text=True, timeout=900)
            except OSError as e:                  # no tectonic on this machine: skip the picture, keep the chapter
                self.warn('TikZ picture skipped, tectonic not available (%s)' % e)
                return ''
            if r.returncode:
                self.warn('TikZ picture failed to compile, skipped: %s' % r.stderr[-200:].replace('\n', ' '))
                return ''
            subprocess.run(['pdfcrop', 'tikzfig.pdf', 'crop.pdf'], cwd=tmp, capture_output=True)
            subprocess.run(['pdftocairo', '-svg', '-f', '1', '-l', '1', os.path.join(tmp, 'crop.pdf'), cached], capture_output=True)
            shutil.rmtree(tmp, ignore_errors=True)
            if not os.path.exists(cached):
                self.warn('TikZ picture: crop/convert failed')
                return ''
        self.imgs += 1
        out = 'f%02d-%s.svg' % (self.imgs, h[:6])
        shutil.copy(cached, os.path.join(self.outdir, out))
        w = self.svg_width(cached)
        return '<img class="asy tikz" src="%s" alt="" loading="lazy" decoding="async"%s style="max-width:100%%;%s">' % (
            out, self.svg_size(cached, w), 'width:%dpx' % w if w else '')

    @staticmethod
    def svg_width(path):
        head = open(path, encoding='utf-8', errors='ignore').read(600)
        m = re.search(r'width="([0-9.]+)(pt)?"', head)
        if m:   # pt -> px (1.333), x1.3 because web body text is ~17 px vs the book's 10 pt (TG 8926: figures were too small)
            return int(float(m.group(1)) * 1.333 * 1.3)
        return None

    @staticmethod
    def svg_size(path, w):
        head = open(path, encoding='utf-8', errors='ignore').read(600)
        m = re.search(r'width="([0-9.]+)(?:pt)?" height="([0-9.]+)(?:pt)?"', head)
        if m and w:
            return ' width="%d" height="%d"' % (w, round(w * float(m.group(2)) / float(m.group(1))))
        return ''

    def group_minipages(self, h):
        # consecutive side-by-side minipages -> one flex row
        return re.sub(r'((?:<div class="mp" style="flex-basis:\d+%">.*?</div>\s*){2,})',
                      lambda m: '<div class="row">%s</div>' % m.group(1), h, flags=re.S) if False else self._rows(h)

    def _rows(self, h):
        out, i = [], 0
        tag = '<div class="mp" '
        while True:
            k = h.find(tag, i)
            if k < 0:
                out.append(h[i:]); break
            out.append(h[i:k])
            run, j = [], k
            while h.startswith(tag, j):
                e = self._div_end(h, j)
                run.append(h[j:e])
                j2 = e
                while j2 < len(h) and h[j2] in ' \n':
                    j2 += 1
                if h.startswith(tag, j2):
                    j = j2
                else:
                    j = e; break
            out.append('<div class="row">%s</div>' % ''.join(run) if len(run) > 1 else run[0])
            i = j
        return ''.join(out)

    @staticmethod
    def _div_end(h, i):
        depth = 0
        for m in re.finditer(r'<div\b|</div>', h[i:]):
            depth += 1 if m.group(0) == '<div' else -1
            if depth == 0:
                return i + m.end()
        return len(h)

    # ------------------------------------------------------------ bibliography
    def load_bib(self, pre):
        texts = re.findall(r'\\begin\{filecontents\*?\}(?:\[[^]]*\])?\{[^}]*\}\n(.*?)\\end\{filecontents\*?\}', pre, re.S)
        for m in re.findall(r'\\addbibresource\{([^}]*)\}', pre):
            p = self.src_file(m.replace('\\jobname', self.job))
            if os.path.exists(p):
                texts.append(open(p, encoding='utf-8').read())
        entries, seen = [], set()
        for t in texts:
            for m in re.finditer(r'@(\w+)\s*\{\s*([^,\s]+)\s*,', t):
                key = m.group(2)
                j = m.end()
                depth = 1
                k = j
                while k < len(t) and depth:
                    if t[k] == '{':
                        depth += 1
                    elif t[k] == '}':
                        depth -= 1
                    k += 1
                if key in seen:
                    continue
                seen.add(key)
                fields = {}
                body = t[j:k - 1]
                for fm in re.finditer(r'(\w+)\s*=\s*', body):
                    q = fm.end()
                    if q < len(body) and body[q] == '{':
                        val, _ = self.group(body, q)
                    elif q < len(body) and body[q] == '"':
                        e = body.find('"', q + 1); val = body[q + 1:e]
                    else:
                        vm = re.match(r'[^,\n]+', body[q:]); val = vm.group(0) if vm else ''
                    fields.setdefault(fm.group(1).lower(), val.strip())
                entries.append((m.group(1).lower(), key, fields))
        return entries

    def bibliography(self, kw):
        items = []
        for typ, key, f in self.bib:
            if kw and kw not in [x.strip() for x in f.get('keywords', '').split(',')]:
                continue
            parts = []
            if f.get('author'):
                parts.append(ESC(plain(f['author'].replace(' and ', ', '))))
            t = plain(f.get('title', ''))
            url = f.get('url', '')
            if t:
                parts.append('<a href="%s" rel="noopener">%s</a>' % (ESC(url), ESC(t)) if url else '<i>%s</i>' % ESC(t))
            elif url:
                parts.append('<a href="%s" rel="noopener">%s</a>' % (ESC(url), ESC(url)))
            for fld in ('journaltitle', 'journal', 'booktitle', 'publisher', 'organization', 'location'):
                if f.get(fld):
                    parts.append(ESC(plain(f[fld])))
            if f.get('date') or f.get('year'):
                parts.append(ESC(plain(f.get('date') or f.get('year'))))
            if parts:
                items.append('<li>%s</li>' % '. '.join(parts))
        if not items:
            return ''
        a = self.new_id('sources')
        self.toc.append((a, self.L['sources']))
        return BO + '<h2 class="sect" id="%s">%s</h2><ul class="bib">%s</ul>' % (a, self.L['sources'], ''.join(items)) + BC

    # ------------------------------------------------------------ links
    def resolve_links(self, h, chid, rel):
        def rep(m):
            name = html.unescape(m.group(1))
            t = self.targets.get(name)
            if not t and name in self.aliases:
                return '%s%s/' % (rel, self.aliases[name]) if self.aliases[name] != chid else '#top'
            if not t:
                self.missing.setdefault(chid, set()).add(name)
                return '#'
            if t[0] == chid:
                return '#' + t[1]
            return '%s%s/#%s' % (rel, t[0], t[1])
        h = re.sub('\x05([^\x05]*)\x05', rep, h)
        h = re.sub(r'<a href="#">(.*?)</a>', r'\1', h)
        return h

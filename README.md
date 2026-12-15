# Easy to Learn

Книга по олимпиадной математике для школьников: 40 глав: о том, как устроены олимпиады и как писать решения, и главы по комбинаторике, алгебре и теории чисел. Математические главы идут вперемешку по сложности, от простых к сложным.

Готовая книга на русском: [book/EasyToLearn-ru.pdf](book/EasyToLearn-ru.pdf) (350 страниц).

## Что где лежит

| Папка | Что внутри |
|---|---|
| `combinatorics/`, `algebra/`, `number-theory/` | главы: `<раздел>/<глава>/ru/` (есть и `kk/`, `en/` у части глав). В папке языка исходник `.tex`, рисунки Asymptote (`.asy` и готовые `.pdf`), картинки, `.bib` с источниками задач и PDF главы |
| `book/` | сборка всей книги: `main-ru.tex`, `build.py`, `order.yaml` (порядок глав и уровни сложности), `interludes/ru/` (главы из `translations/ru/`), `covers/` (обложка), `md2tex.py` |
| `translations/ru/` | главы без задач в Markdown ("Это спорт", "Число пи" и другие), из них `build.py` делает `book/interludes/ru/*.tex` |
| `tex/` | стиль `EtoL.sty`, `biblatex.bst` и руководство по стилю `guide/` |
| `SOURCES.yaml` | источник, автор и лицензия каждой растровой картинки (png/jpg) и PDF-рисунков со встроенными картинками |

Каждая глава собирается и отдельно, как самостоятельный документ.

## Как помочь

Нашёл ошибку, хочешь добавить задачу или перевести главу: простая инструкция в [CONTRIBUTING.md](CONTRIBUTING.md).

## Сайт и автоматическая сборка

Сайт [easytolearn.kz](https://easytolearn.kz) собирается из этого репозитория (`site/`: `build.py`, `tex2html.py`, `md2html.py`, `prerender_math.py`). GitHub Actions на каждый pull request собирает PDF и сайт, чтобы было видно, не сломалось ли что-то. После каждого изменения в `main` PDF и сайт собираются заново и публикуются на easytolearn.kz.

```sh
python3 site/build.py            # сайт в site/_site (нужны Pillow, Playwright с Chromium, pdftocairo, pdfcrop)
python3 site/build.py --serve    # собрать и открыть на http://localhost:8000
```

## Как собрать книгу

Нужны Python 3 и [tectonic](https://tectonic-typesetting.github.io/). Пакет `asymptote.sty` берётся из системного TeX (`kpsewhich asymptote.sty`), программа `asy` нужна только для перерисовки рисунков.

```sh
python3 book/build.py            # книга: book/EasyToLearn-ru.pdf
python3 book/build.py --lang en  # английская книга: book/EasyToLearn-en.pdf (главы <глава>/en/, интерлюдии translations/en)
python3 book/build.py --asy      # сначала перерисовать рисунки из .asy
python3 book/build.py --no-md    # не пересобирать главы из translations/ru/*.md
TECTONIC=/path/to/tectonic python3 book/build.py   # если tectonic не в PATH
```

Промежуточные файлы складываются в `book/_build/` и `book/_build-en/` (в git не попадают). PDF отдельных глав лежат рядом с исходниками (`<глава>/ru/*.pdf`, `<глава>/en/*.pdf`), их пересобирают вручную.

## Лицензия

- Текст глав, рисунки авторов проекта: [CC BY-SA 4.0](LICENSE). Можно копировать, изменять и распространять, в том числе за деньги, с указанием авторов и под той же лицензией.
- Картинки не из проекта (портреты, гравюры из книги 1879 года, Wikimedia Commons) распространяются на условиях своих лицензий, источник и автор каждой указаны в [SOURCES.yaml](SOURCES.yaml).
- Код: `tex/EtoL.sty`, `book/build.py`, `book/md2tex.py` и другие скрипты: [MIT](LICENSE-CODE).
- `tex/biblatex.bst`: изменённая копия файла из пакета biblatex, лицензия LPPL 1.3c, как у оригинала (условия в шапке файла).
- Условия олимпиадных задач приводятся с указанием источника, права на них принадлежат их правообладателям. Лицензия CC распространяется на оригинальный текст книги.

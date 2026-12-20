"""Generate one self-contained handout page next to the site's local MathJax.

Run: python tools/handouts.py PATH_TO_SITE
No source notebooks, HTML pages or assets are changed.
"""
from __future__ import annotations

import argparse
import re
from dataclasses import dataclass
from html import escape
from pathlib import Path

from bs4 import BeautifulSoup


@dataclass(frozen=True)
class Paper:
    key: str
    short: str
    kind: str
    topic: str
    minutes: int
    notes: list[str]
    variants: list[list[str]]


def normalize(tag):
    return ' '.join(tag.get_text().split())


def safe(text):
    """Only keep the source's text and inline TeX. Never copy live nodes."""
    if text.count(r'\(') != text.count(r'\)'):
        raise ValueError(f'Незакрытая формула в {text!r}')
    # Keep short numbers with units, including units after inline math.
    parts = re.split(r'(\\\(.*?\\\))', text)
    formatted = []
    for pos, part in enumerate(parts):
        if pos % 2:
            formatted.append(escape(part))
            continue
        if pos > 0 and part.startswith(' '):
            part = re.sub(r'^ (?=(?:[мкн]?Кл|кВт|В[т]?|Ом|Н|А|мА|кг|с|см|мм|м)\b)', '\u00A0', part)
        part = re.sub(r'(?<=\d) (?=(?:[мкн]?Кл|мкН|Н|[км]?Вт|Ом|В|мА|А|кг|Дж|мин|ч|с|см|мм|м|%|°С)(?:\b|²|[ .,!?]|$))',
                      '\u00A0', part)
        formatted.append(escape(part))
    return ''.join(formatted)


def one_file(directory, pattern):
    candidates = sorted(directory.glob(pattern))
    if len(candidates) != 1:
        raise ValueError(f'Для {directory}/{pattern} требуется один файл, найдено {len(candidates)}')
    return candidates[0]


def read_paper(site: Path, number: int) -> Paper:
    test = number >= 58
    pattern = f'{number}-*.html' if test else f'sr-{number:02d}-*.html'
    folder = 'lessons' if test else 'samostoyatelnye'
    src = one_file(site / 'grade8' / folder, pattern)
    doc = BeautifulSoup(src.read_text(encoding='utf-8'), 'html.parser')
    article = doc.select_one('article.bd-article') or doc.select_one('article')
    if article is None:
        raise ValueError(f'{src}: нет текста работы')
    for node in article.select('a.headerlink, .admonition, script, style, .cell_output, .cell_input'):
        node.decompose()
    h1 = article.find('h1')
    title = normalize(h1)
    if test:
        key, short = f'kr-{number}', f'КР · урок {number}'
        kind = f'Контрольная работа · урок {number}'
        topic = re.sub(r'^Урок\s+\d+\.\s*Контрольная работа\s*(?:по теме\s*)?', '', title, flags=re.I)
        topic = topic.strip('«». "“”')
    else:
        key, short = f'sr-{number:02d}', f'СР {number}'
        kind = f'Самостоятельная работа {number}'
        topic = re.sub(r'^Самостоятельная работа\s*№?\s*\d+\.\s*', '', title, flags=re.I)
    if topic == title or not topic:
        raise ValueError(f'{src}: проверьте название {title!r}')

    topic = re.sub(r'Закон (Кулона|Ома|Джоуля)', lambda m: 'Закон\u00a0'+m[1], topic)
    topic = topic.replace('Джоуля — Ленца', 'Джоуля\u00a0—\u00a0Ленца')
    # Include the common data before the first variant only. References to the
    # source lesson and the working programme have no place on a student copy.
    notes = []
    minutes = 40 if test else 15
    for node in h1.find_all_next(['p', 'h2']):
        if node.name == 'h2':
            break
        s = normalize(node)
        timing = re.search(r'Время (?:работы|выполнения)\s+(?:составляет\s+)?(\d+)\s+минут', s)
        if timing:
            minutes = int(timing[1])
        s = re.sub(r'^После урок(?:ов|а)\s+[\d\s,–—-]+\.\s*', '', s)
        s = re.sub(r'^Время (?:работы|выполнения)[^.]*\.\s*', '', s)
        s = re.sub(r'^Выполните один вариант\.\s*', '', s)
        s = re.sub(r'^Для повторения.*?(?<!\bс)\.(?: |$)', '', s)
        if s:
            notes.append(s)
    variants = []
    for i in [1, 2]:
        found = [h for h in article.find_all('h2')
                 if re.fullmatch(rf'Вариант\s+{i}\.?', normalize(h), re.I)]
        if len(found) != 1:
            raise ValueError(f'{src}: не найден заголовок варианта {i}')
        # Do not walk into any subsequent section or the teacher's answer key.
        ordered = found[0].find_next(['ol', 'h2', 'h3'])
        if ordered is None or ordered.name != 'ol':
            raise ValueError(f'{src}: нет списка заданий варианта {i}')
        qs = [normalize(li) for li in ordered.find_all('li', recursive=False)]
        expected = 6 if test else 5
        if len(qs) != expected or not all(qs):
            raise ValueError(f'{src}: {len(qs)} заданий в варианте {i}, ожидалось {expected}')
        if ordered.find(['img', 'svg', 'table']):
            raise ValueError(f'{src}: задания содержат иллюстрации, проверьте печатный вариант')
        variants.append(qs)
    content = ' '.join(notes + variants[0] + variants[1])
    if re.search(r'критерии|балл(?:а|ов)?\b|оценивани|для учителя|ответы\b|впр\b',content,re.I):
        raise ValueError(f'{src}: при формировании листка обнаружены служебные строки')
    if variants[0] == variants[1]:
        raise ValueError(f'{src}: задания двух вариантов полностью совпадают')
    return Paper(key, short, kind, topic, minutes, notes, variants)


CSS = """
:root {--ink:#172e3c;--accent:#116058;--line:#acbcc2;--nav:84px}
* {box-sizing:border-box}
html {scroll-padding-top:var(--nav); background:#e9efef;color:var(--ink)}
body {margin:0;font:normal 16px/1.45 system-ui,-apple-system,sans-serif}
nav {position:sticky;z-index:5;top:0;background:#143543;color:white}
.controls {max-width:1220px;margin:auto;padding:14px 20px;display:flex;align-items:center;
 gap:10px;justify-content:center;flex-wrap:wrap}
.controls strong {font-size:15px;margin-right:6px}
nav select,nav button {height:40px;padding:0 12px;border-radius:6px;
 font:500 14px/1 system-ui,-apple-system,sans-serif;cursor:pointer}
nav :focus-visible {outline:3px solid #ffc765;outline-offset:3px}
nav select {text-overflow:ellipsis;min-width:0;max-width:100%;width:410px;border:1px solid #bcccd1;background:white;color:#18323f}
nav button {border:1px solid #92afb5;background:transparent;color:inherit}
nav button.primary {font-weight:650;color:#0d352e;background:#b3eddb;border-color:#b3eddb}
nav button:hover {border-color:white;background-color:#275565}
nav button.primary:hover {background-color:white}
nav button:disabled {opacity:.65;cursor:progress}
.sheet {background:white;width:min(210mm,100%);margin:24px auto;padding:13mm 16mm 14mm;
 box-shadow:0 2px 12px #1e3c4220;font:normal 12pt/1.38 Georgia,"Times New Roman",serif;
 display:flex;flex-direction:column;min-height:297mm;overflow-wrap:break-word}
.topline,.identity,.notes,.index,.caption,.mark {font-family:Arial,Helvetica,sans-serif}
.topline {display:flex;align-items:baseline;gap:12px;padding-bottom:3mm;
 color:var(--accent);border-bottom:1.6pt solid;font-size:10pt;font-weight:bold}
.topline .course {letter-spacing:.07em;text-transform:uppercase}
.topline .name {padding-left:12px;border-left:1px solid var(--line);flex:1;color:var(--ink)}
.title {margin:5mm 0 4mm;display:flex;gap:14px;align-items:baseline}
h2 {font:700 19pt/1.11 Georgia,"Times New Roman",serif;letter-spacing:-.02em;margin:0;
 flex:1;text-wrap:balance}
.mark {white-space:nowrap;letter-spacing:.01em;color:var(--accent);font-size:12pt;font-weight:700}
.identity {display:flex;gap:6mm;font-size:10pt;margin:1mm 0 6mm}
.identity span {display:flex;align-items:baseline;gap:5px}
.identity .student {flex:1}
.identity i {display:block;border-bottom:.7pt solid #536c75;width:28mm;min-height:4mm}
.identity .student i {flex:1}
.notes {font-size:10.7pt;line-height:1.37;border-left:2.4pt solid var(--accent);
 padding-left:3.6mm;margin:0 0 4.5mm;color:#2d4650}
p {margin:0}p+p {margin-top:1.2mm}
ol {margin:0;padding:0 0 0 7.3mm}
li {padding-left:1.8mm;margin:0;break-inside:avoid}
li+li {margin-top:4mm}
li::marker {font:bold 11pt/1 Arial,Helvetica,sans-serif;color:var(--accent)}
mjx-container[jax="SVG"] {font-size:98%!important}
mjx-container svg {max-width:100%}
.space {flex:1;min-height:4mm;margin-top:3mm;position:relative}
.ruling {position:absolute;inset:0;overflow:hidden}
.ruling i {display:block;height:8mm;border-bottom:.65pt solid #c5d1d6}
.index {display:flex;justify-content:space-between;align-items:baseline;gap:10px;
 color:#566d77;font-size:9pt;letter-spacing:.025em;margin-top:5mm;
 border-top:.7pt solid #92a6ae;padding-top:2.3mm}
@media screen and (max-width:1050px) {.controls strong {display:none}}
@media screen and (max-width:830px) {
 .controls {gap:8px;padding:10px} nav select {width:100%;flex-basis:100%}
 nav button {flex-grow:1;font-size:13px;padding:0 8px}
 .sheet {min-height:0;padding:24px;margin:12px auto;}
 .space {display:none}
}
@media screen and (max-width:550px) {
 .sheet {padding:20px 16px;font-size:12pt}
 .topline {flex-wrap:wrap;gap:4px 12px;font-size:9pt}
 .topline .name {order:3;flex:0 0 100%;border:0;padding:0}
 .title {display:block;margin:14px 0}
 .mark {display:inline-block;margin-top:6px;font-size:11pt}
 .identity {display:none}
 h2 {font-size:17pt}.index {font-size:8pt}
 .notes {font-size:10pt} .space {display:none}
 nav button {height:34px}
}
@page {size:A4 portrait;margin:13mm 16mm 14mm}
@media print {
 html,body {background:white;margin:0;padding:0;print-color-adjust:exact;-webkit-print-color-adjust:exact}
 nav {display:none!important}
 .sheet {width:auto;margin:0;padding:0;box-shadow:none;min-height:269mm;
  break-before:page;page-break-before:always;color:#142630}
 .sheet:first-child,body[data-print] .sheet.chosen:first-of-type {break-before:auto;page-break-before:auto}
 body[data-print] .sheet:not(.chosen) {display:none}
 body[data-print] .sheet.chosen {break-before:auto;page-break-before:auto}
 body[data-print] .sheet.chosen + .sheet.chosen {break-before:page;page-break-before:always}
}
"""

JS = """
const menu=document.querySelector('#jump');
const sheets=Array.from(document.querySelectorAll('article.sheet'));
const buttons=Array.from(document.querySelectorAll('nav button'));
const bar=document.querySelector('nav');
function offset(){
  document.documentElement.style.setProperty('--nav',(bar.offsetHeight+12)+'px');
}
function selected(){
  return sheets.find(s=>s.id===menu.value)||sheets[0];
}
function move(){
  const target=sheets.find(s=>s.id===location.hash.slice(1));
  if(!target)return;
  menu.value=target.id;
  target.scrollIntoView({block:'start'});
}
function readScroll(){
  if(document.body.dataset.print)return;
  const line=bar.offsetHeight+Math.min(160,innerHeight/4);
  const current=sheets.filter(s=>s.getBoundingClientRect().top<=line).pop();
  if(current&&menu.value!==current.id)menu.value=current.id;
}
offset();
window.addEventListener('resize',offset);
window.addEventListener('hashchange',move);
menu.onchange=()=>{
  if(location.hash==='#'+menu.value)move();else location.hash=menu.value;
};
window.addEventListener('afterprint',()=>{
  delete document.body.dataset.print;
  for(const s of sheets)s.classList.remove('chosen');
});
for(const button of buttons)button.onclick=()=>{
  const how=button.dataset.mode,one=selected();
  if(how!=='all')document.body.dataset.print=how;
  for(const s of sheets)s.classList.toggle('chosen',how==='one'?s===one:how==='both'&&s.dataset.paper===one.dataset.paper);
  window.print();
};
window.addEventListener('load',async()=>{
  if(window.MathJax&&MathJax.startup)await MathJax.startup.promise;
  if(document.fonts)await document.fonts.ready;
  offset();
  move();
  for(const b of buttons)b.disabled=false;
  window.addEventListener('scroll',readScroll,{passive:true});
  document.documentElement.dataset.ready='true';
});
"""


def page(papers):
    options, sheets = [], []
    ruling = '<i></i>' * 20
    for p in papers:
        for i, variant in enumerate(p.variants, 1):
            ident=f'{p.key}-{i}'
            options.append(f'<option value="{ident}">{escape(p.short)} · Вариант {i} · {escape(p.topic)}</option>')
            note = ''.join(f'<p>{safe(x)}</p>' for x in p.notes)
            note = f'<div class="notes">{note}</div>' if note else ''
            questions='\n'.join(f'<li>{safe(q)}</li>' for q in variant)
            sheets.append(f"""<article class="sheet" id="{ident}" data-paper="{p.key}" aria-labelledby="title-{ident}">
<div class="topline"><span class="course">Физика · 8 класс</span><span class="name">{escape(p.kind)}</span><span>{p.minutes} мин</span></div>
<header class="title"><h2 id="title-{ident}">{escape(p.topic)}</h2><strong class="mark">Вариант {i}</strong></header>
<div class="identity"><span class="student">Фамилия и имя<i></i></span><span>Класс<i></i></span><span>Дата<i></i></span></div>
{note}
<ol>{questions}</ol>
<div class="space" aria-hidden="true"><div class="ruling">{ruling}</div></div>
<footer class="index"><span>{escape(p.short)} · Вариант {i}</span><span>Физика · 8 класс</span></footer>
</article>""")
    return f"""<!doctype html>
<html lang="ru"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Физика. 8 класс. Самостоятельные и контрольные работы</title>
<style>{CSS}</style>
<script>window.MathJax={{svg:{{fontCache:'none'}},options:{{enableMenu:false}}}};</script>
<script defer src="tex-mml-svg.js"></script>
</head><body>
<nav aria-label="Выбор работы и печать"><div class="controls">
<strong>Физика · 8 класс</strong>
<select id="jump" aria-label="Выберите работу и вариант">{''.join(options)}</select>
<button type="button" class="primary" data-mode="one" disabled>Печать варианта</button>
<button type="button" data-mode="both" disabled>Оба варианта</button>
<button type="button" data-mode="all" disabled>Все {len(sheets)} листа</button>
</div></nav>
<main>{''.join(sheets)}</main>
<script>{JS}</script>
</body></html>
"""


def build(site):
    if not (site/'tex-mml-svg.js').is_file():
        raise FileNotFoundError(f'{site}: нет локального tex-mml-svg.js')
    papers=[read_paper(site,n) for n in [*range(8,17),58,66]]
    html=page(papers)
    assert html.count('<article class="sheet"')==22
    target=site/'print.html'
    target.write_text(html,encoding='utf-8')
    print(f'{target} · {len(papers)} работ, 22 варианта, {html.count("<li>")} заданий')
    for p in papers:
        print(f'{p.short:14s} · {p.minutes:2d} мин · {p.topic}')


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('site',type=Path)
    build(parser.parse_args().site)

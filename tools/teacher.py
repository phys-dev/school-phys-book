"""Карточки уроков и листы для печати. После сборки выполните python tools/teacher.py."""
from html import escape
import json
from pathlib import Path
import re
import sys

from markdown_it import MarkdownIt

import handouts

book = Path(__file__).resolve().parents[1]
site = Path(sys.argv[1]) if len(sys.argv) > 1 else book / '_build/html'
lessons = sorted((book/'grade8/lessons').glob('*.ipynb'))[28:68]
works = sorted((book/'grade8/samostoyatelnye').glob('*.md'))[7:16]
handouts.build(site)
out=['''<!DOCTYPE html>
<html lang="ru"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Физика · 8 класс · Уроки 29–68</title>
<style>
*{box-sizing:border-box}body{font:16px/1.53 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;color:#21374e;background:#fcfcfa;margin:0}
main,header,footer{max-width:980px;margin:auto;padding:0 36px}header{padding-top:27px}
nav,section,.foot,.top{display:flex;align-items:baseline;justify-content:space-between;gap:14px;flex-wrap:wrap}
nav{border-bottom:1px solid #afbdc7;padding-bottom:15px;font-size:.93rem;letter-spacing:.018em}
h1,h2,.num{font-family:Georgia,serif;font-weight:400;line-height:1.15;letter-spacing:-.03em}
.jump{display:flex;flex-wrap:wrap;gap:4px 17px;font-size:.95rem;margin-top:18px}.jump a{white-space:nowrap}article:target{background:#eff6f4}
article{scroll-margin:12px}article>div{min-width:0}article p,li,small{overflow-wrap:anywhere}
h1{font-size:clamp(2rem,5.6vw,3.8rem);margin:31px 0 8px}h2{font-size:1.83rem;margin:0}
header p{max-width:745px;margin:9px 0 0;color:#465c70}small{color:#4b6175;font-size:.87rem}
section{margin:37px 0 0;border-bottom:2px solid #2b5069;padding-bottom:11px}
a{color:#19577d;text-decoration:underline;text-underline-offset:.2em;text-decoration-color:#8baec1}
a:hover,summary:hover{color:#036c53;text-decoration-color:currentColor}a:focus-visible,summary:focus-visible,button:focus-visible{outline:2px solid #236f92;outline-offset:3px}
article{display:grid;grid-template-columns:58px 1fr;gap:0 8px;border-bottom:1px solid #ccd4d9;padding:18px 0 14px;break-inside:avoid}
.num{font-size:2.2rem;color:#547183;font-variant-numeric:tabular-nums}h3{font-size:1.1rem;line-height:1.42;margin:0;max-width:650px}
h3 a{text-decoration:none}h3 a:hover{text-decoration:underline}article p{margin:7px 0;color:#374e62;font-size:.956rem}
details{margin-top:7px}summary{cursor:pointer;display:list-item;color:#126447;font-size:.92rem;font-weight:600;width:fit-content}
ol{margin:9px 0;padding:13px 15px 13px 37px;background:#eef5f1;color:#254238}li+li{margin-top:7px}
button{color:#126447;background:transparent;font:inherit;font-size:.92rem;border:1px solid #88a89e;border-radius:4px;padding:6px 12px;cursor:pointer}
button:hover{background:#eef5f1}.test{margin:13px 0 17px;text-align:right;font-size:.94rem}.foot{padding:18px 0 55px;border-top:1px solid #afbdc7;margin-top:45px}
@media(max-width:620px){main,header,footer{padding-left:17px;padding-right:17px}article{grid-template-columns:37px minmax(0,1fr)}.num{font-size:1.8rem}.top{gap:4px}h2{font-size:1.58rem}h3{font-size:1.03rem}.test{text-align:left}}
@media print{body{font-size:11pt;background:white}nav,button,summary,.jump,.print{display:none}header,main,footer{padding:0}a{text-decoration:none;color:inherit}article{padding:7px 0}section{break-after:avoid;margin:18px 0 0}h1{margin-top:0;font-size:26pt}h2{font-size:19pt}.test{break-before:avoid}ol{background:none;padding-top:0;padding-bottom:0}}
</style></head>
<body><header><nav><strong>Физика · 8 класс</strong><a href="grade8/index.html">Программа на 68 часов</a><a href="print.html">Листы для печати</a></nav>
<h1>Электричество и магнетизм</h1>
<p>К урокам 29–68 собраны списки оборудования и домашние задания. Нажмите на название урока, чтобы открыть его. Для раздачи в классе выберите листы без ответов.</p>
<p><small>И. М. Перышкин, А. И. Иванов, «Физика», 2026. А. Е. Марон, Е. А. Марон, С. В. Позойский, «Сборник вопросов и задач», 2019. Номера задач приведены без скобок.</small></p>
<div class="jump"><a href="#lesson-29">29 · Заряды</a><a href="#lesson-39">39 · Ток</a><a href="#lesson-47">47 · Цепи</a><a href="#lesson-54">54 · Магниты</a><a href="#lesson-60">60 · Индукция и машины</a><a href="#lesson-65">65 · Повторение</a></div>
</header><main>''']
materials = {29: 'Два воздушных шарика, газета, нити, перекладина и линейка.',
 30: 'Листковый электроскоп, эбонитовая палочка и мех или пластмассовая линейка и шерстяная ткань, '
     'миллиметровая бумага.',
 31: 'Гильза из фольги на нити, пластмассовая палочка, шерстяная ткань, линейка и бумага в клетку.',
 32: 'Два воздушных шарика, шерстяная ткань, гильза из фольги на нити и бумага в клетку.',
 33: 'Электронные кухонные весы, непрозрачный стакан и восемь одинаковых монет.',
 34: 'Электроскоп, фольга, сухая пластмассовая линейка, палочка, шерстяная ткань, секундомер и '
     'миллиметровая бумага.',
 35: 'Два одинаковых шарика из фольги на нитях, штатив, пластмассовая палочка, шерстяная ткань, '
     'линейка и бумага в клетку.',
 36: 'Учебная модель с солнечной батареей и двигателем, метка, картон и секундомер. Для второго '
     'варианта нужны два электроскопа и проводник.',
 37: 'Компас, катушка на рамке, элемент на 1,5 В в держателе, лампа на 1,5 В в патроне, ключ и '
     'провода. Опыт проводят с учителем.',
 38: 'Штатив, нити, фольга, бумага, линейка, стеклянная и эбонитовая палочки, шёлк и мех. Для '
     'дополнительного опыта нужны два электроскопа.',
 39: 'Кондуктометр с батарейным питанием, три стаканчика, дистиллированная вода, растворы сахара и '
     'поваренной соли, вода для промывания датчика. '
     'Для показа газового разряда понадобится запись опыта с разрядными трубками.',
 40: 'Школьный источник 3 В с ограничением тока, лампа на 3 В в патроне, два ключа, соединительные '
     'провода.',
 41: 'Школьный источник 3 В с ограничением тока, ключ, резистор 10 Ом (2 Вт), реостат 20 Ом (не менее '
     '0,3 А), амперметр и провода.',
 42: 'Школьный источник 3 В с ограничением тока, ключ, резистор 10 Ом (2 Вт), реостат 20 Ом (не менее '
     '0,3 А), вольтметр и провода.',
 43: 'Отрезок неизолированной нихромовой проволоки с обработанными концами, карандаш, миллиметровая '
     'линейка и рулетка.',
 44: 'Стенд с тремя никелиновыми и одной нихромовой проволоками, регулируемый источник до 3 В с '
     'ограничением тока, ключ, амперметр, вольтметр, провода.',
 45: 'Регулируемый школьный источник до 3 В с ограничением тока, лампа накаливания на 3 В в патроне, '
     'амперметр, вольтметр, ключ, провода.',
 46: 'Регулируемый школьный источник до 3 В с ограничением тока, резисторы 10, 20 и 40 Ом (по 2 Вт), '
     'амперметр, вольтметр, ключ, провода. '
     'Для демонстрации нужны магазин сопротивлений и реостат.',
 47: 'Источник 3 В с ограничением тока, два резистора по 30 Ом (не менее 1 Вт), миллиамперметр, '
     'вольтметр, ключ, провода.',
 48: 'Регулируемый источник 3–4 В с ограничением тока, резисторы 10 и 20 Ом (не менее 1 Вт), '
     'вольтметр, ключ, провода.',
 49: 'Регулируемый источник 2–3 В с ограничением тока, резисторы 30 и 60 Ом (не менее 1 Вт), '
     'миллиамперметр, вольтметр, ключ, провода.',
 50: 'Источник 3 В с ограничением тока, три резистора по 30 Ом (не менее 1 Вт), миллиамперметр, '
     'вольтметр, ключ, провода.',
 51: 'Регулируемый источник 2–3 В с ограничением тока, резистор 30 Ом (не менее 1 Вт), миллиамперметр, '
     'вольтметр, секундомер, ключ, провода. '
     'Для второго опыта приготовьте отдельный источник, калориметр с нагревателем и мешалкой, '
     'воду, весы, термометр и приборы, рассчитанные на ток и напряжение нагревателя.',
 52: 'Источник 3 В с ограничением тока, лампа накаливания 3,5 В и 0,28 А в патроне, миллиамперметр, '
     'вольтметр, секундомер, ключ, провода.',
 53: 'Источник 3 В с ограничением тока, три резистора по 60 Ом (не менее 1 Вт), миллиамперметр, '
     'вольтметр, ключ, провода.',
 54: 'Два полосовых магнита, стальная шайба, нить, чувствительный динамометр, немагнитная подставка с '
     'креплением.',
 55: 'Два полосовых магнита, малый компас, большой лист бумаги, линейка, карандаш и транспортир.',
 56: 'Компас, лист бумаги с угловой шкалой, карандаш, стальной предмет, линейка.',
 57: 'Тетрадь для схем и расчётов. Сравнение двух соединений резисторов на модели.',
 58: 'Два варианта по шесть заданий. 40 минут. Если на эту дату назначена ВПР, используйте официальные '
     'материалы школы.',
 59: 'Резервный урок. Текст о фонаре на макете железной дороги и таблица измерений. По плану в этот '
     'час возможна ВПР.',
 60: 'Компас, школьная катушка со съёмным сердечником из мягкого железа, амперметр, ключ, резистор, '
     'провода и низковольтный источник постоянного тока с ограничением тока. '
     'Для измерения силы нужны ещё постоянный магнит, два штатива, немагнитный держатель, '
     'двусторонний датчик силы и линейка.',
 61: 'Школьная установка с подвижным проводником и поворотным магнитом, шкала, ключ, резистор, провода '
     'и низковольтный источник постоянного тока с ограничением тока.',
 62: 'Учебный конструктор двигателя с постоянными магнитами, коллектором и защитным экраном, ключ, '
     'провода, низковольтный источник постоянного тока с ограничением тока, секундомер. '
     'Для определения КПД понадобятся учебный подъёмник, груз с подвесом, весы, линейка, '
     'амперметр и вольтметр.',
 63: 'Учебная катушка, полосовой магнит, гальванометр с нулём посередине шкалы, провода, линейка и '
     'секундомер.',
 64: 'Ручной учебный генератор переменного напряжения с одной парой полюсов, низковольтный датчик '
     'напряжения с записью графика, провода и секундомер. '
     'Для сопоставления двух графиков нужна модель с контактными кольцами и коллектором.',
 65: 'В тетради понадобится таблица для четырёх опытов с катушкой. Результаты можно проверить на модели.',
 66: 'Два варианта по шесть заданий. 40 минут. Ответы и шкала оценивания свёрнуты в конце урока.',
 67: 'Резервный урок. Текст и фрагмент журнала измерений на стенде с электромагнитом.',
 68: 'Резервный урок. Для расшифровки телеграммы понадобятся полоски бумаги, карандаши и линейки.'}

md = MarkdownIt()
sections = {
    29: 'Электризация и поле', 33: 'Заряд и строение атома',
    36: 'Электрический ток и его действия', 39: 'Ток в разных средах. Электрическая цепь',
    43: 'Сопротивление и закон Ома', 47: 'Соединения проводников',
    51: 'Работа и мощность тока', 54: 'Постоянные магниты',
    57: 'Повторение. Заряды и постоянный ток', 60: 'Магнитное поле тока и индукция',
    65: 'Итоговая работа и повторение',
}
after = [32, 35, 38, 42, 46, 50, 53, 56, 64]
for i, p in enumerate(lessons, 29):
    n = json.loads(p.read_text(encoding="utf-8"))
    body = '\n'.join(''.join(c['source']) for c in n['cells'] if c['cell_type'] == 'markdown')
    title = escape(body.splitlines()[0].split('. ', 1)[1])
    paragraphs = re.findall(r'§+\s*(\d+(?:–\d+)?(?:, \d+(?:–\d+)?)*)', body.split('\n\n', 2)[1])
    refs = ', '.join(paragraphs)
    prefix = '§§ ' if ',' in refs or '–' in refs else '§ '
    short = {57:'с. 182', 58:'40 мин', 65:'с. 182, 228', 66:'40 мин'}
    hint = short.get(i, prefix + refs if refs else '')
    if i in sections:
        btn = '<button type="button" id="hw">Показать все домашние задания</button>' if i == 29 else ''
        out.append(f'<section><h2>{sections[i]}</h2>{btn}</section>')
    lesson = site/'grade8/lessons'/p.with_suffix('.html').name
    if not lesson.is_file():
        raise FileNotFoundError(lesson)
    extra = ''
    if i in (58, 66):
        extra = f'<a class="print" href="print.html#kr-{i}-1">Варианты для печати</a>'
    elif i != 68:
        hw = body.split('Домашнее задание\n', 1)[1].split(chr(96)*3)[0].strip()
        hw = hw.replace('$e$', '<i>e</i>').replace('$I(U)$', '<i>I(U)</i>').replace('$К_2$', 'К<sub>2</sub>')
        if '$' in hw:
            raise ValueError(f'В домашнем задании урока {i} есть новая формула')
        extra = f'<details><summary>Домашнее задание</summary>{md.render(hw)}</details>'
    out.append(f"""<article id="lesson-{i}"><span class="num">{i}</span>
<div><div class="top"><h3><a href="{lesson.relative_to(site)}">{title}</a></h3>
<small>{escape(hint)}</small></div><p>{escape(materials[i])}</p>{extra}</div></article>""")
    if i in after:
        j = after.index(i)
        link = 'grade8/samostoyatelnye/' + works[j].with_suffix('.html').name
        out.append(f'<div class="test"><a href="{link}">Самостоятельная работа № {8+j}</a> · '
                   f'15 минут · <a class="print" href="print.html#sr-{8+j:02}-1">Варианты для печати</a></div>')
out.append('''</main><footer><div class="foot"><strong>В. В. Федоров</strong><small>Физика. 7–9 классы · Электрические и магнитные явления</small></div></footer>
<script>
const hw=document.getElementById('hw'), all=[...document.querySelectorAll('details')];
function label(){hw.textContent=all.every(e=>e.open)?'Свернуть все домашние задания':'Показать все домашние задания'}
hw.onclick=()=>{let v=all.some(e=>!e.open);all.forEach(e=>e.open=v);label()};
all.forEach(e=>e.addEventListener('toggle',label));
let state=[];
window.onbeforeprint=()=>{state=all.map(e=>e.open);all.forEach(e=>e.open=true)};
window.onafterprint=()=>all.forEach((e,i)=>e.open=state[i]);
</script></body></html>''')
(site/'electricity.html').write_text('\n'.join(out), encoding='utf-8')

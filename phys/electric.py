"""Опыты по электричеству для тетради и статического сайта.

Рисунки с зарядами на поверхности тел качественные. В моделях закона
Кулона и поля все расстояния и заряды переводятся в СИ до вычисления.
"""

from .sim import _build, _slider


def _button(name, caption):
    return f'<button type="button" data-name="{name}">{caption}</button>'


def _model(title, script, controls, hint, height=270):
    # Рисуем с двойным разрешением. Статические схемы перерисовываются по событию.
    rows = "".join(f'<div class="ps-row">{row}</div>' for row in controls)
    css = """<style>
    .phys-sim .ps-row label:has(input[type=range]) {flex-wrap:wrap; max-width:100%;
      margin:0; row-gap:2px}
    .phys-sim .ps-row input[type=range] {max-width:100%}
    .phys-sim .ps-row button {color:inherit; white-space:normal}
    .phys-sim .ps-row button:disabled {opacity:.55;cursor:default}
    .phys-sim .ps-row button[aria-pressed=true] {border-color:#3a8fb7;
      background:rgba(58,143,183,.22)}
    </style>"""
    return _build(title, _PEN + script, {}, css + rows, hint, width=1200, height=2 * height)


_PEN = """
  running = false;
  const W=600, H=cv.height/2, ink='#203650', grey='#687887', line='#bfccd8';
  const blue='#205e9c', red='#b93446', green='#147661';
  ctx.scale(2,2);
  cv.setAttribute('role','img');
  cv.setAttribute('aria-label',root.querySelector('.ps-title').textContent);
  out.setAttribute('aria-live','polite');
  const fmt=(n,d=2)=>n.toLocaleString('ru-RU',{maximumFractionDigits:d});
  const signed=n=>n>0?'+'+fmt(n):n<0?'−'+fmt(-n):'0';
  const color=q=>q>0?red:q<0?blue:grey;
  const sign=q=>q>0?'+':q<0?'−':'0';
  function clear(){ctx.clearRect(0,0,W,H)}
  function text(s,x,y,size=19,c=ink,bold=false,align='center'){
    ctx.fillStyle=c; ctx.textAlign=align; ctx.textBaseline='middle';
    ctx.font=(bold?'600 ':'')+size+'px system-ui, sans-serif';
    ctx.fillText(s,x,y);
  }
  function seg(x,y,X,Y,c=grey,w=2,dash=[]){
    ctx.beginPath(); ctx.strokeStyle=c; ctx.lineWidth=w; ctx.setLineDash(dash);
    ctx.moveTo(x,y); ctx.lineTo(X,Y); ctx.stroke(); ctx.setLineDash([]);
  }
  function rect(x,y,w,h,fill,border=line){
    ctx.fillStyle=fill; ctx.strokeStyle=border; ctx.lineWidth=1.6;
    ctx.fillRect(x,y,w,h); ctx.strokeRect(x,y,w,h);
  }
  function circle(x,y,r,fill,border=fill,w=1.5){
    ctx.beginPath();ctx.arc(x,y,r,0,2*Math.PI);
    ctx.fillStyle=fill;ctx.fill();ctx.strokeStyle=border;ctx.lineWidth=w;ctx.stroke();
  }
  function charge(x,y,q,r=21){
    circle(x,y,r,color(q)); text(sign(q),x,y-1,r*1.6,'white',true);
  }
  function arrow(x,y,X,Y,c=ink,w=3,tip=10){
    const L=Math.hypot(X-x,Y-y); if(L<0.5)return;
    const dx=(X-x)/L,dy=(Y-y)/L,t=Math.min(tip,L*.55);
    seg(x,y,X-dx*t*.7,Y-dy*t*.7,c,w);
    ctx.fillStyle=c;ctx.beginPath();ctx.moveTo(X,Y);
    ctx.lineTo(X-dx*t-dy*t*.5,Y-dy*t+dx*t*.5);
    ctx.lineTo(X-dx*t+dy*t*.5,Y-dy*t-dx*t*.5);ctx.closePath();ctx.fill();
  }
  function val(name,suffix=''){
    const v=+el(name).value;
    el(name+'-v').textContent=fmt(v)+suffix;
    return v;
  }
  function on(name,action){
    el(name).onclick=()=>{action();draw()};
  }
  function rod(x,y,q){
    rect(x-18,y-53,36,106,q>0?'#ffe9eb':'#e4f0ff',color(q));
    for(let i=-1;i<=1;i++)text(sign(q),x,y+i*32,26,color(q),true);
  }
  function step(){}
"""


def signs():
    """Взаимодействие двух одинаковых заряженных подвесов."""
    return _model("Два шарика на нитях", """
  let a,b;
  function init(){a=1;b=1}
  on('a',()=>a=-a);on('b',()=>b=-b);
  function draw(){
    clear();
    const d=a*b, x1=195-d*43,x2=405+d*43;
    seg(88,31,512,31,ink,5);
    for(const [x,X,q,s] of [[195,x1,a,-d],[405,x2,b,d]]){
      seg(x,31,x,213,line,2,[5,6]);seg(x,31,X,179,grey);
      circle(x,31,5,ink);charge(X,179,q,28);
      arrow(X+32*s,179,X+57*s,179,green,4,14);
    }
    text(d>0?'Отталкивание':'Притяжение',300,243,22,ink,true);
    out.textContent='Левый шарик '+sign(a)+', правый '+sign(b)+'. Расстояние между шариками '+
      (d>0?'больше':'меньше')+' расстояния между точками подвеса.';
  }
""", [_button("a", "Сменить знак слева") + _button("b", "Сменить знак справа")
      + _button("reset", "Заново")],
        "Пунктиром показаны вертикали, стрелками показаны направления электрических сил. Схема качественная.")


def induction():
    """Последовательность операций при индукции и при передаче заряда."""
    return _model("Два металлических шара и заряженная палочка", """
  let q,near,joined,a,b,contact;
  function init(){q=-1; near=false;joined=true;a=0;b=0;contact=false}
  on('sign',()=>q=-q);
  on('near',()=>{near=!near; contact=false});
  on('connect',()=>{
    if(joined){
      if(near){a=-q;b=q}
    }else{a=b=(a+b)/2}
    joined=!joined;
  });
  on('touch',()=>{a=b=q;near=false;contact=true});
  function draw(){
    clear();
    el('near').textContent=near?'Убрать палочку':'Поднести палочку';
    el('sign').textContent='Знак палочки '+sign(q)+' · сменить';
    el('connect').textContent=joined?'Разъединить шары':'Соединить шары';
    // Повторные воздействия на уже заряженную пару требуют отдельной модели.
    el('touch').disabled=!joined||a!==0||b!==0;
    el('near').disabled=!near&&(a!==0||b!==0);
    el('sign').disabled=near;
    if(joined)rect(274,119,124,10,'#b3c4d2',grey);
    if(near)rod(100,124,q);
    const polarized=near&&joined;
    const left=polarized?-q:a,right=polarized?q:b;
    for(const [x,s,label,side] of [[218,left,'А',-1],[454,right,'Б',1]]){
      rect(x-6,181,12,44,'#ecddbc');seg(x-36,225,x+36,225,grey,5);
      circle(x,124,62,'#eef4f9',grey,2);
      text(label,x,124,22,ink,true);
      if(s!==0){
        for(let i=0;i<5;i++){
          const angle=near?(i-2)*.48:2*Math.PI*i/5;
          text(sign(s),x+side*46*Math.cos(angle),124+46*Math.sin(angle),23,color(s),true);
        }
      }
      text(s===0?'нейтрален':s>0?'положительный':'отрицательный',x,28,17,color(s),true);
    }
    text(joined?'Есть контакт между шарами':'Шары разъединены',300,265,19,ink,true);
    out.textContent=contact?'Палочка коснулась шара А, затем её убрали. Заряд передан обоим шарам.':
      near&&!joined&&a===0?'Шары были разделены заранее. Заряд каждого равен нулю, поляризация каждого шара не показана.':
      polarized?'Заряды разделены. Общий заряд пары равен нулю. Проверьте два разных порядка действий.':
      a*b<0?'У каждого шара остался свой заряд. В сумме заряды дают нуль.':
      a!==0?'Шары заряжены одноимённо. Для нового опыта нажмите «Заново».':
      'Суммарный заряд каждого шара равен нулю.';
  }
""", [_button("sign", "Сменить знак") + _button("near", "Поднести палочку")
      + _button("connect", "Разъединить шары"),
      _button("touch", "Коснуться шара А и убрать палочку") + _button("reset", "Заново")],
        "Знаки обозначают избыток заряда. Для каждого опыта возьмите первоначально нейтральную пару.", 294)


def coulomb():
    """Модуль и направление сил для двух покоящихся точечных зарядов."""
    return _model("Закон Кулона", """
  function init(){el('a').value=2;el('b').value=-4;el('r').value=6}
  function draw(){
    clear();
    const a=val('a',' нКл'),b=val('b',' нКл'),r=val('r',' см');
    const F=9e9*Math.abs(a*b)*1e-18/(r*.01)**2*1e6;
    const d=Math.sign(a*b), h=8*r, x1=300-h, x2=300+h;
    for(const [x,q,s,y,n] of [[x1,a,-d,80,'q₁'],[x2,b,d,150,'q₂']]){
      seg(x,112,x,y,line,1.8,[4,3]);
      // Смещённые строки для векторов исключают перекрытие на малых расстояниях.
      if(d!==0)arrow(x,y,x+s*80,y,green,4,12);
      charge(x,114,q,13);
      text(n+' = '+signed(q)+' нКл',x+(n==='q₁'?-55:55),35,18,color(q),true);
      seg(x,168,x,190,grey);
    }
    seg(x1,179,x2,179,grey);
    text('r = '+r+' см',300,201,17);
    text('F = '+fmt(F,3)+' мкН',300,242,24,ink,true);
    out.textContent=(d===0?'Сила равна нулю':d>0?'Отталкивание':'Притяжение')+
      '. На каждый заряд действует сила '+fmt(F,3)+' мкН.';
  }
""", [_slider("a", "q₁", -8, 8, 2, suffix=" нКл") + _slider("b", "q₂", -8, 8, -4, suffix=" нКл"),
      _slider("r", "Расстояние", 2, 24, 6, suffix=" см") + _button("reset", "Заново")],
        "Стрелки над и под осью показывают только направления сил. Их модули приведены в микроньютонах.")


def field():
    """Сложение полей на прямой между двумя зарядами."""
    return _model("Поле в точке A между зарядами", """
  let a,b;
  function init(){a=1;b=1;el('x').value=6}
  on('a',()=>a=-a); on('b',()=>b=b===1?-1:b===-1?0:1);
  function draw(){
    clear();
    const x=val('x',' см'), X=60+40*x;
    const E1=9e9*a*1e-9/(x*.01)**2, E2=-9e9*b*1e-9/((12-x)*.01)**2;
    const scale=172/Math.max(Math.abs(E1),Math.abs(E2),Math.abs(E1+E2));
    seg(60,79,540,79,grey);
    for(let i=0;i<=12;i++){
      seg(60+i*40,72,60+i*40,86,grey);
      text(String(i),60+i*40,111,15,grey);
    }
    charge(60,79,a);if(b)charge(540,79,b);else circle(540,79,6,grey);
    text('A',X,47,19,ink,true);circle(X,79,6,green);
    text('см',575,111,15,grey);
    for(const [v,y,t,c] of [[E1,152,'E₁',color(a)],[E2,198,'E₂',color(b)],[E1+E2,244,'E',green]]){
      text(t,40,y,20,c,true);seg(300,y-10,300,y+10,line);
      if(v)arrow(300,y,300+scale*v,y,c,4,12);else text('0',300,y,18,c,true);
      text(fmt(Math.abs(v),0),583,y,17,c,true,'right');
    }
    text('Н/Кл',580,137,13,grey,false,'right');
    out.textContent='Слева '+signed(a)+' нКл. '+(b?'Справа '+signed(b)+' нКл. ':'Правый заряд удалён. ')+
      (E1+E2===0?'В точке A поле равно нулю.':'Поле направлено '+(E1+E2>0?'вправо':'влево')+
       ', модуль '+fmt(Math.abs(E1+E2),1)+' Н/Кл.');
  }
""", [_slider("x", "От левого заряда до A", 2, 10, 6, suffix=" см"),
      _button("a", "Сменить знак слева") + _button("b", "Справа + / − / убрать") + _button("reset", "Заново")],
        "В каждой строке указан модуль. Масштаб трёх стрелок общий и меняется при переносе точки.", 275)


def atom():
    """Подсчёт суммарного заряда ядра и электронной оболочки."""
    return _model("Заряд атома и иона", """
  const names=['','Водород','Гелий','Литий','Бериллий','Бор','Углерод','Азот','Кислород','Фтор','Неон'];
  function init(){el('z').value=8;el('n').value=8}
  on('neutral',()=>el('n').value=el('z').value);
  function draw(){
    clear();
    const z=val('z'),n=val('n'),q=z-n;
    circle(146,133,109,'#eff6fc',line);
    circle(146,133,40,'#fae3e7',red);text('+'+z+'e',146,133,21,red,true);
    for(let i=0;i<n;i++){
      const phi=2*Math.PI*i/n-Math.PI/2;
      charge(146+83*Math.cos(phi),133+83*Math.sin(phi),-1,12);
    }
    text(names[z],416,44,23,ink,true);
    text('Ядро',285,94,18,ink,false,'left');text('+'+z+'e',548,94,20,red,true,'right');
    text('Электроны',285,131,18,ink,false,'left');text(signed(-n)+'e',548,131,20,blue,true,'right');
    seg(285,159,548,159,line);
    text('Заряд',285,191,20,ink,true,'left');text(q?signed(q)+'e':'0',548,191,23,color(q),true,'right');
    out.textContent=(q===0?'Нейтральный атом':q>0?'Положительный заряд':'Отрицательный заряд')+
       '. Суммарный заряд '+(q===0?'0':signed(q*1.6)+' · 10⁻¹⁹')+' Кл.';
  }
""", [_slider("z", "Протоны", 1, 10, 8) + _slider("n", "Электроны", 0, 12, 8),
      _button("neutral", "Нейтральный атом") + _button("reset", "Заново")],
        "Это схема для счёта. Положения электронов условны. Не всякий набор частиц образует устойчивый ион.")


def sharing():
    """Два одинаковых проводящих шара вдали от других заряженных тел."""
    return _model("Перераспределение заряда", """
  let joined;
  function init(){joined=false;el('a').value=6;el('b').value=-2}
  on('join',()=>joined=true);
  for(const name of ['a','b'])el(name).oninput=()=>{joined=false};
  function draw(){
    clear();
    const a=val('a',' нКл'),b=val('b',' нКл'),m=(a+b)/2;
    const left=joined?m:a,right=joined?m:b;
    text(joined?'После соприкосновения и разделения':'До соприкосновения',300,31,20,ink,true);
    for(const [x,v,k] of [[160,left,'А'],[440,right,'Б']]){
      circle(x,131,63,'#eef4f9',color(v),3);
      text(k,x,107,18,ink,true);
      text(signed(v)+' нКл',x,147,21,color(v),true);
    }
    if(joined&&a!==b){
      const d=Math.sign(a-b);
      arrow(300+58*d,131,300-58*d,131,blue,3,11);text('электроны',300,108,16,blue);
    }
    text('Общий заряд   '+signed(a+b)+' нКл',300,235,21,green,true);
    out.textContent=joined?'На каждом шаре '+signed(m)+' нКл. '+(a===b?'Переноса заряда не было.':
        'При контакте электроны перешли с шара '+(a>b?'Б на А.':'А на Б.')):
        'Задайте начальные заряды. Предскажите результат и проверьте его.';
    el('join').disabled=joined;
  }
""", [_slider("a", "А", -8, 8, 6, suffix=" нКл") + _slider("b", "Б", -8, 8, -2, suffix=" нКл"),
      _button("join", "Соприкоснуть и разделить") + _button("reset", "Заново")],
        "При изменении начальных зарядов опыт начинается заново. Внешнее поле отсутствует.")


def drift():
    """Перенос заряда через сечение. Каждый шаг доступен и без анимации."""
    return _model("Движение электронов в участке металлического проводника", """
  let field, particles, L, R, ticks, seed;
  function init(){
    field=0; L=R=ticks=0; seed=19;
    particles=Array.from({length:60},(_,i)=>({x:18+36*(i%15),y:88+28*Math.floor(i/15)}));
  }
  function advance(){
    for(const p of particles){
      // Одинаковая последовательность случайных смещений для сравнения серий.
      seed=(seed*16807)%2147483647;
      const x=p.x+(seed%2===0?9:-9)-4*field;
      if(p.x<270&&x>=270)R++;
      if(p.x>=270&&x<270)L++;
      p.x=(x+540)%540;
    }
    ticks++;
  }
  on('next',advance);
  on('series',()=>{for(let i=0;i<50;i++)advance()});
  on('direction',()=>{const f=field===0?1:field===1?-1:0;init();field=f});
  function draw(){
    clear();
    rect(30,67,540,126,'#eaf3fa');
    seg(300,54,300,206,green,2,[5,4]);
    const tracked=particles[22];
    for(const p of particles)if(p!==tracked)charge(p.x+30,p.y,-1,6.6);
    circle(tracked.x+30,tracked.y,9.5,'#fff','#e28500',3);
    charge(tracked.x+30,tracked.y,-1,6.6);
    if(field){
      text('Поле и ток',130,28,18,ink,true);
      arrow(300-72*field,28,300+72*field,28,red,4);
      text('Дрейф электронов',136,236,18,ink,true);
      arrow(300+72*field,236,300-72*field,236,blue,4);
    }else{
      text('Без внешнего поля',300,28,20,ink,true);
      text('Беспорядочное движение',300,236,18,ink,true);
    }
    out.textContent='Шагов '+ticks+'. Через сечение влево прошло '+L+', вправо '+R+
      '. Разность (влево минус вправо) '+signed(L-R)+'.';
  }
""", [_button("direction", "Поле вправо / влево / выключить"),
      _button("next", "Один шаг") + _button("series", "50 шагов") + _button("reset", "Заново")],
        "При смене поля счёт начинается заново. Частицы, вышедшие с одного края, появляются с другого.")


def effects():
    """Три независимых опыта с током одного и того же модуля."""
    return _model("Что меняется при перемене направления тока", """
  let d;
  function init(){d=1;el('seconds').value=30}
  on('reverse',()=>d=-d);
  function draw(){
    clear();
    const t=val('seconds',' с'),delta=21*t/(4200*.05);
    const s=t>0?d:0;
    for(const [x,name] of [[100,'Нагревание'],[300,'Электролиз'],[500,'Компас']])
      text(name,x,28,19,ink,true);
    seg(196,13,196,251,line,1);seg(404,13,404,251,line,1);
    // Вода получает 21 Дж в секунду, потерями пренебрегаем.
    rect(38,99,124,94,'#d7edfc',blue);
    rect(91,58,18,109,'white',grey);
    rect(95,154-delta*14,10,delta*14+13,red,red);
    circle(100,166,11,red);
    text(fmt(20+delta,1)+' °C',100,224,21,red,true);
    // Осадок показан с сильным увеличением. Массу здесь не определяем.
    rect(221,99,158,94,'#c9e7f8',blue);
    for(const side of [-1,1]){
      const x=300+side*51, q=side*d;
      rect(x-7,80,14,97,'#c47540','#8a4c26');
      text(sign(q),x,62,24,color(q),true);
      if(q<0&&t>0)rect(x+(side<0?7:-7-t*.34),103,t*.34,74,'#e69652','#af5a26');
    }
    text(!t?'До включения':d>0?'Медь слева':'Медь справа',300,224,18,ink,true);
    circle(500,129,66,'white',grey);
    seg(500,68,500,190,line,2,[4,4]);
    const theta=s*.63;
    text('N',500+78*Math.sin(theta),129-78*Math.cos(theta),16,blue,true);
    arrow(500,129,500+53*Math.sin(theta),129-53*Math.cos(theta),blue,6,15);
    arrow(500,129,500-53*Math.sin(theta),129+53*Math.cos(theta),red,6,15);
    circle(500,129,5,ink);
    text(!s?'До включения':s>0?'Вправо':'Влево',500,224,18,ink,true);
    out.textContent=t===0?'Начало опыта. Ток ещё не включён.':
      'Вода получила '+(21*t)+' Дж. Медь осаждается на отрицательном электроде. Отклонение стрелки условное.';
  }
""", [_slider("seconds", "Время", 0, 60, 30, step=5, suffix=" с"),
      _button("reverse", "Повторить с обратным направлением тока") + _button("reset", "Заново")],
        "Показаны три отдельных опыта. При смене направления каждый опыт повторяется с исходного состояния.")


def polarization():
    """Различие свободных и связанных зарядов в неоднородном поле."""
    return _model("Проводник и диэлектрик в поле заряженной палочки", """
  let q;
  function init(){q=-1;el('gap').value=2}
  on('sign',()=>q=-q);
  function draw(){
    clear();
    const gap=val('gap'),x=212-gap*28;
    const count=Math.max(1,7-gap);
    for(const [y,label] of [[93,'Проводник'],[257,'Диэлектрик']]){
      text(label,400,y-68,19,ink,true);
      rod(x,y,q);
      rect(230,y-53,340,106,y===93?'#edf3fa':'#fdf4e6',grey);
    }
    for(let i=0;i<count;i++){
      const y=93+(i-(count-1)/2)*17;
      text(sign(-q),245,y,20,color(-q),true);
      text(sign(q),555,y,20,color(q),true);
    }
    text('Свободные заряды',400,80,17,ink);
    text('перераспределились',400,105,17,ink);
    for(let i=0;i<5;i++){
      const X=266+i*67,shift=4+10/(1+.17*gap+i*.7);
      for(const y of [233,281]){
        circle(X,y,22,'#fffdf9','#d6c6aa');
        for(const s of [-1,1])text(sign(q*s),X+s*shift,y,17,color(q*s),true);
      }
    }
    out.textContent='Ближняя сторона каждого тела заряжена '+(q>0?'отрицательно':'положительно')+
       '. Полный заряд каждого тела равен нулю.';
  }
""", [_slider("gap", "Расстояние, усл. ед.", 1, 6, 2),
      _button("sign", "Сменить знак палочки") + _button("reset", "Заново")],
        "Два независимых опыта. Внизу показано смещение зарядов внутри частиц. Смещения увеличены.", 338)

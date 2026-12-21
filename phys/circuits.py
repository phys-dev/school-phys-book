"""Модели цепей постоянного тока. В расчётах используются идеальные приборы."""

from .electric import _button, _model
from .sim import _slider

_RESET = _button("reset", "Заново")
_SWITCH = _button("key", "Замкнуть ключ")
_U = _slider("u", "Напряжение", 1, 6, 3, suffix=" В")


def _resistor(name, label, value):
    return _slider(name, label, 5, 60, value, step=5, suffix=" Ом")


_DRAW = """
  function wire(x,y,X,Y){seg(x,y,X,Y,ink,2.7)}
  function node(x,y){circle(x,y,4,ink)}
  function resistor(x,y,t,w=86){
    rect(x-w/2,y-14,w,28,'#e6f0fa',blue);
    text(t,x,y,17,blue,true);
  }
  function meter(x,y,letter){
    circle(x,y,19,'white',green,2.5);
    text(letter,x,y,20,green,true);
  }
  function cell(x,y,v){
    rect(x-11,y-22,22,44,'#fbfcfd','#fbfcfd');
    wire(x-12,y,x-7,y);wire(x+7,y,x+12,y);
    seg(x-7,y-23,x-7,y+23,ink,3);seg(x+7,y-12,x+7,y+12,ink,5);
    text('+',x-24,y-17,20,red,true);text('−',x+24,y-17,20,blue,true);
    if(v)text(v,x,y+39,17,ink,true);
  }
  function key(x,y,closed){
    rect(x-21,y-4,42,8,'#fbfcfd','#fbfcfd');
    seg(x-20,y,x+20,closed?y:y-24,closed?green:ink,3);
    node(x-20,y);node(x+20,y);
    el('key').textContent=closed?'Разомкнуть ключ':'Замкнуть ключ';
  }
  function loopPath(x,y,X,Y){
    wire(x,y,X,y);wire(X,y,X,Y);wire(X,Y,x,Y);wire(x,Y,x,y);
  }
  function value(t,x,y){text(t,x,y,20,green,true)}
"""


def carriers():
    """Условные перемещения носителей вдоль электрического поля и против него."""
    return _model("Носители тока в разных средах", """
  let medium,field,phase;
  function init(){medium=0;field=1;phase=0}
  on('medium',()=>{medium=(medium+1)%3;phase=0});
  on('field',()=>{field=field===1?-1:field===-1?0:1;phase=0});
  on('advance',()=>phase++);
  function draw(){
    clear();
    text(['Металл','Электролит','Ионизированный газ'][medium],300,24,21,ink,true);
    rect(28,85,544,126,'#f1f5fb');
    if(field)arrow(300-73*field,58,300+73*field,58,green,4);
    text(field?'Поле и ток':'Поле выключено',field?132:300,58,18,green,true);
    for(let i=0;i<8;i++){
      const x=69+66*i;
      if(!medium)charge(x,120,1,13);
      else charge(51+((x-51+phase*field*11)%528+528)%528,120,1,13);
      const n=medium===1?11:22;
      charge(51+((x-51-phase*field*n)%528+528)%528,176,-1,12);
    }
    text(['Ионы решётки и электроны','Положительные и отрицательные ионы',
          'Положительные ионы и электроны'][medium],300,241,18,ink,true);
    const dir=field>0?'вправо':'влево',inv=field>0?'влево':'вправо';
    out.textContent=field?(['Ионы колеблются около узлов решётки. Электроны смещаются '+inv+'.',
      'Положительные ионы движутся '+dir+', отрицательные '+inv+'.',
      'Положительные ионы движутся '+dir+', электроны '+inv+'.'][medium])+
      ' Ток направлен '+dir+'.':'Направленного движения нет. Тепловое движение сохраняется.';
  }
""", [_button("medium", "Сменить среду") + _button("field", "Поле вправо / влево / выключить"),
      _button("advance", "Шаг") + _RESET],
        "Показан дрейф в участке среды. Тепловое движение не изображено. Частицы за границей заменяются входящими.")


def circuit():
    """Поиск разрыва в простейшей цепи."""
    return _model("Источник, ключ, провода и лампа", _DRAW + """
  let closed,broken,burnt;
  function init(){closed=broken=burnt=false}
  on('key',()=>closed=!closed);on('wire',()=>broken=!broken);on('lamp',()=>burnt=!burnt);
  function draw(){
    clear();
    const lit=closed&&!broken&&!burnt;
    loopPath(82,73,518,195);cell(300,195,'1,5 В');key(185,73,closed);
    text('Ключ',185,25,18);
    if(broken){rect(510,116,16,36,'#fbfcfd','#fbfcfd');node(518,116);node(518,152)}
    el('wire').textContent=broken?'Восстановить провод':'Разорвать провод';
    el('lamp').textContent=burnt?'Поставить исправную лампу':'Поставить перегоревшую лампу';
    if(lit)circle(390,73,41,'#fbecc2');
    circle(390,73,25,lit?'#ffda67':'white',ink,2.5);
    seg(373,56,407,90,ink,2);seg(373,90,407,56,ink,2);
    if(burnt){circle(390,73,12,'white');text('×',390,73,21,red,true)}
    if(lit)arrow(227,73,305,73,green,4);
    text(lit?'Лампа светится':'Лампа не светится',300,138,20,lit?green:ink,true);
    out.textContent=[closed?'Ключ замкнут':'Ключ разомкнут',broken?'разрыв провода':'провод цел',
        burnt?'нить перегорела':'нить цела'].join(', ')+'.';
  }
""", [_SWITCH + _button("wire", "Разорвать провод"), _button("lamp", "Сменить лампу") + _RESET],
        "Замените лампу, проверьте провод и ключ. Для свечения лампы нужен замкнутый путь через её нить.")


def _instrument(volts):
    mode = "true" if volts else "false"
    return _model("Измерение напряжения" if volts else "Измерение силы тока",
        _DRAW + "  const volts=" + mode + ";\n" + """
  let closed,position;
  function init(){closed=false;position=0;el('r').value=20}
  on('key',()=>closed=!closed);
  on('position',()=>position=(position+1)%(volts?3:2));
  function draw(){
    clear();
    const r=val('r',' Ом'),I=closed?3/(r+10):0;
    const readings=[10*I,r*I,3], unit=volts?'В':'А',v=volts?readings[position]:I;
    loopPath(47,111,553,199);key(474,199,closed);cell(262,199,'3 В');
    resistor(188,111,'10 Ом');resistor(414,111,r+' Ом');
    arrow(442,79,406,106,ink,2.4,8);
    if(volts){
      const [x,X,y,Y]=[[126,250,111,42],[352,476,111,42],[189,335,199,272]][position];
      wire(x,y,x,Y);wire(x,Y,X,Y);wire(X,Y,X,y);node(x,y);node(X,y);meter((x+X)/2,Y,'V');
      text('+',(x+X)/2-28,Y-16,15,red,true);
    }else{
      const x=position?281:96;
      meter(x,111,'A');text('+',x-25,89,17,red,true);
    }
    text(volts?['На резисторе','На реостате','На источнике'][position]:
      ['До резистора','После резистора'][position],300,155,19,ink,true);
    const max=volts?3:.3, y=volts?339:289;
    seg(65,y,535,y,grey);
    for(let i=0;i<=30;i++){
      const x=65+470*i/30;
      seg(x,y,x,y+(i%5===0?13:7),grey,1.3);
      if(i%5===0)text(fmt(i*max/30),x,y+29,16,ink);
    }
    const p=65+470*v/max;
    arrow(p,y-32,p,y,red,4);
    value(fmt(v,3)+' '+unit,300,y+63);
    out.textContent=(closed?'Ключ замкнут. ':'Ключ разомкнут. ')+
      'Показание прибора '+fmt(v,3)+' '+unit+'. Цена деления '+fmt(max/30)+' '+unit+'.';
  }
""", [_slider("r", "Реостат", 0, 20, 20, suffix=" Ом"),
      _SWITCH + _button("position", "Переставить прибор") + _RESET],
        "В модели переключение мгновенное. В классе изменяйте схему только при отключённом источнике.",
        424 if volts else 374)


def ammeter():
    return _instrument(False)


def voltmeter():
    return _instrument(True)


def wire():
    return _model("Сопротивление однородной проволоки", """
  let material;
  function init(){material=2;el('l').value=2;el('s').value=.4}
  on('metal',()=>material=(material+1)%4);
  function draw(){
    clear();
    const l=val('l',' м'),s=val('s',' мм²');
    const rho=[.017,.028,.4,1.1][material],R=rho*l/s;
    const name=['Медь','Алюминий','Никелин','Нихром'][material];
    const x=31+104*l,d=44*Math.sqrt(s),c=['#b86132','#9eb4c1','#6b7c8e','#5b6969'][material];
    text(name+'     ρ = '+fmt(rho,3)+' Ом·мм²/м',300,32,20,ink,true);
    rect(31,119-d/2,x-31,d,c,c);
    seg(31,74,x,74);seg(31,67,31,81);seg(x,67,x,81);
    text(fmt(l)+' м',(31+x)/2,172,18);
    circle(521,119,51*Math.sqrt(s),c);
    text('Сечение',521,62,16);
    text(fmt(s)+' мм²',521,191,17);
    text('R = '+fmt(R,5)+' Ом',300,230,23,green,true);
    out.textContent='При одной и той же температуре сопротивление равно '+fmt(R,5)+' Ом.';
  }
""", [_slider("l", "Длина", .5, 4, 2, step=.5, suffix=" м"),
      _slider("s", "Площадь сечения", .1, 1, .4, step=.1, suffix=" мм²"),
      _button("metal", "Сменить материал") + _RESET],
        "Длина и поперечные размеры показаны в разных масштабах. Толщина пропорциональна квадратному корню из площади.")


def ohm():
    return _model("Закон Ома для участка цепи", """
  let fixedU;
  function init(){fixedU=false;el('u').value=3;el('r').value=20}
  on('graph',()=>fixedU=!fixedU);
  function draw(){
    clear();
    const u=val('u',' В'),r=val('r',' Ом'),I=u/r;
    const x=t=>80+440*(fixedU?(t-10)/50:t/6), y=i=>260-325*i;
    const f=t=>fixedU?u/t:t/r;
    for(let j=0;j<=6;j++){
      seg(80,y(j/10),520,y(j/10),line,1);text(fmt(j/10),53,y(j/10),16);
    }
    for(let j=fixedU?10:0;j<=(fixedU?60:6);j+=fixedU?10:1){
      seg(x(j),65,x(j),260,line,1);text(j,x(j),281,16);
    }
    arrow(80,260,555,260,ink,2);arrow(80,260,80,40,ink,2);
    text('I, А',40,32,18,ink,true);text(fixedU?'R, Ом':'U, В',550,309,17,ink,true);
    text(fixedU?'U = '+fmt(u)+' В':'R = '+r+' Ом',300,30,20,ink,true);
    const t0=fixedU?10:0, dt=fixedU ? .5 : .06;
    for(let j=0;j<100;j++){
      const t=t0+j*dt;seg(x(t),y(f(t)),x(t+dt),y(f(t+dt)),blue,3);
    }
    const X=x(fixedU?r:u);
    seg(X,260,X,y(I),red,1.7,[5,4]);seg(80,y(I),X,y(I),red,1.7,[5,4]);circle(X,y(I),6,red);
    text('I = '+fmt(I,4)+' А',300,316,21,green,true);
    el('graph').textContent=fixedU?'Показать I(U)':'Показать I(R)';
    out.textContent='Сила тока '+fmt(I*1000,2)+' мА. '+(fixedU?'Напряжение постоянно вдоль кривой.':'Сопротивление постоянно вдоль прямой.');
  }
""", [_slider("u", "Напряжение", 0, 6, 3, step=.5, suffix=" В"),
      _slider("r", "Сопротивление", 10, 60, 20, step=5, suffix=" Ом"),
      _button("graph", "Показать I(R)") + _RESET],
        "Красная точка соответствует выбранной паре значений. Температуру резистора считаем постоянной.", 349)


def _pair(kind):
    """Общая схема для сравнения соединений и двух лабораторных работ."""
    labels = {"both": "Два вида соединения", "series": "Напряжения на резисторах",
              "parallel": "Токи в ветвях и в общей цепи"}
    controls = [_U + _SWITCH, _resistor("a", "R₁", 10 if kind == "series" else 30)
                + _resistor("b", "R₂", {"series": 20, "parallel": 60, "both": 30}[kind]),
                (_button("type", "Сменить соединение") if kind == "both" else
                 _button("place", "Переставить прибор")) + _RESET]
    return _model(labels[kind], _DRAW + f'  const mode="{kind}";\n' + """
  let closed,parallel,place;
  function init(){
    closed=true;parallel=mode==='parallel';place=0;
    for(const n of ['u','a','b'])el(n).value=el(n).defaultValue;
  }
  on('key',()=>closed=!closed);
  if(el('type'))on('type',()=>parallel=!parallel);
  if(el('place'))on('place',()=>place=(place+1)%3);
  function draw(){
    clear();
    const u=val('u',' В'),a=val('a',' Ом'),b=val('b',' Ом'),U=closed?u:0;
    const r=parallel?a*b/(a+b):a+b,I=U/r;
    const i1=parallel?U/a:I,i2=parallel?U/b:I,v1=i1*a,v2=i2*b;
    const A='R₁   '+a+' Ом',B='R₂   '+b+' Ом';
    const y=parallel?119:142;
    wire(45,y,45,230);wire(555,y,555,230);wire(45,230,555,230);
    cell(263,230,u+' В');key(453,230,closed);
    if(parallel){
      wire(45,y,149,y);wire(451,y,555,y);
      loopPath(149,66,451,172);node(149,y);node(451,y);
      resistor(314,66,A,120);resistor(314,172,B,120);
      if(mode==='parallel'){
        const [x,Y]=[[205,66],[205,172],[95,119]][place];meter(x,Y,'A');text('+',x-24,Y-22,16,red,true);
      }
    }else{
      wire(45,y,555,y);resistor(189,y,A,125);resistor(411,y,B,125);node(300,y);
      if(mode==='series'){
        const [x,X]=[[80,300],[300,520],[80,520]][place];
        wire(x,142,x,66);wire(x,66,X,66);wire(X,66,X,142);
        node(x,142);node(X,142);meter((x+X)/2,66,'V');text('+',(x+X)/2-25,46,16,red,true);
      }
    }
    text(parallel?'Параллельное соединение':'Последовательное соединение',300,22,20,ink,true);
    if(mode==='both'){
      value('R = '+fmt(r,3)+' Ом      I = '+fmt(I*1000,2)+' мА',300,313);
    }else{
      const volts=mode==='series',read=volts?[v1,v2,U][place]:[i1,i2,I][place]*1000;
      value((volts?['U₁','U₂','U']:['I₁','I₂','I'])[place]+' = '+fmt(read,3)+(volts?' В':' мА'),300,313);
    }
    out.textContent=mode==='both'?'U₁ = '+fmt(v1,3)+' В, U₂ = '+fmt(v2,3)+' В. I₁ = '+fmt(1000*i1,2)+
      ' мА, I₂ = '+fmt(1000*i2,2)+' мА.':(closed?'Ключ замкнут. ':'Ключ разомкнут. ')+
      ['Измерение на первом резисторе.','Измерение на втором резисторе.','Измерение для всего участка.'][place]+
      ' Показание '+(mode==='series'?fmt([v1,v2,U][place],3)+' В':fmt(1000*[i1,i2,I][place],3)+' мА')+'.';
  }
""", controls, "Приборы и провода идеальны. Менять соединения в реальном опыте можно только при отключённом питании.", 343)


def connection():
    return _pair("both")


def series():
    return _pair("series")


def parallel():
    return _pair("parallel")


def mixed():
    return _model("Смешанное соединение трёх резисторов", _DRAW + """
  let second;
  function init(){second=false;for(const n of ['u','a','b','c'])el(n).value=el(n).defaultValue}
  on('type',()=>second=!second);
  function draw(){
    clear();
    const u=val('u',' В'),a=val('a',' Ом'),b=val('b',' Ом'),c=val('c',' Ом');
    const r=second?1/(1/(a+b)+1/c):a*b/(a+b)+c,I=u/r;
    const currents=second?[u/(a+b),u/(a+b),u/c]:[I*b/(a+b),I*a/(a+b),I];
    const R=[a,b,c],symbol=['R₁','R₂','R₃'];
    const label=j=>symbol[j]+'  '+R[j]+' Ом';
    const right=second?494:309;
    text(second?'Б. Цепочка из двух резисторов и резистор R₃':'А. Разветвлённый участок и резистор R₃',300,25,18,ink,true);
    wire(45,124,45,226);wire(555,124,555,226);wire(45,226,555,226);
    cell(300,226,u+' В');wire(45,124,106,124);wire(right,124,555,124);
    loopPath(106,73,right,175);node(106,124);node(right,124);
    resistor(204,73,label(0),114);
    if(second){resistor(390,73,label(1),114);resistor(300,175,label(2),114)}
    else{resistor(204,175,label(1),114);resistor(433,124,label(2),114)}
    value('R = '+fmt(r,3)+' Ом       I = '+fmt(1000*I,2)+' мА',300,299);
    for(let j=0;j<3;j++){
      text(symbol[j],100+j*200,340,18,blue,true);
      text(fmt(currents[j]*1000,2)+' мА',100+j*200,368,17,ink);
      text(fmt(currents[j]*R[j],3)+' В',100+j*200,393,17,ink);
    }
    out.textContent=(second?'Б. Ветвь R₁ и R₂ включена параллельно R₃.':'А. Пара R₁ и R₂ включена последовательно с R₃.')+
      ' Сопротивление цепи '+fmt(r,3)+' Ом.';
  }
""", [_U + _button("type", "Схема А / Б"), _resistor("a", "R₁", 30) + _resistor("b", "R₂", 30),
      _resistor("c", "R₃", 30) + _RESET],
        "Внизу указаны ток и напряжение для каждого резистора. При смене схемы сохраняются номиналы.", 419)


def power():
    return _model("Мощность резистора и работа тока", _DRAW + """
  function init(){for(const n of ['u','r','t'])el(n).value=el(n).defaultValue}
  function draw(){
    clear();
    const u=val('u',' В'),r=val('r',' Ом'),t=val('t',' с'),i=u/r,p=u*i,A=t*p;
    value('I = '+fmt(i*1000,2)+' мА      P = '+fmt(p,3)+' Вт',300,28);
    const top=Math.max(1,Math.ceil(300*p)),x=n=>76+n*1.52,y=n=>235-158*n/top;
    for(let j=0;j<=4;j++){
      seg(76,y(top*j/4),532,y(top*j/4),line,1);text(fmt(top*j/4),44,y(top*j/4),15);
    }
    for(let j=0;j<=300;j+=60){
      seg(x(j),77,x(j),235,line,1);text(j,x(j),256,16);
    }
    arrow(76,235,560,235,ink,2);arrow(76,235,76,51,ink,2);
    text('A, Дж',44,48,16,ink,true);text('t, с',564,258,16,ink,true);
    seg(76,235,x(300),y(300*p),blue,3);
    seg(x(t),235,x(t),y(A),red,1.8,[4,3]);circle(x(t),y(A),6,red);
    value('A = Q = '+fmt(A,3)+' Дж',300,297);
    out.textContent='За '+t+' с ток совершает работу '+fmt(A,3)+' Дж. Тепловая мощность '+fmt(p,3)+' Вт.';
  }
""", [_U + _resistor("r", "R", 30), _slider("t", "Время", 0, 300, 60, step=10, suffix=" с") + _RESET],
        "Вся работа тока в резисторе переходит в теплоту. При изменении мощности масштаб оси работы подстраивается.", 322)


def home():
    return _model("Нагрузка на одну линию сети", """
  const watts=[2000,2000,10,1500], names=['Утюг','Чайник','Лампа','Обогреватель'];
  let active;
  function init(){active=[false,true,true,false]}
  for(let j=0;j<4;j++)on('s'+j,()=>active[j]=!active[j]);
  function draw(){
    clear();
    const p=watts.reduce((s,n,j)=>s+(active[j]?n:0),0),i=p/230,limit=16;
    text('230 В       Номинальный ток автомата 16 А',300,26,19,ink,true);
    for(let j=0;j<4;j++){
      const x=86+143*j;
      const c=active[j]?green:grey;
      rect(x-65,60,130,74,active[j]?'#e1f4ef':'#f1f3f5',c);
      text(names[j],x,80,16,c,true);text(watts[j]+' Вт',x,112,17,c);
      el('s'+j).setAttribute('aria-pressed',String(active[j]));
    }
    rect(35,181,530,24,'#edf0f3');
    if(i>0)rect(35,181,530*i/25,24,i>limit?red:green,i>limit?red:green);
    const x=35+530*limit/25;
    seg(x,167,x,219,ink,3);text('16 А',x,155,16,ink,true);
    text('0',35,224,16);text('25 А',550,225,16);
    text(fmt(p)+' Вт       '+fmt(i)+' А',300,264,22,i>limit?red:green,true);
    out.textContent='Расчётный ток '+fmt(i)+' А. '+(i>limit?'Перегрузка. Номинал превышен на '+fmt(i-limit)+' А.':
      'Расчётное значение не превышает номинал автомата.');
  }
""", ["".join(_button("s"+str(i), name) for i, name in enumerate(
          ["Утюг", "Чайник", "Лампа", "Обогреватель"])) + _RESET],
        "Учебный расчёт при постоянной мощности активных нагрузок. Время срабатывания защиты здесь не определяется. Опыт проводят только на модели.", 299)

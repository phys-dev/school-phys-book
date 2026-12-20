"""Магнитные явления. Векторные схемы и модели для учебных опытов."""

from .electric import _button, _model
from .sim import _slider

_RESET = _button("reset", "Заново")
_MAG = """
  const rad=Math.PI/180;
  function bar(x,y,w,h,nLeft){
    for(let i=0;i<2;i++){
      const n=(i===0)===nLeft,c=n?blue:red;
      rect(x+i*w/2,y,w/2,h,c,c);
      text(n?'N':'S',x+(i+.5)*w/2,y+h/2,21,'white',true);
    }
  }
  function needle(x,y,dx,dy,r=35){
    const norm=Math.hypot(dx,dy);
    circle(x,y,r,'#ffffff',grey,2);
    if(norm<1e-10){text('?',x,y,r*.9,ink,true);return}
    const ux=dx/norm,uy=dy/norm;
    for(let s of [-1,1]){
      const t=r*.83*s;
      ctx.fillStyle=s===1?blue:red;ctx.beginPath();
      ctx.moveTo(x+t*ux,y+t*uy);ctx.lineTo(x-r*.16*uy,y+r*.16*ux);
      ctx.lineTo(x+r*.16*uy,y-r*.16*ux);ctx.closePath();ctx.fill();
    }
    circle(x,y,r*.08,ink);
  }
  function current(x,y,i){
    circle(x,y,22,'white',ink,3);
    if(i===1)circle(x,y,6,ink);
    if(i===-1){seg(x-11,y-11,x+11,y+11,ink,3);seg(x-11,y+11,x+11,y-11,ink,3)}
    if(i===0)text('0',x,y,20);
  }
"""


def magnets():
    return _model("Взаимодействие двух магнитов", _MAG + """
  let a,b;
  function init(){a=true;b=true;el('d').value=3}
  on('a',()=>a=!a);on('b',()=>b=!b);
  function draw(){
    clear();
    const d=val('d'),gap=17+15*d, x=300-gap/2-88,X=600-x;
    const s=a===b?1:-1;
    text('Левый магнит',x,41,18);text('Правый магнит',X,41,18);
    bar(x-88,80,176,58,a);bar(X-88,80,176,58,b);
    arrow(x,175,x+65*s,175,green,4,12);arrow(X,175,X-65*s,175,green,4,12);
    text(s===1?'Притяжение':'Отталкивание',300,225,22,ink,true);
    out.textContent='Друг к другу обращены полюса '+(a?'S':'N')+' и '+(b?'N':'S')+
      '. '+(s===1?'Магниты притягиваются.':'Магниты отталкиваются.');
  }
""", [_button("a", "Перевернуть левый") + _button("b", "Перевернуть правый"),
      _slider("d", "Зазор, усл. ед.", 1, 8, 3) + _RESET],
        "Стрелки показывают только направления сил. Для каждого положения сравните четыре сочетания полюсов.", 253)


def compass():
    """Внешнее поле полосового магнита в приближении двух полюсов и поле Земли."""
    return _model("Компас в магнитном поле", _MAG + """
  let nLeft,earth,magnet;
  function init(){nLeft=true;earth=false;magnet=true;el('x').value=0;el('y').value=4}
  on('flip',()=>nLeft=!nLeft);on('earth',()=>earth=!earth);on('magnet',()=>magnet=!magnet);
  function field(x,y){
    let u=0,v=earth ? .055 : 0;
    if(magnet)for(const p of [-3,3]){
      const dx=x-p, d=Math.hypot(dx,y),q=(p<0)===nLeft?1:-1;
      if(d<.01)continue;
      u+=q*dx/d**3;v+=q*y/d**3;
    }
    return [u,v];
  }
  function draw(){
    clear();
    const x=val('x'),y=val('y'),X=300+25*x,Y=198-25*y;
    const inside=magnet&&Math.abs(x)<=3&&Math.abs(y)<=1;
    el('flip').disabled=!magnet;
    el('earth').textContent=earth?'Убрать поле Земли':'Добавить поле Земли';
    el('magnet').textContent=magnet?'Убрать магнит':'Вернуть магнит';
    text(earth?'Поле Земли включено, север вверху':'Поле Земли выключено',300,20,18,ink,true);
    for(let ix=-10;ix<=10;ix+=2)for(let iy=-6;iy<=6;iy+=2){
      if(magnet&&Math.abs(ix)<=3&&iy===0)continue;
      const [u,v]=field(ix,iy), d=Math.hypot(u,v);
      if(d<1e-10)continue;
      const a=300+25*ix,b=198-25*iy,dx=12*u/d,dy=-12*v/d;
      arrow(a-dx,b-dy,a+dx,b+dy,'#7590a6',1.8,7);
    }
    if(magnet)bar(218,175,164,46,nLeft);
    if(inside){
      text('Выберите точку вне магнита',300,385,18,blue,true);
      out.textContent='Внутри магнита компас разместить нельзя. Измените координату x или y.';return;
    }
    const [u,v]=field(x,y),angle=(Math.atan2(u,v)/rad+360)%360;
    needle(X,Y,u,-v,26);
    const msg=Math.hypot(u,v)<1e-10?'У поля нет выделенного направления':
      'Угол от направления вверх по часовой стрелке '+fmt(angle,1)+'°';
    text(msg,300,385,17,green,true);
    out.textContent='x = '+x+', y = '+y+'. '+msg+'.';
  }
""",
        [_slider("x", "x", -10, 10, 0) + _slider("y", "y", -6, 6, 4),
         _button("flip", "Перевернуть магнит") + _button("magnet", "Убрать магнит"),
         _button("earth", "Добавить поле Земли") + _RESET],
        "Ось x направлена вправо, y вверх. Синий конец стрелки северный. Серые стрелки показывают направление, длина условна. Поле Земли здесь горизонтально.", 411)


def wire():
    return _model("Компас около прямого проводника", _MAG + """
  let i;
  function init(){i=1;el('phi').value=0}
  on('i',()=>i=i===1?-1:i===-1?0:1);
  function draw(){
    clear();
    const phi=val('phi','°')*rad,x=300+111*Math.cos(phi),y=166-111*Math.sin(phi);
    const tag=i===1?'Ток к наблюдателю':i===-1?'Ток от наблюдателя':'Тока нет';
    text(tag,300,22,20,ink,true);
    if(i)for(const r of [62,111]){
      ctx.beginPath();ctx.arc(300,166,r,0,Math.PI*2);ctx.strokeStyle=line;ctx.lineWidth=2;ctx.stroke();
      for(let deg=0;deg<360;deg+=45){
        const a=deg*rad,b=300+r*Math.cos(a),c=166-r*Math.sin(a);
        const tx=-11*i*Math.sin(a),ty=-11*i*Math.cos(a);
        arrow(b-tx,c-ty,b+tx,c+ty,green,2.4,8);
      }
    }
    current(300,166,i);
    needle(x,y,-i*Math.sin(phi),-i*Math.cos(phi),26);
    out.textContent=tag+'. '+(i===1?'Магнитные линии направлены против часовой стрелки.':
      i===-1?'Магнитные линии направлены по часовой стрелке.':'В отсутствие других полей у стрелки нет предпочтительного направления.');
  }
""", [_slider("phi", "Положение компаса", 0, 360, 0, step=15, suffix="°"),
      _button("i", "Изменить направление / выключить") + _RESET],
        "Вид вдоль провода. Угол отсчитывается от направления вправо против часовой стрелки. Поле Земли не учитывается.", 321)


def force():
    return _model("Действие магнитного поля на проводник", _MAG + """
  let i,b;
  function init(){i=1;b=1}
  on('i',()=>i=i===1?-1:i===-1?0:1);on('b',()=>b=-b);
  function draw(){
    clear();
    for(const s of [-1,1]){
      const X=s<0?42:458,n=s*b<0,c=n?blue:red;
      rect(X,68,100,154,c,c);text(n?'N':'S',X+50,145,30,'white',true);
    }
    for(const y of [83,114,145,176,207])arrow(300-145*b,y,300+145*b,y,'#96abba',2,10);
    if(i){
      const sign=i*b;arrow(300,145-24*sign,300,145-111*sign,green,5,14);
      text('F',320,145-99*sign,21,green,true);
    }
    current(300,145,i);
    const msg=!i?'Тока нет':i===1?'Ток к наблюдателю':'Ток от наблюдателя';
    text(msg,300,282,19,ink,true);
    out.textContent='Поле направлено '+(b===1?'вправо':'влево')+'. '+msg+'. '+
      (i?'Сила направлена '+(i*b===1?'вверх.':'вниз.'):'Магнитная сила равна нулю.');
  }
""", [_button("i", "Ток к нам / от нас / выключить") + _button("b", "Перевернуть магнит") + _RESET],
        "Точка обозначает ток к наблюдателю, крестик от наблюдателя. Зелёная стрелка показывает силу.", 311)


def motor():
    """Сечение рамки. Угол между нормалью к плоскости рамки и полем."""
    return _model("Один оборот рамки в магнитном поле", _MAG + """
  let split,polarity;
  function init(){split=true;polarity=1;el('angle').value=45}
  on('comm',()=>split=!split);on('polarity',()=>polarity=-polarity);
  function torque(a){return polarity*(split?Math.abs(Math.sin(a)):Math.sin(a))}
  function draw(){
    clear();
    const phi=val('angle','°')*rad,s=Math.sin(phi),c=Math.cos(phi);
    const dir=polarity*(split?(Math.abs(s)<1e-8?0:Math.sign(s)):1);
    el('comm').textContent=split?'Без коллектора':'С коллектором';
    text(split?'С коллектором':'Без коллектора',300,22,21,ink,true);
    rect(57,62,54,164,blue,blue);rect(489,62,54,164,red,red);
    text('N',84,144,24,'white',true);text('S',516,144,24,'white',true);
    for(let y=64;y<=226;y+=40)arrow(123,y,477,y,'#afc1d0',1.7,9);
    const dx=78*s,dy=78*c;
    seg(300-dx,144-dy,300+dx,144+dy,ink,4);circle(300,144,5,ink);
    arrow(300,144,300+60*c,144-60*s,grey,2,9);
    for(const side of [-1,1]){
      const x=300+side*dx,y=144+side*dy,i=side*dir;
      current(x,y,i);
      if(i)arrow(x,y-23*i,x,y-54*i,green,4,11);
    }
    text('Вращающее действие',300,295,18,ink,true);
    const X=d=>60+d*480/360,Y=t=>373-t*52;
    arrow(60,373,562,373,ink,2);arrow(60,430,60,307,ink,2);
    for(let d=0;d<=360;d+=90){
      seg(X(d),319,X(d),430,line,1);
      text(d+'°',X(d),447,15,ink);
    }
    text('+',40,322,19);text('−',40,424,19);
    for(let d=0;d<360;d+=2)seg(X(d),Y(torque(d*rad)),X(d+2),Y(torque((d+2)*rad)),red,3);
    circle(X(phi/rad),Y(torque(phi)),6,blue);
    const m=torque(phi);
    out.textContent=(polarity===1?'Прямая':'Обратная')+' полярность. '+(Math.abs(m)<1e-8?
      'Вращающий момент равен нулю.':m>0?'Момент направлен против часовой стрелки.':'Момент направлен по часовой стрелке.');
  }
""", [_slider("angle", "Угол поворота", 0, 360, 45, step=15, suffix="°"),
      _button("comm", "Без коллектора") + _button("polarity", "Поменять полюсы источника") + _RESET],
        "Вид с торца. Серая стрелка обозначает нормаль к рамке. Зелёные стрелки показывают силы. На графике момент дан в относительных единицах. Переключение мгновенное.", 470)


def induction():
    return _model("Движение магнита относительно катушки", _MAG + """
  let north,motion;
  function init(){north=true;motion=1;el('speed').value=2}
  on('pole',()=>north=!north);on('move',()=>motion=motion===1?0:motion===0?-1:1);
  function draw(){
    clear();
    const speed=val('speed'),n=(north?1:-1)*motion;
    bar(42,86,180,61,!north);
    if(motion)arrow(132-motion*57,62,132+motion*57,62,green,4);
    text(motion===1?'К катушке':motion===-1?'От катушки':'Покой',132,27,19,ink,true);
    for(let i=0;i<8;i++){
      ctx.beginPath();ctx.ellipse(335+i*24,117,18,53,0,0,Math.PI*2);
      ctx.strokeStyle='#975733';ctx.lineWidth=3;ctx.stroke();
    }
    seg(335,170,335,261,ink);seg(503,170,503,261,ink);seg(335,261,503,261,ink);
    circle(419,261,70,'white',grey,2);
    for(let j=-5;j<=5;j++){
      const a=j*.21;
      seg(419+49*Math.sin(a),261-49*Math.cos(a),419+58*Math.sin(a),261-58*Math.cos(a),ink,2);
    }
    const a=n*speed*.21;
    arrow(419,261,419+49*Math.sin(a),261-49*Math.cos(a),blue,3,9);
    text('−',373,254,17);text('+',465,254,17);text('0',419,222,15);
    text('Гальванометр',419,292,15);
    text('Ближний торец',151,214,18,ink,true);
    text(n===0?'Тока нет':n>0?'N':'S',151,255,25,n===0?grey:n>0?blue:red,true);
    out.textContent=(n?'Ближний торец катушки '+(n>0?'N':'S')+'. ':'Магнитный поток постоянен. ')+
      'Отклонение '+signed(n*speed)+' усл. ед.';
  }
""", [_button("pole", "Сменить полюс") + _button("move", "К катушке / покой / от катушки"),
      _slider("speed", "Скорость, усл. ед.", 1, 5, 2) + _RESET],
        "Сравниваются мгновенные значения в одной точке пути. Цепь замкнута. Знак отклонения задан подключением прибора, запаздывание стрелки не учитывается.", 353)


def generator():
    return _model("Генератор переменного напряжения", """
  function init(){el('f').value=2;el('n').value=4;el('time').value=0}
  function draw(){
    clear();
    const f=val('f',' об/с'),n=val('n'),t=val('time',' с'),w=2*Math.PI*f;
    // Ради получения чисел в вольтах заданы B = 0,1 Тл и S = 0,01 м².
    const voltage=s=>.001*n*w*Math.sin(w*s);
    const x=s=>62+478*s,y=v=>279-270*v;
    rect(109,30,50,128,blue,blue);rect(441,30,50,128,red,red);
    text('N',134,94,23,'white',true);text('S',466,94,23,'white',true);
    for(let j=49;j<155;j+=30)arrow(177,j,423,j,'#adbdcb',2);
    const dx=Math.sin(w*t)*66,dy=Math.cos(w*t)*66;
    seg(300-dx,94-dy,300+dx,94+dy,ink,5);circle(300,94,5,ink);
    arrow(300,94,300+51*Math.cos(w*t),94-51*Math.sin(w*t),green,3);
    for(let i=0;i<=5;i++){
      seg(x(i/5),189,x(i/5),372,line,1);
      text(fmt(i/5,1),x(i/5),388,16);
    }
    for(let i=-1;i<=1;i++){
      seg(62,y(i*.3),540,y(i*.3),line,1);text(fmt(i*.3),33,y(i*.3),15);
    }
    arrow(62,279,561,279,ink,2);arrow(62,372,62,176,ink,2);
    text('ЭДС, В',52,157,17,ink,true);text('t, с',563,386,16,ink,true);
    for(let j=0;j<500;j++){
      seg(x(j/500),y(voltage(j/500)),x((j+1)/500),y(voltage((j+1)/500)),red,2.4);
    }
    seg(x(t),189,x(t),371,green,1.8,[4,3]);circle(x(t),y(voltage(t)),5,blue);
    const v=voltage(t);
    out.textContent='За секунду периодов '+f+'. Период '+fmt(1/f,3)+' с. Амплитуда ЭДС '+
      fmt(.001*n*w,4)+' В. В выбранный момент '+fmt(Math.abs(v)<1e-10?0:v,4)+' В.';
  }
""", [_slider("f", "Частота", 1, 5, 2, suffix=" об/с") + _slider("n", "Витки", 1, 10, 4),
      _slider("time", "Время", 0, 1, 0, step=.01, suffix=" с") + _RESET],
        "Одна пара полюсов. Рамка площадью 0,01 м² вращается в однородном поле 0,1 Тл. Зелёная стрелка обозначает нормаль к рамке.", 412)

"""Обработка наблюдений на странице урока без запущенного ядра Jupyter."""

from html import escape
from itertools import count

from IPython.display import HTML

_ids = count(1)

# Единицы и порядок столбцов совпадают с опытами и примерами на Python.
# Последняя строка каждой записи задаёт расчёт по строкам таблицы a.
_EXPERIMENTS = {
    "balloons": (
        ["До опыта, см", "Контроль, см", "После трения, см"],
        [("Узелки", 18, 18, 26)],
        """
        const [x,y,z]=a[0];
        return 'Изменение в контроле '+fmt(y-x)+' см, после трения '+fmt(z-y)+
          ' см. При симметрии каждый узелок сместился на '+fmt(Math.abs(z-y)/2)+' см.';
        """),
    "induction": (
        ["До, мм", "После, мм"],
        [("А", 2, 2), ("Б", 2, 17), ("В", 2, 12), ("Г", 2, 3)],
        """
        return 'Изменение расстояния между листочками, мм. '+
          a.map(([x,y],i)=>names[i]+' '+fmt(y-x)).join(' · ');
        """),
    "repulsion": (
        ["Зазор, см", "Смещение, мм"],
        [("1", 8, 4), ("2", 6, 7), ("3", 4, 13), ("Повтор", 8, 3)],
        """
        if(a[0][0]!==a[3][0])return 'Для сравнения повторите измерение при первом зазоре.';
        return 'Расхождение при возврате к первому зазору '+fmt(Math.abs(a[0][1]-a[3][1]))+' мм.';
        """),
    "fields": (
        ["Слева, мм", "Справа, мм", "Оба, мм"],
        [("Смещение", 9, -7, 1)],
        """
        const [l,r,b]=a[0];
        return 'Отклонения в первых двух опытах '+(l*r<0?'противоположны. ':
          l*r===0?'включают нулевой отсчёт. ':'направлены в одну сторону. ')+
          'С двумя шариками модуль смещения '+(Math.abs(b)<Math.min(Math.abs(l),Math.abs(r))?
          'меньше каждого из первых двух.':'не меньше хотя бы одного из первых двух.');
        """),
    "coins": (
        ["Восемь монет, г", "Осталось, г"],
        [("Масса", 40, 30)],
        """
        const [m,n]=a[0];
        if(!m||n>m)return 'Проверьте взвешивание. Масса восьми монет должна быть положительной и не меньше оставшейся.';
        const count=8*(m-n)/m;
        if(Math.abs(count%1-.5)<1e-8)return 'Получилось '+fmt(count)+'. Для однозначного округления взвесьте монеты точнее.';
        const lost=Math.round(count);
        return 'Средняя масса монеты '+fmt(m/8)+' г. Убрано монет по расчёту '+fmt(count)+
          '. В модели осталось электронов '+(8-lost)+'. Заряд '+(lost?'+'+lost+'e.':'0.');
        """),
    "insulators": (
        ["До, мм", "После, мм"],
        [("Контроль", 20, 19), ("Линейка", 21, 19), ("Фольга", 20, 1)],
        """
        return 'Остаточное расхождение листочков в процентах от начального. '+
          a.map(([x,y],i)=>names[i]+' '+(x?fmt(100*y/x)+' %':'повторите опыт с заряженным прибором')).join(' · ');
        """),
    "suspension": (
        ["Расстояние d, см", "Высота h, см"],
        [("Шарики", 4, 25)],
        """
        const [d,h]=a[0];
        if(h<=0||d<=0)return 'Укажите две положительные длины для разошедшихся шариков.';
        return 'Электрическая сила составляет '+fmt(100*d/(2*h))+' % силы тяжести.';
        """),
    "solar": (
        ["Оборотов за 20 с"],
        [("Вся батарея", 24), ("Половина", 9), ("Закрыта", 0), ("Снова вся", 23)],
        """
        return 'Частота вращения, об/мин. '+a.map(([n],i)=>names[i]+' '+fmt(3*n)).join(' · ');
        """),
    "compass": (
        ["Первый угол, °", "Второй угол, °"],
        [("Стрелка", 28, -26)],
        """
        const [u,v]=a[0];
        if(Math.max(Math.abs(u),Math.abs(v))>180)return 'Отсчитайте угол от начального направления в пределах 180°.';
        return (u*v<0?'Отклонения в разные стороны. ':u*v===0?'Есть нулевое отклонение. ':
          'Отклонения в одну сторону. ')+'Разность модулей углов '+fmt(Math.abs(Math.abs(u)-Math.abs(v)))+'°.';
        """),
    "polarization": (
        ["Начало x₀, мм", "Отсчёт x, мм"],
        [("Фольга, контроль", 100, 100), ("Фольга, стекло", 100, 92), ("Фольга, эбонит", 100, 91),
         ("Бумага, контроль", 101, 100), ("Бумага, стекло", 101, 95), ("Бумага, эбонит", 101, 96)],
        """
        return 'Смещение к палочке, мм. '+a.map(([x,y],i)=>names[i]+' '+fmt(x-y)).join(' · ');
        """),
    "solutions": (
        ["Отсчёт 1, мкСм/см", "Отсчёт 2, мкСм/см"],
        [("Вода", 4, 6), ("Сахар", 7, 9), ("Соль", 1980, 2020)],
        """
        const mean=a.map(([x,y])=>(x+y)/2);
        return 'Средние показания, мкСм/см. '+mean.map((v,i)=>names[i]+' '+fmt(v)).join(' · ')+
          '. Изменение по сравнению с водой для сахара '+fmt(mean[1]-mean[0])+
          ', для соли '+fmt(mean[2]-mean[0])+' мкСм/см.';
        """),
    "switch": (
        ["Лампа горит (1) или нет (0)"],
        [("Оба разомкнуты", 0), ("Замкнут только первый", 0),
         ("Замкнут только второй", 0), ("Оба замкнуты", 1)],
        """
        if(a.some(([v])=>v!==0&&v!==1))return 'Введите 1 для горящей лампы и 0 для погасшей.';
        const k=a.reduce((s,[x])=>s+x,0);
        const err=names.filter((name,i)=>a[i][0]!==Number(i===3));
        return 'Лампа горела в '+k+' из 4 случаев. '+(err.length?
          'Сверьте сборку со схемой и повторите наблюдение. Проверьте строки «'+err.join('», «')+'».':
          'Цепь замкнута только при двух замкнутых ключах.');
        """),
    "ammeter": (
        ["До резистора, А", "После, А"],
        [("I", 0.10, 0.10), ("II", 0.15, 0.15), ("III", 0.20, 0.20)],
        """
        const d=a.map(([x,y])=>Math.abs(x-y));
        const first=a.map(([x])=>x);
        return 'Расхождение показаний, А. '+d.map((v,i)=>names[i]+' — '+fmt(v)).join(' · ')+
          '. Разность наибольшего и наименьшего показаний до резистора '+
          fmt(Math.max(...first)-Math.min(...first))+' А.';
        """),
    "voltmeter": (
        ["Резистор, В", "Реостат, В", "Источник, В"],
        [("I", 1, 2, 3), ("II", 1.5, 1.5, 3), ("III", 2, 1, 3)],
        """
        return 'Сумма двух напряжений и её расхождение с напряжением источника. '+
          a.map(([u,v,w],i)=>names[i]+' — '+fmt(u+v)+' В, расхождение '+fmt(Math.abs(u+v-w))+' В').join(' · ');
        """),
    "resistance": (
        ["Число витков", "Ширина ряда, мм", "Длина провода, м"],
        [("Нихром", 20, 8, 2)],
        """
        const [n,b,l]=a[0];
        if(!Number.isInteger(n)||n<=0||b<=0||l<=0)
          return 'Число витков должно быть целым и положительным. Проверьте обе длины.';
        const d=b/n, s=Math.PI*d*d/4;
        const show=v=>v.toLocaleString('ru-RU',{maximumSignificantDigits:3});
        return 'Диаметр '+show(d)+' мм, площадь сечения '+show(s)+' мм². '+
          'Расчётное сопротивление нихромового провода '+show(1.1*l/s)+' Ом.';
        """),
    "wires": (
        ["Длина, м", "Сечение, мм²", "U, В", "I, А"],
        [("А. Никелин", 1, 0.1, 0.40, 0.10), ("Б. Никелин", 2, 0.1, 0.80, 0.10),
         ("В. Никелин", 1, 0.2, 0.20, 0.10), ("Г. Нихром", 1, 0.1, 1.10, 0.10),
         ("А, повтор", 1, 0.1, 0.40, 0.10)],
        """
        if(a.some(row=>row.some(v=>v<=0)))return 'Для расчёта нужны положительные длина, площадь, напряжение и сила тока.';
        if(a[0][0]!==a[4][0]||a[0][1]!==a[4][1])return 'При повторном измерении длина и сечение проволоки А должны остаться прежними.';
        const rs=a.map(([l,s,u,i])=>u/i);
        return a.map(([l,s],j)=>names[j]+' — '+fmt(rs[j])+' Ом, ρ ≈ '+fmt(rs[j]*s/l)+' Ом·мм²/м').join(' · ')+
          '. Отношения сопротивлений Б/А, А/В и Г/А равны '+[rs[1]/rs[0],rs[0]/rs[2],rs[3]/rs[0]].map(fmt).join(' · ')+
          '. Расхождение для А '+fmt(Math.abs(rs[4]-rs[0]))+' Ом.';
        """),
    "slope": (
        ["U, В", "I лампы, А"],
        [("1", 1, 0.08), ("2", 2, 0.12), ("3", 3, 0.15)],
        """
        if(a.some(([u,i])=>u<=0||i<=0))return 'Выберите три ненулевых режима с положительными показаниями.';
        return 'Сопротивление нити при каждом напряжении. '+
          a.map(([u,i])=>fmt(u)+' В — '+fmt(u/i)+' Ом').join(' · ')+'.';
        """),
    "ohmlab": (
        ["R по маркировке, Ом", "U, В", "I, А"],
        [("А1", 20, 1, 0.05), ("А2", 20, 2, 0.10), ("А3", 20, 3, 0.15),
         ("Б1", 10, 2, 0.20), ("Б2", 20, 2, 0.10), ("Б3", 40, 2, 0.05)],
        """
        if(a.some(row=>row.some(v=>v<=0)))return 'Введите положительные значения R, U и I. При нулевом токе отношение U/I не определено.';
        const first=a.slice(0,3),second=a.slice(3);
        if(first.some(([r])=>r!==first[0][0]))return 'В серии А нужно оставить один и тот же резистор.';
        return 'Серия А. U/I, Ом. '+first.map(([r,u,i])=>fmt(u/i)).join(' · ')+
          '. Серия Б. IR, В. '+second.map(([r,u,i])=>fmt(r*i)).join(' · ')+
          '. Разброс измеренных напряжений в серии Б '+
          fmt(Math.max(...second.map(row=>row[1]))-Math.min(...second.map(row=>row[1])))+' В.';
        """),
    "networks": (
        ["U, В", "I, мА"],
        [("Один резистор", 3, 100), ("Последовательно", 3, 50), ("Параллельно", 3, 200)],
        """
        if(a.some(([u,i])=>!u||!i))return 'Для расчёта сопротивления нужны положительные напряжения и токи.';
        const r=a.map(([u,i])=>1000*u/i);
        return 'Сопротивление участка, Ом. '+r.map((v,j)=>names[j]+' '+fmt(v)).join(' · ')+
          '. Отношение токов при параллельном и последовательном соединениях '+fmt(a[2][1]/a[1][1])+'.';
        """),
    "voltage_sum": (
        ["U₁, В", "U₂, В", "U, В", "ΔU, В"],
        [("1", 1, 2, 3, 0.1), ("2", 1.3, 2.7, 3.9, 0.1)],
        """
        if(a.some(v=>v.some(x=>x<=0)))return 'Введите положительные напряжения и погрешность одного измерения.';
        return a.map(([u1,u2,u,d],j)=>{
          const gap=Math.abs(u-u1-u2);
          return 'Опыт '+names[j]+'. Сумма '+fmt(u1+u2)+' В, расхождение '+fmt(gap)+
            ' В, граница '+fmt(3*d)+' В. '+(gap<=3*d+1e-10?'Согласуется.':'Проверьте измерения.');
        }).join(' ');
        """),
    "current_sum": (
        ["I₁, мА", "I₂, мА", "I, мА", "ΔI, мА"],
        [("1", 66, 34, 100, 2), ("2", 100, 50, 148, 2)],
        """
        if(a.some(v=>v.some(x=>x<=0)))return 'Введите положительные силы тока и погрешность одного измерения.';
        return a.map(([i1,i2,i,d],j)=>{
          const gap=Math.abs(i-i1-i2);
          return 'Опыт '+names[j]+'. Сумма '+fmt(i1+i2)+' мА, расхождение '+fmt(gap)+
            ' мА, граница '+fmt(3*d)+' мА. '+(gap<=3*d+1e-10?'Согласуется.':'Проверьте измерения.');
        }).join(' ');
        """),
    "mixed_load": (
        ["U, В", "I, мА", "U₃, В"],
        [("А", 3, 67, 2), ("Б", 3, 150, 3)],
        """
        if(a.some(([u,i,u3])=>!u||!i||!u3))return 'Для обеих схем нужны положительные напряжения и токи.';
        return a.map(([u,i,u3],j)=>'Схема '+names[j]+'. Общее сопротивление '+
          fmt(1000*u/i)+' Ом. На третьем резисторе '+fmt(100*u3/u)+' % общего напряжения.').join(' ');
        """),
    "joule_heat": (
        ["U, В", "I, мА", "t, с"],
        [("1", 2, 67, 60), ("2", 3, 100, 60)],
        """
        if(a.some(v=>v.some(x=>x<=0)))return 'Укажите положительные напряжение, силу тока и время.';
        const heat=a.map(([u,i,t])=>u*i*t/1000);
        return a.map(([u,i,t],j)=>'Опыт '+names[j]+'. Мощность '+fmt(u*i/1000)+' Вт, работа '+
          fmt(heat[j])+' Дж, выделилось '+fmt(heat[j])+' Дж.').join(' ')+
          ' Отношение Q₂/Q₁ равно '+fmt(heat[1]/heat[0])+'. '+
          (a[0][2]===a[1][2]?'Квадрат отношения напряжений '+fmt((a[1][0]/a[0][0])**2)+'.':
            'Время нагревания разное. Учтите отношение времён.');
        """),
    "heater_efficiency": (
        ["m, г", "t₁, °C", "t₂, °C", "U, В", "I, А", "τ, с"],
        [("Вода", 100, 20, 27, 6, 2, 300)],
        """
        const [m,t1,t2,u,i,tau]=a[0];
        if(Math.min(m,u,i,tau)<=0)return 'Укажите положительные массу, напряжение, силу тока и время.';
        if(t2<=t1)return 'При нагревании воды конечная температура должна быть выше начальной.';
        const q=4.2*m*(t2-t1), w=u*i*tau;
        return 'Вода получила '+fmt(q)+' Дж. Работа тока '+fmt(w)+' Дж. КПД нагревателя ≈ '+
          fmt(Math.round(1000*q/w)/10)+' %.'+
          (q>w?' Получилось больше 100 %. Проверьте измерения и единицы величин.':'');
        """),
    "lamp_work": (
        ["I, мА", "U, В", "t, с"],
        [("1", 250, 3, 20), ("2", 250, 3, 40)],
        """
        if(a.some(v=>v.some(x=>x<=0)))return 'Укажите положительные силу тока, напряжение и время.';
        const p=a.map(([i,u])=>i*u/1000);
        return a.map((v,j)=>'Опыт '+names[j]+'. Мощность '+fmt(p[j])+' Вт, работа '+
          fmt(p[j]*v[2])+' Дж.').join(' ')+' Отношение работ A₂/A₁ равно '+
          fmt(p[1]*a[1][2]/(p[0]*a[0][2]))+'.';
        """),
    "load_limit": (
        ["U, В", "I, мА"],
        [("Одна ветвь", 3, 50), ("Две ветви", 3, 100), ("Три ветви", 3, 150)],
        """
        if(a.some(([u,i])=>!u||!i))return 'Укажите положительные напряжения и силы тока в работающих цепях.';
        return a.map(([u,i],j)=>names[j]+' — '+fmt(u*i/1000)+' Вт, '+
          (i>120?'условная граница превышена на '+fmt(i-120)+' мА.':i===120?
          'достигнута условная граница.':'до условной границы '+fmt(120-i)+' мА.')).join(' ');
        """),
    'poles': (
        ['Без магнита, Н', 'При отрыве, Н'],
        [('Край N', 0.1, 0.45), ('Середина', 0.1, 0.15), ('Край S', 0.1, 0.50)],
        """
        if(a.some(([p,t])=>t<p))return 'Проверьте отсчёты. При медленном подъёме сила натяжения в момент отрыва не должна быть меньше веса шайбы.';
        return 'Оценка силы притяжения. '+a.map(([p,t],i)=>names[i]+' '+fmt(t-p)+' Н').join(' · ');
        """),
    'mapping': (
        ['До поворота, °', 'После поворота, °'],
        [('Слева', 268, 91), ('Справа', 272, 88), ('Сверху', 86, 275), ('Снизу', 87, 273)],
        """
        if(a.some(row=>row.some(v=>v>360)))return 'Укажите углы от 0 до 360°.';
        return 'Меньший угол между направлениями стрелки. '+a.map(([p,t],i)=>{
          const d=Math.abs(t-p);return names[i]+' '+fmt(Math.min(d,360-d))+'°';
        }).join(' · ');
        """),
    'meridian': (
        ['До, °', 'С предметом, °', 'После, °'],
        [('Место А', 358, 17, 359), ('Место Б', 2, 11, 1)],
        """
        if(a.some(row=>row.some(v=>v>360)))return 'Укажите углы от 0 до 360°.';
        const angle=(x,y)=>Math.min(Math.abs(x-y),360-Math.abs(x-y));
        return a.map(([p,t,k],i)=>names[i]+'. Отклонение '+fmt(angle(p,t))+
          '°, после удаления предмета отклонение от исходного направления '+fmt(angle(p,k))+'°.').join(' ');
        """),
    'coil': (
        ['До, °', 'С током, °', 'После, °'],
        [('Без сердечника', 0, 17, 1), ('С сердечником', 3, 54, 4)],
        """
        if(a.some(row=>row.some(v=>v>360)))return 'Укажите углы от 0 до 360°.';
        const angle=(x,y)=>Math.min(Math.abs(x-y),360-Math.abs(x-y));
        return a.map(([p,t,k],i)=>names[i]+'. При включении стрелка повернулась на '+fmt(angle(p,t))+
          '°, после выключения отличается от исходного направления на '+fmt(angle(p,k))+'°.').join(' ');
        """),
    'ampere': (
        ['До, мм', 'После включения, мм'],
        [('А', 50, 56), ('Б', 50, 45), ('В', 51, 45), ('Г', 50, 56)],
        """
        return 'Смещение проводника. '+a.map(([p,t],i)=>names[i]+' '+(t>p?'+':'')+fmt(t-p)+' мм').join(' · ');
        """),
    "coil_force": (
        ["I, мА", "Показание датчика, мН"],
        [("До опыта", 0, 0.1), ("А₁", 100, 1.3), ("А₂", 200, 2.5),
         ("Б₁", 100, -1.1), ("Б₂", 200, -2.3), ("После опыта", 0, 0.1)],
        """
        if(a[0][0]!==0||a[5][0]!==0)return 'Начальный и конечный отсчёты снимают без тока.';
        if(a.slice(1,5).some(([i])=>i<=0))return 'В опытах А и Б укажите положительные значения силы тока.';
        const f0=a[0][1];
        return a.slice(1,5).map(([,f],j)=>names[j+1]+' '+fmt(f-f0)+' мН').join(' · ')+
          '. Изменение показания без тока '+fmt(a[5][1]-f0)+' мН.';
        """),
    "lift_efficiency": (
        ["m, г", "h, см", "U, В", "I, А", "t, с"],
        [("1", 50, 40, 3, 0.10, 2.0), ("2", 50, 40, 3, 0.10, 2.1)],
        """
        if(a.some(row=>row.some(v=>v<=0)))return 'Для расчёта нужны положительные значения всех величин.';
        return a.map(([m,h,u,i,t],j)=>{
          const useful=(m/1000)*10*(h/100), w=u*i*t;
          return 'Опыт '+names[j]+'. Полезная работа '+fmt(useful)+' Дж, работа тока '+fmt(w)+
            ' Дж. КПД ≈ '+fmt(Math.round(1000*useful/w)/10)+' %.'+
            (useful>w?' Получилось больше 100 %. Проверьте измерения и единицы величин.':'');
        }).join(' ');
        """),
    'motor': (
        ['Число оборотов', 'Время, с'],
        [('А', 12, 4), ('Б', 11, 4), ('Повтор А', 13, 4)],
        """
        if(a.some(([n,t])=>t<=0||!Number.isInteger(n)))return 'Укажите целое число полных оборотов и положительное время наблюдения.';
        return 'Частота вращения. '+a.map(([n,t],i)=>names[i]+' '+fmt(60*n/t)+' об/мин').join(' · ');
        """),
    'faraday': (
        ['Время, с', 'Отклонение, дел.'],
        [('N к катушке', 2, 4), ('Остановка', 3, 0), ('N от катушки', 2, -4),
         ('N быстрее', 1, 7), ('S к катушке', 2, -4)],
        """
        if(a.some(([t])=>t<=0))return 'Время наблюдения должно быть положительным.';
        const [u,p,v,w,z]=a.map(row=>row[1]);
        const compare=(x,y)=>x*y<0?'разные знаки':x*y>0?'одинаковые знаки':'есть нулевой отсчёт';
        return 'Ввод и вывод магнита — '+compare(u,v)+'. При смене полюса — '+compare(u,z)+
          '. В покое '+fmt(p)+' дел. При двух вводах полюса N модули отклонения '+fmt(Math.abs(u))+' и '+fmt(Math.abs(w))+' дел.';
        """),
    'alternator': (
        ['Обороты ротора', 'Время, с', 'Периоды сигнала'],
        [('А', 5, 5, 5), ('Б', 10, 5, 10), ('В', 15, 5, 15)],
        """
        if(a.some(([n,t,p])=>t<=0||!Number.isInteger(n)||!Number.isInteger(p)))return 'Укажите целое число полных оборотов и периодов и положительное время.';
        return a.map(([n,t,p],i)=>names[i]+'. Частота вращения '+fmt(n/t)+' об/с, частота сигнала '+fmt(p/t)+' Гц.').join(' ');
        """),
}


def table(experiment: str) -> HTML:
    """Вывести редактируемый пример. Расчёт выполняется локально в браузере."""
    columns, rows, calculation = _EXPERIMENTS[experiment]
    signed = experiment in {"fields", "compass", "polarization", "faraday", "coil_force"}
    mode = "text" if signed else "decimal"
    uid = f"experiment-{next(_ids)}"
    head = "".join(f'<th scope="col">{escape(c)}</th>' for c in columns)
    body = []
    for label, *values in rows:
        fields = "".join(
            f'<td><input aria-label="{escape(label)}, {escape(col)}" inputmode="{mode}" '
            f'autocomplete="off" value="{val}" size="5"></td>'
            for col, val in zip(columns, values, strict=True))
        body.append(f'<tr><th scope="row">{escape(label)}</th>{fields}</tr>')
    script = _SCRIPT.replace("__ID__", uid).replace("__CALC__", calculation)
    script = script.replace("__SIGNED__", "true" if signed else "false")
    return HTML(_STYLE + f"""
<div id="{uid}" class="phys-data">
  <strong>Ваши измерения</strong>
  <div>Замените числа в примере своими. Расчёт обновится сразу.</div>
  <div style="overflow-x:auto"><table style="table-layout:fixed;display:table;min-width:{5 * (1 + len(columns))}em"><thead><tr><th scope="col">Опыт</th>{head}</tr></thead>
  <tbody>{''.join(body)}</tbody></table></div>
  <div class="pd-result" role="status"></div>
  <button type="button">Вернуть пример</button>
</div>
""" + script)


_STYLE = """
<style>
.phys-data {padding: 12px 14px; margin: 0.8em 0; border-left: 4px solid #2a9161;
  background: rgba(42,157,92,.065); border-radius: 6px; font-size: .94rem;}
.phys-data table {width:100%; table-layout:fixed; margin: 10px 0; line-height:1.28;}
.phys-data th,.phys-data td {padding:4px; text-align:center; overflow-wrap:anywhere;}
.phys-data tr th:first-child {text-align:left;}
.phys-data th {font-size:.91em; hyphens:auto;}
.phys-data input,.phys-data button {font:inherit; border:1px solid #839b97;
  padding:4px 7px; color:inherit; background:transparent; border-radius:5px;}
.phys-data button {background:rgba(42,157,92,.09); cursor:pointer; font-size:.91em;}
.phys-data input {width:100%; min-width:0; max-width:9em; box-sizing:border-box;
  text-align:center; font-variant-numeric:tabular-nums;}
.phys-data input[aria-invalid=true] {border-color:#be3347;}
.phys-data .pd-result {margin:8px 0; font-weight:550;}
@media(max-width:480px) {.phys-data {padding:9px;} .phys-data th {font-size: .8em;}}
</style>
"""

_SCRIPT = r"""
<script>
(()=>{
  const root=document.getElementById('__ID__');
  const rows=Array.from(root.querySelectorAll('tbody tr'));
  const names=rows.map(row=>row.querySelector('th').textContent);
  const out=root.querySelector('.pd-result');
  const fmt=n=>n.toLocaleString('ru-RU',{maximumFractionDigits:3});
  function calculate(a){__CALC__}
  function update(){
    let valid=true;
    const a=rows.map(row=>Array.from(row.querySelectorAll('input'),input=>{
      const raw=input.value.trim().replace(/−/g,'-').replace(',','.');
      const x=Number(raw);
      const ok=/^[+-]?(?:\d+(?:\.\d*)?|\.\d+)$/.test(raw)&&Number.isFinite(x)&&(__SIGNED__||x>=0);
      input.setAttribute('aria-invalid',String(!ok));
      valid=valid&&ok;
      return x;
    }));
    out.textContent=valid?calculate(a):'Проверьте выделенные ячейки. Введите числа без единиц измерения.';
  }
  root.addEventListener('input',update);
  root.querySelector('button').onclick=()=>{
    root.querySelectorAll('input').forEach(input=>input.value=input.defaultValue);
    update();
  };
  update();
})();
</script>
"""

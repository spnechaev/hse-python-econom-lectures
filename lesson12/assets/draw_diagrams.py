#!/usr/bin/env python3
"""Пересоздать SVG-схемы лекции 12 без сторонних библиотек."""
import json
from html import escape
from math import hypot
from pathlib import Path

ROOT = Path(__file__).resolve().parent
INK = '#243247'
BLUE = '#32667d'
GREEN = '#2c6b52'
RED = '#a34d38'
GOLD = '#93691d'

def text(x, y, value, size=22, color=INK, weight='400', anchor='start'):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(value))}</text>'

def box(x, y, w, h, lines, color=BLUE, fill='#edf3f7'):
    body=f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{fill}" stroke="{color}" stroke-width="2"/>'
    for i,line in enumerate(lines):
        body+=text(x+18,y+33+i*29,line,23 if i==0 else 19,color if i==0 else INK,'600' if i==0 else '400')
    return body

def arrow(x1,y1,x2,y2,color=BLUE):
    distance = hypot(x2-x1,y2-y1)
    dx,dy = (x2-x1)/distance,(y2-y1)/distance
    bx,by = x2-12*dx,y2-12*dy
    points = f"{x2},{y2} {bx-6*dy},{by+6*dx} {bx+6*dy},{by-6*dx}"
    return f'<path d="M{x1} {y1} L{x2} {y2}" fill="none" stroke="{color}" stroke-width="3"/><polygon points="{points}" fill="{color}"/>'

def save(name,title,desc,body,height):
    svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="{height}" viewBox="0 0 1120 {height}" role="img" aria-labelledby="title desc"><title id="title">{escape(title)}</title><desc id="desc">{escape(desc)}</desc><defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8 Z" fill="context-stroke"/></marker></defs><rect width="1120" height="{height}" rx="18" fill="#fcfbf7"/><g font-family="Arial, Helvetica, sans-serif">{body}</g></svg>\n'''
    (ROOT/name).write_text(svg,encoding='utf-8')


MINI_ROWS = [(10, 'кабель', 2), (20, 'чайник', 1), (30, 'кабель', 3)]
MINI_HEADER = ('', 'product_name', 'units')


def code_text(x, y, value, size=24, color=INK, anchor='start'):
    return '<g font-family="Menlo, Consolas, monospace">' + text(x, y, value, size, color, anchor=anchor) + '</g>'


def grid(x, y, widths, rows, *, header=True, index=False, marked=(), row_height=50):
    """Нарисовать ячейки. Метки индекса и заголовки отделены от данных."""
    parts = []
    for i, row in enumerate(rows):
        left = x
        for j, (value, width) in enumerate(zip(row, widths)):
            top = y + i * row_height
            fill, ink, stroke, weight = '#ffffff', INK, '#9aabb0', '400'
            if header and i == 0:
                fill, ink, weight = '#e3edf2', BLUE, '600'
            if index and j == 0:
                fill, ink, weight = '#f5ebd8', GOLD, '600'
            if (i, j) in marked:
                fill, ink, stroke, weight = '#d5ebdc', GREEN, GREEN, '700'
            parts.append(f'<rect x="{left}" y="{top}" width="{width}" height="{row_height}" fill="{fill}" stroke="{stroke}"/>')
            parts.append(text(left + width / 2, top + row_height / 2 + 8, value, 23, ink, weight, 'middle'))
            left += width
    return ''.join(parts)


def dataframe_anatomy():
    body = text(40, 52, 'Как из словаря получается DataFrame', 32, weight='600')
    body += text(40, 113, 'Словарь Python', 24, BLUE, '600')
    body += code_text(40, 166, '{', 20)
    for column, key in enumerate(MINI_HEADER[1:], start=1):
        values = [row[column] for row in MINI_ROWS]
        line = f'"{key}": {json.dumps(values, ensure_ascii=False)},'
        body += code_text(88, 166 + 42 * column, line, 20)
    body += code_text(40, 292, '}', 20)
    body += text(40, 371, 'Ключ задаёт имя столбца, список содержит его значения.', 22)
    body += arrow(666, 235, 712, 235)
    body += text(771, 113, 'Индекс', 23, GOLD, '600', 'middle')
    body += text(950, 113, 'Столбцы данных', 24, BLUE, '600', 'middle')
    body += grid(730, 137, (82, 182, 92), [MINI_HEADER, *MINI_ROWS], index=True)
    body += code_text(730, 371, 'index=[10, 20, 30]', 21, GOLD)
    body += code_text(40, 435, 'mini.shape → (3, 2)', 26, GREEN)
    body += text(390, 435, 'Три строки, два столбца данных.', 24)
    save('dataframe-anatomy.svg', 'Словарь списков и таблица DataFrame',
         'В фигурных скобках записан словарь. Ключу "product_name" соответствует список ["кабель", "чайник", "кабель"], '
         'а ключу "units" — список [2, 1, 3]. Ключи становятся названиями столбцов. '
         'Метки строк 10, 20 и 30 задаёт параметр index. Форма таблицы (3, 2).', body, 470)


def series_or_frame():
    body = text(40, 52, 'Что вернёт выбор одного столбца?', 32, weight='600')
    body += '<path d="M560 84 V390" stroke="#c7d0d0" stroke-width="2"/>'
    body += code_text(65, 110, 'mini["units"]', 28, BLUE)
    body += code_text(615, 110, 'mini[["units"]]', 28, BLUE)
    body += text(65, 152, 'Передали имя столбца', 22)
    body += text(615, 152, 'Передали список из одного имени', 22)
    body += text(172, 208, 'метка', 21, GOLD, '600', 'middle')
    body += text(357, 208, 'значение', 21, BLUE, '600', 'middle')
    for i, (label, _, quantity) in enumerate(MINI_ROWS):
        baseline = 247 + i * 49
        body += text(172, baseline, label, 24, GOLD, '600', 'middle')
        body += arrow(217, baseline - 8, 310, baseline - 8)
        body += text(357, baseline, quantity, 26, GREEN, '600', 'middle')
    quantities = [(label, quantity) for label, _, quantity in MINI_ROWS]
    body += grid(660, 178, (132, 270), [('', 'units'), *quantities],
                 index=True, row_height=46)
    body += text(65, 409, 'Series', 28, GREEN, '600')
    body += code_text(220, 409, 'shape (3,)', 24)
    body += text(615, 409, 'DataFrame', 28, GREEN, '600')
    body += code_text(820, 409, 'shape (3, 1)', 24)
    save('series-or-frame.svg', 'Series и DataFrame с одним столбцом',
         'При выборе по имени получаем одномерный Series из трёх значений. При выборе по списку имён получаем DataFrame из трёх строк и одного столбца. Метки 10, 20 и 30 те же в обоих результатах.', body, 450)


def label_and_position():
    body = text(40, 52, 'Как найти одну ячейку двумя способами', 32, weight='600')
    body += text(438, 108, 'Позиции столбцов', 22, BLUE, '600', 'middle')
    body += text(365, 145, 0, 22, BLUE, '600', 'middle')
    body += text(526, 145, 1, 22, BLUE, '600', 'middle')
    body += text(82, 193, 'Позиция', 21, BLUE, '600', 'middle')
    body += grid(153, 161, (106, 212, 110), [('метка', 'product_name', 'units'), *MINI_ROWS],
                 index=True, marked={(3, 2)})
    for i in range(3):
        body += text(82, 244 + 50 * i, i, 23, BLUE, '600', 'middle')
    body += text(652, 152, 'Метка строки и имя столбца', 23, GOLD, '600')
    body += code_text(652, 198, 'mini.loc[30, "units"]', 25)
    body += text(652, 272, 'Позиции строки и столбца', 23, BLUE, '600')
    body += code_text(652, 318, 'mini.iloc[2, 1]', 25)
    body += text(153, 417, 'Оба выражения возвращают количество в третьей строке — 3.', 25, GREEN, '600')
    save('loc-iloc.svg', 'Доступ по меткам и по позициям',
         'У третьей строки метка 30 и позиция 2. У столбца units позиция 1. По обоим адресам получаем число 3.', body, 454)


def boolean_mask():
    body = text(40, 52, 'В каких продажах взяли хотя бы две штуки?', 32, weight='600')
    body += code_text(40, 116, 'mini["units"]', 24)
    body += code_text(365, 116, 'mini["units"] >= 2', 24)
    body += code_text(754, 116, 'mini.loc[mask]', 24)
    quantities = [(label, quantity) for label, _, quantity in MINI_ROWS]
    answers = [(label, quantity >= 2) for label, quantity in quantities]
    selected = [row for row in MINI_ROWS if row[2] >= 2]
    body += grid(40, 144, (92, 104), [('метка', 'units'), *quantities], index=True)
    body += arrow(249, 246, 340, 246)
    body += grid(365, 144, (92, 133), [('метка', 'mask'), *answers], index=True, marked={(1, 1), (3, 1)})
    body += arrow(606, 246, 705, 246)
    body += grid(721, 144, (87, 176, 95), [MINI_HEADER, *selected], index=True)
    body += text(40, 405, 'Строка 20 получила False. У выбранных продаж сохранились метки 10 и 30.', 24)
    save('boolean-mask.svg', 'Булева маска и выбранные строки',
         'Количествам 2, 1 и 3 соответствуют ответы True, False и True. В таблице остаются обе продажи кабеля с метками 10 и 30.', body, 442)


def grouped_units():
    body = text(40, 52, 'Сколько штук каждого товара продано?', 32, weight='600')
    body += text(40, 116, 'Отдельные продажи', 24, BLUE, '600')
    body += text(470, 116, 'Складываем внутри группы', 22, BLUE, '600')
    body += text(843, 116, 'Свод по товарам', 23, GREEN, '600')
    sales = [(product, quantity) for _, product, quantity in MINI_ROWS]
    body += grid(40, 143, (188, 101), [('product_name', 'units'), *sales])
    body += arrow(338, 218, 454, 207)
    body += arrow(338, 268, 454, 303, GOLD)
    body += arrow(338, 318, 454, 224)
    body += box(470, 163, 259, 80, ['кабель', '2 + 3 = 5 шт.'])
    body += box(470, 263, 259, 80, ['чайник', '1 шт.'], GOLD, '#f8f2e3')
    body += arrow(741, 212, 796, 212)
    body += arrow(741, 303, 796, 269, GOLD)
    body += grid(812, 143, (180, 88), [('product_name', 'units'), ('кабель', 5), ('чайник', 1)])
    body += text(40, 411, 'Две продажи кабеля дали одну строку в своде. Всего продано по-прежнему 6 штук.', 23)
    save('groupby-sum.svg', 'Группировка продаж по названию товара',
         'Первая и третья строки с кабелем попадают в одну группу и дают 2 плюс 3, всего 5 штук. Группа чайника даёт 1. После суммирования в таблице две строки.', body, 450)


def numpy_axes():
    body = text(40, 52, 'Сколько магазин потратил на рекламу?', 32, weight='600')
    body += code_text(40, 103, 'a.shape → (2, 3)', 25)
    body += text(345, 103, 'Два месяца, три канала. Все суммы в рублях.', 24)
    spending = [(8000, 0, 3000), (18000, 0, 4000)]
    rows = [('Месяц', 'Поиск', 'Прямой', 'Соцсети')]
    for month, amounts in zip(('Январь', 'Февраль'), spending):
        rows.append((month, *(f'{amount:,}'.replace(',', ' ') for amount in amounts)))
    body += grid(40, 150, (150, 150, 150, 150), rows, index=True, row_height=62)
    body += code_text(789, 158, 'a.sum(axis=1)', 26, GREEN)
    body += text(789, 192, 'За каждый месяц', 24, GREEN, '600')
    for i, amounts in enumerate(spending):
        center = 243 + i * 62
        body += arrow(652, center, 760, center, GREEN)
        body += text(789, center + 8, f'{sum(amounts):,}'.replace(',', ' '), 28, GREEN, '600')
    for i, amounts in enumerate(zip(*spending)):
        center = 265 + i * 150
        body += arrow(center, 347, center, 390)
        body += text(center, 432, f'{sum(amounts):,}'.replace(',', ' '), 28, BLUE, '600', 'middle')
    body += code_text(789, 397, 'a.sum(axis=0)', 26, BLUE)
    body += text(789, 432, 'За два месяца по каналу', 23, BLUE, '600')
    save('numpy-axes.svg', 'Расходы на рекламу по месяцу и по каналу',
         'У массива две строки и три столбца. В январе расходы на поиск, прямой канал и соцсети составили '
         '8000, 0 и 3000 рублей. В феврале — 18000, 0 и 4000 рублей. '
         'Сумма по оси 1 даёт месячные итоги 11000 и 22000 рублей. '
         'Сумма по оси 0 даёт по каналам 26000, 0 и 7000 рублей.', body, 480)


def one_to_one_merge():
    body = text(40, 50, 'one_to_one — ключ уникален в каждой таблице', 32, weight='600')
    body += text(40, 92, 'Ключ — пара «месяц, канал». Возьмём данные за февраль.', 24)

    body += text(40, 151, 'Свод продаж', 25, BLUE, '600')
    sales = [
        ('Месяц', 'Канал', 'Выручка, ₽'),
        ('2026-02', 'поиск', '76 800'),
        ('2026-02', 'прямой', '8 100'),
    ]
    body += grid(40, 171, (145, 177, 158), sales, row_height=48)

    body += text(600, 151, 'Расходы на рекламу', 25, BLUE, '600')
    ads = [
        ('Месяц', 'Канал', 'Расход, ₽'),
        ('2026-02', 'поиск', '18 000'),
        ('2026-02', 'соцсети', '4 000'),
        ('2026-02', 'прямой', '0'),
    ]
    body += grid(600, 171, (145, 177, 158), ads, marked={(2, 1), (2, 2)}, row_height=48)
    body += arrow(280, 323, 280, 399) + arrow(840, 371, 840, 399)
    body += code_text(560, 394, 'how="outer"', 24, BLUE, 'middle')

    joined = [
        ('Месяц', 'Канал', 'Выручка, ₽', 'Расход, ₽', '_merge'),
        ('2026-02', 'поиск', '76 800', '18 000', 'both'),
        ('2026-02', 'прямой', '8 100', '0', 'both'),
        ('2026-02', 'соцсети', 'пропуск', '4 000', 'right_only'),
    ]
    body += grid(120, 410, (156, 180, 184, 174, 186), joined, marked={(3, 1), (3, 3), (3, 4)}, row_height=48)
    body += text(40, 657, 'У соцсетей есть только расход. outer сохраняет эту строку и её 4 000 ₽.', 24)
    body += text(40, 702, 'Повтор пары в любой таблице вызовет MergeError при validate="one_to_one".', 23, RED)
    save('merge-one-to-one.svg', 'Соединение один к одному по месяцу и каналу',
         'В каждом февральском своде канал встречается не более раза. Поиск и прямой канал есть с обеих сторон. '
         'Соцсети есть только в рекламе. После внешнего соединения у них пропуск в выручке, расход 4 000 рублей и метка right_only.',
         body, 740)


def main():
    dataframe_anatomy()
    series_or_frame()
    label_and_position()
    boolean_mask()
    grouped_units()
    numpy_axes()
    one_to_one_merge()

    b=text(35,47,'Сначала строки событий, затем месячные расходы',29,weight='600')
    b+=box(35,85,310,100,['transactions.csv','117 строк выгрузки'])
    b+=box(405,85,310,100,['products.csv','4 уникальных товара'])
    b+=box(775,85,310,100,['advertising.csv','6 пар «месяц + канал»'])
    b+=arrow(190,185,220,290)+arrow(560,185,530,290)
    b+=box(35,300,680,110,['Проверить и посчитать товарные строки','3 повтора, 8 отказов и 6 отмен — отдельно','100 принятых событий для расчёта'],GREEN,'#edf5ed')
    b+=arrow(245,410,245,490)
    b+=box(35,500,400,100,['Свод продаж','5 пар «месяц + канал»'])
    b+=arrow(435,550,495,550)
    b+=box(505,500,580,100,['Свод + реклама → 6 групп','Расход без продаж тоже остаётся','По нему и собираем два месячных итога'],GREEN,'#edf5ed')
    b+=arrow(930,185,930,490)
    b+=text(35,657,'В своде каждый месячный расход канала учтён ровно один раз.',22,GREEN)
    save('data-to-report.svg','Уровни данных и порядок расчёта','События соединяются с товарами после проверок. Реклама присоединяется только к своду по месяцу и каналу; группа без продаж сохраняется.',b,695)

    b=text(35,47,'many_to_one — несколько продаж находят один товар',29,weight='600')
    b+=text(35,97,'Справа ключ уникален',23,GREEN,weight='600')
    b+=box(35,120,265,110,['Две продажи','A → товар 001','B → товар 001'])
    b+=arrow(305,175,355,175)
    b+=box(365,120,305,110,['Одна строка товара','001 → стоимость 1500'])
    b+=arrow(675,175,725,175)
    b+=box(735,120,350,110,['Две строки результата','На один чайник — 1 500 ₽'],GREEN,'#edf5ed')
    b+=text(35,301,'Справа один ключ встречается дважды',23,RED,weight='600')
    b+=box(35,325,265,110,['Две продажи','A → товар 001','B → товар 001'])
    b+=arrow(305,380,355,380)
    b+=box(365,325,305,110,['Две строки товара','001 → стоимость 1500','001 → стоимость 1500'],RED,'#faefea')
    b+=arrow(675,380,725,380,RED)
    b+=box(735,325,350,110,['Без проверки: 4 строки','Каждая продажа удвоилась'],RED,'#faefea')
    b+=text(35,492,'validate="many_to_one" останавливает второй случай до расчёта.',24,GREEN)
    b+=text(35,535,'Но даже уникальный месячный расход нельзя суммировать у товарных строк.',20,RED)
    save('merge-cardinality.svg','Число совпадений при merge','Две продажи и одна строка товара дают две строки. Две строки того же товара справа дали бы четыре; validate many_to_one отклоняет такой справочник.',b,575)

    b=text(35,47,'Что именно должно иметь одинаковый вес?',29,weight='600')
    b+=box(35,90,500,100,['Одна строка: 1 лампа по 1200 руб.','Другая строка: 5 кабелей по 400 руб.'])
    b+=box(585,90,500,100,['Среднее по двум строкам','(1200 + 400) / 2 = 800 руб.'],GOLD,'#f8f2e3')
    b+=text(35,248,'Цена одной проданной единицы',25,GREEN,weight='600')
    for i in range(6):
        x=35+i*175
        fill='#f4e8d4' if i==0 else '#e4eef4'
        b+=box(x,280,150,95,['Лампа' if i==0 else 'Кабель','1200 руб.' if i==0 else '400 руб.'],GOLD if i==0 else BLUE,fill)
    b+=text(35,435,'(1 × 1200 + 5 × 400) / (1 + 5) = 533,33… руб.',28,GREEN,weight='600')
    b+=text(35,488,'Теперь каждая из шести проданных вещей имеет одинаковый вес.',22)
    b+=text(35,531,'При изменении состава продаж эта средняя меняется даже без изменения цен.',20,RED)
    save('weighted-price.svg','Средняя цена строки и средняя цена единицы','Среднее двух строк равно800рублям, но средняя цена одной из шести проданных единиц равна533,33рубля. Веса определяются смыслом показателя.',b,570)

    b=text(35,47,'Метки и позиции — два разных правила',29,weight='600')
    b+=box(35,90,285,130,['left','А →100','Б →200'])
    b+=box(415,90,285,130,['right','Б →10','А →20'])
    b+=box(795,90,290,130,['pandas: по меткам','А →100 +20 =120','Б →200 +10 =210'],GREEN,'#edf5ed')
    b+=text(365,166,'+',34,anchor='middle')+arrow(705,155,785,155)
    b+=text(35,290,'После to_numpy() у чисел больше нет подписей строк',24,RED,weight='600')
    b+=box(35,330,285,110,['[100,200]','Тот же порядок left'])
    b+=box(415,330,285,110,['[10,20]','Тот же порядок right'])
    b+=box(795,330,290,110,['NumPy: по позициям','[110,220]'],RED,'#faefea')
    b+=text(365,396,'+',34,anchor='middle')+arrow(705,385,785,385,RED)
    b+=text(35,502,'Одинаковая длина не доказывает соответствие клиентов, товаров или дат.',22)
    save('index-alignment.svg','Выравнивание Series и позиционные массивы','Series сопоставляет метки А и Б. После удаления индексов NumPy складывает числа на одинаковых позициях, что даёт другой результат.',b,545)

    b = text(40, 52, 'Сколько останется на кабелях при каждой цене и объёме?', 31, weight='600')
    b += text(40, 104, 'Магазин закупает кабель за 320 ₽. Из выручки вычитаем стоимость проданных кабелей.', 23)
    b += text(40, 173, 'Две заданные пары', 25, BLUE, '600')
    b += box(40, 200, 375, 85, ['400 ₽ и 100 штук', '(400 − 320) × 100 = 8 000 ₽'])
    b += box(40, 306, 375, 85, ['360 ₽ и 130 штук', '(360 − 320) × 130 = 5 200 ₽'])
    b += text(465, 173, 'Все четыре сочетания', 25, GREEN, '600')
    prices, volumes = (400, 360), (100, 130)
    grid_rows = [('Цена', *(f'{volume} штук' for volume in volumes))]
    for price in prices:
        margins = [f'{(price - 320) * volume:,} ₽'.replace(',', ' ') for volume in volumes]
        grid_rows.append((f'{price} ₽', *margins))
    b += grid(465, 200, (135, 225, 225), grid_rows, index=True, marked={(1, 1), (2, 2)}, row_height=63)
    b += text(465, 427, 'Две пары слева занимают диагональ таблицы.', 22)
    b += text(40, 491, 'При цене 360 ₽ с кабеля остаётся 40 ₽. Для прежних 8 000 ₽ нужно продать 200 штук.', 23)
    save('broadcast-scenarios.svg', 'Две заданные пары и четыре сценария продажи кабелей',
         'При цене 400 рублей продажа 100 или 130 кабелей даёт 8000 или 10400 рублей после стоимости товара. '
         'При цене 360 рублей те же объёмы дают 4000 или 5200 рублей. Попарное умножение даёт только 8000 и 5200.',
         b, 530)
    print('Схемы лекции 12 сохранены.')

if __name__=='__main__':main()

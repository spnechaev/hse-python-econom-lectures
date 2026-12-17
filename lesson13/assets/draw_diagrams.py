"""Схемы лекции 13. Запуск из любой папки, только стандартная библиотека."""

from html import escape
from math import atan2, cos, sin
from pathlib import Path

ROOT = Path(__file__).resolve().parent
INK = "#1d3045"
MUTED = "#53657a"
RULE = "#c7d2da"
BLUE = "#245e7c"
GREEN = "#146655"
RED = "#a34932"
SKY = "#e5eff6"
MINT = "#e0f1e9"
PEACH = "#f9e9dd"
PAPER = "#fcfbf7"
WHITE = "#ffffff"


def text(x, y, value, size=22, color=INK, *, bold=False, center=False, mono=False):
    font = "Menlo, Consolas, monospace" if mono else "Arial, Helvetica, sans-serif"
    weight = 700 if bold else 400
    anchor = "middle" if center else "start"
    return (
        f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-family="{font}" '
        f'font-weight="{weight}" text-anchor="{anchor}" xml:space="preserve">'
        f"{escape(str(value))}</text>"
    )


def rect(x, y, w, h, fill, stroke="none", radius=10):
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
    )


def line(x1, y1, x2, y2, color=RULE, width=1.5):
    return f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{color}" stroke-width="{width}" fill="none"/>'


def arrow(x1, y1, x2, y2, color=BLUE):
    angle = atan2(y2 - y1, x2 - x1)
    points = [f"{x2},{y2}"]
    for side in (angle - 0.48, angle + 0.48):
        points.append(f"{x2 - 13 * cos(side):.1f},{y2 - 13 * sin(side):.1f}")
    return line(x1, y1, x2, y2, color, 2.6) + f'<polygon points="{" ".join(points)}" fill="{color}"/>'


def save(name, title, description, height, parts):
    elements = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="{height}" '
        f'viewBox="0 0 1100 {height}" role="img" aria-labelledby="title desc">',
        f'<title id="title">{escape(title)}</title>',
        f'<desc id="desc">{escape(description)}</desc>',
        rect(0, 0, 1100, height, PAPER, radius=16),
        text(38, 50, title, 32, bold=True),
        *parts,
        "</svg>",
    ]
    (ROOT / f"{name}.svg").write_text("\n".join(elements) + "\n", encoding="utf-8")


def positions():
    parts = []
    for i, (reader, seen) in enumerate([("Бухгалтер", 2), ("Управляющий", 1)]):
        y = 85 + i * 122
        parts.append(text(40, y + 35, reader, 26, bold=True))
        note = "Дважды вызвал next" if seen == 2 else "Один раз вызвал next"
        parts.append(text(40, y + 70, note, 20, MUTED))
        for j, amount in enumerate(["800 ₽", "2 400 ₽", "1 200 ₽"]):
            x = 295 + 258 * j
            if j < seen:
                fill, stroke, color, note = "#eef0f2", RULE, MUTED, "уже прочитан"
            elif j == seen:
                fill, stroke, color, note = MINT, GREEN, GREEN, "следующий чек"
            else:
                fill, stroke, color, note = WHITE, RULE, INK, "ещё впереди"
            parts += [
                rect(x, y, 238, 96, fill, stroke),
                text(x + 119, y + 40, amount, 28, color, bold=True, center=True),
                text(x + 119, y + 73, note, 20, color, center=True),
            ]
    parts.append(line(40, 333, 1058, 333))
    parts.append(text(40, 376, "Бухгалтеру осталось прочитать один чек, управляющему — два.", 24))
    save("positions", "Одна лента, два итератора",
         "Следующий чек у бухгалтера на 1 200 рублей, у управляющего — на 2 400.",
         408, parts)


def for_loop():
    parts = [
        rect(40, 78, 1020, 64, SKY),
        text(62, 118, "for amount in reader:", 23, BLUE, mono=True),
        arrow(372, 110, 426, 110),
        text(452, 118, "iter(reader)", 23, BLUE, mono=True),
        arrow(645, 110, 699, 110),
        text(726, 118, "Получили тот же reader", 23, BLUE),
    ]
    for position, result in enumerate(["800 ₽", "2 400 ₽", "1 200 ₽", "StopIteration"]):
        x = 40 + 264 * position
        cx = x + 114
        finished = position == 3
        color, fill = (RED, PEACH) if finished else (GREEN, MINT)
        parts += [
            text(cx, 193, f"Позиция {position}", 22, MUTED, center=True),
            rect(x, 212, 228, 123, fill, color),
            text(cx, 251, "next(reader)", 21, color, mono=True, center=True),
            text(cx, 304, result, 26, color, bold=True, center=True),
        ]
        if position:
            parts.append(arrow(x - 31, 274, x - 5, 274, MUTED))
    parts += [
        line(40, 359, 796, 359, GREEN, 3),
        line(832, 359, 1060, 359, RED, 3),
        text(418, 399, "Три раза заходим в тело цикла", 24, GREEN, bold=True, center=True),
        text(946, 399, "Выход из цикла", 23, RED, bold=True, center=True),
    ]
    save("for-loop", "Три чека, четыре вызова __next__",
         "Цикл один раз вызывает iter. На позициях 0, 1 и 2 он получает суммы, "
         "на позиции 3 возникает StopIteration.",
         435, parts)


def generator():
    parts = [rect(36, 83, 564, 257, WHITE, RULE)]
    rows = [
        "for line in lines:",
        "    amount = int(line)",
        '    print("Отдаю", amount)',
        "    yield amount",
        '    print("Продолжаю после", amount)',
    ]
    for i, source in enumerate(rows):
        y = 126 + 46 * i
        color = INK
        if i >= 3:
            color, fill = (BLUE, SKY) if i == 3 else (GREEN, MINT)
            parts.append(rect(46, y - 29, 544, 40, fill, radius=5))
        parts.append(text(55, y, source, 22, color, mono=True))
    parts += [
        arrow(590, 254, 662, 180, BLUE),
        arrow(662, 300, 590, 300, GREEN),
        text(682, 114, "Первый next", 26, BLUE, bold=True),
        text(682, 150, "Получили 800.", 22),
        text(682, 183, "Генератор остановился на yield.", 22),
        text(682, 254, "Второй next", 26, GREEN, bold=True),
        text(682, 290, "Печатаем «Продолжаю после 800».", 21),
        text(682, 322, "Читаем следующую строку.", 22),
        line(40, 373, 1060, 373),
        text(40, 416, "Когда генератор продолжает работу, в переменной amount по-прежнему 800.", 24),
    ]
    save("yield", "Что запомнил генератор",
         "При первом вызове next генератор выдаёт 800. При втором печатает прежнее значение amount и читает следующую строку.",
         449, parts)


def workers():
    parts = [
        line(550, 80, 550, 414),
        text(273, 113, "Два потока", 27, BLUE, bold=True, center=True),
        text(828, 113, "Два рабочих процесса", 27, GREEN, bold=True, center=True),
        rect(40, 141, 468, 222, SKY, BLUE),
        text(274, 177, "Один процесс", 21, BLUE, bold=True, center=True),
        rect(101, 280, 346, 59, WHITE, BLUE),
        text(274, 317, "Общий словарь registers", 22, BLUE, center=True),
    ]
    for j in range(2):
        cx = 167 + j * 214
        parts += [
            rect(cx - 92, 196, 184, 51, WHITE, RULE),
            text(cx, 229, f"Поток {j + 1}", 22, center=True),
            arrow(cx, 247, cx, 277),
        ]
        cx = 705 + j * 244
        parts += [
            rect(cx - 109, 141, 218, 222, MINT, GREEN),
            text(cx, 177, f"Процесс {j + 1}", 21, GREEN, center=True, bold=True),
            text(cx, 218, "Интерпретатор", 21, center=True),
            text(cx, 249, "Своя память", 21, center=True),
            arrow(cx, 265, cx, 295, GREEN),
            text(cx, 329, "Сумма", 23, GREEN, center=True, bold=True),
        ]
    parts += [
        text(274, 409, "Оба потока читают один словарь.", 22, center=True),
        text(828, 409, "Суммы получит основной процесс.", 22, center=True),
    ]
    save("workers", "Как устроена память у потоков и процессов",
         "Потоки одного процесса могут читать общий словарь. У каждого рабочего процесса своя память. Вычисленные суммы он передаёт в основной процесс.",
         446, parts)


def waiting():
    # Ось времени от x=260 до x=1040. Те же координаты использует waiting.html.
    parts = []
    for n in range(7):
        x = 260 + 130 * n
        parts.append(line(x, 103, x, 469, "#adbfc8" if n == 3 else "#dce3e6", 2 if n == 3 else 1.5))
        parts.append(text(x, 90, 100 * n, 20, MUTED, center=True))
    parts += [
        text(40, 90, "Время, мс", 20, MUTED),
        text(40, 133, "По очереди", 24, bold=True),
        text(40, 164, "один поток", 20, MUTED),
        text(40, 237, "Пул потоков", 24, bold=True),
        text(40, 269, "три потока", 20, MUTED),
        text(40, 387, "Три задачи", 24, bold=True),
        text(40, 419, "один поток asyncio", 20, MUTED),
        line(40, 186, 1060, 186),
        line(40, 332, 1060, 332),
    ]
    start = 260
    for i, (label, delay, color) in enumerate([("А", 300, BLUE), ("Б", 100, RED), ("В", 200, GREEN)]):
        width = delay * 1.3
        for x, y, h in [(start, 114, 50), (260, 201 + i * 41, 34), (260, 349 + i * 41, 34)]:
            parts += [
                rect(x + 1, y, width - 2, h, color, radius=5),
                text(x + width / 2, y + h / 2 + 7, f"{label}  ·  {delay}", 20, WHITE, center=True, bold=True),
            ]
        start += width
    parts += [
        text(40, 510, "Полоса показывает время ожидания ответа. Отправку запроса считаем мгновенной.", 22),
    ]
    save("waiting", "Три кассы. Когда придёт последний ответ?",
         "Последовательные запросы к А, Б, В завершаются через 300, 400 и 600 миллисекунд. При одновременном старте ответы приходят через 300, 100 и 200 миллисекунд.",
         540, parts)


if __name__ == "__main__":
    positions()
    for_loop()
    generator()
    workers()
    waiting()

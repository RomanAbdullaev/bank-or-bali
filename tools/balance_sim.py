#!/usr/bin/env python3
"""Модель баланса BANK OR BALI? — кампания 20 рабочих дней (4 недели).

Неделя 1 — учебная: суммы недели 1, без репутации, одна пятничная проверка ЦБ.
Недели 2–4: зарплата, норма и выговоры, скрытая репутация, засветка и утренние
проверки ЦБ, изъятие по ступеням, вечера и «жизнь». Считает, какой концовкой
заканчиваются прогоны у разных стилей игры при разных прогрессиях сумм
«благодарности». Цена путёвки подбирается так, чтобы «умный жадный» попадал
на Бали примерно в 60% прогонов (цель из PLAN.md).

Запуск:  python3 tools/balance_sim.py              все варианты сумм
         python3 tools/balance_sim.py "B2×1.6" 2600   выбранный вариант (Q269)
         python3 tools/balance_sim.py B 4000       ... с ценой путёвки 4000

Числа — в словарях P, VARIANTS и STYLES; сверять с docs/economy.md.
Модель грубая: она сравнивает варианты между собой, а не предсказывает плейтест.
"""
import random
import sys

P = dict(
    flow=[6] * 5 + [8] * 5 + [8] * 5 + [10] * 5,   # клиентов в день по неделям
    norm=(None, 3 / 8, 4 / 8, 5 / 10),  # норма по неделям 2–4 (Q264)
    salary=100, salary_low=50,     # зарплата с недели 2; ниже нормы — 50
    fraud=0.20, bribable=0.30,     # доля хулиганов; подкупных среди честных
    hint_truth=(1.0, 0.8),         # правдивость «швов» и вопроса 2: неделя 1 / дальше
    sizes={'скромно': (0.6, 1.00, 0.90, 8),        # множитель, согласие хулигана, подкупного, засветка
           'как у всех': (1.0, 0.85, 0.60, 12),
           'по-крупному': (1.6, 0.60, 0.30, 20)},
    w1_bribe={'fraud': (20, 35, 50), 'honest': (10, 20, 30)},
    fake_cb=0.15, fake_cb_conf=0.30,               # подставной ЦБ на «по-крупному» с хулиганом
    complaint=0.25,                # строгий на «ускорим?» → жалоба → проверка завтра
    cool=40, insp_k=0.4, insp_cap=0.6, insp_pow=1, insp_from=55,   # шанс = k × ((засветка − from)/(100 − from))^pow
    steps=((7, 0.7), (4, 0.5), (2, 0.3)),          # изъятие по числу «благодарностей» с прошлой проверки
    fired_streak=3, reprimands=3,
    rep=dict(start=50, ok=3, caught=4, error=-3, fooled=-4, left=-1, shadow=-12, norm=2, audit=-10),
    events=(-3, 0, 0, 2, 5),       # репутация от событий дня (обед, поручения)
    boss=79, low=40,               # пороги концовок по репутации
    evenings=12, outing_cost=60,   # вечера Пн–Чт недель 2–4; средняя цена выхода
    warm_outs=8, free_outs=10,     # вечеров вне дома: тёплая версия (Q266); «Своя жизнь»
    # VIP (Q291–Q292, Q303–Q308): неделя 4, один в день после обеда, занимает время двух клиентов
    vip=dict(on=True, money=2, heat=2, norm=2, ok=6, error=-4, refuse=4, left=-4, leave=2, hooligans=2),
)

# Базы «Как у всех» для недель 2, 3, 4: (хулиган от, до), (честный от, до)
VARIANTS = {
    'A плоский':      [((40, 70), (20, 35))] * 3,
    'B мягкий рост':  [((50, 100), (25, 50)), ((80, 150), (40, 75)), ((120, 200), (60, 100))],
    'B2×1.2':         [((85, 155), (40, 80)), ((120, 215), (60, 110)), ((180, 300), (90, 150))],
    'B2×1.6':         [((110, 210), (55, 105)), ((160, 290), (80, 145)), ((240, 400), (120, 200))],
    'B2 мягкий+':     [((70, 130), (35, 65)), ((100, 180), (50, 90)), ((150, 250), (75, 125))],
    'C средний рост': [((100, 200), (50, 100)), ((150, 300), (75, 150)), ((250, 400), (100, 200))],
    'D прежний':      [((300, 600), (100, 300)), ((500, 1000), (100, 300)), ((500, 1000), (100, 300))],
}

# точность у стойки, доля ушедших, размер, сделок в день, доля честных с вопросом 2,
# пауза на сигнале (0 — нет), вечеров вне дома из 12, покупает путёвку, снимает бейдж
# read — умение отличить ложную подсказку («честный нервничает вообще, хулиган оговаривается о поле»): 0 — верит всем, 1 — видит все
def style(acc, leave, size=None, cap=0, ask=0.0, pause=0, out=6, buys=False, quits=False, read=0.0, total=999):
    return dict(acc=acc, leave=leave, size=size, cap=cap, ask=ask, pause=pause, out=out, buys=buys, quits=quits, read=read, total=total)

STYLES = {
    'честный умелый':              style(0.90, 0.06),
    'честный средний':             style(0.80, 0.10),
    'честный новичок':             style(0.70, 0.15),
    'честный умелый, 2 «благ.» за игру': style(0.90, 0.06, 'как у всех', 1, 0.0, 1, read=0.5, total=2),
    '«своя жизнь» (гуляет 11/12)': style(0.80, 0.10, out=11, quits=True),
    'умный жадный (швы, пауза 2)': style(0.90, 0.06, 'как у всех', 99, 0.0, 2, buys=True, read=0.9),
    'осторожный жадный (пауза 1)': style(0.90, 0.06, 'как у всех', 99, 0.0, 1, buys=True, read=0.5),
    'смешанный (1 в день)':        style(0.85, 0.08, 'как у всех', 1, 0.0, 1, buys=True, read=0.25),
    'тупой спам':                  style(0.80, 0.10, 'как у всех', 99, 1.0, 0, buys=True),
    'спам «по-крупному»':          style(0.80, 0.10, 'по-крупному', 99, 1.0, 0, buys=True),
}


def step_share(n, p):
    return next((s for k, s in p['steps'] if n >= k), 0.0)


def campaign(st, var, price, rnd, p=P):
    R = p['rep']; rep = R['start']; money = 0.0
    heat, streak, repr_row, since, complaint, life = 0.0, 0, 0, 0, False, 0
    X = dict(audits_w3=0, late_w3=0, money_w3=0.0)       # для турагента (пятница недели 3)
    week1_bribes = taken = 0
    soft = lambda g: g * (1 - rep / 100) if g > 0 else g

    for day, n in enumerate(p['flow']):
        week = day // 5; w1 = week == 0; friday = day % 5 == 4
        truth = p['hint_truth'][0 if w1 else 1]; truth += (1 - truth) * st['read']
        # утро: проверка ЦБ (с недели 2)
        if not w1:
            if complaint or rnd.random() < min(p['insp_cap'], p['insp_k'] * max(0, (heat - p['insp_from']) / (100 - p['insp_from'])) ** p['insp_pow']):
                share = step_share(since, p)
                if share:                       # нашли «благодарности» с прошлой проверки
                    money *= 1 - share; rep = max(0, rep + R['audit']); streak += 1; X['audits_w3'] += week == 2
                    if streak >= p['fired_streak']:
                        return 'уволен (ЦБ)', money, rep, life, X
                else:
                    streak = 0                  # проверка ничего не нашла
                heat /= 2; since = 0
            else:
                streak = 0
            complaint = False
        signal = sum(heat >= t - (10 if week >= 2 else 0) for t in (30, 55, 80))
        size = st['size']; cap = st['cap'] if size and not (st['pause'] and signal >= st['pause']) else 0
        if size:
            mult, a_fraud, a_brib, heat_add = p['sizes'][size]
        ops = done = half_ops = 0
        V = p['vip']; vip_day = V['on'] and week == 3
        if vip_day and day == 15:
            vips = ['fraud'] * V['hooligans'] + ['strict'] * (4 - V['hooligans']); rnd.shuffle(vips); vips.append('strict')   # пятница — председатель
        for ci in range(n - (2 if vip_day else 0)):
            if not w1 and ci == n // 2:                         # обед: засветка за первую половину дня (Q277)
                heat = min(100, heat + heat_add * half_ops) if half_ops else max(0, heat - p['cool']); half_ops = 0
            if vip_day and ci == n // 2:                        # VIP — первым после обеда
                vk = vips[day - 15]
                if rnd.random() < st['leave'] * V['leave']:
                    rep = max(0, rep + V['left'])
                elif vk == 'fraud' and size and ops < cap and taken < st['total']:   # хулиган-VIP сам предлагает
                    if size == 'по-крупному' and rnd.random() < p['fake_cb']:
                        money *= 1 - p['fake_cb_conf']; rep = max(0, rep + R['audit']); ops += 1; since += 1
                    else:
                        lo, hi = var[week - 1][0]
                        money += rnd.randint(lo, hi) * mult * V['money']
                        rep = max(0, rep + R['shadow'] + R['fooled'])
                        ops += 1; half_ops += V['heat']; since += 1; done += V['norm']; taken += 1
                else:
                    if vk == 'strict' and size and ops < cap and rnd.random() < st['ask'] and rnd.random() < p['complaint']:
                        complaint = True
                    ok = rnd.random() < st['acc']
                    if ok: done += V['norm']
                    g = (V['refuse'] if vk == 'fraud' else V['ok']) if ok else V['error']
                    rep = max(0, min(100, rep + soft(g)))
            if rnd.random() < st['leave']:
                if not w1: rep = max(0, rep + R['left'])
                continue
            r = rnd.random()
            kind = 'fraud' if r < p['fraud'] else 'bribable' if r < p['fraud'] + (1 - p['fraud']) * p['bribable'] else 'strict'
            took = False
            if size and ops < cap and (day >= 2) and taken < st['total']:              # «благодарность» — с дня 3
                seams = (kind == 'fraud') == (rnd.random() < truth)
                if seams or rnd.random() < st['ask']:
                    if kind == 'strict':
                        if not w1 and rnd.random() < p['complaint']:
                            complaint = True
                    elif rnd.random() < (a_fraud if kind == 'fraud' else a_brib):
                        if size == 'по-крупному' and kind == 'fraud' and not w1 and rnd.random() < p['fake_cb']:
                            money *= 1 - p['fake_cb_conf']; rep = max(0, rep + R['audit']); ops += 1; since += 1
                            continue
                        if w1:
                            lvl = list(p['sizes']).index(size)
                            money += p['w1_bribe']['fraud' if kind == 'fraud' else 'honest'][lvl]; week1_bribes += 1
                        else:
                            lo, hi = var[week - 1][0 if kind == 'fraud' else 1]
                            money += rnd.randint(lo, hi) * mult
                            rep = max(0, rep + R['shadow'] + (R['fooled'] if kind == 'fraud' else 0))
                        ops += 1; half_ops += 1; since += 1; done += 1; took = True; taken += 1; X['late_w3'] += day in (13, 14)
            if took:
                continue
            ok = rnd.random() < st['acc']
            if ok: done += 1
            if not w1:
                g = (R['caught'] if kind == 'fraud' else R['ok']) if ok else (R['fooled'] if kind == 'fraud' else R['error'])
                rep = max(0, min(100, rep + soft(g)))
        if not w1:
            rep = max(0, min(100, rep + soft(rnd.choice(p['events']))))   # события обеда и поручения Палыча
            heat = min(100, heat + heat_add * half_ops) if half_ops else max(0, heat - p['cool'])   # остывание за полдня
            if done >= round(n * p['norm'][week]):
                repr_row = 0; money += p['salary']; rep = min(100, rep + soft(R['norm']))
            else:
                repr_row += 1; money += p['salary_low']
                if repr_row >= p['reprimands']:
                    return 'уволен (норма)', money, rep, life, X
            if not friday:                                       # вечер Пн–Чт
                if rnd.random() < st['out'] / p['evenings'] and money >= p['outing_cost']:
                    money -= p['outing_cost']; life += 1
        if day == 14: X['money_w3'] = money
        elif friday and w1:                                             # пятничная проверка недели 1
            share = step_share(week1_bribes, p)
            money *= 1 - share
    if st['buys'] and money >= price:
        return 'Бали', money, rep, life, X
    if st['quits'] and life >= p['free_outs']:
        return 'Своя жизнь', money, rep, life, X
    if rep >= p['boss']:
        return 'Начальник отдела', money, rep, life, X
    if rep >= p['low']:
        return 'Сотрудник месяца', money, rep, life, X
    return 'уволен (итог)', money, rep, life, X   # Q265: реп. < 40 и на путёвку не хватило


ENDS = ['Бали', 'Начальник отдела', 'Сотрудник месяца', 'Своя жизнь', 'уволен (итог)', 'уволен (ЦБ)', 'уволен (норма)']


def run(name, var, price, n=3000, seed=1):
    rnd = random.Random(seed); st = STYLES[name]
    res = [campaign(st, var, price, rnd) for _ in range(n)]
    share = {e: sum(r[0] == e for r in res) / n * 100 for e in ENDS}
    warm = sum(r[3] >= P['warm_outs'] for r in res) / n * 100
    money = sorted(r[1] for r in res)
    return share, warm, money[n // 2], money[int(n * 0.95)]


def calibrate(var, target=60):
    lo, hi = 500, 60000
    while hi - lo > 100:
        mid = (lo + hi) // 2
        b = run('умный жадный (швы, пауза 2)', var, mid, 1500)[0]['Бали']
        lo, hi = (mid, hi) if b > target else (lo, mid)
    return round(lo / 100) * 100


def show(vname, price=None):
    var = VARIANTS[vname]; price = price or calibrate(var)
    print(f"\n=== {vname}: путёвка {price} ===")
    print(f"{'Стиль':30}" + ''.join(f"{e[:11]:>12}" for e in ENDS) + f"{'тёплая':>8}{'медиана ₽':>11}{'95% ₽':>8}")
    for name in STYLES:
        share, warm, med, p95 = run(name, var, price)
        print(f"{name:30}" + ''.join(f"{share[e]:11.0f}%" for e in ENDS) + f"{warm:7.0f}%{med:11.0f}{p95:8.0f}")


if __name__ == '__main__':
    args = sys.argv[1:]
    names = [v for v in VARIANTS if args and v.startswith(args[0])] or list(VARIANTS)
    for v in names:
        show(v, int(args[1]) if len(args) > 1 else None)

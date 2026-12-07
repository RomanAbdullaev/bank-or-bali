#!/usr/bin/env python3
"""Модель экономики «Теневого» для BANK OR BALI?

Прогоняет 10 дней кампании для разных стилей жадного игрока и считает,
какая доля прогонов набирает на путёвку и сколько заканчивается увольнением.

Запуск:  python3 tools/balance_sim.py            (таблица по стилям)
         python3 tools/balance_sim.py --grid     (перебор чисел засветки)
         python3 tools/balance_sim.py --rep      (репутация честного игрока по уровням)

Все числа — в словаре P ниже; меняйте их там и сверяйте с GDD.md.
"""
import random
import sys

P = dict(
    flow=[6, 6, 8, 8, 8, 8, 8, 8, 10, 10],  # клиентов в день
    start=200, salary=100, bali=5000,      # путёвка — Q125
    fraud=0.20,                  # доля мошенников
    bribable=0.30,               # доля подкупных среди честных
    hint_truth=(1.0, 0.8),       # правдивость подсказок: 1-я / 2-я неделя
    # размер сделки: множитель суммы, согласие мошенника, согласие подкупного, прирост засветки
    sizes={'скромно': (0.6, 1.00, 0.90, 8),       # засветка — Q123
           'как у всех': (1.0, 0.85, 0.60, 12),
           'по-крупному': (1.6, 0.60, 0.30, 20)},
    bribe_fraud=((300, 600), (500, 1000)),  # база мошенника: 1-я / 2-я неделя
    bribe_honest=(100, 300),
    fake_cb=0.15, fake_cb_conf=0.30,        # подставной ЦБ на «по-крупному»
    complaint=0.25,              # «намекаете?!» → жалоба → проверка завтра
    cool=40,                     # остывание за день без теневых
    insp_k=0.4, insp_cap=0.6,    # шанс проверки = засветка × k, не больше cap
    conf=0.30,                   # конфискация при проверке
    fired_streak=3,              # проверок подряд → увольнение
)


def campaign(strat, rnd, p=P):
    money, heat, streak, complaint = p['start'], 0.0, 0, False
    for day, n in enumerate(p['flow']):
        wk2 = day >= 5
        # утро: проверка
        if complaint or rnd.random() < min(p['insp_cap'], heat * p['insp_k'] / 100):
            money *= 1 - p['conf']
            heat /= 2
            streak += 1
            if streak >= p['fired_streak']:
                return money, 'уволен'
        else:
            streak = 0
        complaint = False
        money += p['salary']
        signal = sum(heat >= t - (10 if wk2 else 0) for t in (30, 55, 80))
        size, cap, ask_honest = strat(signal, day)
        mult, a_fraud, a_brib, heat_add = p['sizes'][size]
        truth = p['hint_truth'][wk2]
        ops = 0
        for _ in range(n):
            if ops >= cap:
                break
            r = rnd.random()
            if r < p['fraud']:
                kind = 'fraud'
            elif r < p['fraud'] + (1 - p['fraud']) * p['bribable']:
                kind = 'bribable'
            else:
                kind = 'strict'
            # «швы» в вопросе 1 выдают мошенника; честному вопрос 2 задаём с долей ask_honest
            seams = (kind == 'fraud') == (rnd.random() < truth)
            if not seams and rnd.random() >= ask_honest:
                continue
            # вопрос 2 «Может, ускорим?»
            if kind == 'strict':
                if rnd.random() < truth:
                    if rnd.random() < p['complaint']:
                        complaint = True
                    continue
                # ложная подсказка: игрок предлагает строгому → тот уходит, 20% жалоба
                if rnd.random() < 0.20:
                    complaint = True
                continue
            agree = a_fraud if kind == 'fraud' else a_brib
            if rnd.random() >= agree:
                continue
            lo, hi = p['bribe_fraud'][wk2] if kind == 'fraud' else p['bribe_honest']
            if size == 'по-крупному' and kind == 'fraud' and rnd.random() < p['fake_cb']:
                money *= 1 - p['fake_cb_conf']
                ops += 1
                continue
            money += rnd.randint(lo, hi) * mult
            ops += 1
        heat = min(100, heat + heat_add * ops) if ops else max(0, heat - p['cool'])
    return money, 'бали' if money >= p['bali'] else 'не хватило'


STRATS = {
    # (размер, максимум сделок в день, доля честных, которым задаём вопрос 2)
    'тупой спам: всех спрашивает, со всех берёт': lambda s, d: ('как у всех', 99, 1.0),
    'тупой спам «по-крупному»': lambda s, d: ('по-крупному', 99, 1.0),
    'спам только по «швам»': lambda s, d: ('как у всех', 99, 0.0),
    'по «швам» + треть честных': lambda s, d: ('как у всех', 99, 0.33),
    'по «швам», пауза на 2-м сигнале': lambda s, d: ('как у всех', 0 if s >= 2 else 99, 0.0),
    'по «швам», пауза на 1-м сигнале': lambda s, d: ('как у всех', 0 if s >= 1 else 99, 0.0),
    'по «швам», скромно, пауза на 2-м': lambda s, d: ('скромно', 0 if s >= 2 else 99, 0.0),
    'смешанный: 1 в день, пауза на 1-м': lambda s, d: ('как у всех', 0 if s >= 1 else 1, 0.0),
}


def table(n=5000, seed=1, p=P):
    rows = []
    for name, f in STRATS.items():
        rnd = random.Random(seed)
        res = [campaign(f, rnd, p) for _ in range(n)]
        bali = sum(r[1] == 'бали' for r in res) / n * 100
        fired = sum(r[1] == 'уволен' for r in res) / n * 100
        avg = sum(r[0] for r in res) / n
        rows.append((name, bali, fired, avg))
    return rows


def show(rows):
    print(f"{'Стиль':44} {'Бали':>6} {'Уволен':>7} {'Ср. денег':>10}")
    for name, b, f, a in rows:
        print(f"{name:44} {b:5.0f}% {f:6.0f}% {a:10.0f}")


# ---------- Репутация честного игрока (GDD 0.32, Q151) ----------
REP = dict(ok=2, caught=4, error=-4, fooled=-4, left=-3, norm=2, start=50,
           soft_cap=True,   # прирост × (1 − репутация/100), штрафы полные
           pressure=0)      # утреннее давление (отменено, Q151)
HONEST = {  # точность решений у стойки, доля ушедших клиентов
    'новичок': (0.70, 0.15), 'средний': (0.80, 0.10),
    'умелый': (0.90, 0.06), 'мастер': (0.95, 0.03)}


def honest_rep(acc, leave, rnd, r=REP, p=P):
    rep = r['start']
    cap = lambda g: g * (1 - rep / 100) if (g > 0 and r['soft_cap']) else g
    for n in p['flow']:
        rep = max(0, rep - r['pressure']); done = 0
        for _ in range(n):
            if rnd.random() < leave:
                g = r['left']
            else:
                fraud = rnd.random() < p['fraud']
                if rnd.random() < acc:
                    g = r['caught'] if fraud else r['ok']; done += 1
                else:
                    g = r['fooled'] if fraud else r['error']
            rep = max(0, min(100, rep + cap(g)))
        if done >= round(n * 5 / 8):
            rep = min(100, rep + cap(r['norm']))
        rep = max(0, min(100, rep + cap(rnd.choice([-3, 0, 0, 2, 5]))))  # события дня
    return rep


def rep_table(n=4000, seed=1):
    print(f"{'Честный игрок':10} {'Нач. отдела':>12} {'Сотр. месяца':>13} {'Уволен':>7} {'Ср. реп.':>9}")
    for name, (acc, leave) in HONEST.items():
        rnd = random.Random(seed); res = [honest_rep(acc, leave, rnd) for _ in range(n)]
        b = sum(x >= 70 for x in res) / n * 100; f = sum(x < 40 for x in res) / n * 100
        print(f"{name:10} {b:11.0f}% {100 - b - f:12.0f}% {f:6.0f}% {sum(res) / n:9.0f}")


if __name__ == '__main__':
    if '--rep' in sys.argv:
        rep_table(); sys.exit()
    if '--grid' in sys.argv:
        import itertools
        base = dict(P)
        for k, cool, small in itertools.product((0.4, 0.6, 0.8), (20, 30, 40), (8, 10, 12)):
            p = dict(base, insp_k=k, cool=cool,
                     sizes={'скромно': (0.6, 1.0, 0.9, small),
                            'как у всех': (1.0, 0.85, 0.6, round(small * 1.5)),
                            'по-крупному': (1.6, 0.6, 0.3, round(small * 2.5))})
            r = {name: b for name, b, _, _ in table(2000, p=p)}
            print(k, cool, small, ' | '.join(f"{v:3.0f}" for v in r.values()))
    else:
        show(table())

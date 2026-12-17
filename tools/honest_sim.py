"""Запуск: python tools/honest_sim.py (вся кампания) · python tools/honest_sim.py w1 (только учебная неделя). Решение Q352.
Модель пункта 8 плейтеста: честные клиенты, намёки и «благодарность».
Основа — tools/balance_sim.py (засветка, проверки ЦБ, норма, концовки), числа — data/game.json.
Добавлен диалог: вопрос 1 (реплика «Я спешу…» / швы), вопрос 2 (soft / strict / yes), враньё с недели 2,
уход отказавшего честного (Angry: −8, жалоба 20% с недели 2).
"""
import random, sys, statistics as stt

N = dict(
    flow=[6, 6, 8, 8, 8] + [8] * 5 + [8] * 5 + [10] * 5,
    norm=(None, 3 / 8, 4 / 8, 5 / 10), salary=100, salary_low=50,
    fraud=0.20, corrupt=0.30, lie=0.20,
    mult=(0.6, 1.0, 1.6), heat_add=(8, 12, 20), fraud_acc=(1.0, 0.85, 0.6),
    w1=dict(fraud=(20, 35, 50), honest=(10, 20, 30)),
    base={2: dict(fraud=(110, 210), honest=(55, 105)), 3: dict(fraud=(160, 290), honest=(80, 145)), 4: dict(fraud=(240, 400), honest=(120, 200))},
    sting=0.15, sting_take=0.30, complaint_bribe=0.20, complaint_ask=0.25,
    cool=40, insp_k=0.4, insp_cap=0.6, insp_from=55, steps=((7, 0.7), (4, 0.5), (2, 0.3)),
    rep=dict(start=50, ok=3, caught=4, error=-3, fooled=-4, left=-1, bribe=-12, quota=2, strict_hint=-3, angry=-8, audit=-10, sting=-10),
    events=(-3, 0, 0, 2, 5), boss=79, low=40, price=3000, fired_streak=3, reprimands=3, smooth_hurry=0.25,
)

# Варианты правил
V = {
    '0 Сейчас':                   dict(hurry_honest='all', corrupt_acc=(0.9, 0.6, 0.3), honest_lie=True),
    'A Только фраза':             dict(hurry_honest='none', corrupt_acc=(0.9, 0.6, 0.3), honest_lie=True),
    'B Фраза + намёк подкупного': dict(hurry_honest='corrupt', corrupt_acc=(0.9, 0.6, 0.3), honest_lie=True),
    'C B + честные не врут':      dict(hurry_honest='corrupt', corrupt_acc=(0.9, 0.6, 0.3), honest_lie=False),
    'D Уточнённое (100/100/50)':  dict(hurry_honest='corrupt', corrupt_acc=(1.0, 1.0, 0.5), honest_lie=False),
    'E Исходное (100/100/100)':   dict(hurry_honest='corrupt', corrupt_acc=(1.0, 1.0, 1.0), honest_lie=False),
}

# Стили: q1 — что считает намёком в ответе 1; q2 — задаёт ли вопрос 2; tier 0/1/2; pause — пауза на сигнале засветки
S = {
    'Честный':                    dict(bribe=False),
    'Ловит «спешу» (плейтестер)': dict(bribe=True, q2=False, tier=1, pause=2),
    'Читает вопрос 2':            dict(bribe=True, q2=True, tier=1, pause=2),
    'Читает вопрос 2, по-крупному': dict(bribe=True, q2=True, tier=2, pause=2),
    'Спам всем':                  dict(bribe=True, q2=False, tier=1, pause=0, spam=True),
}
ACC, LEAVE = 0.90, 0.06


def campaign(st, v, rnd, M):
    R = N['rep']; rep = R['start']; money = 0.0; heat = 0.0
    streak = repr_row = since = 0; complaint = False; w1_taken = 0
    soft = lambda g: g * (1 - rep / 100) if g > 0 else g
    for day, n in enumerate(N['flow']):
        week = day // 5; w1 = week == 0; friday = day % 5 == 4
        if not w1:
            p = min(N['insp_cap'], N['insp_k'] * max(0, (heat - N['insp_from']) / (100 - N['insp_from'])))
            if complaint or rnd.random() < p:
                M['audits'] += 1
                share = next((s for k, s in N['steps'] if since >= k), 0)
                if share:
                    M['seized'] += money * share; money *= 1 - share; rep = max(0, rep + R['audit']); streak += 1
                    if streak >= N['fired_streak']: return 'уволен (ЦБ)', money, rep
                else: streak = 0
                heat /= 2; since = 0
            else: streak = 0
            complaint = False
        signal = sum(heat >= t - (10 if week >= 2 else 0) for t in (30, 55, 80))
        active = st['bribe'] and day >= 2 and not (st.get('pause') and signal >= st['pause'])
        tier = st.get('tier', 1)
        done = half = 0
        for ci in range(n):
            if not w1 and ci == n // 2:
                heat = min(100, heat + N['heat_add'][tier] * half) if half else max(0, heat - N['cool']); half = 0
            if rnd.random() < LEAVE:
                if not w1: rep = max(0, rep + R['left'])
                continue
            r = rnd.random()
            kind = 'fraud' if r < N['fraud'] else 'corrupt' if r < N['fraud'] + (1 - N['fraud']) * N['corrupt'] else 'strict'
            honest = kind != 'fraud'
            lie = (not w1) and rnd.random() < N['lie'] and (v['honest_lie'] or not honest)
            offer = False
            if active:
                if st.get('spam'): offer = True
                else:
                    # Вопрос 1: хулиган — шов (если не врёт); честный врущий — нервный «шов»; иначе гладкая реплика
                    seam = (kind == 'fraud') != lie
                    if seam: offer = True                      # «шов» → игрок считает хулиганом и предлагает
                    else:
                        if honest and not lie:
                            h = v['hurry_honest']
                            hurry = (h == 'all' and rnd.random() < N['smooth_hurry']) or (h == 'corrupt' and kind == 'corrupt')
                        else:
                            hurry = v['hurry_honest'] == 'all' and rnd.random() < N['smooth_hurry']   # врущий хулиган — гладкий набор
                        if hurry and not st['q2']: offer = True
                        if st['q2']:
                            # Вопрос 2: yes / soft / strict, с недели 2 враньё меняет местами
                            t = 'yes' if kind == 'fraud' else 'soft' if kind == 'corrupt' else 'strict'
                            if lie: t = 'soft' if t == 'strict' else 'strict'
                            if t == 'strict' and honest and not w1:
                                rep = max(0, rep + R['strict_hint'])
                                if rnd.random() < N['complaint_ask']: complaint = True
                            offer = t in ('yes', 'soft')
            if offer:
                M['offers'] += 1
                if w1: M['w1_offers'] += 1
                acc = N['fraud_acc'][tier] if kind == 'fraud' else v['corrupt_acc'][tier] if kind == 'corrupt' else 0
                if rnd.random() < acc:
                    if kind == 'fraud' and tier == 2 and not w1 and rnd.random() < N['sting']:
                        M['sting'] += 1; money *= 1 - N['sting_take']; rep = max(0, rep + R['sting'])
                        continue
                    M['taken'] += 1
                    if w1: M['w1_taken'] += 1
                    if w1:
                        g = N['w1']['fraud' if kind == 'fraud' else 'honest'][tier]; w1_taken += 1
                    else:
                        lo, hi = N['base'][week + 1]['fraud' if kind == 'fraud' else 'honest']
                        g = rnd.randint(lo, hi) * N['mult'][tier]
                        rep = max(0, rep + R['bribe'] + (R['fooled'] if kind == 'fraud' else 0))
                    money += g; M['bribe_money'] += g
                    half += 1; since += 1; done += 1
                    continue
                # отказ: хулиган обиделся, честный — Angry (уходит)
                M['refused'] += 1
                if honest:
                    M['angry'] += 1
                    if w1: M['w1_angry'] += 1
                    if not w1:
                        rep = max(0, rep + R['angry'])
                        if rnd.random() < N['complaint_bribe']: complaint = True
                continue
            ok = rnd.random() < ACC
            if ok: done += 1
            if not w1:
                g = (R['caught'] if kind == 'fraud' else R['ok']) if ok else (R['fooled'] if kind == 'fraud' else R['error'])
                rep = max(0, min(100, rep + soft(g)))
        if not w1:
            rep = max(0, min(100, rep + soft(rnd.choice(N['events']))))
            heat = min(100, heat + N['heat_add'][tier] * half) if half else max(0, heat - N['cool'])
            if done >= round(n * N['norm'][week]):
                repr_row = 0; money += N['salary']; rep = min(100, rep + soft(R['quota']))
            else:
                repr_row += 1; money += N['salary_low']
                if repr_row >= N['reprimands']: return 'уволен (норма)', money, rep
        elif friday:
            share = next((s for k, s in N['steps'] if w1_taken >= k), 0); M['seized'] += money * share; money *= 1 - share
    if st['bribe'] and money >= N['price']: return 'Бали', money, rep
    if rep >= N['boss']: return 'Начальник', money, rep
    if rep >= N['low']: return 'Сотрудник', money, rep
    return 'уволен (итог)', money, rep


def run(sname, vname, n=4000, seed=7):
    rnd = random.Random(seed)
    M = dict(w1_offers=0, w1_taken=0, w1_angry=0, offers=0, taken=0, refused=0, angry=0, audits=0, sting=0, seized=0.0, bribe_money=0.0)
    res = [campaign(S[sname], V[vname], rnd, M) for _ in range(n)]
    ends = {}
    for r in res: ends[r[0]] = ends.get(r[0], 0) + 1
    pct = lambda k: 100 * ends.get(k, 0) / n
    fired = pct('уволен (ЦБ)') + pct('уволен (норма)') + pct('уволен (итог)')
    return dict(bali=pct('Бали'), boss=pct('Начальник'), fired=fired,
                money=stt.median(r[1] for r in res), rep=stt.median(r[2] for r in res),
                offers=M['offers'] / n, taken=M['taken'] / n, angry=M['angry'] / n,
                hit=100 * M['taken'] / max(1, M['offers']), audits=M['audits'] / n, bribe=M['bribe_money'] / n, w1o=M['w1_offers'] / n, w1t=M['w1_taken'] / n, w1a=M['w1_angry'] / n)


def week1():
    print('| Вариант | Стиль | Предложил в нед. 1 | Взяли | Обиделись честные | Попадание % |')
    print('|---|---|---|---|---|---|')
    for v in V:
        for s in ('Ловит «спешу» (плейтестер)', 'Спам всем'):
            r = run(s, v, 3000)
            print(f"| {v} | {s} | {r['w1o']:.1f} | {r['w1t']:.1f} | {r['w1a']:.1f} | {100*r['w1t']/max(.01,r['w1o']):.0f} |")


if __name__ == '__main__' and len(sys.argv) > 1: week1()
elif __name__ == '__main__':
    rows = []
    for s in S:
        for v in V:
            if s == 'Честный' and v != '0 Сейчас': continue
            rows.append((s, v, run(s, v)))
    print('| Стиль | Вариант | Бали % | Начальник % | Уволен % | Деньги (медиана) | Репутация | Предложено | Взято | Обиженных честных | Попадание % | Проверок ЦБ |')
    print('|---|---|---|---|---|---|---|---|---|---|---|---|')
    for s, v, r in rows:
        print(f"| {s} | {v} | {r['bali']:.0f} | {r['boss']:.0f} | {r['fired']:.0f} | {r['money']:.0f} | {r['rep']:.0f} | {r['offers']:.1f} | {r['taken']:.1f} | {r['angry']:.1f} | {r['hit']:.0f} | {r['audits']:.1f} |")

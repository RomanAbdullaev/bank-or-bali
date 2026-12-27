"""Портреты 40×48 (бюст): параметрический конструктор внешности (docs/world.md «Герой», docs/editor.md «look»)."""
import random
from pix import Img

W, H = 40, 48

SKIN = {'1': ('skin1', 'skin2'), '2': ('skin2', 'skin3'), '3': ('skin3', 'skin4'), '4': ('skin4', 'woodd')}
HAIR = {'black': ('night', 'ink'), 'brown': ('woodl', 'wood'), 'blond': ('gold', 'brass'), 'red': ('redl', 'red'), 'grey': ('fog', 'mist'), 'white': ('white', 'fog'), 'dark': ('woodd', 'ink')}
CLOTH = ['slate3', 'blue', 'green', 'red', 'woodl', 'brass', 'slate4', 'greend', 'redd', 'mist', 'uv', 'night']


def look_random(rng, g):
    return {
        'g': g, 'skin': rng.choice('1112234'), 'hair': rng.choice(['black', 'brown', 'brown', 'blond', 'red', 'dark'] + (['grey'] if rng.random() < .3 else [])),
        'style': rng.choice(['short', 'side', 'bald', 'curly', 'buzz']) if g == 'm' else rng.choice(['long', 'bun', 'bob', 'long', 'curly', 'pony']),
        'cloth': rng.choice(CLOTH), 'collar': rng.choice(['shirt', 'tee', 'tie', 'scarf', 'hoodie']),
        'glasses': rng.random() < .25 and rng.choice(['round', 'square']), 'beard': g == 'm' and rng.random() < .2, 'mustache': g == 'm' and rng.random() < .2,
        'hat': rng.random() < .15 and rng.choice(['beanie', 'cap']), 'hatc': rng.choice(['red', 'brass', 'green', 'blue', 'slate3']), 'age': rng.choice([0, 0, 0, 1, 2]),
        'fat': rng.random() < .25, 'eyes': rng.choice(['dot', 'dot', 'tired', 'wide']), 'mouth': rng.choice(['flat', 'smile', 'frown', 'flat']),
    }


def face(lk):
    g = lk.get('g', 'm')
    sk, skd = SKIN[str(lk.get('skin', '1'))]
    hc, hcd = HAIR.get(lk.get('hair', 'brown'), HAIR['brown'])
    cl = lk.get('cloth', 'slate3')
    fat = lk.get('fat', False)
    im = Img(W, H)
    # Плечи
    im.ellipse(20, 50, 18 if fat else 16, 12, cl)
    im.rect(4 if fat else 6, 46, 32 if fat else 28, 2, cl)
    col = lk.get('collar', 'shirt')
    if col == 'shirt' or col == 'tie':
        im.poly([(15, 38), (20, 44), (25, 38), (25, 41), (20, 47), (15, 41)], 'white')
        if col == 'tie':
            im.rect(19, 43, 2, 5, lk.get('tie', 'red'))
    elif col == 'scarf':
        im.rect(12, 38, 16, 4, lk.get('hatc', 'red')); im.rect(22, 41, 4, 6, lk.get('hatc', 'red'))
    elif col == 'hoodie':
        im.ellipse(20, 40, 12, 4, cl); im.vline(17, 42, 47, 'fog'); im.vline(23, 42, 47, 'fog')
    else:
        im.ellipse(20, 39, 5, 2, skd)
    if lk.get('badge'):
        im.rect(28, 43, 3, 3, 'gold')
    if lk.get('apron'):
        im.rect(13, 42, 14, 6, 'white')
    if lk.get('medals'):
        for i in range(3):
            im.rect(11 + i * 3, 42, 2, 3, 'gold' if i != 1 else 'redl')
    if lk.get('chain'):
        im.hline(14, 26, 41, 'gold'); im.set(20, 42, 'gold')
    if lk.get('pearls'):
        for x in range(14, 27, 2):
            im.set(x, 40 + (1 if 17 < x < 24 else 0), 'white')
    # Шея и голова
    im.rect(16, 32, 8, 7, skd)
    rx = 11 if fat else 10
    im.ellipse(20, 21, rx, 13, sk)
    im.ellipse(9 if not fat else 8, 22, 2, 3, sk); im.ellipse(31 if not fat else 32, 22, 2, 3, sk)
    im.hline(16, 24, 33, skd)
    # Волосы
    st = lk.get('style', 'short')
    if st in ('long', 'pony', 'bob', 'curly') and g == 'f' or st == 'long':
        back = {'long': (6, 10, 28, 30), 'bob': (7, 10, 26, 22), 'curly': (5, 8, 30, 26), 'pony': (8, 9, 24, 18)}[st if st in ('long', 'bob', 'curly', 'pony') else 'long']
        x, y, w, h = back
        im.ellipse(x + w / 2, y + h / 2, w / 2, h / 2, hc)
        im.ellipse(20, 21, rx, 13, sk)
    if st == 'bald':
        im.ellipse(20, 12, 8, 4, sk)
        im.rect(9, 15, 3, 7, hc); im.rect(28, 15, 3, 7, hc)
        if lk.get('combover'):
            im.line(12, 11, 27, 9, hc); im.line(13, 12, 28, 10, hc)
    elif st == 'buzz':
        im.ellipse(20, 12, 10, 5, hcd); im.rect(10, 12, 20, 3, hcd)
    elif st == 'curly':
        for (cx, cy) in [(12, 10), (17, 7), (23, 7), (28, 10), (10, 15), (30, 15), (20, 6)]:
            im.ellipse(cx, cy, 4, 4, hc)
    elif st == 'bun':
        im.ellipse(20, 12, 11, 6, hc); im.ellipse(20, 4, 5, 4, hc); im.rect(9, 12, 3, 8, hc); im.rect(28, 12, 3, 8, hc)
    elif st == 'side':
        im.ellipse(20, 11, 11, 6, hc); im.rect(9, 11, 4, 9, hc); im.rect(28, 11, 3, 7, hc); im.line(14, 13, 27, 11, hcd)
    elif st == 'mohawk':
        im.rect(18, 2, 4, 10, hc)
    else:  # short, long, bob, pony
        im.ellipse(20, 11, 11, 6, hc)
        im.rect(9, 11, 3, 8 if st == 'short' else 14, hc); im.rect(28, 11, 3, 8 if st == 'short' else 14, hc)
        if st in ('long', 'bob', 'pony'):
            im.rect(10, 13, 6, 3, hc)
        if st == 'pony':
            im.ellipse(32, 18, 3, 6, hc)
    # Лицо
    ey = 21
    e = lk.get('eyes', 'dot')
    for ex in (15, 24):
        if lk.get('blink'):
            im.hline(ex - 1, ex + 2, ey + 1, 'ink')
            im.hline(ex - 1, ex + 2, ey - 3, hcd if st != 'bald' else skd)
            continue
        if e == 'wide':
            im.rect(ex, ey - 1, 2, 3, 'white'); im.rect(ex + (1 if ex == 15 else 0), ey, 1, 2, 'ink')
        else:
            im.rect(ex, ey, 2, 2, 'ink')
            if e == 'tired':
                im.hline(ex, ex + 1, ey - 1, skd)
        im.hline(ex - 1, ex + 2, ey - 3, hcd if st != 'bald' else skd)
    im.set(20, 24, skd); im.set(20, 25, skd); im.set(21, 25, skd)
    m = lk.get('mouth', 'flat')
    if lk.get('talk'):
        im.rect(18, 27, 5, 4, 'redd'); im.rect(19, 28, 3, 2, 'ink'); im.hline(19, 21, 30, 'redl')
    elif m == 'smile':
        im.hline(18, 22, 29, 'redd'); im.set(17, 28, 'redd'); im.set(23, 28, 'redd')
    elif m == 'frown':
        im.hline(18, 22, 28, 'redd'); im.set(17, 29, 'redd'); im.set(23, 29, 'redd')
    elif m == 'grin':
        im.rect(17, 28, 7, 2, 'white'); im.hline(17, 23, 30, 'redd')
    else:
        im.hline(18, 22, 29, 'redd')
    if lk.get('blush', g == 'f'):
        im.rect(12, 25, 2, 1, 'redl'); im.rect(26, 25, 2, 1, 'redl')
    if lk.get('age', 0) >= 2:
        im.set(13, 27, skd); im.set(27, 27, skd); im.hline(17, 18, 18, skd); im.hline(22, 23, 18, skd)
    if lk.get('beard'):
        im.poly([(10, 24), (30, 24), (28, 32), (20, 36), (12, 32)], hc); im.ellipse(20, 26, 7, 4, sk)
        if lk.get('talk'):
            im.rect(18, 28, 5, 3, 'redd'); im.rect(19, 29, 3, 1, 'ink')
        else:
            im.hline(18, 22, 29, 'redd')
    if lk.get('mustache') or lk.get('beard'):
        im.rect(16, 26, 9, 2, hc)
    gl = lk.get('glasses')
    if gl:
        c = lk.get('glassc', 'ink')
        if gl == 'round':
            im.frame(13, 19, 6, 6, c); im.frame(22, 19, 6, 6, c)
        else:
            im.frame(12, 19, 8, 5, c); im.frame(21, 19, 8, 5, c)
        im.hline(19, 21, 21, c)
        for ex in (15, 24):
            im.rect(ex, ey, 2, 2, 'ink')
    if lk.get('sunglasses'):
        im.rect(12, 19, 8, 5, 'ink'); im.rect(21, 19, 8, 5, 'ink'); im.hline(19, 21, 20, 'ink'); im.set(13, 20, 'slate4'); im.set(22, 20, 'slate4')
    # Головной убор
    hat = lk.get('hat')
    hcol = lk.get('hatc', 'red')
    if hat == 'beanie':
        im.ellipse(20, 10, 12, 7, hcol); im.rect(8, 11, 24, 4, hcol); im.hline(8, 31, 14, 'ink' if hcol == 'night' else 'woodd')
        im.ellipse(20, 3, 3, 2, 'white')
    elif hat == 'cap':
        im.ellipse(20, 10, 11, 6, hcol); im.rect(9, 11, 22, 3, hcol); im.rect(20, 12, 14, 2, hcol)
    elif hat == 'scarf':
        im.ellipse(20, 12, 13, 9, hcol); im.rect(7, 12, 4, 20, hcol); im.rect(29, 12, 4, 20, hcol); im.ellipse(20, 22, 9, 11, sk)
        for ex in (15, 24):
            im.rect(ex, ey, 2, 2, 'ink')
        im.hline(18, 22, 29, 'redd')
    elif hat == 'wizard':
        im.poly([(8, 13), (32, 13), (22, -2)], hcol); im.rect(6, 12, 28, 2, hcol); im.set(21, 6, 'yellow')
    elif hat == 'fedora':
        im.rect(5, 11, 30, 2, hcol); im.ellipse(20, 8, 9, 5, hcol); im.hline(11, 29, 10, 'ink')
    elif hat == 'officer':
        im.rect(8, 8, 24, 5, hcol); im.rect(6, 12, 28, 2, 'ink'); im.rect(18, 8, 4, 3, 'gold')
    elif hat == 'chef':
        im.rect(11, 6, 18, 7, 'white'); im.ellipse(20, 5, 9, 4, 'white')
    if lk.get('shadow'):
        for y in range(12, 30):
            for x in range(9, 32):
                if im.get(x, y) is not None and (x + y) % 2 == 0:
                    im.set(x, y, 'slate2')
    acc = lk.get('acc')
    if acc == 'owl':
        im.ellipse(33, 38, 4, 5, 'woodl'); im.set(32, 37, 'yellow'); im.set(34, 37, 'yellow')
    elif acc == 'phone':
        im.rect(30, 38, 4, 7, 'ink'); im.rect(31, 39, 2, 4, 'cyan')
    elif acc == 'cat':
        im.ellipse(32, 42, 5, 4, 'brass'); im.set(30, 38, 'brass'); im.set(34, 38, 'brass')
    im.outline('ink')
    return im


# ---------- Постоянный состав и сюжетные лица ----------
NAMED = {
    # Приметы из слуха тёти Вали (кадры lunch-rumor-2-*) и грабитель
    'rumor_beard': dict(g='m', skin='1', hair='brown', style='short', cloth='slate3', collar='tie', tie='uv', beard=True, mouth='flat', age=1),
    'rumor_yhat': dict(g='f', skin='1', hair='white', style='bun', cloth='redl', collar='tee', hat='sunhat', hatc='yellow', pearls=True, mouth='smile', age=2),
    'rumor_bcap': dict(g='m', skin='1', hair='blond', style='buzz', cloth='red', collar='hoodie', chain=True, hat='cap', hatc='blue', mouth='smirk'),
    'robber': dict(g='m', skin='1', hair='dark', style='buzz', cloth='night', collar='tee', hat='balaclava', brow='thick', eyeshape='narrow', iris='grey', mouth='flat', acc='pistol'),
    'palych': dict(g='m', skin='1', hair='grey', style='bald', combover=True, cloth='slate2', collar='tie', tie='redd', badge=True, fat=True, mouth='frown', age=2, eyes='tired'),
    'ilya': dict(g='m', skin='1', hair='blond', style='side', cloth='green', collar='shirt', badge=True, mouth='smile'),
    'valya': dict(g='f', skin='2', hair='red', style='bun', cloth='slate4', apron=True, hat='chef', mouth='smile', fat=True, age=2),
    'granny': dict(g='f', skin='1', hair='white', style='bun', cloth='redd', hat='scarf', hatc='blue', age=2, mouth='smile'),
    'courier': dict(g='m', skin='3', hair='black', style='buzz', cloth='yellow', collar='tee', hat='cap', hatc='green', mouth='flat'),
    'chair': dict(g='m', skin='2', hair='white', style='side', cloth='ink', collar='tee', mouth='grin', age=1),
    'grey': dict(g='m', skin='1', hair='dark', style='short', cloth='slate4', collar='tie', tie='slate2', hat='fedora', hatc='slate3', shadow=True, mouth='flat'),
    'vip1': dict(g='m', skin='2', hair='dark', style='bald', cloth='night', collar='shirt', chain=True, fat=True, sunglasses=True, mouth='smile'),
    'vip2': dict(g='f', skin='1', hair='blond', style='curly', cloth='violet', collar='tee', pearls=True, mouth='smile', glasses='round', glassc='gold'),
    'vip3': dict(g='m', skin='1', hair='grey', style='buzz', cloth='greend', collar='tie', tie='green', hat='officer', hatc='greend', medals=True, mustache=True, age=2, mouth='frown'),
    'vip4': dict(g='m', skin='1', hair='brown', style='short', cloth='slate3', collar='hoodie', hat='beanie', hatc='night', glasses='square', mouth='smile'),
    'npc_lesha': dict(g='m', skin='1', hair='brown', style='curly', cloth='blue', collar='tie', glasses='square', eyes='tired'),
    'npc_tolik': dict(g='m', skin='2', hair='black', style='buzz', cloth='night', collar='shirt', badge=True, fat=True, mouth='smile'),
    'npc_rimma': dict(g='f', skin='1', hair='black', style='bob', cloth='redd', collar='tee', glasses='round', mouth='flat', age=1),
    'npc_bum': dict(g='m', skin='2', hair='grey', style='long', cloth='woodl', collar='scarf', hatc='green', beard=True, age=2, eyes='tired'),
    'npc_fil': dict(g='m', skin='1', hair='blond', style='mohawk', cloth='yellow', collar='hoodie', sunglasses=True, mouth='grin'),
    'npc_zina': dict(g='f', skin='2', hair='grey', style='bun', cloth='blue', hat='scarf', hatc='green', age=2, mouth='smile'),
    'npc_kirill': dict(g='m', skin='1', hair='dark', style='curly', cloth='night', collar='hoodie', glasses='square', eyes='tired'),
    'npc_masha': dict(g='f', skin='1', hair='red', style='long', cloth='green', collar='tee', mouth='smile'),
    'npc_mom': dict(g='f', skin='1', hair='brown', style='bun', cloth='redl', collar='tee', mouth='smile', age=1),
    'npc_neigh': dict(g='f', skin='2', hair='blond', style='curly', cloth='uv', collar='tee', mouth='smile', age=1),
    'npc_neigh_m': dict(g='m', skin='2', hair='blond', style='curly', cloth='uv', collar='tee', mouth='smile', beard=True, age=1),
    'npc_date_f': dict(g='f', skin='2', hair='dark', style='bob', cloth='cyan', collar='scarf', hatc='yellow', mouth='smile'),
    'npc_date_m': dict(g='m', skin='1', hair='dark', style='side', cloth='green', collar='scarf', hatc='yellow', mouth='smile', glasses='round'),
    'npc_kassa': dict(g='f', skin='1', hair='red', style='bun', cloth='violet', collar='shirt', glasses='round', glassc='gold', mouth='flat', age=1),
    'npc_scarf': dict(g='m', skin='1', hair='grey', style='long', cloth='night', collar='scarf', hatc='red', beard=True, hat='beanie', mouth='o', age=1),
    'npc_cyborg': dict(g='m', skin='2', hair='dark', style='buzz', cloth='night', collar='shirt', sunglasses=True, mouth='flat'),
    'npc_crunch': dict(g='m', skin='1', hair='brown', style='short', cloth='green', collar='tee', fat=True, mouth='flat'),
    'npc_barista': dict(g='m', skin='2', hair='dark', style='curly', cloth='blue', collar='tee', apron=True, eyes='tired', mouth='flat'),
    'npc_host': dict(g='m', skin='1', hair='black', style='side', cloth='yellow', collar='tie', tie='red', mustache=True, mouth='grin'),
    'npc_guest': dict(g='m', skin='1', hair='red', style='bald', cloth='redd', collar='shirt', glasses='square', fat=True, mouth='smile', age=1),
    'npc_fortune': dict(g='f', skin='2', hair='black', style='long', cloth='redd', collar='tee', hat='scarf', hatc='violet', pearls=True, mouth='smile', lips='medium', lipstick=True, age=2),
    'npc_match_f': dict(g='f', skin='3', hair='black', style='curly', cloth='yellow', collar='tee', mouth='smile'),
    'npc_match_m': dict(g='m', skin='3', hair='black', style='short', cloth='yellow', collar='hoodie', beard=True, mouth='smile'),
    'npc_yar': dict(g='m', skin='2', hair='black', style='side', cloth='violet', collar='shirt', chain=True, sunglasses=True, mouth='grin'),
    'npc_tv': dict(g='m', skin='1', hair='grey', style='short', cloth='woodl', collar='tie', tie='redd', hat='fedora', hatc='woodd', mustache=True, mouth='flat', age=1),
    'npc_classmate': dict(g='m', skin='1', hair='brown', style='side', cloth='white', collar='tee', sunglasses=True, mouth='grin'),
    'npc_snezh': dict(g='f', skin='1', hair='blond', style='long', cloth='redl', collar='tee', pearls=True, mouth='smile', lips='medium', lipstick=True),
    'npc_diplo': dict(g='m', skin='1', hair='black', style='short', cloth='night', collar='tie', tie='slate4', hat='fedora', hatc='slate2', sunglasses=True, mustache=True, mouth='flat'),
    'npc_zaven': dict(g='m', skin='2', hair='black', style='bald', cloth='white', collar='shirt', mustache=True, fat=True, mouth='smile', age=1),
    'npc_friend': dict(g='m', skin='1', hair='brown', style='short', cloth='red', collar='tee', beard=True, mouth='smile'),
    'npc_friend2': dict(g='f', skin='3', hair='black', style='pony', cloth='cyan', collar='tee', mouth='smile'),
}

# Слова из data/characters.json («look») → параметры конструктора.
W_SKIN = {'светлая': '1', 'бледная': '1', 'смуглая': '2', 'загорелая': '2', 'тёмная': '3', 'темная': '3', 'очень тёмная': '4'}
W_HAIR = {'чёрн': 'black', 'черн': 'black', 'каштан': 'brown', 'коричн': 'brown', 'рыж': 'red', 'красн': 'red', 'светл': 'blond', 'блонд': 'blond', 'русые': 'brown', 'сед': 'grey', 'бел': 'white', 'тёмн': 'dark'}
W_STYLE = {'длинн': 'long', 'пыш': 'curly', 'кудр': 'curly', 'лыс': 'bald', 'залыс': 'bald', 'ёжик': 'buzz', 'короткая': 'short', 'пучок': 'bun', 'хвост': 'pony', 'каре': 'bob', 'ирокез': 'mohawk', 'набок': 'side'}
W_CLOTH = {'сер': 'slate4', 'чёрн': 'night', 'черн': 'night', 'красн': 'red', 'бордов': 'redd', 'син': 'blue', 'голуб': 'cyan', 'зел': 'green', 'жёлт': 'yellow', 'желт': 'yellow', 'бел': 'white', 'коричн': 'woodl', 'фиолет': 'uv', 'оранж': 'brass', 'бежев': 'papers', 'золот': 'gold', 'розов': 'redl'}
W_HAT = {'шапка': 'beanie', 'кепк': 'cap', 'бейсболк': 'cap', 'шляп': 'fedora', 'платок': 'scarf', 'маг': 'wizard', 'фуражк': 'officer', 'колпак': 'chef'}


def _find(word, table, default):
    w = (word or '').lower()
    for k, v in table.items():
        if k in w:
            return v
    return default


def look_from_words(lk, gender, rng):
    base = look_random(rng, gender)
    base['skin'] = _find(lk.get('skin'), W_SKIN, base['skin'])
    base['hair'] = _find(lk.get('hair'), W_HAIR, base['hair'])
    st = _find(lk.get('style'), W_STYLE, None)
    if st:
        base['style'] = st
    base['cloth'] = _find(lk.get('clothes'), W_CLOTH, base['cloth'])
    hat = lk.get('hat') or 'нет'
    base['hat'] = None if hat == 'нет' else _find(hat, W_HAT, 'beanie')
    base['hatc'] = _find(lk.get('hatColor'), W_CLOTH, base['hatc'])
    gl = lk.get('glasses') or 'нет'
    base['glasses'] = None if gl == 'нет' else ('round' if 'кругл' in gl else 'square')
    if 'солнц' in gl or 'тёмн' in gl:
        base['glasses'] = None; base['sunglasses'] = True
    base['beard'] = bool(lk.get('beard')) and gender == 'm'
    base['mustache'] = bool(lk.get('mustache')) and gender == 'm'
    acc = lk.get('acc') or ''
    base['acc'] = 'owl' if 'сов' in acc else 'phone' if 'телеф' in acc else 'cat' if 'кот' in acc else None
    return base

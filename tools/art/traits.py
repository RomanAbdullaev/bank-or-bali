"""Черты лица портретов 128×128: варианты каждого элемента и раздача их персонажам.
Случайным клиентам черты сдаются «колодой» (каждый вариант встречается), остальным — по имени: добавление персонажа не меняет других."""
import random

HEADS = ['oval', 'round', 'square', 'long', 'heart']
EYES = ['big', 'small', 'narrow', 'round', 'droopy', 'cat']
IRISES = ['blue', 'green', 'brown', 'grey', 'hazel']
BROWS = ['thin', 'thick', 'arched', 'flat', 'short']
NOSES = ['small', 'medium', 'long', 'wide', 'hook', 'snub']
LIPS = ['narrow', 'medium', 'wide', 'full', 'thin']
MOUTHS = ['flat', 'smile', 'frown', 'grin', 'smirk']
FACIAL = ['none', 'stubble', 'mustache', 'handlebar', 'goatee', 'beard', 'fullbeard']
STYLES = {
    'm': ['short', 'side', 'quiff', 'spiky', 'buzz', 'medium', 'curly', 'bald', 'long'],
    'f': ['pixie', 'bob', 'long', 'part', 'wavy', 'curly', 'pony', 'bun', 'braid', 'twin'],
}
HAIRS = ['blond', 'black', 'brown', 'dark', 'red', 'grey']
FACIAL_DECK = ['none'] * 8 + ['stubble'] * 4 + ['mustache'] * 3 + ['handlebar'] * 2 + ['goatee'] * 3 + ['beard'] * 3 + ['fullbeard']

# Описание из «Редакции» говорит «короткая» или «длинная» — внутри этого причёски разные.
WITHIN = {
    ('m', 'short'): ['short', 'side', 'quiff', 'spiky', 'buzz'], ('m', 'long'): ['long', 'medium', 'wavy'],
    ('f', 'long'): ['long', 'part', 'wavy', 'braid', 'twin', 'pony'], ('f', 'curly'): ['curly', 'wavy', 'bob', 'bun'],
    ('f', 'short'): ['pixie', 'bob'],
}
FLAT_UNDER_HAT = {'quiff': 'short', 'spiky': 'short', 'mohawk': 'short', 'bun': 'pixie', 'curly': None}

# Постоянные персонажи, у которых черта — часть образа.
FIXED = {
    'rumor_beard': dict(head='square', facial='fullbeard'),
    'robber': dict(head='square', brow='thick', eyeshape='narrow', iris='grey', nose='medium', facial='none'),
    'ilya': dict(head='long', eyeshape='big', iris='green', nose='small', lips='wide'),
    'valya': dict(head='round', eyeshape='small', iris='brown', nose='snub', lips='wide'),
    'chair': dict(head='square', eyeshape='narrow', iris='blue', nose='long', lips='wide'),
    'npc_rimma': dict(head='heart', eyeshape='cat', iris='green', nose='hook', lips='thin'),
    'npc_zaven': dict(head='round', eyeshape='droopy', iris='brown', nose='hook', facial='handlebar'),
    'npc_bum': dict(head='long', eyeshape='droopy', iris='blue', nose='wide', facial='fullbeard'),
    'npc_masha': dict(head='heart', eyeshape='big', iris='green', nose='small', lips='full'),
    'npc_tolik': dict(head='square', eyeshape='small', iris='brown', nose='wide', facial='stubble'),
    'vip3': dict(head='square', eyeshape='narrow', iris='grey', nose='long', facial='handlebar'),
}


def deck(items, n, seed):
    """n карт: варианты по кругу, перемешаны — каждый встречается поровну."""
    out = [items[i % len(items)] for i in range(n)]
    random.Random(seed).shuffle(out)
    return out


def natural_hair(look, rng):
    if look.get('skin') in ('3', '4') and look['hair'] in ('blond', 'red'):
        look['hair'] = rng.choice(['black', 'dark', 'brown'])
    if look.get('age', 0) >= 2 and look['hair'] not in ('grey', 'white'):
        look['age'] = 1


def under_hat(look):
    if look.get('hat') and look['hat'] != 'scarf':
        look['style'] = FLAT_UNDER_HAT.get(look.get('style')) or look.get('style')


def crowd(looks, g):
    """Случайные клиенты одного пола: черты — из колод."""
    n = len(looks)
    d = {k: deck(v, n, g + k) for k, v in dict(head=HEADS, eyeshape=EYES, iris=IRISES, brow=BROWS, nose=NOSES, lips=LIPS,
                                                mouth=MOUTHS, hair=HAIRS, style=STYLES[g], lipstick=[True, False]).items()}
    d['facial'] = deck(FACIAL_DECK if g == 'm' else ['none'], n, g + 'facial')
    out = []
    for i, lk in enumerate(looks):
        look = dict(lk, **{k: v[i] for k, v in d.items()})
        look['beard'] = look['mustache'] = False
        natural_hair(look, random.Random(g + str(i)))
        under_hat(look)
        out.append(look)
    return out


def single(lk, name, words=False):
    """Персонаж с описанием: описание не меняем, недостающие черты — по имени."""
    rng = random.Random('черты ' + name)
    g = lk.get('g', 'm')
    look = dict(head=rng.choice(HEADS), eyeshape=rng.choice(EYES), iris=rng.choice(IRISES), brow=rng.choice(BROWS),
                nose=rng.choice(NOSES), lips=rng.choice(LIPS), lipstick=rng.random() < .5)
    look.update(lk)
    if lk.get('beard'):
        look['facial'] = rng.choice(['goatee', 'beard', 'fullbeard'])
    elif lk.get('mustache'):
        look['facial'] = rng.choice(['mustache', 'handlebar'])
    else:
        look['facial'] = 'stubble' if g == 'm' and rng.random() < .3 else 'none'
    if words:
        look['mouth'] = rng.choice(MOUTHS)
        look['style'] = rng.choice(WITHIN.get((g, look['style']), [look['style']]))
    look.update(FIXED.get(name, {}))
    under_hat(look)
    return look

# Сборка слайдов Instagram. Нужны TTF Press Start 2P (latin и cyrillic) в /tmp/fnt/ и скриншоты из игры.
# Шрифт: npm pack @fontsource/press-start-2p, затем woff → ttf через fontTools. Лицензия шрифта — SIL OFL.
import sys
from PIL import Image, ImageDraw, ImageFont

FNT = '/tmp/fnt/'
REPO = '/home/claude/bank-or-bali/marketing/'
OUT = REPO + 'instagram/'
BG = (30, 31, 46); YEL = (255, 200, 97); TXT = (243, 234, 215); MUT = (154, 163, 192); TEAL = (64, 200, 190)

_fc = {}
def fonts(size):
    if size not in _fc:
        _fc[size] = (ImageFont.truetype(FNT + 'ps2p-latin.ttf', size),
                     ImageFont.truetype(FNT + 'ps2p-cyrillic.ttf', size))
    return _fc[size]

def font_for(ch, size):
    lat, cyr = fonts(size)
    return cyr if ('Ѐ' <= ch <= 'ӿ') else lat

def text_w(s, size):
    return sum(font_for(c, size).getlength(c) for c in s)

def draw_text(d, xy, s, size, fill):
    x, y = xy
    for c in s:
        f = font_for(c, size)
        d.text((x, y), c, font=f, fill=fill)
        x += f.getlength(c)

def wrap(s, size, maxw):
    lines = []
    for para in s.split('\n'):
        cur = ''
        for w in para.split(' '):
            t = (cur + ' ' + w).strip()
            if text_w(t, size) <= maxw: cur = t
            else: lines.append(cur); cur = w
        lines.append(cur)
    return lines

def block(d, y, s, size, fill, maxw=940, x=70, lh=1.7, center=False):
    for ln in wrap(s, size, maxw):
        xx = (1080 - text_w(ln, size)) / 2 if center else x
        draw_text(d, (xx, y), ln, size, fill)
        y += int(size * lh)
    return y

def paste_pix(canvas, path, box_w, y, crop=None):
    im = Image.open(path).convert('RGB')
    if crop: im = im.crop(crop)
    k = box_w / im.width
    im = im.resize((int(im.width * k), int(im.height * k)), Image.NEAREST)
    x = (1080 - im.width) // 2
    d = ImageDraw.Draw(canvas)
    d.rectangle((x - 8, y - 8, x + im.width + 7, y + im.height + 7), fill=YEL)
    canvas.paste(im, (x, y))
    return y + im.height

def tb(d, top, title, body, bottom=1220):
    h = int(40*1.7) + 24 + len(wrap(body, 32, 940))*int(32*1.7)
    y = top + max(40, (bottom - top - h)//2)
    y = block(d, y, title, 40, YEL)
    block(d, y + 24, body, 32, TXT)

def slide(n, total):
    c = Image.new('RGB', (1080, 1350), BG)
    d = ImageDraw.Draw(c)
    d.rectangle((24, 24, 1055, 1325), outline=YEL, width=6)
    draw_text(d, (70, 1268), 'BANK OR BALI?', 18, YEL)
    lab = f'{n}/{total}'
    draw_text(d, (1010 - text_w(lab, 18), 1268), lab, 18, MUT)
    return c, d

IMG = REPO + 'img/'
SH = REPO + 'img/'
T = 5

c, d = slide(1, T)
y = paste_pix(c, IMG + 'comic_3.png', 940, 90)
y = block(d, y + 70, 'BANK', 96, TXT, center=True)
y = block(d, y - 40, 'или', 40, MUT, center=True)
y = block(d, y - 10, 'BALI?', 96, YEL, center=True)
block(d, y + 10, '8-битная игра про клерка,\nкоторому нужно выбрать', 30, TXT, center=True)
c.save(OUT + 'carousel1_01.png')

c, d = slide(2, T)
y = paste_pix(c, IMG + 'comic_1.png', 940, 90)
tb(d, y, 'Серогорск. «ЧестноБанк».', 'Начальник объявил сокращение. У тебя 10 рабочих дней, чтобы доказать, что ты нужен.')
c.save(OUT + 'carousel1_02.png')

c, d = slide(3, T)
y = paste_pix(c, SH + 'desk_client_013.png', 940, 90, crop=(540, 392, 1076, 545))
tb(d, y, 'Каждый день — очередь.', 'Сверяй паспорт, подпись, памятку и стоп-лист. Примерно каждый пятый клиент с подвохом — и по лицу его не узнать.')
c.save(OUT + 'carousel1_03.png')

c, d = slide(4, T)
y = paste_pix(c, SH + 'desk_client_013.png', 940, 90, crop=(1096, 590, 1548, 702))
tb(d, y, 'А можно взять конверт.', 'Кнопка «Теневой» — и деньги летят в банку «БАЛИ» на столе. Путёвка стоит 6 000. Но у банка есть проверки.')
c.save(OUT + 'carousel1_04.png')

c, d = slide(5, T)
y = block(d, 200, 'Карьера или Бали?', 52, YEL, center=True)
y = block(d, y + 60, 'Делаю эту игру один.\nПоказываю, как она растёт:\nподвохи, персонажи, концовки.', 30, TXT, center=True)
y = block(d, y + 80, 'А ты что выберешь?', 36, TEAL, center=True)
block(d, y + 20, 'Пиши в комментариях:\nБАНК или БАЛИ', 28, TXT, center=True)
c.save(OUT + 'carousel1_05.png')

# avatar options
a = Image.new('RGB', (1080, 1080), BG)
ad = ImageDraw.Draw(a)
y = block(ad, 330, 'BANK', 130, TXT, center=True)
y = block(ad, y - 60, 'or', 56, MUT, center=True)
block(ad, y - 30, 'BALI?', 130, YEL, center=True)
a.save(OUT + 'avatar_wordmark.png')

b = Image.open(IMG + 'comic_3.png').convert('RGB')
side = min(b.size); b = b.crop(((b.width - side) // 2, 0, (b.width - side) // 2 + side, side))
b = b.resize((1080, 1080), Image.NEAREST)
bd = ImageDraw.Draw(b)
bd.rectangle((0, 760, 1080, 1080), fill=BG)
yy = block(bd, 830, 'BANK or', 72, TXT, center=True)
block(bd, yy - 40, 'BALI?', 72, YEL, center=True)
b.save(OUT + 'avatar_beach.png')
print('done')

"""Рука по анатомии: одна плавная форма, свет по объёму. Кисти рисуются под кадр."""
import math

from shots.kit import *  # noqa: F401, F403
from shots.smoke import back_f
from planes import curve
INKS='2a191c'


def tube(im,pts,c,light=(-.45,-.9),lo=-.5,hi=.5,clip=None,plaid=0,edge=None,deep=None):
    """pts — (x, y, радиус) по оси; c — свет, основной, тень. Возвращает маску."""
    ax=curve([p[:2] for p in pts],closed=False,step=1.0); L=[0]
    for a,b in zip(ax,ax[1:]): L.append(L[-1]+math.hypot(b[0]-a[0],b[1]-a[1]))
    # радиус — по ближайшей опорной точке оси
    idx=[min(range(len(ax)),key=lambda i:(ax[i][0]-p[0])**2+(ax[i][1]-p[1])**2) for p in pts]; idx[0]=0; idx[-1]=len(ax)-1
    R=[]
    j=0
    for i in range(len(ax)):
        while j<len(idx)-2 and i>idx[j+1]: j+=1
        t=(i-idx[j])/max(1,idx[j+1]-idx[j]); t=max(0,min(1,t)); t=t*t*(3-2*t); R.append(pts[j][2]+(pts[j+1][2]-pts[j][2])*t)
    best={}
    for i in range(0,len(ax)):
        x,y=ax[i]; r=R[i]
        for v in range(int(y-r)-1,int(y+r)+2):
            for u in range(int(x-r)-1,int(x+r)+2):
                d=math.hypot(u+.5-x,v+.5-y)/r
                if d<=1 and 0<=u<im.w and 0<=v<im.h and (clip is None or (u,v) in clip) and d<best.get((u,v),(9,))[0]: best[(u,v)]=(d,i)
    n=math.hypot(*light); lx,ly=light[0]/n,light[1]/n
    for (u,v),(d,i) in best.items():
        x,y=ax[i]; r=R[i]; s=((u+.5-x)*lx+(v+.5-y)*ly)/r
        col=c[0] if hi<s<.86 else c[2] if s<lo else c[1]
        if edge and s<-.8: col=edge
        if plaid:
            a,b=ax[max(0,i-2)],ax[min(len(ax)-1,i+2)]; tx,ty=b[0]-a[0],b[1]-a[1]; q=math.hypot(tx,ty) or 1; off=(-(u+.5-x)*ty+(v+.5-y)*tx)/q
            if i>2 and 4<L[i]%(plaid*24)<4+plaid*4 or i>0 and abs(off-r*.35)<plaid*1.6 : col=INKS
        im.set(u,v,col)
    return set(best)


def digit(im,pts,sk,w=6,tip=4.2,nail=None,shade=True):
    """Палец: сустав, сгибы, кончик. Тень только снизу, без обводки кругом."""
    n=len(pts); P_=[(x,y,w+(tip-w)*i/(n-1)) for i,(x,y) in enumerate(pts)]
    o=tube(im,[(x+.6,y+1.4,r) for x,y,r in P_],(sk[3],)*3); o|=tube(im,P_,(sk[0],sk[1],sk[1]),light=(-.3,-1),hi=.35)
    for a,b,c_ in zip(P_,P_[1:],P_[2:]):                      # сгиб сустава — короткая чёрточка
        dx,dy=c_[0]-a[0],c_[1]-a[1]; q=math.hypot(dx,dy) or 1; stroke(im,[(b[0]-dy/q*b[2]*.1,b[1]+dx/q*b[2]*.1),(b[0]-dy/q*b[2]*.75,b[1]+dx/q*b[2]*.75)],sk[2],1,1,o)
    if nail:
        a,b=pts[-2],pts[-1]; q=math.hypot(b[0]-a[0],b[1]-a[1]); ux,uy=(b[0]-a[0])/q,(b[1]-a[1])/q; part(im,[(b[0]+ux*tip*.95,b[1]+uy*tip*.95),(b[0]-uy*2.4,b[1]+ux*2.4),(b[0]-ux*2.5,b[1]-uy*2.5),(b[0]+uy*2.4,b[1]-ux*2.4)],nail,o)
    return o


def mass(im,pts,sk,lit=(),dark=()):
    """Тыл кисти или ладонь одной массой."""
    o=part(im,pts,sk[1]); 
    if lit: part(im,lit,sk[0],o)
    if dark: part(im,dark,sk[2],o)
    return o


def place(x, y, deg, k, up=1):
    """Точки кисти: u — от запястья к пальцам, v — в сторону большого пальца. up=1 — большой по часовой стрелке от направления пальцев."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return lambda *p: [(x + (a * c - b * up * s) * k, y + (a * s + b * up * c) * k) + tuple(h) for a, b, *h in p]


def bent(s, w, l1, l2, side=1):
    """Локоть по длине плечевой части и предплечья: длина не меняется, когда рука движется."""
    dx, dy = w[0] - s[0], w[1] - s[1]; d = max(1, min(math.hypot(dx, dy), l1 + l2 - 1)); a = (l1 * l1 - l2 * l2 + d * d) / (2 * d); h = math.sqrt(max(0, l1 * l1 - a * a)); n = math.hypot(dx, dy) or 1
    return (s[0] + dx / n * a - dy / n * h * side, s[1] + dy / n * a + dx / n * h * side)


def limb2(im, s, e, w, k, c, slim=True, plaid=0, cuff=None, light=(-.5, -.85)):
    """Рука от плеча до запястья. slim — тонкая голая, иначе рукав. Рукав человека из кадра сам крепится к плечу портрета."""
    m = None if slim or plaid else owner(im, s, k, c)
    if m:
        return arm_(m[0], m[1], e, w, k, cuff)
    r = (10.5, 11.2, 9.6, 8.6, 9.2, 6.2) if slim else (15, 15, 14, 13, 13, 10.5)
    m = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    # локоть скруглён: ось проходит чуть внутри угла
    o = tube(im, [(*s, r[0] * k), (*m(s, e, .42), r[1] * k), (*m(m(s, e, .9), m(e, w, .1), .5), r[2] * k), (*m(e, w, .34), r[4] * k), (*w, r[5] * k)], c, light, plaid=plaid * k if plaid else 0, lo=-.5)
    if cuff:
        n = math.hypot(w[0] - e[0], w[1] - e[1]) or 1; u = ((w[0] - e[0]) / n, (w[1] - e[1]) / n); R = (r[5] + .8) * k; q = lambda a, b: (w[0] + u[0] * a * k - u[1] * b, w[1] + u[1] * a * k + u[0] * b, 1)
        z = part(im, [q(-4, -R), q(3, -R), q(3, R), q(-4, R)], cuff[0]); part(im, [q(-4, R * .35 if u[0] >= 0 else -R), q(3, R * .35 if u[0] >= 0 else -R), q(3, R if u[0] >= 0 else -R * .35), q(-4, R if u[0] >= 0 else -R * .35)], cuff[1], z)
    return o


def deg(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


def fan(im, q, sk, k, fs, nail=None, w=3.9, t=3.0):
    for f in fs:
        digit(im, [p[:2] for p in q(*f)], sk, w * k, t * k, nail)


PALM = ((-4, 6.5), (7, 9), (19, 9), (26, 5), (27, -4), (21, -10.5), (9, -9.5), (-4, -6.5))


def rest(im, q, sk, k, nail=None, a=0, b=0):
    """Ладонь лежит: видны тыл и пальцы, большой — у тела. a — насколько раздвинуты пальцы, b — насколько согнуты."""
    digit(im, [p[:2] for p in q((9, 6), (19, 11), (28, 10))], sk, 4.2 * k, 3.2 * k, nail)
    fan(im, q, sk, k, (((22, 5), (35, 6 + a), (47 - b, 3 + a)), ((23, 1), (37, 1), (50 - b, -3)), ((22, -3.5), (36, -4.5 - a * .6), (47 - b, -8 - a * .6)), ((19, -7.5), (29, -9.5 - a), (38 - b, -13 - a))), nail)
    mass(im, q(*PALM), sk, q((2, 5), (12, 7), (22, 5), (20, 0), (6, 0)) if q((0, 1))[0][1] < q((0, 0))[0][1] else q((2, -5), (12, -7), (22, -4), (20, 0), (6, 0)), ())
    for v in (4, 0, -4):
        stroke(im, [p[:2] for p in q((21, v), (24, v - .4))], sk[2], 1.2, 1)


def open_(im, q, sk, k, nail=None):
    """Ладонь вверх: большой с дальней стороны."""
    digit(im, [p[:2] for p in q((13, 7), (22, 13), (32, 13))], sk, 4.3 * k, 3.2 * k, nail)
    fan(im, q, sk, k, (((25, 5), (38, 7), (50, 9)), ((26, 1.5), (41, 3), (54, 5)), ((25, -2), (39, -2), (51, .5)), ((22, -6), (33, -7), (43, -5))), nail)
    mass(im, q(*PALM), sk, q((8, 6), (18, 7), (26, 4), (22, -2), (10, 0)), q((-4, -4), (9, -5), (24, -6), (20, -11), (9, -10), (-4, -7)))
    stroke(im, [p[:2] for p in q((9, 5), (15, 0), (16, -5))], sk[2], 1.4, 1)


def write(im, q, sk, k, tool, nail=None):
    """Рука пишет: предмет между большим и указательным, остальные пальцы подобраны. Конец предмета — в точке (62, 2)."""
    a, b, c = (p[:2] for p in q((62, 2), (52, 3), (4, 21)))
    stroke(im, [b, c], tool[2], 7.4 * k, 7.4 * k); stroke(im, [b, c], tool[0], 5.2 * k, 5.2 * k); stroke(im, [a, b], tool[1], 3 * k, 5 * k)
    fan(im, q, sk, k, (((20, -8), (30, -9), (27, -3)), ((23, -4), (35, -5), (33, 1)), ((24, 0), (39, -2), (40, 4))), None)
    digit(im, [p[:2] for p in q((10, 7), (25, 11), (40, 7))], sk, 4.4 * k, 3.4 * k, nail)
    mass(im, q((-4, 6.5), (7, 9), (18, 9), (26, 5), (27, -4), (21, -10), (9, -9.5), (-4, -6.5)), sk, q((2, -5), (12, -8), (24, -4), (24, 2), (10, 1)), ())
    digit(im, [p[:2] for p in q((22, 3), (37, 1), (48, 4))], sk, 4 * k, 3 * k, nail)


def point2(im, q, sk, k, nail=None):
    """Указательный вытянут, три пальца подобраны, большой прижат к ним."""
    fan(im, q, sk, k, (((19, -8), (28, -9), (23, -4)), ((22, -4), (33, -5), (27, 0)), ((23, 0), (36, -1), (30, 4))), None)
    mass(im, q((-4, 6.5), (7, 9), (18, 9.5), (26, 7), (27, -2), (21, -10), (9, -9.5), (-4, -6.5)), sk, q((2, -5), (12, -8), (24, -3), (24, 4), (10, 2)), ())
    digit(im, [p[:2] for p in q((22, 5), (38, 6), (54, 5))], sk, 4.1 * k, 3 * k, nail); digit(im, [p[:2] for p in q((8, 7), (19, 11), (29, 8))], sk, 4.3 * k, 3.3 * k, nail)


CUFF = ('eee2e6', 'c0a6ae')


def hold(im, c, bar, hd, k, sk, obj, r=8, nail=None, thumb=True):
    """Кулак вокруг ручки. c — середина хвата, bar — куда смотрит ручка со стороны указательного, hd — куда смотрит предплечье.
    obj() рисует предмет между ладонью и пальцами. Возвращает запястье: руку до него рисуют раньше — hold_wrist."""
    w = hold_wrist(c, hd, k, r); a = math.radians(bar); up = 1 if (w[0] - c[0]) * -math.sin(a) + (w[1] - c[1]) * math.cos(a) < 0 else -1
    b = place(*c, bar, k, up); h = place(*w, hd, k, 1); e = h((-4, 6.5), (-4, -6.5)); x = b((-20, -r - 5), (20, -r - 6))
    if math.dist(e[0][:2], x[0][:2]) + math.dist(e[1][:2], x[1][:2]) > math.dist(e[0][:2], x[1][:2]) + math.dist(e[1][:2], x[0][:2]):
        e = e[::-1]
    mass(im, [e[0], *b((-19, -r - 3), (-17, 3), (17, 4), (20, -r - 4)), e[1]], sk, (), ()); obj()
    # пальцы разной длины, согнуты к мизинцу; кончики лежат на предмете, дальний край его виден
    for u, v, t in ((-14, r - 10, 4.2), (-5.5, r - 5, 4.9), (4.5, r - 3, 5.1), (14, r - 6, 4.8)):
        digit(im, [p[:2] for p in b((u * .8, -r - 9), (u * 1.12 + 1.5, -r + 1), (u * .95 - 2.5, v))], sk, t * k, (t - 1) * k, nail)
    mass(im, [e[0], *b((-19, -r - 9), (-15, -r - 4), (-5, -r - 3), (5, -r - 2.5), (15, -r - 4), (20, -r - 9)), e[1]], sk, b((-12, -r - 7), (12, -r - 6), (9, -r - 13), (-8, -r - 13)), ())
    if thumb:
        digit(im, [p[:2] for p in b((13, -r - 11), (24, -r - 5), (33, -r + 3))], sk, 4.8 * k, 3.6 * k, nail)
    return w


def edge_(im, q, sk, k, obj, nail=None):
    """Держит лист или пакет за край: пальцы сзади, большой спереди. Край предмета — около u = 24."""
    fan(im, q, sk, k, (((20, -7), (32, -9), (40, -9)), ((23, -3), (37, -4), (48, -4)), ((23, 2), (38, 2), (49, 1))), nail)
    mass(im, q(*PALM), sk, q((2, 4), (12, 7), (22, 6), (20, 0), (6, 0)), q((-4, -4), (9, -6), (22, -6), (20, -10), (9, -9), (-4, -6))); obj()
    digit(im, [p[:2] for p in q((6, 4), (22, 9), (38, 5))], sk, 5.4 * k, 3.6 * k, nail)


def tail_(im, x, y, k, cap, ear, f=0):
    """Героиня в кадрах, где герой со спины нарисован вполоборота: cap — собранные волосы, (x, y) — резинка, ear — серьга."""
    H = ('6a4d58', '402b2f', '2a191c'); d = (0, 2, 0, -2)[f % 4]

    def q(*p):
        return [(x + a * k, y + b * k) + tuple(h) for a, b, *h in p]
    o = part(im, cap, H[1])
    for a in (.2, .4, .6, .8):
        i = cap[0][0] + (cap[1][0] - cap[0][0]) * a; stroke(im, [(i, cap[0][1]), (i + (x - i) * .45, (cap[0][1] + y) / 2), (x + (a - .5) * 9 * k, y)], H[2], 2 * k, 1, o)
    t = part(im, q((-7, 2), (7, 2), (14, 20), (14 + d, 44), (7 + d, 66), (d, 78, 1), (-8 + d, 62), (-13 + d, 42), (-12, 18)), H[1])
    part(im, q((-6, 4), (-1, 4), (-6, 24), (-6 + d, 48), (-3 + d, 70), (-8 + d, 62), (-13 + d, 42), (-12, 18)), H[0], t); part(im, q((5, 4), (14, 20), (14 + d, 44), (7 + d, 66), (5 + d, 42)), H[2], t)
    stroke(im, q((1, 8), (2, 36), (d, 70)), H[2], 2 * k, 1, t)
    part(im, q((-9, -4), (0, -2), (9, -4), (9, 5), (0, 8), (-9, 5)), 'c03a5b'); stroke(im, q((-7, -1), (0, 1)), 'f8a6b8', 2 * k, 1)
    part(im, [(ear[0] + 2.6 * k * math.cos(i * math.tau / 8), ear[1] + 2.6 * k * math.sin(i * math.tau / 8)) for i in range(8)], 'debd52')


def edge_back(im, q, sk, k, nail=None):
    """То, что за предметом: пальцы и ладонь. Рисуют до предмета, после него — edge_thumb. Для двух рук на одном листе."""
    fan(im, q, sk, k, (((20, -7), (32, -9), (40, -9)), ((23, -3), (37, -4), (48, -4)), ((23, 2), (38, 2), (49, 1))), nail)
    mass(im, q(*PALM), sk, q((2, 4), (12, 7), (22, 6), (20, 0), (6, 0)), q((-4, -4), (9, -6), (22, -6), (20, -10), (9, -9), (-4, -6)))


def edge_thumb(im, q, sk, k, nail=None):
    digit(im, [p[:2] for p in q((6, 4), (22, 9), (38, 5))], sk, 5.4 * k, 3.6 * k, nail)


def thumb_(im, q, sk, k, nail=None):
    """Большой палец вверх, тылом к нам: четыре пальца согнуты к ладони."""
    fan(im, q, sk, k, (((18, -8.5), (27, -9.5), (22, -8)), ((21, -4), (32, -4.5), (26, -3)), ((22, .5), (34, .5), (28, 1.5)), ((21, 5), (32, 5.5), (26, 6))), None)
    mass(im, q(*PALM), sk, q((2, 5), (12, 7), (22, 5), (20, 0), (6, 0)), q((-4, -4), (9, -6), (22, -6), (20, -10), (9, -9), (-4, -6)))
    digit(im, [p[:2] for p in q((8, 4), (17, 15), (16, 30))], sk, 5.2 * k, 4 * k, nail)


def aim(tip, g, k, up, at=(56, 5)):
    """Запястье, при котором точка кисти at попадает в tip."""
    u = place(0, 0, g, k, up)(at)[0]; return tip[0] - u[0], tip[1] - u[1]


def sleeve_(im, s, e, w, k, c, cuff=None, rim=None):
    """Рука в рукаве с манжетой. rim — тёмный край, если рукав одного цвета с фоном."""
    if rim:
        limb2(im, s, e, w, k * 1.14, (rim,) * 3, False)
    return limb2(im, s, e, w, k, c, False, 0, cuff or (c[0], c[2]))


_TOP = {}


def owner(im, s, k, c):
    """Чей это рукав: человек с той же тканью, чьё плечо рядом с точкой s."""
    best = None
    for m in getattr(im, 'men', ()):
        if m.cloth[1] == c[1] and m.k >= .8 and not m.char.__name__.endswith('kirill'):
            for d in (-1, 1):
                j = joint(m, d); r = math.hypot(j[0] - s[0], j[1] - s[1]) / m.k
                if r < 27 and (best is None or r < best[2]):
                    best = (m, d, r)
    return best


def joint(m, s):
    """Плечевой сустав, посчитанный по самому портрету: s = -1 — левое в кадре, 1 — правое. Рукав продолжает линию плеча, а не растёт из груди."""
    n = m.char.__name__
    if n not in _TOP:
        try:
            g = m.char.draw(props=False)
        except TypeError:
            g = m.char.draw()
        a, b = extent(m.char); r = []
        for x in (a + 10, b - 11):
            y = 127
            while y > 60 and g.px[y * 128 + x]:
                y -= 1
            r.append((x, y + 1))
        _TOP[n] = r
    x, y = _TOP[n][(s > 0) != bool(m.mirror)]; x = 128 - x if m.mirror else x
    return (m.x + x * m.k, m.y + (y + 15.5) * m.k)


def arm_(m, s, e, w, k=None, cuff=None, clip=None, c=None, end=None, light=(-.5, -.85)):
    """Рука от плеча портрета: тень на корпусе, рукав той же ткани, шов проймы, складки у локтя. e — локоть, w — запястье.
    end — рукав кончается на этой доле пути к локтю, дальше голая рука. Рисовать ОБЕ руки, даже если кисть спрятана."""
    im = m.im; k = k or m.k; c = c or m.cloth; S = joint(m, s); K = m.k
    mid = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    P_ = [(*S, 16.5 * K), (*mid(S, e, .45), 15.5 * K), (*mid(mid(S, e, .9), mid(e, w, .1), .5), 14 * K), (*mid(e, w, .4), 12.8 * k), (*w, 10.5 * k)]
    cl = {tuple(int(z[i:i + 2], 16) for i in (0, 2, 4)) for z in c[:3]}
    hx = lambda p: None if p is None else tuple(int(p[i:i + 2], 16) for i in (0, 2, 4)) if isinstance(p, str) else tuple(p[:3])
    on = {(i % im.w, i // im.w) for i, p in enumerate(im.px) if hx(p) in cl}; on = on if clip is None else on & clip
    if s < 0 and hasattr(m.char, 'pin'):                   # значок рисунка попал под пройму — переколот на лацкан
        m.char.pin(m, on)
    tube(im, [(x - s * 2.4 * K, y + 2.8 * K, r) for x, y, r in P_], (c[2],) * 3, clip=on)   # тень рукава ложится только на ткань корпуса
    if end:
        limb2(im, S, e, w, k, m.sk); E = mid(S, e, end); o = tube(im, [P_[0], (*mid(S, e, end * .55), 15.5 * K), (*E, 14.5 * K)], c, light, lo=-.55, hi=.62, clip=clip)
        n = math.hypot(e[0] - S[0], e[1] - S[1]) or 1; u = ((e[0] - S[0]) / n, (e[1] - S[1]) / n); q = lambda a, b: (E[0] + u[0] * a * K - u[1] * b * K, E[1] + u[1] * a * K + u[0] * b * K, 1)
        o |= part(im, [q(-1, -15), q(13, -16), q(13, 16), q(-1, 15)], c[1], clip) or set(); stroke(im, [q(12, -15)[:2], q(12, 15)[:2]], c[2], 3 * K, 3 * K)
    else:
        o = tube(im, P_, c, light, lo=-.42, hi=.62, clip=clip)
    if getattr(m.char, 'raster', False) and c is m.char.CLOTH:   # ворс пиджака Палыча — и на рукаве
        for x, y in o:
            if (x // 2 * 7919 + y // 2 * 104729 + x // 2 * (y // 2) * 31) % 17 < 2 and hx(im.px[y * im.w + x]) == hx(c[1]):
                im.set(x, y, c[0])
    d = -s; r = 16 * K; L = [(S[0] + d * r * math.cos(t), S[1] + r * math.sin(t)) for t in (-1.0, -.6, -.15, .3, .7)]
    stroke(im, L, c[2], 1.1 * K, 1, clip)                  # пройма
    if not end:                                            # складки на сгибе
        x, y = mid(mid(S, e, .9), mid(e, w, .1), .5); u = (S[0] + w[0] - 2 * e[0], S[1] + w[1] - 2 * e[1]); n = math.hypot(*u) or 1; u = (u[0] / n, u[1] / n)
        if n > 60:
            for t, l in ((-.75, 17), (.3, 11)):
                v = (-u[0] * math.cos(t) + u[1] * math.sin(t), -u[0] * math.sin(t) - u[1] * math.cos(t)); p = (x + u[0] * 14 * K, y + u[1] * 14 * K); stroke(im, [p, (p[0] + v[0] * l * K, p[1] + v[1] * l * K)], c[2], 2.2 * K, 1, o)
        if cuff:
            n = math.hypot(w[0] - e[0], w[1] - e[1]) or 1; u = ((w[0] - e[0]) / n, (w[1] - e[1]) / n); R = 11 * k; q = lambda a, b: (w[0] + u[0] * a * k - u[1] * b, w[1] + u[1] * a * k + u[0] * b, 1)
            z = part(im, [q(-4, -R), q(3, -R), q(3, R), q(-4, R)], cuff[0], clip); v = 1 if u[0] >= 0 else -1; part(im, [q(-4, v * R * .35), q(3, v * R * .35), q(3, v * R), q(-4, v * R)], cuff[1], z)
    return o


def pinch_(im, q, sk, k, obj, nail=None):
    """Щепоть: предмет между большим и указательным, около (54, 4)."""
    fan(im, q, sk, k, (((20, -8), (30, -10), (28, -3)), ((23, -4), (36, -6), (35, 1)), ((24, 0), (40, -3), (42, 3))), None)
    digit(im, [p[:2] for p in q((10, 7), (26, 13), (43, 9))], sk, 4.4 * k, 3.4 * k, nail); obj()
    mass(im, q((-4, 6.5), (7, 9), (18, 9), (26, 5), (27, -4), (21, -10), (9, -9.5), (-4, -6.5)), sk, q((2, -5), (12, -8), (24, -4), (24, 2), (10, 1)), ())
    digit(im, [p[:2] for p in q((22, 3), (39, 0), (50, 4))], sk, 4 * k, 3 * k, nail)


def hold_wrist(c, hd, k, r=8):
    a = math.radians(hd); return (c[0] - math.cos(a) * (28 + r) * k, c[1] - math.sin(a) * (28 + r) * k)


def hero_back(im, x, y, k, sk, lady=False, f=0, tail=True, **kw):
    if lady:
        back_f(im, x, y, k, sk, sway=(0, 3, 0, -3)[f % 4], tail=tail, **kw)
    else:
        back(im, x, y, k, sk, **kw)

"""The scenes of the verbs from Ideating to Puzzling."""
from kit import *


@scene(3)
def ideating():
	pts = [(96, 120), (96, 120), (108, 26), (106, 40), (106, 40), (96, 120)]
	t = [0, .2, .3, .4, .9, 1]
	who = lambda f, m, b: chara(300, 330, 1.3, hair='blond', bangs='swept', back='bob', eye='blue', face=f, mou=m, brow=b, top='sweater', c='#5b8fe0', blink=False, right=A(pts, times=t, grip='point'), left=A((-60, 200)))
	notes = ''.join(G(M('r', [-4, 4, -4], R(-34, -34, 68, 68, c, INK, 3.2, r=3) + L('M-20 -14 H20 M-20 2 H20 M-20 18 H4', dk(c, .4), 4), ph=i * .2), x, y, 1, a) for i, (x, y, c, a) in enumerate(((70, 120, '#ffe98a', -8), (86, 260, '#ff9dbd', 7), (520, 110, '#9fe0c8', 9), (524, 270, '#a9c8ff', -7), (170, 60, '#ffc28a', 5))))
	lit = glow(300, 110, 260, '#fff3a6', 1, .15, 4) + ''.join(L(f'M{n(300 + 92 * math.cos(a))} {n(110 + 92 * math.sin(a))} L{n(300 + 128 * math.cos(a))} {n(110 + 128 * math.sin(a))}', '#ffd34f', 10) for a in (math.pi * (1 + k / 6) for k in range(7)))
	return room('#f5e6ff', '#b58ad0', 480) + notes + show(who('calm', 'pout', 'sad') + G(bulb(0, 0, 1.05, False), 300, 130), (0, .28)) + show(lit + who('star', 'open', 'up') + pop(G(bulb(0, 0, 1.3), 300, 130), 300, 110, 4, lo=.95) + sparkles((190, 90, 1.3), (420, 80, 1.5), (440, 190, 1), c='#fff6c9', cyc=4), (.28, 1)) + show(focus('#ffffff', 300, 110, 150), (.28, .42)) + veil(o=.15)


@scene(3)
def imagining():
	crayon = lambda d, c, w=6: L(d, c, w)
	bg = R(0, 0, 600, 600, lin('#2d2a7a', '#8a5fd3')) + M('t', [(0, 0), (-50, 50)], L(' '.join(f'M{x - 14} {y + 14} L{x} {y}' for x in range(0, 700, 50) for y in range(-50, 610, 50)), '#ffffff', 3, .16), ease=False)
	planet = G(M('r', [-5, 5, -5], C(0, 0, 54, '#ff9d6b', '#ffe0c4', 5) + crayon('M-84 24 C-40 48 60 10 88 -26', '#ffe98a', 9) + crayon('M-30 -20 Q0 -6 36 -26 M-40 10 Q-10 22 20 14', '#ffc2a0', 6)), 480, 130)
	box = P('M-120 -60 H120 L104 80 H-104 Z', lin('#e0a868', '#b97a45'), INK, 3.8) + P('M-120 -60 L-168 -20 L-150 6 L-116 -24 Z M120 -60 L168 -20 L150 6 L116 -24 Z', '#d09455', INK, 3.8) + star(-50, 14, 24, '#ff6f91') + G(R(-30, -18, 60, 36, '#c9f0ff', INK, 3.4, r=8), 46, 14) + L('M-108 60 H108', '#8a5a34', 3, .5)
	fins = P('M-104 40 L-160 100 L-100 84 Z M104 40 L160 100 L100 84 Z', '#e0605a', INK, 3.8)
	jet = flip(*[P(f'M-50 80 Q-60 {130 + k} 0 {170 + k} Q60 {130 + k} 50 80 Z', '#ff9d3f', '#ffe98a', 5) + P(f'M-24 80 Q-30 {110 + k} 0 {130 + k} Q30 {110 + k} 24 80 Z', '#ffe98a') for k in (0, 26, 10)], cyc=5)
	who, arms = chara(0, -170, 1.02, hair='brown', bangs='boy', back='boy', spiky=False, eye='green', face='star', mou='open', brow='up', top='jacket', c='#e0484f', c2='#ffd34f', split=True, bob=0, left=A((-100, 70), hold=''), right=A([(108, 30), (112, 14), (108, 30)], cyc=2, hold=L('M0 10 V-70', INK, 12) + L('M0 10 V-70', '#c9cbe0', 6) + P('M0 -70 L54 -54 L0 -36 Z', '#ffd34f', INK, 3.2)),
		extra=P('M-88 -34 C-92 -132 92 -132 88 -34 Q0 -58 -88 -34 Z', lin('#ffffff', '#a9b0cc'), INK, 3.8) + ''.join(C(x, y, 5, '#5a5478') for x, y in ((-50, -70), (-25, -84), (0, -90), (25, -84), (50, -70), (-32, -62), (0, -68), (32, -62))) + L('M-86 -44 h-18 M86 -44 h18', INK, 10))
	ship = M('t', [(-10, 8), (12, -14), (-10, 8)], M('r', [-5, 6, -5], jet + who + fins + box + arms))
	return bg + planet + G(P('M-20 -34 C10 -30 14 10 -14 24 C20 28 44 -6 26 -36 C12 -56 -10 -50 -20 -34 Z', '#ffe98a', '#fff6d9', 5), 100, 120) + ''.join(fly(L(starpath(0, 0, 13), c, 4), (x, -30), (x - 60, 640), p, 1) for x, c, p in ((60, '#ffd34f', 0), (200, '#8ff0ff', .3), (360, '#ff8fc4', .6), (520, '#b0ff9a', .15), (590, '#ffd34f', .8), (280, '#ffffff', .85))) + G(ship, 300, 420) + veil(o=.3)


@scene(4)
def improvising():
	who = lambda hat, prop, f, m, c: chara(300, 230, 1.1, hair='orange', bangs='swept', back='bob', eye='green', face=f, mou=m, brow='up', top='shirt', c=c, extra=hat, bob=6, bobs=4, right=A((104, 70), hold=prop), left=A((-108, 90), grip='open'), blink=False)
	uke = G(P('M-26 20 C-50 10 -46 60 0 60 C46 60 50 10 26 20 C30 -6 -30 -6 -26 20 Z', '#e0a050', INK, 3.4) + C(0, 26, 8, '#5a3226') + R(-6, -64, 12, 68, '#8a5540', INK, 3) + R(-10, -80, 20, 18, '#8a5540', INK, 3), 0, 0, 1, 14)
	acts = [who(tophat(), wand(), 'wink', 'smile', '#8f6bd1'), who(cap_('#5b8fe0', '#3f6fc0'), uke, 'happy', 'open', '#ff9d4f'), who(chefhat(), G(L('M0 0 V-50', INK, 12) + L('M0 0 V-50', '#c9cbe0', 6) + E(0, -64, 18, 22, '#c9cbe0', INK, 3.4)), 'star', 'cat', '#ffffff'), who(witchhat(), G(cat(0, -20, .5)), 'fierce', 'grin', '#58b58c')]
	poof = ''.join(show(burst(300, 270, 230, '#ffffff', '#ffd1f0', 12, cyc=16) + sparkles((140, 160, 1.6), (470, 180, 1.6), (300, 60, 1.4), c='#ffe98a', cyc=8), (max(0, i / 4 - .015), i / 4 + .03)) for i in range(4))
	return stage('#7a2f4f', ((300, '#fff0b0'),), 490) + P('M-10 -10 H120 C100 200 90 420 40 500 H-10 Z M610 -10 H480 C500 200 510 420 560 500 H610 Z', lin('#d9434f', '#8a2040'), INK, 3.8) + L('M30 0 C34 200 24 380 10 490 M74 0 C72 180 60 380 30 480 M570 0 C566 200 576 380 590 490 M526 0 C528 180 540 380 570 480', '#8a2040', 5, .7) + flip(*acts) + poof + E(300, 560, 210, 30, '#fff0b0', o=.3) + veil(o=.35)


@scene(3)
def incubating():
	hood = P('M-94 24 C-116 -70 -70 -130 0 -132 C70 -130 116 -70 94 24 C96 -40 66 -78 0 -78 C-66 -78 -96 -40 -94 24 Z', '#fff6e0', INK, 3.8) + P('M-22 -128 C-34 -160 -10 -164 -6 -148 C-6 -172 18 -170 14 -146 C28 -160 42 -142 24 -126 Z', '#e0484f', INK, 3.4) + P('M-16 -84 L0 -66 L16 -84 Q0 -94 -16 -84 Z', '#ff9d3f', INK, 3) + C(-34, -96, 5, INK) + C(34, -96, 5, INK)
	egg = M('r', [0, -4, 4, -3, 3, 0, 0], P('M-120 70 C-140 -40 -60 -130 0 -130 C60 -130 140 -40 120 70 C100 120 -100 120 -120 70 Z', lin('#ffffff', '#f0dfc9'), INK, 3.8) + ''.join(C(x, y, r, '#ffc2a0') for x, y, r in ((-60, -20, 14), (50, 20, 18), (-20, 50, 10), (70, -40, 9))), piv=(0, 90), times=[0, .1, .2, .3, .4, .5, 1])
	who, arms = chara(300, 190, 1.05, hair='brown', bangs='blunt', back='short', eye='amber', face='closed', mou='smile', top='hoodie', c='#fff6e0', c2='#ff9d3f', c3='#ff9d3f', extra=hood, split=True, tilt=6, left=A([(-104, 168), (-100, 160), (-104, 168)], grip='flat'), right=A([(104, 168), (100, 160), (104, 168)], grip='flat'))
	lamp = L('M480 -10 V60', INK, 6) + P('M430 110 C430 60 530 60 530 110 Z', '#e0605a', INK, 3.8) + C(480, 112, 14, '#fff6c9', INK, 3)
	return room('#ffdcb8', '#b9764c', 480) + lamp + M('s', [1, 1.05, 1], P('M440 114 L520 114 L560 520 H160 Z', lin((0, '#ffe98a', .7), (1, '#ffb347', .1))), piv=(480, 114)) + who + G(egg, 300, 440, 1.05) + arms + P('M110 510 C130 590 470 590 490 510 C420 540 180 540 110 510 Z', '#c98a52', INK, 3.8) + L('M130 530 L220 570 M200 540 L300 576 M300 544 L400 566 M390 540 L460 534 M440 550 L360 574', '#8a5a34', 5) + heart(470, 260, 1.2) + heart(510, 320, .8, ph=.4) + show(L('M150 380 q-18 -20 0 -40 M450 380 q18 -20 0 -40', '#ffffff', 7), (0, .5)) + veil(o=.25)


@scene(4)
def inferring():
	board = R(30, 30, 540, 330, '#d9a066', INK, 3.8, r=8) + R(46, 46, 508, 298, '#e8c08a')
	pins = [(120, 110), (270, 90), (440, 110), (180, 250), (490, 260), (350, 210)]
	art = [G(E(0, 0, 14, 18, None, '#8a5a4a', 4) + E(0, 0, 7, 10, None, '#8a5a4a', 4)), G(L('M-16 -6 q8 -14 16 0 t16 0 M-16 10 h30', '#5b8fe0', 5)), G(mug(0, -2, 1, 'dot', 13)), G(L('M-14 10 A9 9 0 1 1 -2 10 M4 4 L20 -14 M12 -6 l6 6', '#c98a2f', 6)), G(L(GLYPHS['?'], '#e0484f', 8), 0, 2, .7), G(star(0, 0, 18))]
	cards = ''.join(G(R(-42, -40, 84, 80, '#fffdf5', INK, 3.2) + a, x, y, 1, (i * 7) % 11 - 5) for i, ((x, y), a) in enumerate(zip(pins, art)))
	order = [0, 1, 3, 5, 2, 4]
	strings = ''.join(show(L(f'M{pins[a][0]} {pins[a][1] - 34} L{pins[b][0]} {pins[b][1] - 34}', '#e0303f', 5), (.08 + i * .1, .97)) for i, (a, b) in enumerate(zip(order, order[1:]))) + ''.join(C(x, y - 34, 7, '#e0303f', INK, 2.6) for x, y in pins)
	smart = lambda f, m, b: chara(300, 370, 1.15, hair='brown', bangs='side', back='bob', eye='amber', face=f, mou=m, brow=b, top='suit', c='#a8743f', c3='#5b8fe0', blink=False, extra=G(P('M-86 -40 C-86 -124 86 -124 86 -40 Q0 -66 -86 -40 Z', '#c9925a', INK, 3.8) + P('M-88 -42 Q0 -70 88 -42 Q100 -20 60 -28 Q0 -44 -60 -28 Q-100 -20 -88 -42 Z', '#a8743f', INK, 3.8) + L('M-40 -100 V-58 M0 -106 V-62 M40 -100 V-58 M-74 -76 Q0 -100 74 -76', '#a8743f', 3)), right=A([(30, 84), (30, 84), (104, 30), (104, 30), (30, 84)], times=[0, .58, .64, .95, 1], grip='point'), left=A((-20, 180)))
	return room('#8a6a8a', '#5a3f4f', 520) + board + cards + strings + show(smart('calm', 'pout', 'doubt'), (0, .6)) + show(focus('#ffffff', 300, 300, 250, o=.7) + smart('star', 'grin', 'firm') + burst(490, 240, 56, cyc=6) + pop(glyph('!', 100, 420, 2, '#ffd34f'), 100, 420, 6), (.6, 1)) + veil(o=.35)


@scene(4)
def infusing():
	pot_ = P('M160 330 C110 400 130 540 200 550 H400 C470 540 490 400 440 330 Z', '#eafaff', None, 0, .7) + P('M146 400 C140 480 160 540 204 546 H396 C440 540 460 480 454 400 Q300 420 146 400 Z', lin('#ffc27a', '#d9703f'), o=.88)
	curls = ''.join(G(M('s', [.5, 1.5, .5], M('t', [(0, -10), (0, 34), (0, -10)], P('M0 0 C-30 16 -10 40 -34 56 C0 60 22 40 8 24 C24 34 40 20 24 4 Z', '#b9482f', o=.55), ph=i * .2), ph=i * .25), x, 440) for i, x in enumerate((240, 300, 360)))
	outline = P('M160 330 C110 400 130 540 200 550 H400 C470 540 490 400 440 330 Z', None, INK, 3.8) + L('M452 370 C530 350 540 480 456 480', INK, 20) + L('M452 370 C530 350 540 480 456 480', '#d6f0fa', 12) + L('M146 420 C100 410 100 350 70 340', INK, 24) + L('M146 420 C100 410 100 350 70 340', '#d6f0fa', 16) + E(300, 330, 142, 22, '#f5fdff', INK, 3.8) + L('M168 380 C150 420 154 480 170 510', '#ffffff', 10, .85)
	dunk = [(0, 0), (0, 34), (0, 0)]
	bag = M('t', dunk, L('M300 284 V400', '#ffffff', 4) + P('M272 400 H328 L336 460 Q300 474 264 460 Z', '#fff6e0', INK, 3.4) + P('M272 430 H331 L336 460 Q300 474 264 460 Z', '#8a5a3a', o=.7) + P('M288 414 q12 -14 24 0 q-12 12 -24 0 Z', '#58b86e'), cyc=2)
	who, arms = chara(300, 150, 1, hair='green', bangs='part', back='bun', eye='teal', face='closed', mou='smile', top='kimono', c='#8fd6b0', c3='#ff9dbd', split=True, right=A([(6, 116), (6, 150), (6, 116)], cyc=2, grip='flat'), left=A((-104, 150), grip='open'), extra=G(''.join(E(9 * math.cos(k * 1.257), 9 * math.sin(k * 1.257), 8, 8, '#ff9dbd', INK, 2) for k in range(5)) + C(0, 0, 5, '#ffd34f'), 70, -60))
	return room('#d9f0dc', '#a87a5a', 440, (50, 50, 140, 160), out='dawn') + who + table(520, '#b9764c') + pot_ + curls + bag + outline + arms + steam(120, 320, 1.1, 3) + steam(480, 320, 1.1, 3) + fall(PETAL, 5) + veil(o=.22)


@scene(2)
def ionizing():
	bolt = lambda pts: L(pts, '#5fd0ff', 15, .5) + L(pts, '#ffffff', 5)
	zap = flip(*[bolt(d) for d in ('M300 140 L240 170 L200 150 L150 220 M300 140 L370 160 L400 130 L460 210 M300 140 L290 90 L320 50 L300 10', 'M300 140 L230 130 L190 180 L130 160 M300 140 L360 190 L420 170 L470 250 M300 140 L330 80 L300 40 L330 0', 'M300 140 L250 200 L180 200 L140 270 M300 140 L380 130 L420 90 L490 120 M300 140 L270 80 L290 50 L260 6')], cyc=6)
	ring = lambda r: G(E(0, 0, 150, 48, None, '#8ff0ff', 5, .85) + M('t', [(150 * math.cos(2 * math.pi * k / 24), 48 * math.sin(2 * math.pi * k / 24)) for k in range(25)], C(0, 0, 14, '#ffd34f', INK, 3) + L('M-6 0 H6', INK, 3), ease=False, cyc=2, ph=r / 200), 300, 140, 1, r)
	who = chara(300, 400, 1.0, hair='orange', bangs='boy', back='boy', spiky=True, eye='teal', face='star', mou='grin', top='lab', c='#ffffff', c2='#5b8fe0', extra=glasses('#5a4a6a'), left=A((-112, 60), grip='open'), right=A((112, 60), grip='open'))
	who = shake(who, 3, 8)
	return lab('#2d2a6b') + glow(300, 300, 300, '#7fd0ff', .7, .15, 4) + who + zap + ring(0) + ring(60) + ring(120) + C(300, 140, 36, rad('#ffffff', '#ff8fc4', '#a84fd3'), INK, 3.6) + G(L('M-12 0 H12 M0 -12 V12', '#ffffff', 6), 300, 140) + pop(glyph('+', 90, 130, 1.2, '#ff8fc4'), 90, 130, 2) + pop(glyph('-', 520, 150, 1.2, '#8ff0ff'), 520, 150, 2, .4) + pop(glyph('+', 530, 440, 1, '#ffd34f'), 530, 440, 2, .7) + veil(o=.4)


@scene(2)
def jitterbugging():
	kick = lambda s, c, sh, ph, **kw: leg(-1, [(-20, 414), (-86, 360), (-20, 414), (-30, 410), (-20, 414)], c, sh, cyc=1, ph=ph, **kw) + leg(1, [(30, 414), (20, 410), (30, 414), (96, 360), (30, 414)], c, sh, cyc=1, ph=ph, **kw)
	boy = chara(190, 200, .86, hair='black', bangs='side', back='boy', eye='blue', face='happy', mou='open', top='overalls', c='#5a5fa0', c2='#ffffff', look=1, bobs=4, bob=12, nod=6, legs=kick(1, '#5a5fa0', '#8a5540', 0), right=A([(116, 60), (124, 140), (116, 60)], cyc=2), left=A([(-104, 60), (-110, 150), (-104, 60)], grip='open', cyc=2))
	girl = chara(410, 200, .86, hair='red', bangs='swept', back='pony', eye='green', face='happy', mou='open', top='dress', c='#e0484f', look=-1, bobs=4, bob=12, nod=6, legs=kick(1, 'x', '#ffffff', .5, bare=True), low=skirt('#e0484f', 9, 8), left=A([(-116, 60), (-124, 140), (-116, 60)], cyc=2), right=A([(104, 150), (110, 60), (104, 150)], grip='open', cyc=2))
	return stage('#a84f3f', ((120, '#ffd34f'), (480, '#ff8fc4')), 470) + R(0, 40, 600, 10, '#ffd34f', o=.7) + ''.join(M('s', [.7, 1.2, .7], C(30 + i * 60, 45, 12, c, INK, 2.6), piv=(30 + i * 60, 45), cyc=2, ph=i % 2 / 4) for i, c in enumerate(('#ffe98a', '#ff9dbd', '#8ff0ff') * 4) if i < 10) + ''.join(P(f'M{x} {470 + 65 * j} h100 v65 h-100 Z', '#ffffff', o=.16) for j in range(2) for x in range(0 + 100 * j, 600, 200)) + shade(190, 560, 90) + shade(410, 560, 90) + M('r', [-5, 5, -5], boy, piv=(190, 550), cyc=2) + M('r', [5, -5, 5], girl, piv=(410, 550), cyc=2) + note(300, 120, 1.7, '#ffd34f', True) + note(70, 160, 1.3, '#8ff0ff', ph=.3) + note(540, 150, 1.3, '#b0ff9a', ph=.6) + veil(o=.3)


@scene(1)
def julienning():
	knife = P('M-14 0 H110 Q104 44 60 52 H-14 Z', lin('#ffffff', '#b9bfd6'), INK, 3.6) + L('M-4 44 H64', '#ffffff', 4) + P('M-14 2 H-72 Q-84 10 -76 22 H-14 Z', '#5a3a4a', INK, 3.6)
	who, arms = chara(280, 190, 1.12, hair='navy', bangs='boy', back='bob', eye='teal', face='fierce', brow='firm', mou='smile', top='chef', c='#ffffff', c3='#ff9d4f', extra=headband('#ff9d4f'), split=True, bobs=4, bob=3, left=A((-52, 184), grip='flat'), right=A([(94, 168), (90, 194), (94, 168)], cyc=4, hold=G(knife, -36, 0, .9, 0, sx=-1)))
	sticks = ''.join(G(R(-5, -44, 10, 60, c, INK, 2.6, r=2), 330 + i * 17, 486 + (i * 7) % 12, 1, (i * 23) % 40 - 20) for i, c in enumerate(('#ff9d4f', '#ffb36b', '#ff9d4f', '#ffb36b', '#ff8a3f', '#ff9d4f', '#ffb36b', '#ff9d4f', '#ff8a3f')))
	carrot = P('M120 452 C130 430 230 440 268 448 V496 C230 502 130 508 120 484 C112 474 112 462 120 452 Z', lin('#ffb36b', '#f07f2f'), INK, 3.6) + L('M150 450 v14 M190 446 v16 M220 484 v12', '#c9601f', 3.4) + P('M122 468 C90 440 70 446 60 430 C54 460 80 470 100 474 C76 480 66 490 62 508 C90 504 110 490 122 476 Z', '#58b86e', INK, 3.4)
	bits = ''.join(fly(spin(R(-4, -14, 8, 28, '#ffb36b', INK, 2.4, r=2), 0, 0, 2), (290, 450), (x, y), p, 4) for x, y, p in ((420, 330, 0), (470, 380, .4), (360, 300, .7)))
	return kitchen(window=(400, 50, 150, 150)) + who + table(440, '#a8b4d6') + R(80, 480, 460, 70, '#d9a066', INK, 3.8, r=10) + R(80, 480, 460, 16, '#f0c48a', r=8) + sticks + carrot + arms + bits + flip(L('M250 420 L230 392 M290 410 V380 M330 420 L350 392', '#ffffff', 7), '', cyc=4) + veil(o=.2)


@scene(1)
def kerfuffling():
	def puff(k):
		d = 'M'
		pts = 13
		for i in range(pts):
			a, b = 2 * math.pi * i / pts, 2 * math.pi * (i + 1) / pts
			r = 170 + ((i * 53 + k * 31) % 40)
			q = 170 + (((i + 1) % pts * 53 + k * 31) % 40)
			m = (a + b) / 2
			d += ('' if i else f'{n(300 + r * math.cos(a))} {n(310 + r * .85 * math.sin(a))}') + f' Q{n(300 + 1.5 * r * math.cos(m))} {n(310 + 1.32 * r * math.sin(m))} {n(300 + q * math.cos(b))} {n(310 + q * .85 * math.sin(b))}'
		return P(d + ' Z', lin('#ffffff', '#d9d0e8'), INK, 4) + L('M200 250 q30 -40 60 -6 M350 220 q40 -10 40 30 M220 390 q20 34 60 14 M360 400 q44 4 46 -36', '#b3a6c8', 6)
	limb_ = lambda x, y, r, b: G(b, x, y, 1.5, r)
	limbs = [limb_(130, 230, 115, bone(60, 14, 13, '#5b8fe0')[0] + bone(60, 14, 13, '#5b8fe0')[1] + G(hand('fist'), 0, 56, 1.3)), limb_(470, 220, -110, bone(60, 14, 13, '#ff8fb0')[0] + bone(60, 14, 13, '#ff8fb0')[1] + G(hand('open'), 0, 56, 1.3)), limb_(170, 440, 50, bone(56, 15, 12, '#5a5fa0')[0] + bone(56, 15, 12, '#5a5fa0')[1] + G(P('M-14 -10 H13 C15 0 38 2 40 16 C40 22 36 23 32 23 H-14 Z', '#e0484f', INK, 4), 0, 60)), limb_(440, 440, -46, L('M0 0 C10 40 -10 60 10 90', INK, 22) + L('M0 0 C10 40 -10 60 10 90', '#f0a04b', 14))]
	jab = lambda b, dx, dy, ph: M('t', [(0, 0), (dx, dy), (0, 0)], b, cyc=3, ph=ph)
	faces = flip(G(cat(0, 0, .95, kind='tight', m='open'), 200, 190) + G(head(hair='blue', bangs='boy', spiky=True, face='tight', mou='teeth', nod=0), 420, 190, .5, 14), G(head(hair='pink', bangs='swept', face='spiral', mou='shout', nod=0), 180, 170, .5, -16) + G(cat(0, 0, .95, sx=-1, kind='tight', m='open'), 410, 220), cyc=2)
	return rays('#ffd76e', '#ffc04a', 300, 310, 14, 2) + focus('#ffffff', 300, 310, 260) + jab(limbs[0], -26, -12, 0) + jab(limbs[1], 26, -14, .1) + jab(limbs[2], -20, 20, .2) + jab(limbs[3], 22, 18, .28) + faces + shake(flip(puff(0), puff(1), puff(2), cyc=4), 7, 4) + G(L('M-60 -14 L-26 0 L-60 14 M60 -14 L26 0 L60 14', INK, 9), 300, 300) + burst(130, 110, 50, cyc=3) + burst(490, 100, 44, '#ffffff', '#ff8fb0', cyc=3, ph=.15) + star(300, 80, 26) + anger(520, 480, 1.4) + fly(spin(star(0, 0, 18, '#8ff0ff'), 0, 0, 2), (300, 300), (40, 40), 0) + fly(spin(star(0, 0, 18, '#ff8fc4'), 0, 0, 2), (300, 300), (580, 30), .5)


@scene(2)
def kneading():
	dough = M('s', [(1, 1), (1.09, .82), (.96, 1.08), (1.09, .82), (1, 1)], P('M-160 0 C-190 -50 -120 -96 -60 -80 C-20 -108 40 -106 70 -80 C130 -94 188 -46 160 0 Z', lin('#fffaf0', '#f0dcc0'), INK, 3.8) + L('M-96 -40 q20 14 40 0 M60 -36 q20 14 40 0', '#d9b996', 5))
	paw = lambda x, ph: G(M('t', [(0, -30), (0, 6), (0, -30)], P('M-34 -120 C-40 -60 -40 -10 0 0 C40 -10 40 -60 34 -120 Z', '#ffffff', INK, 3.8) + L('M-12 -8 v-16 M8 -8 v-16', INK, 3.6), cyc=2, ph=ph), x, 470)
	c = '#ffb765'
	body = P('M150 470 C130 330 200 280 300 280 C400 280 470 330 450 470 Z', lin(lt(c, .1), c), INK, 3.8) + P('M210 330 C240 300 360 300 390 330 L400 470 H200 Z', '#ffffff', INK, 3.4) + L('M210 330 L180 300 M390 330 L420 300', INK, 9)
	hd = P('M-120 40 L-116 -80 L-50 -40 Q0 -56 50 -40 L116 -80 L120 40 C120 110 60 126 0 126 C-60 126 -120 110 -120 40 Z', lin(lt(c, .15), c), INK, 3.8) + P('M-104 0 L-102 -52 L-68 -28 Z M104 0 L102 -52 L68 -28 Z', '#ffb3c1') + P('M-50 60 C-50 30 50 30 50 60 C50 116 -50 116 -50 60 Z', '#ffffff') + mug(0, 40, 2.4, 'happy', 24, 'cat') + E(0, 56, 9, 6, '#ff8fa0', INK, 2.6) + L('M-70 60 H-128 M-70 74 L-124 86 M70 60 H128 M70 74 L124 86', INK, 3) + G(chefhat(), 0, 20, .95)
	return kitchen('#ffe3d1', window=(400, 50, 160, 150)) + G(M('t', [0, 8, 0], body + G(hd, 300, 200), cyc=2)) + table(470, '#d99a6c') + E(300, 500, 230, 26, '#ffffff', o=.6) + G(dough, 300, 530) + paw(230, 0) + paw(370, .25) + ''.join(fly(M('s', [.2, 1.3, .2], C(0, 0, 14, '#ffffff', None, 0, .8), cyc=2, ph=p), (x, 480), (x + d, 380), p, 2) for x, d, p in ((150, -60, 0), (450, 60, .5), (300, 30, .75))) + heart(120, 200, 1.4) + heart(490, 260, 1.1, ph=.3) + veil(o=.18)


@scene(4)
def leavening():
	t = [0, .7, .85, .92, 1]
	puff = M('s', [(.92, .35), (1, 1), (1.05, 1.1), (1.04, 1.06), (.92, .35)], P('M-150 0 C-190 -90 -130 -190 0 -196 C130 -190 190 -90 150 0 Z', lin('#fffaf0', '#f0d9b8'), INK, 3.8) + E(-60, -140, 34, 16, '#ffffff', o=.9), times=t)
	face_ = G(M('t', [70, 0, -14, -8, 70], mug(0, 0, 2.6, 'happy', 22, 'cat'), times=t), 300, 340)
	cloth = M('t', [118, 0, -20, -12, 118], P('M170 250 C200 206 400 206 430 250 L452 300 L400 286 L360 306 L300 290 L240 306 L200 286 L148 300 Z', '#ff9d9d', INK, 3.8) + L('M200 246 C260 222 340 222 400 246 M172 276 Q300 236 428 276 M250 222 L236 300 M300 216 V288 M350 222 L364 300', '#ffffff', 5, .85), times=t)
	clock = C(0, 0, 54, '#fffaf0', INK, 3.8) + ''.join(G(L('M0 -46 V-40', INK, 4), r=i * 30) for i in range(12)) + spin(L('M0 0 V-38', INK, 5), 0, 0, 3) + spin(L('M0 0 V-24', '#e0484f', 6), 0, 0, 1) + C(0, 0, 5, INK)
	bowl_ = P('M120 420 C130 520 200 560 240 560 H360 C400 560 470 520 480 420 Z', lin('#9cd0ff', '#5b8fe0', '#3f66b0', x2=1, y2=0), INK, 3.8) + P('M112 404 H488 Q496 414 488 424 H112 Q104 414 112 404 Z', '#c9e4ff', INK, 3.8) + L('M146 450 Q160 510 206 536', '#ffffff', 9, .6)
	return kitchen(window=(240, 40, 150, 130)) + G(clock, 500, 110) + table(500) + G(puff, 300, 424) + face_ + cloth + bowl_ + L('M80 420 V330 M66 346 L80 326 L94 346 M520 420 V330 M506 346 L520 326 L534 346', '#ffffff', 9, .9) + G(R(-34, -46, 68, 46, '#ffe98a', INK, 3.6, r=6) + L('M-20 -30 H20 M-20 -16 H8', '#d9a03f', 5), 80, 560) + sparkles((160, 220, 1.2), (450, 210, 1.4), (110, 480, .9), cyc=2) + veil(o=.2)


@scene(4)
def levitating():
	who = chara(300, 200, .98, hair='purple', bangs='part', back='long', eye='violet', face='closed', mou='smile', top='robe', c='#ff9d4f', c2='#ffffff', c3='#ffd34f', bob=0, nod=2, left=A((-92, 196), grip='open'), right=A((92, 196), grip='open'),
		over=P('M-100 300 C-150 300 -150 250 -90 244 H90 C150 250 150 300 100 300 C60 318 -60 318 -100 300 Z', '#5a4bb0', INK, 3.8) + P('M-40 290 C-90 296 -130 286 -128 270 C-90 262 -30 270 0 288 Z M40 290 C90 296 130 286 128 270 C90 262 30 270 0 288 Z', SKIN, INK, 3.4))
	stone = lambda x, y, r, ph: M('t', [(0, 8), (0, -14), (0, 8)], P(f'M{x - r} {y} L{x - r * .5} {y - r * .7} L{x + r * .5} {y - r * .6} L{x + r} {y + r * .1} L{x + r * .4} {y + r * .7} L{x - r * .6} {y + r * .6} Z', lin('#a9a5c4', '#6a6488'), INK, 3.6), ph=ph)
	ring = lambda r, k, turn: spin(''.join(C(300 + r * math.cos(2 * math.pi * i / k), 300 + r * math.sin(2 * math.pi * i / k), 5, '#ffe98a') for i in range(k)) + C(300, 300, r, None, '#ffe98a', 3, .5), 300, 300, turn)
	return sky('dawn', (300, 300, 120), [(80, 130, .9), (520, 170, .9)]) + ring(250, 12, .5 if False else 1) + ring(205, 8, -1) + hills(530, '#7a6fc0') + M('s', [1, .8, 1], shade(300, 560, 130), piv=(300, 560)) + stone(90, 400, 34, 0) + stone(510, 380, 40, .3) + stone(130, 500, 22, .6) + stone(470, 500, 26, .8) + M('t', [10, -26, 10], glow(300, 300, 210, '#fff3b0', .7) + who) + rise(star(0, 0, 9, '#fff6c9', None), 180, 560, -380, 3) + rise(star(0, 0, 9, '#fff6c9', None), 420, 560, -380, 3) + fall(PETAL, 6) + veil(o=.2)


@scene(4)
def lollygagging():
	lolly = L('M0 0 V44', INK, 10) + L('M0 0 V44', '#ffffff', 5) + C(0, -20, 30, '#ff8fb0', INK, 3.6) + L('M0 -20 c4 -10 18 -2 12 10 c-8 14 -32 6 -28 -14 c4 -22 36 -24 42 0', '#ffffff', 5)
	ham = P('M60 300 C140 440 460 440 540 300 C470 500 130 500 60 300 Z', lin('#ffd34f', '#f0963f'), INK, 3.8) + L('M120 380 Q300 480 480 380 M96 350 Q300 440 504 350', '#e0605a', 6, .8)
	body = G(torso('tee', '#58b58c', '#ffffff'), 236, 330, .9, -66) + G(''.join(bone(80, 22, 17, '#5b8fe0')) + G(''.join(bone(76, 17, 13, '#5b8fe0')) + G(P('M-14 -10 H13 C15 0 38 2 40 16 C40 22 36 23 32 23 H-14 C-19 14 -18 0 -14 -10 Z', '#ffffff', INK, 4), 0, 78, .8), 0, 78, 1, -70), 450, 400, .9, -118)
	hd = G(hair_back('bob', HAIR['orange'], 0) + head(hair='orange', bangs='swept', eye='green', face='calm', mou='cat', look=.6, nod=1), 196, 290, .95, -24)
	arm_ = G(L('M0 0 L-60 -30', INK, 34) + L('M0 0 L-60 -30', '#58b58c', 27) + '', 250, 360)
	lick = M('t', [(0, 0), (-6, -4), (0, 0)], G(''.join(bone(84, 15, 12, SKIN)) , 330, 400, .9, 142) + G(lolly, 276, 316, 1, -14) + G(hand('fist'), 282, 344, 1.1, 150), cyc=2)
	bed = M('r', [-4, 4, -4], L('M40 200 L62 304 M560 200 L538 304', INK, 8) + body + hd + ham + lick + G(cat(0, 0, .7, kind='closed'), 410, 394), piv=(300, 60))
	return field('day', '#8fdc78', 460, ((160, 90, .9), (430, 150, .8)), None) + G(tree(0, 0, 2.6, sway=1), 20, 560) + G(tree(0, 0, 2.6, '#63bf7a', sway=1), 590, 560) + bed + shade(300, 556, 190) + G(glyph('z', 0, 0, .9, '#ffffff') , 420, 260) + fall(LEAF, 5, 1, drift=100) + butterfly(330, 170, .6, '#7fb3f0', 4) + veil(o=.15)


@scene(4)
def manifesting():
	who = chara(300, 330, 1.3, hair='navy', bangs='part', back='long', eye='violet', face='closed', mou='smile', brow='soft', top='robe', c='#5a4bb0', c2='#c9a8ff', c3='#ffd34f', left=A([(-110, 80), (-104, 64), (-110, 80)], grip='open', cyc=2), right=A([(110, 80), (104, 64), (110, 80)], grip='open', cyc=2))
	dust = ''.join(M('t', [(300 + 330 * math.cos(a), 130 + 330 * math.sin(a)), (300 + 120 * math.cos(a + 1), 130 + 120 * math.sin(a + 1)), (300, 130)], M('s', [0, 1, .4], C(0, 0, 9, c)), ph=i / 14, cyc=2, ease=False) for i, (a, c) in enumerate((i * 2.4, ('#ffe98a', '#ff9df0', '#8ff0ff')[i % 3]) for i in range(14)))
	star_ = M('s', [.12, .5, 1.05, 1, 1, .12], glow(0, 0, 170, '#fff3a6', .95) + star(0, 0, 74, lin('#fffbe0', '#ffc23f'), w=4) + mug(0, 2, 1.4, 'happy'), times=[0, .35, .55, .62, .94, 1])
	return sky('space', stars=40) + spin(C(300, 130, 200, None, '#c9a8ff', 3, .6) + ''.join(star(300 + 200 * math.cos(k * 1.047), 130 + 200 * math.sin(k * 1.047), 12, '#ffe98a', None) for k in range(6)), 300, 130) + dust + who + G(M('t', [0, -10, 0], star_, cyc=2), 300, 130) + sparkles((120, 260, 1.2), (490, 240, 1.4), (60, 450, 1), (550, 460, 1.1), cyc=2) + veil(o=.4)


@scene(3)
def marinating():
	meat = P('M-130 40 C-150 -50 -90 -100 -10 -90 C70 -104 140 -60 130 40 Z', lin('#f0907a', '#c9503f'), INK, 3.8) + P('M-120 20 C-130 -40 -80 -80 -10 -72 C60 -84 118 -44 114 20', None, '#ffd9c4', 11) + mug(0, -4, 2.2, 'closed', 22, 'cat') + P('M-60 -84 C-60 -128 60 -132 64 -88 Q0 -66 -60 -84 Z', '#ffffff', INK, 3.6) + L('M-40 -100 Q0 -112 44 -102', '#7fd0ff', 7)
	tub = P('M80 390 C90 520 170 560 220 560 H380 C430 560 510 520 520 390 Z', lin('#ffffff', '#d9e3f5'), INK, 3.8) + L('M96 450 Q300 500 504 450', '#5b8fe0', 13) + E(300, 390, 222, 46, '#f5f9ff', INK, 3.8) + E(300, 392, 200, 36, lin('#c9632f', '#8a3a24'))
	front = P('M100 398 C130 440 470 440 500 398 C470 424 130 424 100 398 Z', '#e08a4a', o=.8) + P('M88 402 C100 440 190 470 300 470 C410 470 500 440 512 402 C500 520 430 560 380 560 H220 C170 560 100 520 88 402 Z', lin('#ffffff', '#d9e3f5')) + L('M80 390 C90 520 170 560 220 560 H380 C430 560 510 520 520 390', INK, 3.8) + L('M100 462 Q300 516 500 462', '#5b8fe0', 13) + L('M92 400 C120 446 480 446 508 400', INK, 3.4)
	herb = lambda x, y, ph: G(M('t', [(-6, 3), (6, -3), (-6, 3)], L('M-26 6 Q0 -6 26 0', '#3f8a4a', 5) + ''.join(P(f'M{k} 0 q6 -18 16 -16 q0 14 -16 16 Z M{k} 2 q-2 16 8 20 q8 -10 -8 -20 Z', '#58b86e', INK, 2.4) for k in (-18, 0)), ph=ph), x, y)
	slice_ = lambda x, y, ph: G(M('t', [(5, -3), (-5, 3), (5, -3)], E(0, 0, 32, 13, '#ffe98a', INK, 3.2) + L('M-20 0 H20 M-10 -8 L10 8 M10 -8 L-10 8', '#f2b134', 3), ph=ph), x, y)
	return room('#ffe0c4', '#a8683c', 440, (60, 60, 150, 150), out='sunset') + R(400, 90, 170, 10, '#a8683c', INK, 3) + ''.join(G(R(-16, -60, 32, 60, c, INK, 3.4, r=7) + R(-8, -78, 16, 20, c, INK, 3.4), x, 90) for x, c in ((430, '#8a3a24'), (486, '#d9b13f'), (540, '#58b86e'))) + table(540, '#c98455') + tub + G(M('t', [0, 9, 0], meat), 300, 370) + front + herb(160, 408, 0) + herb(440, 402, .5) + slice_(390, 418, .2) + slice_(200, 428, .7) + steam(130, 330, 1.3, 3) + steam(470, 330, 1.3, 3) + steam(300, 240, 1.3, 3) + bubbles(240, 410, 3, -60, '#ffd1a8') + bubbles(360, 410, 3, -60, '#ffd1a8') + note(500, 220, 1.3, '#ff8fb0') + veil(o=.22)


@scene(4)
def meandering():
	road = P('M260 620 C200 540 520 520 470 450 C430 400 180 420 210 360 C230 320 380 330 360 296 C350 280 310 278 300 270 L312 268 C360 274 400 284 400 306 C400 350 290 350 290 372 C290 400 580 390 590 460 C600 540 420 540 440 620 Z', lin('#f5dfae', '#e0b070'), INK, 3.6)
	walker = chara(0, -392, .9, hair='teal', bangs='swept', back='twin', eye='amber', face='closed', mou='o', top='jacket', c='#e07a5f', c2='#ffd34f', look=.7, extra=cap_('#58b58c', '#3f8a68'), legs=run('#5a5fa0', '#ffffff', 46, 26, 2, 414), left=A([(-70, 226), (-96, 200), (-70, 226)], cyc=2), right=A([(96, 200), (70, 226), (96, 200)], cyc=2), behind=R(-62, 116, 124, 110, '#ffd34f', INK, 3.8, r=22), bobs=4, bob=5, nod=4)
	stroll = M('t', [(-60, 0), (60, 14), (-60, 0)], M('r', [-3, 3, -3], walker, cyc=2), ease=True)
	return sky('day', (100, 90, 34), [(260, 120, .9), (500, 190, .7)]) + hills(290, '#a8dcae', 40, 30) + hills(330, '#8fd07a', 26, -20) + road + G(tree(0, 0, .8), 100, 390) + G(tree(0, 0, .65, '#ff9dbd'), 520, 360) + tufts(420, '#4fa85a', 8, 1) + G(L('M0 0 V-90', INK, 13) + L('M0 0 V-90', '#a8683c', 7) + P('M-50 -88 H40 L60 -72 L40 -56 H-50 Z', '#e0b070', INK, 3.4) + P('M46 -48 H-34 L-54 -34 L-34 -20 H46 Z', '#d09455', INK, 3.4), 500, 560) + shade(280, 560, 80) + G(stroll, 280, 545, .95) + butterfly(420, 230, .7, '#ffb03f') + note(400, 180, 1.1, '#8f6bd1') + ''.join(flower(x, y, .6, c, stem=50, ph=x % 7 / 7) for x, y, c in ((40, 580, '#ffffff'), (120, 560, '#ff8fb0'), (570, 590, '#ffd34f'))) + veil(o=.12)


@scene(4)
def metamorphosing():
	branch = L('M-10 150 C160 110 380 180 610 130', INK, 32) + L('M-10 150 C160 110 380 180 610 130', '#a8683c', 24) + P('M470 140 C500 90 560 90 580 60 C590 110 560 150 500 150 Z M90 130 C60 90 20 90 4 66 C0 110 40 146 80 142 Z', '#6cc46c', INK, 3.4)
	seg = ''.join(M('t', [0, -14, 0], C(200 + i * 44, 330, 33, ('#a8e07a', '#8ed060')[i % 2], INK, 3.6) + L(f'M{192 + i * 44} 360 v10 M{208 + i * 44} 360 v10', INK, 6), cyc=8, ph=i * .02) for i in range(4))
	larva = M('t', [(-40, 0), (40, 0)], seg + M('t', [0, -14, 0], C(384, 312, 46, '#b8ec8a', INK, 3.8) + mug(390, 310, 1.5, 'dot', 15, 'cat') + L('M366 272 q-6 -22 -20 -26 M398 268 q4 -22 18 -28', INK, 5) + C(344, 246, 6, '#ff8f6b', INK, 2.4) + C(418, 240, 6, '#ff8f6b', INK, 2.4), cyc=8, ph=.08), ease=False)
	leaf_ = P('M100 380 C180 330 440 330 520 372 C440 430 200 440 100 380 Z', '#6cc46c', INK, 3.8) + L('M110 380 Q300 372 508 374', '#3f9a5c', 4)
	pupa = M('r', [-6, 6, -5, 5, -6], L('M300 140 V200', INK, 7) + P('M300 190 C370 210 380 330 340 400 C326 430 274 430 260 400 C220 330 230 210 300 190 Z', lin('#c9ec8a', '#6cb45a'), INK, 3.8) + L('M242 270 Q300 300 358 270 M240 320 Q300 350 360 320 M254 370 Q300 396 346 370', '#4a8a45', 5) + mug(300, 246, 1.2, 'closed', 15, 'smile'), piv=(300, 140), cyc=2)
	wing = P('M0 0 C-20 -100 -150 -150 -196 -90 C-220 -20 -110 10 0 6 Z M0 10 C-80 10 -150 40 -130 100 C-100 150 -20 80 0 20 Z', lin('#ffd34f', '#ff7a4f', '#e0488a'), INK, 3.8) + C(-130, -72, 20, '#fff6c9') + C(-160, -40, 10, '#fff6c9') + C(-86, 70, 14, '#fff6c9')
	fairy = M('s', [(1, 1), (.35, 1), (1, 1)], wing, cyc=8) + M('s', [(-1, 1), (-.35, 1), (-1, 1)], wing, cyc=8) + E(0, 20, 18, 60, '#5a3f7a', INK, 3.6) + C(0, -46, 34, '#ffe0cc', INK, 3.6) + mug(0, -44, 1.1, 'happy', 13, 'open') + L('M-10 -78 q-6 -26 -26 -30 M10 -78 q6 -26 26 -30', INK, 5)
	return sky('mint', (300, 300, 150)) + ''.join(C(x, y, r, '#ffffff', o=.35) for x, y, r in ((80, 460, 40), (500, 480, 60), (440, 240, 26), (120, 260, 30))) + branch + show(leaf_ + larva, (0, .32)) + show(pupa, (.32, .64)) + show(rays('#c9f5ff', '#e8fbff', turn=2) + G(M('t', [(0, 20), (0, -16), (0, 20)], fairy, cyc=2), 300, 310, 1.15) + sparkles((90, 130, 1.6), (510, 150, 1.8), (110, 470, 1.3), (500, 470, 1.4), c='#ffd34f', cyc=3) + confetti(12), (.66, 1)) + show(R(0, 0, 600, 600, '#ffffff', o=.85), (.3, .33), (.64, .67))


@scene(2)
def misting():
	bottle = G(P('M-26 0 H26 V70 Q26 80 16 80 H-16 Q-26 80 -26 70 Z', '#8fd8f5', INK, 3.6) + P('M-26 34 H26 V70 Q26 80 16 80 H-16 Q-26 80 -26 70 Z', '#4fb0e8', o=.8) + P('M-14 0 L-10 -20 H30 L44 -34 H-6 Q-24 -30 -20 -12 Z', '#ffffff', INK, 3.4) + R(42, -38, 14, 14, '#ff8fb0', INK, 3, r=3), -6, -2, .9)
	spray = ''.join(M('t', [(0, 0), (130, dy), (190, dy * 1.5)], M('s', [.3, 1.4, 0], C(0, 0, r, '#ffffff', None, 0, .75), cyc=4, ph=p), cyc=4, ph=p, ease=False) for dy, r, p in ((-50, 15, 0), (-22, 18, .03), (4, 20, .06), (30, 17, .09), (56, 14, .12), (-36, 10, .14), (44, 10, .17)))
	who = chara(170, 260, 1.15, hair='pink', bangs='side', back='bun', eye='green', face='closed', mou='o', top='apron', c='#fff1dc', c2='#7fb3f0', look=1, right=A([(98, 98), (94, 100), (98, 98)], cyc=4, hold=bottle), left=A((-60, 200)))
	leaf_ = lambda x, y, s, r, c, ph: G(M('r', [-3, 4, -3], P('M0 0 C-60 -20 -70 -90 0 -140 C70 -90 60 -20 0 0 Z', lin(lt(c, .25), c), INK, 3.6) + L('M0 0 V-124 M0 -40 L-30 -62 M0 -40 L30 -62 M0 -74 L-24 -94 M0 -74 L24 -94', dk(c, .3), 3), ph=ph), x, y, s, r)
	plant = leaf_(470, 420, 1.2, -44, '#4fae6b', 0) + leaf_(480, 420, 1.25, 40, '#4fae6b', .3) + leaf_(476, 430, 1.4, -2, '#63c47a', .6) + leaf_(460, 440, .9, -76, '#3f9a5c', .2) + leaf_(492, 440, .9, 74, '#3f9a5c', .5) + P('M400 430 H552 L532 550 H420 Z', lin('#ff9d7a', '#d9643f'), INK, 3.8) + R(388, 414, 176, 30, '#ffb08f', INK, 3.8, r=6) + mug(476, 492, 1.5, 'happy', 16, 'cat')
	drops = ''.join(M('t', [0, 20, 60], C(x, y, 5, '#bfeaff', '#4fa8e8', 2), cyc=1, ph=p, ease=False) for x, y, p in ((420, 330, .1), (510, 300, .5), (540, 370, .8), (470, 260, .3)))
	bow = ''.join(L(f'M{300 + i * 8} 350 A{150 - i * 8} {150 - i * 8} 0 0 1 {600 - i * 8} 350', c, 8, .5) for i, c in enumerate(('#ff8f8f', '#ffc27a', '#fff08a', '#9fe89a', '#8fc4ff')))
	return room('#dff5ec', '#b98a62', 460, (330, 50, 220, 210)) + bow + plant + who + G(spray, 330, 372) + table(550, '#c98455') + drops + sparkles((420, 200, 1), (560, 230, 1.2), (380, 440, .9), cyc=2) + veil(o=.12)


@scene(2)
def moonwalking():
	earth = C(480, 130, 74, rad('#c9f0ff', '#4fa0f0', '#1f4fb0', cx=.35, cy=.3, r=.85)) + P('M430 110 C450 84 480 90 486 110 C470 130 480 146 456 152 C436 146 426 130 430 110 Z M500 140 C520 130 544 140 540 156 C526 180 504 176 500 140 Z', '#6cc46c', o=.9) + glow(480, 130, 130, '#8fd0ff', .4)
	ground_ = P('M-10 470 C120 440 300 460 610 446 V610 H-10 Z', lin('#e3e0f2', '#8f8ab8'), INK, 3.8)
	crater = M('t', [(0, 0), (700, 0)], ''.join(E(x + q, y, r, r * .28, '#a9a4cc', '#7a75a8', 3) for q in (0, -700) for x, y, r in ((80, 510, 44), (260, 570, 60), (430, 505, 34), (600, 560, 50))), ease=False)
	slide = lambda ph: [(-54, 414), (40, 414), (30, 398), (-54, 414)]
	who = chara(290, 190, .9, hair='black', bangs='side', back='bob', eye='teal', face='calm', mou='grin', top='space', c='#ffffff', c2='#c9d6ff', bobs=2, bob=4, nod=3, sx=-1, tilt=-4,
		legs=leg(-1, [(50, 412), (-50, 412), (-20, 400), (50, 412)], '#f0f2ff', '#5a5fa0', toe=1, bend=-1, times=[0, .5, .75, 1], ease=False) + leg(1, [(50, 412), (-50, 412), (-20, 400), (50, 412)], '#f0f2ff', '#5a5fa0', toe=1, bend=-1, ph=.5, times=[0, .5, .75, 1], ease=False), right=A([(94, 190), (60, 210), (94, 190)], cyc=2), left=A((-104, 10)),
		extra=P('M-60 -70 C-56 -128 60 -128 62 -70 Z', '#3b3350', INK, 3.8) + P('M-112 -60 C-70 -86 70 -86 112 -60 C70 -44 -70 -44 -112 -60 Z', '#3b3350', INK, 3.8) + L('M-60 -78 Q0 -62 62 -78', '#ffffff', 10))
	helmet_ = C(290, 176, 118, '#bfeaff', None, 0, .18) + C(290, 176, 118, None, '#ffffff', 6, .85) + L('M206 130 Q222 92 262 74', '#ffffff', 9, .8)
	return sky('space', stars=50) + earth + ground_ + crater + shade(290, 562, 90) + who + M('t', [0, 4, 0], helmet_, cyc=2) + L('M400 540 h70 M420 560 h50 M410 520 h40', '#ffffff', 6, .8) + note(110, 140, 1.6, '#ff8fc4', True) + note(170, 320, 1.1, '#8ff0ff', ph=.5) + sparkles((90, 420, 1), (540, 360, 1.1)) + veil(o=.35)


@scene(4)
def moseying():
	hat = P('M-58 -66 C-66 -130 -30 -140 0 -122 C30 -140 66 -130 58 -66 Z', lin('#c98a52', '#8a5a3a'), INK, 3.8) + P('M-134 -76 C-110 -46 110 -46 134 -76 C110 -96 90 -70 58 -72 H-58 C-90 -70 -110 -96 -134 -76 Z', '#a8683c', INK, 3.8) + L('M-58 -78 Q0 -62 58 -78', '#e0484f', 8)
	who = chara(300, 200, .9, hair='brown', bangs='side', back='bob', eye='green', face='half', mou='smile', top='jacket', c='#e0605a', c2='#f0c98a', extra=hat + L('M20 66 L58 60', '#8a9a3f', 5) + L('M58 60 l14 -8 M58 60 l12 4', '#d9c04f', 4), look=.8, legs=run('#5a6fb0', '#8a5540', 44, 22, 2, 414), left=A((-40, 216)), right=A((44, 216)), bobs=4, bob=5, nod=4)
	cactus = lambda x, y, s: G(L('M0 0 V-150 M0 -60 H-46 V-104 M0 -84 H44 V-126', INK, 42) + L('M0 0 V-150 M0 -60 H-46 V-104 M0 -84 H44 V-126', '#58a86b', 34) + L('M-6 -10 V-150 M-46 -70 V-100 M40 -92 V-120', '#8fd68a', 5, .8), x, y, s)
	weed = spin(L('M-30 0 C-30 -40 30 -40 30 0 C30 40 -30 40 -30 0 M-20 -20 C10 -30 30 10 0 26 M20 -20 C-20 -20 -30 20 10 28 M-28 6 C0 -10 20 -10 28 8 M0 -30 C-10 0 0 20 4 30', '#a8743f', 5), 0, 0, 3)
	return sky('sunset', (430, 330, 70), [(150, 130, .9)]) + P('M20 440 V330 H60 V300 H140 V330 H170 V440 Z M480 440 V360 H520 V340 H570 V360 H600 V440 Z', '#a85f6b') + fly(cactus(0, 430, .55), (700, 0), (-100, 0), .2) + R(0, 430, 600, 180, lin('#f5b87a', '#c9704f')) + fly(cactus(0, 500, 1), (760, 0), (-160, 0), .55) + shade(310, 566, 90) + who + fly(M('t', [0, -44, 0], weed, cyc=4), (680, 540), (-80, 548), .1) + G(M('s', [.3, 1.1, .3], C(0, 0, 18, '#ffe0b8', None, 0, .7), cyc=2), 240, 560) + note(440, 170, 1.2, '#ffe98a') + veil(o=.28)


@scene(4)
def mulling():
	pot_ = P('M110 400 C110 520 160 560 210 560 H390 C440 560 490 520 490 400 Z', lin('#c9743f', '#e8a06a', '#8a4528', x2=1, y2=0), INK, 3.8) + E(300, 400, 190, 40, '#e8b08a', INK, 3.8) + E(300, 402, 168, 30, lin('#a82f4a', '#7a1f3f')) + L('M110 430 H70 M490 430 H530', INK, 24) + L('M110 430 H70 M490 430 H530', '#c9743f', 15)
	orange = lambda a: E(0, 0, 30, 13, '#ffb03f', INK, 3.2) + E(0, 0, 22, 9, '#ffd98a') + L('M-20 0 H20 M-10 -7 L10 7 M10 -7 L-10 7', '#ffb03f', 2.6)
	drift = ''.join(M('t', [(300 + 112 * math.cos(2 * math.pi * k / 16), 402 + 15 * math.sin(2 * math.pi * k / 16)) for k in range(17)], b, ease=False, ph=ph) for b, ph in ((orange(0), 0), (star(0, 0, 13, '#8a4a2f'), .25), (orange(1), .5), (R(-26, -6, 52, 12, '#a8683c', INK, 3, r=5), .75)))
	spoon = L('M0 -60 L6 76', INK, 16) + L('M0 -60 L6 76', '#d9a066', 9)
	stir = [(40, 138), (6, 146), (-26, 138), (6, 130), (40, 138)]
	who, arms = chara(300, 170, 1.12, hair='red', bangs='part', back='long', eye='brown', face='calm', mou='pout', brow='doubt', top='sweater', c='#58907a', tilt=6, split=True, right=A(stir, hold=spoon, cyc=2), left=A((-26, 84), grip='point'))
	return room('#c98a6a', '#6a3f3f', 440, (420, 40, 140, 160), out='night') + ''.join(L(f'M0 {60 + i * 26} Q300 {110 + i * 26} 600 {60 + i * 26}', INK, 2) + ''.join(M('s', [.7, 1.3, .7], C(x, 60 + i * 26 + 50 * (1 - ((x - 300) / 300) ** 2) * .5, 8, c), piv=(x, 60 + i * 26 + 25 * (1 - ((x - 300) / 300) ** 2)), cyc=2, ph=x % 7 / 7) for x, c in ((40, '#ffe98a'), (110, '#ff8f8f'), (180, '#8ee0a0'), (400, '#ffe98a'), (470, '#ff8f8f'), (550, '#8fc4ff'))) for i in range(1)) + who + table(530, '#8a4a34') + pot_ + drift + arms + steam(140, 360, 1.5, 3, '#ffd9d9') + steam(450, 360, 1.5, 3, '#ffd9d9') + G(M('t', [0, -8, 0], C(0, 40, 6, '#ffffff', INK, 3) + C(14, 20, 9, '#ffffff', INK, 3) + bubble(66, -40, .72, flip(*[''.join(C(-26 + 26 * i, -2, 8, '#8a5a6a') for i in range(k)) for k in (1, 2, 3)], cyc=2), False, -1)), 60, 230) + veil(o=.35)


@scene(2)
def mustering():
	flag = L('M0 90 V-150', INK, 12) + L('M0 90 V-150', '#d9a066', 6) + flip(*[P(f'M0 -148 C36 {-164 + k} 70 {-130 - k} 116 {-146 + k} V{-74 + k} C70 {-60 - k} 36 {-94 + k} 0 -78 Z', '#5b8fe0', INK, 3.6) + G(L('M-16 6 L0 -10 L16 6 M-16 20 L0 4 L16 20', '#ffffff', 7), 56, -114) for k in (0, 9, -6)], cyc=3)
	who = chara(130, 210, .92, hair='green', bangs='side', back='pony', eye='amber', face='fierce', brow='angry', mou='shout', top='blazer', c='#3f6f58', c3='#ffd34f', look=.7, extra=cap_('#3f6f58', '#2a4a3a') + star(0, -84, 15), legs=stand('#fff1dc', '#5a3f4a'), right=A([(92, 40), (98, 24), (92, 40)], hold=flag, cyc=2), left=A((-64, 206)), talk=(('shout', 'teeth'), 3))
	troop = lambda x, y, s, p, k='fierce': G(M('t', [0, -20, 0], chick(0, 0, s, hop=0) + G(P('M-32 -58 C-34 -92 34 -92 32 -58 Q0 -68 -32 -58 Z', '#6a9a6a', INK, 3.4) + L('M20 -30 L40 -84', INK, 7) + P('M34 -84 h12 l-6 -18 Z', '#d9dcf0', INK, 2.6), 0, 0, s), cyc=2, ph=p), x, y)
	return ground('day', '#d9c08a', 440, sun=(500, 80, 34), clouds=((330, 130, 1),)) + hills(440, '#a8c47a', 20) + R(0, 460, 600, 150, lin('#e8cf98', '#c9a060')) + shade(130, 590, 80) + who + ''.join(troop(x, y, s, p) for x, y, s, p in ((290, 480, .75, 0), (370, 480, .75, .06), (450, 480, .75, .12), (530, 480, .75, .18), (320, 570, .95, .1), (425, 570, .95, .16), (530, 570, .95, .22))) + show(L('M210 200 l34 -16 M216 226 h38 M210 252 l34 14', '#ffffff', 8), (0, .25), (.5, .75)) + pop(glyph('!', 470, 330, 1.6, '#ffd34f'), 470, 330, 3) + veil(o=.15)


@scene(4)
def nebulizing():
	mist = ''.join(M('t', [(0, 0), (90 + dx * .5, dy * .6), (180 + dx, dy)], M('s', [.1, 1, 1.7, 0], C(0, 0, 60, rad((0, c, .85), (1, c, 0))), times=[0, .4, .9, 1], ph=p), ph=p, ease=False) for dx, dy, c, p in ((0, -150, '#ff8fe0', 0), (60, -90, '#8f9bff', .12), (90, -10, '#6fe0ff', .25), (40, 60, '#ff9d8f', .37), (110, -190, '#c98fff', .5), (20, -60, '#ffd98a', .62), (80, 30, '#8ff0c9', .75), (60, -130, '#ff8fb0', .87)))
	galaxy = G(spin(''.join(C((26 + i * 7) * math.cos(i * .55 + a), (26 + i * 7) * .6 * math.sin(i * .55 + a), 7 - i * .3, c, None, 0, .95 - i * .04) for a, c in ((0, '#ffffff'), (3.14, '#ffd9ff')) for i in range(16)) + C(0, 0, 24, rad('#ffffff', (1, '#ff9df0', 0))), 0, 0), 440, 190, 1.05)
	can = G(R(-26, -10, 52, 96, lin('#c98fff', '#6a4bc0'), INK, 3.6, r=10) + R(-18, -28, 36, 20, '#ffffff', INK, 3.4, r=5) + star(0, 38, 17), 0, 0, .9)
	who = chara(150, 300, 1.2, hair='blue', bangs='swept', back='long', eye='violet', face='star', mou='open', brow='up', top='lab', c='#ffffff', c2='#c98fff', look=1, right=A([(104, 92), (108, 84), (104, 92)], hold=can, cyc=2), left=A((-60, 200)))
	return sky('space', stars=60) + glow(430, 200, 260, '#c98fff', .5) + who + G(mist, 270, 350) + galaxy + sparkles((520, 90, 1.4), (360, 80, 1), (540, 330, 1.2), (420, 420, .9), (240, 90, 1), cyc=2) + veil(o=.4)


@scene(3)
def nesting():
	branch = L('M-10 500 C160 470 400 560 610 490', INK, 42) + L('M-10 500 C160 470 400 560 610 490', '#a8683c', 33)
	nest = P('M110 400 C130 520 220 540 300 540 C380 540 470 520 490 400 Q300 460 110 400 Z', lin('#d9a05f', '#8a5a34'), INK, 3.8) + L('M130 430 L230 510 M180 440 L300 524 M250 446 L380 516 M330 446 L440 480 M460 430 L360 520 M400 440 L280 528 M330 446 L200 500 M250 446 L160 470 M106 406 l-24 -14 M494 406 l26 -10 M470 440 l30 8', '#6b4226', 5)
	egg = lambda x, ph: G(M('r', [-5, 5, -5], P('M-34 0 C-44 -40 -20 -78 0 -78 C20 -78 44 -40 34 0 Z', lin('#d6f5ff', '#8fd0e8'), INK, 3.6) + C(-10, -30, 5, '#5fa8c9') + C(12, -46, 4, '#5fa8c9') + C(10, -16, 4, '#5fa8c9'), ph=ph, cyc=2), x, 424)
	t = [0, .3, .5, .7, 1]
	c = '#5b8fe0'
	body = P('M-110 30 L-190 50 L-176 70 L-190 92 L-104 76 Z', dk(c, .15), INK, 3.8) + P('M-120 60 C-120 -20 -40 -40 10 -40 C40 -40 80 0 70 60 C60 110 -100 116 -120 60 Z', lin(lt(c, .15), c), INK, 3.8) + P('M-60 92 C-40 40 40 20 70 40 C74 100 -10 112 -60 92 Z', '#ff9d6b') + M('r', [0, -9, 0], P('M-90 40 C-60 -10 10 0 20 30 C0 80 -70 80 -90 40 Z', dk(c, .12), INK, 3.6) + L('M-60 44 Q-30 54 0 40 M-50 58 Q-30 64 -10 56', dk(c, .45), 3), piv=(0, 20), cyc=3)
	hd = M('r', [0, 24, 26, 0, 0], C(60, -56, 58, c, INK, 3.8) + E(80, -58, 11, 14, INK) + C(76, -64, 5, '#ffffff') + C(84, -52, 2.4, '#ffffff') + E(58, -34, 12, 8, '#ff8f8f', o=.7) + P('M112 -72 L156 -52 L110 -36 Z', '#ffb03f', INK, 3.6) + L('M90 -30 L190 -74 M150 -56 l14 -22', INK, 9) + L('M90 -30 L190 -74 M150 -56 l14 -22', '#a8743f', 4) + L('M40 -110 q-10 -20 6 -28 M58 -114 q0 -18 16 -20', INK, 5), piv=(20, 0), times=t)
	return sky('dawn', (120, 140, 46), [(400, 100, 1), (180, 260, .7)]) + G(tree(0, 0, 2, '#ff9dbd'), 560, 660) + egg(290, 0) + egg(370, .3) + egg(330, .6) + G(body + hd, 230, 330, 1.05) + branch + nest + P('M60 490 q-40 -50 -10 -90 q44 30 10 90 Z M540 500 q50 -30 50 -80 q-54 10 -50 80 Z', '#6cc46c', INK, 3.4) + fall(PETAL, 8, 1, drift=110) + heart(400, 210, 1.3) + heart(450, 270, .8, ph=.3) + veil(o=.15)


@scene(2)
def newspapering():
	sheet = R(-52, -66, 104, 132, '#fffdf5', INK, 3.4, r=3) + R(-42, -56, 84, 18, '#5a4a6a') + R(-42, -30, 40, 40, '#a9c8ff', INK, 2.6) + L('M8 -26 H42 M8 -14 H42 M8 -2 H42 M-42 24 H42 M-42 36 H42 M-42 48 H20', '#b3a6c4', 5)
	who = chara(300, 260, 1.22, hair='brown', bangs='boy', back='bob', eye='green', face='star', brow='up', top='apron', c='#c9925a', c2='#8a5a3a', extra=cap_('#8a8ab0', '#6a6a94'), talk=(('shout', 'open', 'shout', 'smile'), 3), bobs=4, bob=9, right=A([(104, 40), (112, 14), (104, 40)], hold=G(sheet, 6, -36, .95, 8), cyc=4), left=A((-52, 176), grip='flat', hold=G(sheet, 6, 0, .9, -74) + G(sheet, 6, -12, .9, -78)))
	blow = ''.join(fly(spin(G(sheet, 0, 0, s), 0, 0, k), (x0, y0), (x1, y1), p) for s, k, x0, y0, x1, y1, p in ((.6, 1, -60, 500, 660, 60, 0), (.5, -1, -60, 200, 660, 330, .4), (.7, 1, -80, 90, 680, 480, .7)))
	return city('dawn', 470) + R(0, 470, 600, 140, '#c9b3d0') + R(0, 470, 600, 10, '#a890b8') + blow + who + show(L('M200 210 l-34 -14 M196 240 h-38', '#ffffff', 8), (0, .16), (.33, .5), (.66, .83)) + pop(glyph('!', 90, 130, 1.7, '#ff6f6f'), 90, 130, 3) + pop(glyph('!', 134, 118, 1.3, '#ff6f6f'), 134, 118, 3) + veil(o=.18)


@scene(2)
def noodling():
	strand = lambda k: ''.join(L(d, INK, 12) + L(d, '#ffe08a', 7) for d in (f'M{286 + i * 14} 296 C{280 + i * 14 + k} 340 {296 + i * 14 - k} 380 {270 + i * 22} 440' for i in range(4)))
	sticks = lambda: L('M-50 -70 L4 60 M-26 -80 L22 56', INK, 13) + L('M-50 -70 L4 60 M-26 -80 L22 56', '#e0605a', 7)
	who, arms = chara(300, 200, 1.22, hair='orange', bangs='boy', back='boy', spiky=True, eye='amber', face='closed', mou='o', top='hoodie', c='#5b8fe0', split=True, blush=True, tilt=0, nod=2, right=A([(100, 116), (94, 96), (100, 116)], cyc=2, hold=G(sticks(), -46, 20, .95, 52)), left=A((-104, 178), grip='open'), over=sweat(-96, -20, 1, 2))
	bowl_ = P('M90 440 C100 540 200 570 240 570 H360 C400 570 500 540 510 440 Z', lin('#ff7a6b', '#d9434f', '#8f2f45', x2=1, y2=0), INK, 3.8) + L('M112 486 Q300 536 488 486', '#ffffff', 5) + ''.join(L(f'M{x} {y} h14 v-12 h-22 v24 h30', '#ffffff', 4) for x, y in ((170, 524), (290, 540), (400, 526))) + E(300, 440, 210, 40, '#ff9d8a', INK, 3.8) + E(300, 442, 188, 30, lin('#ffcf7a', '#f0a04b'))
	top = G(E(0, 0, 34, 14, '#ffffff', INK, 3.2) + E(0, -1, 14, 7, '#ff9d3f'), 200, 440) + G(C(0, 0, 0, None) + E(0, 0, 28, 12, '#ffffff', INK, 3) + L('M-8 0 q8 -10 14 0 q-4 8 -12 4', '#ff6f91', 4), 400, 444) + ''.join(L(f'M{x} {y} l16 -6', '#58b86e', 7) for x, y in ((240, 456), (350, 458), (330, 430), (260, 430))) + P('M420 420 L460 350 L496 366 L470 432 Z', '#3f5a4a', INK, 3.4) + L('M230 448 q20 -14 40 0 t40 0 t40 0 M250 462 q20 -10 40 0 t40 0', '#ffe08a', 6)
	return room('#ffd9b0', '#b9643f', 450) + ''.join(P(f'M{x} -10 H{x + 110} V90 Q{x + 55} 104 {x} 90 Z', '#d9434f', INK, 3.6) + C(x + 55, 44, 22, '#ffffff') for x in (0, 122, 244, 366, 488)) + who + table(530, '#a8503f') + bowl_ + top + flip(*[strand(k) for k in (0, 9, 0, -9)], cyc=3) + arms + steam(140, 400, 1.6, 3) + steam(470, 400, 1.6, 3) + show(L('M210 300 q-14 -16 0 -32 M392 300 q14 -16 0 -32', '#ffffff', 6), (0, .25), (.5, .75)) + veil(o=.2)


@scene(4)
def nucleating():
	arm_ = L('M0 0 V-190 M0 -60 L-34 -94 M0 -60 L34 -94 M0 -110 L-44 -154 M0 -110 L44 -154 M0 -156 L-24 -180 M0 -156 L24 -180', '#ffffff', 13) + L('M0 0 V-190 M0 -60 L-34 -94 M0 -60 L34 -94 M0 -110 L-44 -154 M0 -110 L44 -154 M0 -156 L-24 -180 M0 -156 L24 -180', '#8fd8ff', 5)
	flake = ''.join(G(M('s', [(.3, .02), (.8, .45), (1, 1), (1, 1.03), (.3, .02)], arm_, times=[0, .3, .75, .93, 1]), r=i * 60) for i in range(6))
	core = P('M0 -52 L45 -26 V26 L0 52 L-45 26 V-26 Z', lin('#ffffff', '#9fe0ff'), INK, 3.8) + mug(0, 0, 1.4, 'happy', 14, 'cat')
	mol = ''.join(M('t', [(300 + 420 * math.cos(a), 300 + 420 * math.sin(a)), (300 + 190 * math.cos(a + .5), 300 + 190 * math.sin(a + .5)), (300 + 40 * math.cos(a + .8), 300 + 40 * math.sin(a + .8))], C(0, 0, 13, '#c9f0ff', INK, 3) + C(-4, -4, 4, '#ffffff'), ph=i / 16, cyc=2, ease=False) for i, a in enumerate(k * 2.4 for k in range(16)))
	return R(0, 0, 600, 600, rad('#8fd8ff', '#3f5fc0', '#1f2a6b', r=.75)) + glow(300, 300, 290, '#e8fbff', .7, .1, 2) + mol + G(M('r', [0, 60], flake + '', ease=False), 300, 300, 1.25) + G(pop(core, 0, 0, 2, lo=.96), 300, 300, 1.15) + sparkles((90, 100, 1.4), (520, 120, 1.6), (80, 480, 1.1), (520, 500, 1.4), (300, 50, 1), cyc=3) + fall(C(0, 0, 5, '#ffffff', None, 0, .8), 10, spinning=False) + veil('#0f1440', .4)


@scene(2)
def onioning():
	onion = lambda: P('M0 -70 C-10 -90 8 -100 4 -114 C24 -104 20 -84 16 -70 C70 -60 80 10 30 34 H-30 C-80 10 -66 -60 0 -70 Z', lin('#f5d9a8', '#d9a050'), INK, 3.8) + L('M-6 -66 C-50 -40 -46 10 -20 32 M8 -68 C8 -30 8 0 6 32 M20 -64 C56 -40 50 10 26 32', '#b97a3f', 3.4)
	half = E(0, 0, 58, 46, '#fffbe8', INK, 3.8) + ''.join(E(0, 4, r, r * .78, None, '#c9dca0', 4) for r in (44, 30, 16)) + E(0, 6, 6, 5, '#c9dca0')
	knife = P('M-14 0 H110 Q104 44 60 52 H-14 Z', lin('#ffffff', '#b9bfd6'), INK, 3.6) + P('M-14 2 H-72 Q-84 10 -76 22 H-14 Z', '#5a3a4a', INK, 3.6)
	tear = lambda x, d, p: M('t', [(0, 0), (d * .4, 40), (d, 120)], P('M0 -14 C9 0 9 10 0 12 C-9 10 -9 0 0 -14 Z', '#9ddcff', INK, 2.8), cyc=2, ph=p, ease=False).join((f'<g transform="translate({x} 36)">', '</g>'))
	flow = ''.join(P(f'M{x - 9} 34 C{x - 13} 60 {x - 13} 80 {x - 7} 88 H{x + 7} C{x + 13} 80 {x + 13} 60 {x + 9} 34 Z', '#9ddcff', INK, 2.8, .92) for x in (-42, 42))
	who, arms = chara(300, 210, 1.2, hair='brown', bangs='swept', back='bun', eye='blue', face='tight', mou='wavy', brow='sad', top='apron', c='#ffd98a', c2='#8f6bd1', split=True, extra=flow + tear(-60, -46, 0) + tear(60, 46, .2) + tear(-70, -80, .3) + tear(70, 80, .45), left=A((-50, 186), grip='flat'), right=A([(92, 168), (88, 190), (92, 168)], cyc=4, hold=G(knife, -30, 4, .9, 0, sx=-1)), nod=4)
	return kitchen(window=(410, 50, 150, 150)) + who + table(480) + R(90, 500, 420, 60, '#d9a066', INK, 3.8, r=10) + G(half, 250, 482) + G(onion(), 450, 490, .95) + ''.join(L(f'M{x} {y} q16 -14 32 0', INK, 11) + L(f'M{x} {y} q16 -14 32 0', '#fffbe8', 6) for x, y in ((320, 520), (350, 536), (300, 540))) + arms + rise(L('M0 0 q-12 -12 0 -24 q12 -12 0 -24', '#c9e88a', 6, .8), 250, 440, -170, 4) + veil(o=.18)


@scene(4)
def orbiting():
	globe = C(300, 300, 122, rad('#d6f5ff', '#5fb0f5', '#2a55b8', cx=.35, cy=.3, r=.85), INK, 3.8) + P('M210 250 C230 200 290 196 310 220 C300 250 270 250 280 280 C260 310 220 300 210 250 Z M330 300 C370 280 410 300 404 340 C380 390 340 390 330 350 Z M250 370 C270 360 300 380 290 404 C270 410 252 396 250 370 Z', '#7fd07a', '#3f9a5c', 3) + mug(300, 300, 2.1, 'dot', 24, 'cat') + C(256, 226, 14, '#ffffff', o=.6)
	def around(body, rx, ry, ph, tilt, cyc=1):
		pts = [(rx * math.cos(2 * math.pi * k / 24), ry * math.sin(2 * math.pi * k / 24)) for k in range(25)]
		run_ = M('t', pts, G(M('s', [1, 1.25, 1, .75, 1], body, cyc=cyc, ph=ph), 0, 0, 1, -tilt), ease=False, ph=ph, cyc=cyc)
		f0, f1 = ph % (1 / cyc), 1
		spans = sorted(((c + a) / cyc + ph, (c + b) / cyc + ph) for c in range(-1, cyc) for a, b in ((0, .5),))
		front = [(max(0, a), min(1, b)) for a, b in spans if b > 0 and a < 1]
		back = []
		t_ = 0
		for a, b in front:
			if a > t_:
				back.append((t_, a))
			t_ = b
		if t_ < 1:
			back.append((t_, 1))
		at = lambda b: G(b, 300, 300, 1, tilt)
		return at(show(run_, *back)), at(show(run_, *front))
	cat_ = G(C(0, -46, 60, '#dff6ff', None, 0, .3) + cat(0, 14, .8) + C(0, -46, 60, None, '#ffffff', 5) + L('M-36 -78 Q-22 -96 0 -98', '#ffffff', 6), 0, 10, .85)
	sat = R(-70, -14, 46, 28, '#5b8fe0', INK, 3.4) + R(24, -14, 46, 28, '#5b8fe0', INK, 3.4) + L('M-54 -14 V14 M-40 -14 V14 M40 -14 V14 M54 -14 V14', INK, 2.4) + R(-22, -22, 44, 44, '#e3e6f5', INK, 3.6, r=7) + C(0, 0, 9, '#ff8f6b', INK, 3)
	b1, f1 = around(cat_, 232, 78, 0, -18)
	b2, f2 = around(sat, 214, 60, .45, 24)
	path = E(300, 300, 232, 78, None, '#ffffff', 3, .35)
	return sky('space', stars=60) + glow(300, 300, 270, '#5fb0f5', .5) + G(G(path, -300, -300), 300, 300, 1, -18) + G(G(E(300, 300, 214, 60, None, '#ffffff', 3, .3), -300, -300), 300, 300, 1, 24) + b1 + b2 + globe + f1 + f2 + C(90, 110, 32, '#ffd98a', INK, 3.4) + E(90, 110, 56, 13, None, '#ffb07a', 6) + sparkles((520, 90, 1.3), (500, 520, 1), (70, 480, 1.2), cyc=2) + veil(o=.4)


@scene(2)
def orchestrating():
	baton = L('M0 10 L0 -86', INK, 9) + L('M0 10 L0 -86', '#ffffff', 5)
	who = chara(300, 270, 1.28, hair='silver', bangs='side', back='boy', spiky=True, eye='violet', face='closed', mou='open', brow='firm', top='suit', c='#2f2a4a', c3='#ffffff', nod=8, bobs=2, bob=8, right=A([(116, 60), (70, 150), (124, 110), (96, 24), (116, 60)], hold=G(baton, 0, 0, 1, 26)), left=A([(-112, 110), (-122, 60), (-96, 30), (-116, 70), (-112, 110)], grip='open'))
	fiddle = G(P('M-30 60 C-60 40 -40 10 -28 2 C-44 -20 -24 -50 0 -50 C24 -50 44 -20 28 2 C40 10 60 40 30 60 C14 72 -14 72 -30 60 Z', '#c9743f', INK, 3.6) + R(-6, -110, 12, 90, '#5a3226', INK, 3) + L('M0 -20 V40', '#fff1dc', 3))
	horn = G(L('M-60 0 H10', INK, 15) + L('M-60 0 H10', '#ffd34f', 8) + P('M8 -8 L54 -34 V34 L8 8 Z', '#ffd34f', INK, 3.6) + L('M-40 0 v20 h26 v-20', INK, 11) + L('M-40 0 v20 h26 v-20', '#ffd34f', 5))
	drum = G(P('M-50 -30 V30 Q0 50 50 30 V-30 Z', '#e0484f', INK, 3.6) + E(0, -30, 50, 15, '#fff6e0', INK, 3.6) + L('M-50 -20 L-25 34 L0 -14 L25 34 L50 -20', '#ffd34f', 4))
	fl = lambda b, x, y, r, ph: G(M('t', [0, -22, 0], M('r', [-9, 9, -9], b, cyc=2, ph=ph), cyc=2, ph=ph), x, y, 1.15, r)
	lines = ''.join(M('t', [(-14, 0), (14, 0), (-14, 0)], L(f'M-40 {420 + i * 15} C120 {350 + i * 15} 200 {500 + i * 13} 320 {430 + i * 14} S520 {370 + i * 15} 640 {440 + i * 14}', '#ffe98a', 3.4, .7), ph=i * .04) for i in range(5))
	return stage('#6a2040', ((300, '#fff0b0'), (100, '#ff9d6b'), (500, '#c98fff')), 520) + lines + fl(fiddle, 90, 190, -18, 0) + fl(horn, 510, 170, 10, .15) + fl(drum, 90, 470, -8, .3) + fl(G(L('M0 -60 V50', INK, 15) + L('M0 -60 V50', '#8a8ab0', 9) + ''.join(C(0, y, 4, '#ffffff') for y in (-30, -12, 6, 24))), 520, 460, 30, .4) + who + note(200, 70, 1.4, '#8ff0ff', True) + note(400, 70, 1.4, '#ff8fc4', ph=.5) + sparkles((60, 330, 1), (550, 320, 1.2), cyc=2) + veil(o=.4)


@scene(4)
def osmosing():
	bk = P('M120 470 L160 430 H300 L300 478 Z', '#fffaf0', INK, 3.6) + P('M480 470 L440 430 H300 V478 Z', '#f3e8d8', INK, 3.6) + P('M110 472 H490 L482 492 H118 Z', '#5b8fe0', INK, 3.6)
	c = HAIR['blond']
	sleeper = G(hair_back('bob', c, 0), 300, 360, 1.15, 78) + P('M400 470 C420 390 520 390 560 470 V500 H390 Z', '#8f6bd1', INK, 3.8) + G(head(hair='blond', bangs='swept', face='closed', mou='smile', nod=0, extra=rise(C(0, 0, 13, '#c9f0ff', '#7fc4e8', 2.6, .8), 10, 40, -20, 1, big=1.6)), 296, 366, 1.15, 78) + P('M130 480 C140 430 260 440 330 456 L340 490 H140 Z', '#8f6bd1', INK, 3.8) + G(hand('flat'), 150, 470, 1.3, 80)
	bits = [glyph('pi', 0, 0, .8, '#ffd34f'), G(star(0, 0, 17)), glyph('sum', 0, 0, .75, '#8ff0ff'), G(C(0, 0, 8, '#ff8fc4', INK, 2.6) + E(0, 0, 24, 9, None, '#8ff0ff', 4) + G(E(0, 0, 24, 9, None, '#8ff0ff', 4), r=60)), glyph('root', 0, 0, .7, '#b0ff9a'), G(heart(0, 0, .8, cyc=1)), note(0, 0, .8, '#ffb07a')]
	knowledge = ''.join(M('t', [(200 + i % 3 * 90, 450), (120 + (i * 61) % 330, 300 - i * 7), (240 + (i * 37) % 120, 130), (352, 300)], M('s', [0, 1, 1.1, 0], b, times=[0, .25, .7, 1], ph=i / 7), ph=i / 7, ease=False) for i, b in enumerate(bits))
	return room('#3f4680', '#4a3560', 450, (390, 50, 160, 170), out='night') + glow(300, 300, 280, '#ffe0a0', .55, .06) + table(480, '#8a5540') + bk + G(M('t', [0, 5, 0], sleeper)) + knowledge + G(M('t', [0, -10, 0], glyph('z', 0, 0, .8, '#ffffff')), 120, 330) + G(M('t', [0, -10, 0], glyph('z', 0, 0, 1.1, '#ffffff'), ph=.2), 86, 270) + G(M('t', [0, -10, 0], glyph('z', 0, 0, 1.4, '#ffffff'), ph=.4), 60, 196) + cup(80, 560, .9, '#ff8f6b') + steam(80, 490, .7) + veil(o=.45)


@scene(2)
def perambulating():
	wheel = lambda x, y, r: spin(C(x, y, r, '#fff6e0', INK, 4) + L(f'M{x - r} {y} H{x + r} M{x} {y - r} V{y + r}', INK, 3) + C(x, y, 6, '#e0484f', INK, 2.6), x, y, 2)
	pram = L('M-100 -120 L-60 -84', INK, 11) + P('M-70 -90 H90 C90 -20 60 -10 20 -10 C-30 -10 -66 -30 -70 -90 Z', lin('#8fc4ff', '#5b8fe0'), INK, 3.8) + P('M10 -90 C6 -160 90 -160 92 -90 Z', '#ff9dbd', INK, 3.8) + L('M10 -90 L46 -140 M46 -90 L70 -134', '#d9507a', 3) + G(C(0, 0, 25, SKIN, INK, 3.4) + mug(0, 2, .9, 'happy', 10, 'open') + L('M-2 -24 q-8 -12 6 -14', INK, 4), -20, -100) + wheel(-36, 16, 30) + wheel(58, 16, 30)
	who = chara(200, 190, .9, hair='blond', bangs='blunt', back='bun', eye='blue', face='happy', mou='smile', top='dress', c='#58b58c', look=.9, legs=run('x', '#8a5540', 42, 24, 1, 414, bare=True), low=skirt('#58b58c', 3, 30), right=A((110, 236)), left=A((102, 238), back=True), bobs=2, bob=5, extra=strawhat('#fff1dc', '#ff8fb0'))
	return sky('day', (520, 80, 32), [(140, 110, .9), (400, 170, .7)]) + hills(400, '#a8e08a') + fly(G(tree(0, 0, 1.1), 0, 450), (740, 0), (-140, 0), .1) + fly(G(tree(0, 0, 1, '#ff9dbd'), 0, 450), (740, 0), (-140, 0), .6) + fly(G(R(-60, -40, 120, 10, '#c98a52', INK, 3) + R(-60, -66, 120, 10, '#c98a52', INK, 3) + L('M-46 -30 V0 M46 -30 V0', INK, 7), 0, 456), (740, 0), (-140, 0), .35) + R(0, 450, 600, 160, lin('#f5dfae', '#e0b87a')) + R(0, 450, 600, 7, '#c9a060') + shade(210, 566, 90) + shade(420, 574, 110) + who + G(M('t', [0, -4, 0], pram, cyc=4), 400, 530) + fall(PETAL, 9, 1, drift=-120) + bird(430, 230, .55, '#ff9d6b', 5) + veil(o=.12)


@scene(2)
def percolating():
	pot_ = P('M200 300 L176 530 H424 L400 300 Z', lin('#f2f4ff', '#c9cde8', '#8a8fb8', x2=1, y2=0), INK, 3.8) + P('M186 430 H414', None, INK, 3.6) + P('M200 300 L150 280 L180 340 Z', '#c9cde8', INK, 3.8) + L('M402 320 C480 310 480 450 414 450', INK, 26) + L('M402 320 C480 310 480 450 414 450', '#5a3a4a', 17) + P('M196 300 L230 240 H370 L404 300 Z', lin('#ffffff', '#b9bfe0'), INK, 3.8) + L('M216 340 L204 500', '#ffffff', 12, .8)
	dome = M('t', [0, -14, 0, -9, 0], M('r', [0, 5, 0, -5, 0], C(300, 226, 32, '#fff3d9', INK, 3.8, .85) + flip(C(300, 226, 18, '#8a5136'), C(296, 220, 24, '#8a5136') + C(312, 214, 6, '#c98a5c'), C(304, 230, 15, '#8a5136'), cyc=4) + L('M286 212 q4 -8 12 -8', '#ffffff', 5), piv=(300, 250), cyc=2), cyc=2)
	face_ = mug(300, 380, 2, 'tight', 22, 'o')
	jets = ''.join(rise(C(0, 0, 9, '#8a5136', INK, 2.6), 300 + d, 200, -90, 2, dx=d) for d in (-30, 30))
	fire = ''.join(flame(x, 566, .55, 4, True) for x in (220, 265, 310, 355, 390))
	who = chara(500, 300, .8, hair='navy', bangs='boy', back='bob', eye='brown', face='half', mou='wavy', brow='sad', top='hoodie', c='#8fd6b0', look=-.9, left=A((-60, 150), hold=cup(0, 20, .9, '#ffd34f', '#ffffff', -1), grip='fist'), right=A((60, 200)))
	return kitchen('#ffe0c9', out='dawn', window=(50, 50, 1, 1)) + who + R(130, 560, 340, 60, '#5a5478', INK, 3.8, r=8) + fire + R(150, 536, 300, 12, '#3b3558', INK, 3, r=5) + shake(pot_ + face_, 2, 6) + dome + jets + steam(150, 260, 1.3, 3) + steam(430, 240, 1.1, 3) + flip(L('M170 210 l-24 -16 M160 240 h-28 M430 200 l24 -16', '#ffffff', 7), '', cyc=4) + note(90, 330, 1.2, '#c98a5c') + veil(o=.25)


@scene(4)
def perusing():
	bk = lambda: P('M-84 -46 C-60 -60 -20 -56 0 -40 C20 -56 60 -60 84 -46 V46 C60 34 20 38 0 52 C-20 38 -60 34 -84 46 Z', '#58907a', INK, 3.8) + P('M-76 -50 C-54 -62 -18 -56 0 -42 V44 C-18 30 -54 26 -76 38 Z', '#fffaf0', INK, 3) + P('M76 -50 C54 -62 18 -56 0 -42 V44 C18 30 54 26 76 38 Z', '#f5ebda', INK, 3) + L('M-62 -34 Q-36 -42 -14 -28 M-62 -18 Q-36 -26 -14 -12 M-62 -2 Q-36 -10 -14 4 M62 -34 Q36 -42 14 -28 M62 -18 Q36 -26 14 -12 M62 -2 Q36 -10 14 4', '#c4b8cc', 3.6)
	page = M('s', [(1, 1), (0, 1.12), (-1, 1), (-1, 1)], P('M0 -42 C18 -58 54 -64 76 -52 V36 C54 24 18 28 0 44 Z', '#ffffff', INK, 3), piv=(0, 0), times=[0, .1, .2, 1])
	who, arms = chara(300, 230, 1.2, hair='purple', bangs='swept', back='long', eye='amber', face='calm', mou='smile', top='sweater', c='#e8a04f', c2='#fff1dc', extra=glasses('#8a4a5a', shine=False), split=True, tilt=4, left=A((-74, 172)), right=A((74, 172)))
	peek = G(M('t', [(0, 0), (-14, 0), (14, 0), (0, 0)], E(0, 0, 1, 1, '#ffffff', o=.01), cyc=2))
	return library() + R(0, 0, 600, 600, '#ffb765', o=.06) + who + G(M('t', [0, 4, 0], bk() + page), 300, 470, 1.25) + arms + peek + G(cat(0, 0, .85, '#7a6fa8', kind='closed'), 520, 560) + ''.join(G(R(-56, -20, 112, 20, c, INK, 3.4, r=4) + R(-48, -15, 90, 9, '#fff6e0'), 86, y, 1, a) for c, y, a in (('#e0605a', 560, 0), ('#5b8fe0', 540, 3), ('#58b58c', 519, -2))) + sparkles((120, 140, .9), (480, 160, 1), c='#ffe98a') + fall(C(0, 0, 4, '#ffe9b0', None, 0, .8), 9, spinning=False) + veil(o=.4)


@scene(4)
def philosophizing():
	pillar = lambda x: G(R(-44, -360, 88, 360, lin('#ffffff', '#e0dcf0', '#b3add0', x2=1, y2=0), INK, 3.8) + L('M-24 -350 V-10 M0 -350 V-10 M24 -350 V-10', '#b9b3d6', 5) + R(-60, -390, 120, 34, '#f5f3ff', INK, 3.8, r=5) + R(-60, -8, 120, 30, '#f5f3ff', INK, 3.8, r=5), x, 500)
	laurel = ''.join(G(P('M0 0 C-10 -12 -6 -26 4 -30 C12 -20 10 -8 0 0 Z', '#7fc46a', INK, 2.6), x, y, 1, r) for x, y, r in ((-78, -36, -30), (-64, -58, -14), (-44, -74, 4), (-20, -84, 20), (78, -36, 30), (64, -58, 14), (44, -74, -4), (20, -84, -20)))
	beard = P('M-68 18 C-66 50 -52 56 -34 42 C-22 34 22 34 34 42 C52 56 66 50 68 18 C76 70 64 112 42 130 L35 116 L23 150 L11 134 L0 168 L-11 134 L-23 150 L-35 116 L-42 130 C-64 112 -76 70 -68 18 Z', lin('#dfe3f3', '#b3badb'), INK, 3.4) + L('M-34 84 Q-32 104 -26 122 M-12 92 Q-10 116 -4 134 M34 84 Q32 104 26 122 M12 92 Q10 116 4 134', '#959dc4', 3) + E(0, 66, 17, 13, SKIN)
	tache = P('M0 48 C-10 36 -32 38 -44 58 C-30 60 -12 60 0 51 C12 60 30 60 44 58 C32 38 10 36 0 48 Z', '#f3f5fd', INK, 3)
	who = chara(300, 270, 1.2, hair='silver', bangs='part', back='bob', eye='blue', face='half', brow='doubt', mou='none', top='robe', c='#ffffff', c2='#8f6bd1', c3='#ffd34f', extra=laurel + beard + G(flip(mouth('flat'), mouth('o'), mouth('smile'), mouth('o'), cyc=2), 0, 8) + tache, tilt=-4, right=A([(108, 40), (112, 24), (108, 40)], grip='point', cyc=2), left=A((-30, 176)))
	thought = lambda b, x, y, s, a: show(G(M('t', [0, -8, 0], bubble(0, 0, 1, b, True, 1 if x < 300 else -1)), x, y, s), (a, .97))
	return sky('dawn', (300, 230, 90), [(130, 100, .7), (470, 90, .8)]) + hills(480, '#a8b87a') + pillar(70) + pillar(530) + R(0, 500, 600, 110, lin('#e8e3f5', '#b3add0'), INK, 3.8) + who + thought(glyph('?', 0, -6, 1.1, '#8f6bd1'), 110, 120, .95, .1) + thought(G(C(0, 0, 13, '#ffb03f', INK, 3) + E(0, 0, 40, 14, None, '#5b8fe0', 4) + spin(C(40, 0, 6, '#5b8fe0', INK, 2), 0, 0, 2), -4, -6), 490, 110, .95, .35) + thought(G(chick(0, 0, .6, hop=0), -4, 26), 330, 70, .72, .6) + veil(o=.22)


@scene(4)
def photosynthesizing():
	sprig = G(sprout(0, 0, 1.15, '#6cd06a', 8), 0, -104)
	sun = glow(480, 110, 200, '#fff3a6', .95, .1, 2) + spin(''.join(P(f'M-13 -78 L0 -112 L13 -78 Z', '#ffb03f', INK, 3.2).join((f'<g transform="translate(480 110) rotate({i * 36})">', '</g>')) for i in range(10)), 480, 110, .1) + C(480, 110, 66, lin('#fff3a6', '#ffc23f'), INK, 3.8) + mug(480, 112, 1.9, 'happy', 20, 'cat')
	beams = ''.join(P(f'M{430 - i * 20} {170 + i * 8} L{470 - i * 14} {184 + i * 6} L{330 - i * 70} 520 L{250 - i * 70} 500 Z', lin((0, '#fff3a6', .75), (1, '#fff3a6', 0))) for i in range(3))
	photons = ''.join(fly(C(0, 0, 8, '#fff6c9', '#ffb03f', 3), (430, 170), (x, y), p, 3) for x, y, p in ((190, 300, 0), (260, 200, .35), (330, 380, .6), (150, 420, .8)))
	o2 = ''.join(rise(C(0, 0, 14, '#c9f5e0', '#58b58c', 3, .85) + C(-12, 8, 11, '#c9f5e0', '#58b58c', 3, .85), x, 330, -260, 3) for x in (80, 440))
	who = chara(260, 270, 1.15, hair='green', bangs='swept', back='bob', eye='green', face='closed', mou='smile', top='dress', c='#8fd97a', extra=sprig, left=A([(-116, 70), (-120, 56), (-116, 70)], grip='open'), right=A([(116, 60), (118, 46), (116, 60)], grip='open'))
	potted = P('M150 470 H370 L344 610 H176 Z', lin('#ff9d7a', '#d9643f'), INK, 3.8) + R(136, 448, 248, 38, '#ffb08f', INK, 3.8, r=8) + E(260, 452, 110, 10, '#7a4a34')
	return sky('day', None, [(140, 120, .8)]) + hills(480, '#8fdc78') + sun + beams + who + potted + photons + o2 + tufts(520, '#4fa85a', 7, 4) + butterfly(110, 460, .7, '#ff9dbd', 5) + sparkles((190, 110, .9), (330, 120, 1), c='#fff6c9', cyc=2) + veil(o=.1)


@scene(2)
def polishing():
	cup_ = P('M-84 -170 H84 C84 -80 50 -40 20 -30 V0 H46 V26 H-46 V0 H-20 V-30 C-50 -40 -84 -80 -84 -170 Z', lin('#fff3b0', '#ffc23f', '#d98a1f', x2=1, y2=0), INK, 3.8) + L('M-84 -150 C-140 -156 -130 -76 -58 -76 M84 -150 C140 -156 130 -76 58 -76', INK, 19) + L('M-84 -150 C-140 -156 -130 -76 -58 -76 M84 -150 C140 -156 130 -76 58 -76', '#ffc23f', 11) + star(0, -112, 30, '#fff9d9') + L('M-62 -150 C-60 -100 -46 -74 -34 -62', '#ffffff', 11, .85) + R(-60, 22, 120, 34, '#8a5a4a', INK, 3.8, r=6)
	rag = P('M-30 -14 C-10 -30 30 -24 34 0 C44 20 20 36 0 28 C-24 36 -44 10 -30 -14 Z', '#7fd0ff', INK, 3.4)
	who, arms = chara(300, 200, 1.14, hair='teal', bangs='blunt', back='twin', eye='pink', face='star', mou='open', top='apron', c='#ffffff', c2='#e07a9a', split=True, right=A([(62, 150), (96, 126), (72, 110), (40, 130), (62, 150)], cyc=3, hold=rag), left=A((-90, 170), grip='open'))
	gleam = show(M('t', [(-120, 0), (120, 0)], P('M-14 -180 H16 L-24 20 H-54 Z', '#ffffff', o=.6), ease=False), (0, 1))
	return room('#e4dcff', '#a87ac0', 440, (420, 50, 140, 150)) + who + table(530, '#c98455') + G(cup_ + clip(gleam, 'M-84 -170 H84 C84 -80 50 -40 20 -30 H-20 C-50 -40 -84 -80 -84 -170 Z'), 300, 488) + arms + sparkles((190, 300, 1.7), (420, 320, 1.9), (380, 480, 1.2), (160, 450, 1.2), (300, 270, 1), c='#fffbe0', cyc=2) + L('M452 400 q18 10 18 30 M440 380 q34 8 44 40', '#ffffff', 6) + veil(o=.18)


@scene(4)
def pollinating():
	bee = lambda: M('s', [(1, 1), (1, .3), (1, 1)], E(-8, -52, 26, 40, '#e8f8ff', INK, 3.4, .85) + E(28, -50, 22, 34, '#e8f8ff', INK, 3.4, .85), piv=(6, -20), cyc=24) + P('M-70 0 C-74 -40 -30 -48 10 -44 C56 -44 74 -20 70 4 C66 36 20 42 -20 38 C-50 36 -68 24 -70 0 Z', '#ffd34f', INK, 3.8) + P('M-36 -42 C-46 -14 -46 14 -36 36 L-14 38 C-24 14 -24 -18 -14 -44 Z M6 -44 C-2 -16 -2 14 6 40 L26 38 C20 14 20 -18 28 -43 Z', '#3b2f4a') + P('M-70 -8 L-92 0 L-68 10 Z', '#3b2f4a', INK, 3) + mug(48, -6, 1, 'dot', 10, 'cat') + L('M48 -42 q2 -22 18 -26 M60 -36 q10 -18 26 -16', INK, 4) + C(-10, 44, 10, '#ffb03f', INK, 2.6) + C(16, 46, 10, '#ffb03f', INK, 2.6)
	big = lambda x, y, s, c, mid, m, ph: G(M('r', [-3, 3, -3], L('M0 0 Q14 90 0 260', INK, 21) + L('M0 0 Q14 90 0 260', '#4fa85a', 13) + ''.join(G(E(0, -66, 30, 44, lin(lt(c, .3), c), dk(c, .5), 3.6), r=i * 45) for i in range(8)) + C(0, 0, 44, mid, dk(mid, .5), 3.6) + mug(0, 0, 1.4, m, 14, 'cat'), ph=ph), x, y, s)
	route = [(150, 210), (150, 236), (300, 120), (450, 230), (450, 256), (310, 150), (150, 210)]
	pollen = ''.join(M('t', [route[(j + 0) % 7] for j in range(7)], C(dx, 56 + dy, 5, '#ffe98a', '#e0a02f', 2), times=[0, .14, .34, .5, .64, .84, 1], ph=.03 + k * .025) for k, (dx, dy) in enumerate(((-10, 0), (14, 8), (0, 18), (-18, 24))))
	return field('day', '#8fdc78', 460, ((420, 90, .9), (130, 130, .7)), (300, 60, 30)) + ''.join(flower(x, y, .7, c, stem=70, ph=x % 7 / 7) for x, y, c in ((40, 520, '#ffffff'), (300, 520, '#c98fff'), (560, 530, '#ffffff'))) + big(150, 350, 1.1, '#ff8fb0', '#ffd34f', 'happy', 0) + big(450, 370, 1.1, '#ff9d4f', '#a8683c', 'dot', .4) + pollen + M('t', route, M('t', [0, -10, 0], bee(), cyc=6), times=[0, .14, .34, .5, .64, .84, 1]) + tufts(540, '#4fa85a', 7, 5) + show(sparkles((90, 250, 1), (220, 270, 1.1), c='#fff3b0', cyc=6), (.05, .2)) + show(sparkles((390, 270, 1), (520, 290, 1.1), c='#fff3b0', cyc=6), (.52, .7)) + veil(o=.1)


@scene(4)
def pondering():
	drops = ''.join(fly(L('M0 0 L-5 24', '#bfe0ff', 4, .8), (x, -30), (x - 40, 330), p, 4) for x, p in ((60, 0), (120, .4), (190, .7), (250, .2), (330, .55), (400, .1), (460, .8), (540, .35), (590, .6)))
	win = clip(R(40, 40, 520, 290, lin('#4a5a94', '#8f9bd0')) + ''.join(R(x, 330 - h, 60, h, c) + ''.join(R(x + 10 + 22 * a, 330 - h + 14 + 26 * b, 12, 14, '#ffe08a', o=.8) for a in range(2) for b in range(2)) for x, h, c in ((60, 110, '#3f4c86'), (140, 150, '#38447a'), (420, 130, '#3f4c86'), (490, 170, '#38447a'))) + drops, 'M40 40 H560 V330 H40 Z')
	frame = R(40, 40, 520, 290, None, '#8a5a4a', 16, r=4) + L('M300 40 V330 M40 184 H560', '#8a5a4a', 9) + R(20, 330, 560, 22, '#a8704f', INK, 3.6, r=5)
	who, arms = chara(300, 250, 1.24, hair='brown', bangs='side', back='bob', eye='teal', face='calm', mou='pout', brow='sad', top='sweater', c='#58907a', c2='#fff1dc', look=-.9, tilt=-9, nod=1, split=True, left=A((-46, 84), grip='flat'), right=A((60, 176), grip='flat'))
	return R(0, 0, 600, 600, lin('#6a5a84', '#4a3a5a')) + win + frame + who + table(490, '#a8643f') + arms + cup(470, 540, 1.1, '#ff8f6b') + steam(470, 460, .9) + book(130, 550, .75, '#5b8fe0', False) + G(M('t', [0, -6, 0], bubble(0, 0, .95, flip(*[''.join(C(-30 + 30 * i, 0, 9, '#8f7fb0') for i in range(k)) for k in (1, 2, 3)], cyc=2), True, -1)), 470, 130) + glow(470, 500, 160, '#ffd98a', .3) + veil(o=.4)


@scene(3)
def pontificating():
	who = chara(300, 190, 1.05, hair='silver', bangs='boy', back='boy', eye='brown', face='closed', brow='up', top='suit', c='#5a6fb0', c3='#e0484f', extra=glasses('#f2b134'), talk=(('shout', 'open', 'o', 'shout', 'teeth', 'open'), 2), tilt=-6, nod=5, right=A([(104, 20), (110, -4), (104, 20)], grip='point', cyc=3), left=A((-100, 150), grip='open'))
	stand_ = P('M170 380 H430 L404 610 H196 Z', lin('#c98455', '#8a5136'), INK, 3.8) + R(150, 356, 300, 34, '#e0a070', INK, 3.8, r=6) + star(300, 480, 40) + L('M250 356 C250 320 270 316 276 306', INK, 9) + E(278, 300, 13, 10, '#5a5478', INK, 3.4, 1)
	nap = lambda x, c, k, ph: G(M('r', [-5, 7, -5], C(0, 0, 46, c, dk(c, .6), 3.6) + L('M-22 -30 Q0 -40 20 -28', lt(c, .5), 5, .7), piv=(0, 60), ph=ph) + P('M-62 90 C-62 34 62 34 62 90 Z', k, INK, 3.6), x, 560)
	zz = ''.join(G(rise(glyph('z', 0, 0, .55, '#ffffff'), 0, 0, -90, 2), x, 490) for x in (90, 520))
	lines = L('M-44 -12 H40 M-44 6 H44 M-44 24 H10', '#a59cc4', 7)
	bub = lambda x, y, s, ph: G(M('s', [.1, 1, 1.06, .1], bubble(0, 0, 1, lines, tail=1 if x < 300 else -1), times=[0, .3, .92, 1], ph=ph), x, y, s)
	return room('#d6c9ea', '#7a5f94', 470) + P('M-10 -10 H90 C80 160 60 330 20 470 H-10 Z M610 -10 H510 C520 160 540 330 580 470 H610 Z', lin('#a83a58', '#6a2040'), INK, 3.8) + rays_soft() + bub(120, 130, 1.1, 0) + bub(490, 130, 1.15, .33) + bub(500, 290, .8, .66) + who + stand_ + nap(90, '#8a5540', '#58b58c', 0) + nap(200, '#3b3350', '#ffd34f', .3) + nap(410, '#d9553f', '#7fb3f0', .5) + nap(520, '#f2c161', '#ff8fb0', .2) + zz + veil(o=.3)


def rays_soft():
	return M('s', [1, 1.05, 1], P('M260 -10 H340 L470 480 H130 Z', lin((0, '#fff3c9', .7), (1, '#fff3c9', .1))), piv=(300, 0))


@scene(2)
def pouncing():
	c = '#f0a04b'
	crouch = lambda k: G(L('M-90 -30 C-140 -40 -150 -90 -130 -120', INK, 21) + L('M-90 -30 C-140 -40 -150 -90 -130 -120', c, 14) + G(P('M-100 0 C-120 -60 -70 -90 -20 -70 C20 -60 60 -50 70 0 Z', c, INK, 3.8) + L('M-60 -74 l8 18 M-36 -76 l6 18 M-12 -70 l4 16', dk(c, .35), 6), k, 0) + P('M20 -70 L14 -116 L44 -98 Q64 -104 84 -98 L112 -118 L110 -66 C110 -28 84 -20 64 -20 C40 -20 20 -32 20 -70 Z', c, INK, 3.8) + mug(66, -58, 1.15, 'dot', 17, 'cat') + E(30, -4, 24, 11, '#fff1dc', INK, 3.4) + E(80, -4, 24, 11, '#fff1dc', INK, 3.4))
	leap = L('M-90 10 C-140 10 -160 40 -190 20', INK, 21) + L('M-90 10 C-140 10 -160 40 -190 20', c, 14) + L('M-70 30 L-120 70 M-50 40 L-90 88', INK, 32) + L('M-70 30 L-120 70 M-50 40 L-90 88', c, 24) + P('M-100 20 C-110 -30 -50 -50 10 -44 C60 -40 80 -10 60 20 C30 54 -80 60 -100 20 Z', c, INK, 3.8) + L('M-60 -36 l2 20 M-34 -42 l2 20 M-8 -44 l2 20', dk(c, .35), 6) + L('M50 20 L124 40 M44 0 L130 0', INK, 32) + L('M50 20 L124 40 M44 0 L130 0', c, 24) + E(130, 0, 17, 13, '#fff1dc', INK, 3.4) + E(126, 42, 17, 13, '#fff1dc', INK, 3.4) + P('M30 -60 L20 -108 L52 -92 Q72 -98 92 -92 L120 -112 L120 -60 C120 -20 94 -12 74 -12 C50 -12 30 -24 30 -60 Z', c, INK, 3.8) + mug(76, -52, 1.15, 'wide', 17, 'open')
	yarn = spin(C(0, 0, 40, lin('#ff9dbd', '#e0507f'), INK, 3.8) + L('M-34 -14 Q0 -34 34 -16 M-38 6 Q0 -14 38 6 M-26 26 Q0 6 30 24 M-14 -34 Q-24 0 -8 38 M12 -36 Q24 0 14 36', '#ffd1e0', 3.6), 0, 0, 1)
	wig = flip(crouch(-7), crouch(7), cyc=5)
	air = M('t', [(150, 500), (150, 500), (300, 250), (420, 440), (420, 440)], M('r', [-24, -24, -6, 26, 26], leap), times=[0, .5, .7, .86, 1], ease=False)
	return room('#cfe6f5', '#d9a06c', 420, (60, 60, 170, 170)) + E(320, 530, 270, 48, '#ff9d8a', INK, 3.6) + E(320, 530, 220, 36, '#ffd1b8') + L('M500 530 C540 560 580 520 610 550', INK, 9) + L('M500 530 C540 560 580 520 610 550', '#ff9dbd', 4) + G(M('t', [(0, 0), (0, 0), (30, -50), (0, 0)], yarn, times=[0, .84, .92, 1]), 470, 500) + show(shade(170, 540, 100) + G(wig, 170, 540), (0, .5)) + show(focus('#ffffff', 420, 420, 210) + shade(330, 540, 90) + air, (.5, 1)) + show(burst(470, 470, 80, cyc=6), (.85, .93)) + show(L('M60 440 l-20 -20 M70 420 l-12 -26', '#ffffff', 7), (.1, .2), (.3, .4)) + veil(o=.18)


@scene(2)
def precipitating():
	cloud_ = G(M('t', [(-10, 0), (10, 0), (-10, 0)], G(cloud(0, 0, 1.9, '#a9b4dc')) + mug(0, 0, 2.4, 'closed', 22, 'o')), 300, 90)
	rain = ''.join(fly(P('M0 -14 C7 0 7 9 0 10 C-7 9 -7 0 0 -14 Z', '#bfe6ff', '#5fa8e8', 2.2), (30 + i * 41, 120), (10 + i * 41, 600), i * .37 % 1, 2) for i in range(14))
	umb = L('M0 40 V-250', INK, 11) + L('M0 40 V-250', '#ffffff', 5) + G(P('M-150 -96 C-140 -180 -60 -210 0 -210 C60 -210 140 -180 150 -96 C124 -120 90 -120 74 -98 C52 -122 20 -122 0 -98 C-20 -122 -52 -122 -74 -98 C-90 -120 -124 -120 -150 -96 Z', lin('#ff8f9d', '#e0484f'), INK, 3.8) + L('M0 -208 C-40 -180 -70 -140 -74 -98 M0 -208 C40 -180 70 -140 74 -98 M0 -208 V-98', '#a83248', 3), 0, -112)
	who = chara(300, 270, .8, hair='brown', bangs='blunt', back='twin', eye='blue', face='happy', mou='open', top='raincoat', c='#ffd34f', c2='#ffffff', bob=0, legs=leg(-1, [(-34, 414), (-44, 370), (-34, 414), (-34, 414)], '#ffd34f', '#e0484f', cyc=2) + leg(1, [(34, 414), (34, 414), (34, 414), (34, 414)], '#ffd34f', '#e0484f', cyc=2), low=skirt('#ffd34f', 3, -6), right=A([(104, 100), (108, 94), (104, 100)], hold=G(umb, 0, -10, .8, -20), cyc=2), left=A((-112, 120), grip='open'), bobs=2)
	splash = ''.join(show(L(f'M{x - 14} {y - 6} l-8 -10 M{x} {y - 9} v-13 M{x + 14} {y - 6} l8 -10', '#e8f8ff', 5), (p, p + .12), (p + .5, p + .62)) + M('s', [.2, 1.3, .2], E(x, y, 34, 9, None, '#e8f8ff', 4, .8), piv=(x, y), cyc=2, ph=p) for x, y, p in ((90, 560, .05), (500, 570, .25), (180, 590, .35), (430, 540, .12)))
	return sky('storm') + city_low() + R(0, 480, 600, 130, lin('#7f93c4', '#4a5a94')) + E(300, 575, 190, 26, '#a9c4f0', INK, 3, .9) + cloud_ + who + rain + splash + G(M('t', [0, -12, 0], G(P('M-26 0 C-34 -30 -10 -34 -8 -30 C-6 -46 14 -46 16 -30 C30 -34 38 -10 26 0 Z', '#7fd06a', INK, 3.4) + C(-4, -34, 5, '#ffffff', INK, 2.4) + C(14, -34, 5, '#ffffff', INK, 2.4) + L('M-8 -14 Q4 -6 16 -14', INK, 3)), cyc=2), 520, 520) + veil(o=.3)


def city_low():
	return ''.join(R(x, 480 - h, 74, h + 10, c) + ''.join(R(x + 12 + 26 * a, 496 - h + 30 * b, 14, 16, '#ffe08a', o=.75) for a in range(2) for b in range(3)) for x, h, c in ((0, 150, '#4a5686'), (80, 200, '#414d7c'), (440, 180, '#4a5686'), (520, 230, '#414d7c')))


@scene(3)
def prestidigitating():
	bunny = G(P('M-34 40 C-44 -10 44 -10 34 40 Z', '#ffffff', INK, 3.6) + M('r', [-6, 6, -6], P('M-22 -40 C-40 -100 -20 -124 -10 -112 C0 -100 -4 -70 -6 -44 Z M22 -40 C40 -100 20 -124 10 -112 C0 -100 4 -70 6 -44 Z', '#ffffff', INK, 3.6) + L('M-18 -100 Q-22 -80 -14 -56 M18 -100 Q22 -80 14 -56', '#ffb3c1', 6), piv=(0, -40), cyc=2) + C(0, -14, 40, '#ffffff', INK, 3.6) + mug(0, -16, 1.2, 'dot', 15, 'cat'))
	hat = P('M-70 0 L-58 110 Q0 130 58 110 L70 0 Z', lin('#5a4f7a', '#2d2747', x2=1, y2=0), INK, 3.8) + P('M-68 16 Q0 40 68 16 L64 46 Q0 68 -64 46 Z', '#e0484f', INK, 3.2)
	brim = E(0, 0, 112, 25, '#3b3558', INK, 3.8) + E(0, 0, 74, 15, '#1b1530')
	t = [0, .2, .32, .4, .86, 1]
	hop = M('t', [120, 120, -44, -30, -30, 120], bunny, times=t)
	cards = ''.join(M('t', [(300 + 230 * math.cos(math.pi * (1 - k / 12)), 300 - 230 * math.sin(math.pi * (1 - k / 12))) for k in range(13)], spin(R(-24, -34, 48, 68, '#ffffff', INK, 3.4, r=6) + (heart(0, 0, .9, '#e0484f', 1) if i % 2 else P('M0 -20 L16 0 L0 20 L-16 0 Z', '#5b8fe0')), 0, 0, 1), ph=i / 6, ease=False) for i in range(6))
	who, arms = chara(300, 200, 1.08, hair='navy', bangs='side', back='pony', eye='violet', face='wink', mou='grin', brow='firm', top='suit', c='#6a2f7a', c3='#ffd34f', extra=tophat('#4a3a78'), split=True, right=A([(104, 70), (92, 128), (104, 70)], hold=G(wand(), 0, 0, 1, 34)), left=A((-106, 130), grip='open'))
	return stage('#4a1f5a', ((110, '#c98fff'), (490, '#ff9d6b')), 490) + cards + who + table(520, '#a83a58') + G(E(0, 0, 112, 25, '#3b3558', INK, 3.8), 300, 420) + clip(G(hop, 300, 420), 'M100 100 H500 V426 H100 Z') + G(hat, 300, 420) + G(P('M-112 0 A112 25 0 0 0 112 0 A74 15 0 0 1 -74 0 Z', '#4a4468', INK, 3.8), 300, 420) + arms + show(burst(300, 380, 90, '#fff3c9', '#ff9df0', cyc=10), (.22, .32)) + sparkles((190, 380, 1.4), (420, 360, 1.6), (120, 140, 1.1), (500, 130, 1.3), c='#ffe98a', cyc=3) + veil(o=.4)


@scene(3)
def processing():
	screen = R(-110, -84, 220, 150, '#1f2450', INK, 3.8, r=20)
	bar = R(-80, 26, 160, 22, '#3a4286', INK, 3, r=11) + M('s', [(.06, 1), (.3, 1), (.34, 1), (.7, 1), (.75, 1), (1, 1), (1, 1)], R(0, 30, 152, 14, '#8effb0', r=7), piv=None, times=[0, .2, .35, .55, .65, .85, 1]).join(('<g transform="translate(-76 0)">', '</g>'))
	eyes_ = show(L('M-50 -20 h28 M22 -20 h28', '#8ff0ff', 11), (0, .06), (.45, .51)) + show(R(-50, -40, 28, 38, '#8ff0ff', r=10) + R(22, -40, 28, 38, '#8ff0ff', r=10) + L('M-10 2 q10 8 20 0', '#8ff0ff', 5), (.06, .45), (.51, .85)) + show(L('M-54 -14 q18 -26 36 0 M18 -14 q18 -26 36 0 M-14 0 q14 14 28 0', '#8ff0ff', 9), (.85, 1))
	bot = L('M0 -130 V-160', INK, 11) + L('M0 -130 V-160', '#c9cde8', 5) + M('s', [.8, 1.25, .8], C(0, -170, 15, '#ff6f91', INK, 3.6), piv=(0, -170), cyc=4) + R(-140, -130, 280, 220, lin('#ffffff', '#b9c4ea'), INK, 3.8, r=44) + R(-166, -60, 30, 76, '#8fb3f0', INK, 3.8, r=10) + R(136, -60, 30, 76, '#8fb3f0', INK, 3.8, r=10) + screen + eyes_ + bar
	body = R(-110, 96, 220, 160, lin('#e3e9ff', '#a3b0e0'), INK, 3.8, r=26) + R(-76, 122, 152, 94, '#3a4286', INK, 3.6, r=12) + clip(gear(-30, 172, 40, '#ffb03f', 1) + gear(34, 160, 30, '#ff8fb0', -1, 7) + gear(56, 206, 22, '#8fe0c0', 1, 7), 'M-74 124 H74 V214 H-74 Z')
	hands_ = ''.join(G(M('t', [0, 14, 0], L(f'M0 0 C{s * 40} 20 {s * 50} 60 {s * 20} 96', INK, 28) + L(f'M0 0 C{s * 40} 20 {s * 50} 60 {s * 20} 96', '#8fb3f0', 20) + C(s * 16, 102, 21, '#ffffff', INK, 3.6), cyc=6, ph=p), s * 108, 124) for s, p in ((-1, 0), (1, .08)))
	flow = ''.join(fly(R(-15, -15, 30, 30, c, INK, 3, r=6) + L('M-6 0 h12', '#ffffff', 4), (x0, y0), (x1, y1), p, 2) for c, x0, y0, x1, y1, p in (('#ff8fb0', -40, 200, 130, 220, 0), ('#ffd34f', -40, 280, 130, 230, .33), ('#8fd0ff', -40, 360, 130, 240, .66), ('#8ee07a', 470, 220, 650, 180, .15), ('#8ee07a', 470, 230, 650, 270, .5), ('#8ee07a', 470, 240, 650, 350, .8)))
	grid = M('t', [(0, 0), (0, 40)], L(' '.join(f'M-10 {y} H610' for y in range(-40, 610, 40)) + ' '.join(f' M{x} -50 V610' for x in range(0, 610, 40)), '#8f9be8', 2, .28), ease=False)
	return R(0, 0, 600, 600, lin('#2a2f7a', '#7a4fb0')) + grid + glow(300, 280, 290, '#8fb3ff', .55, .08, 3) + flow + G(M('t', [0, 7, 0], body + hands_ + bot, cyc=2), 300, 262, 1.1) + table(540, '#5a4f94') + R(180, 536, 240, 26, '#d9dcf5', INK, 3.6, r=6) + L('M196 549 H404', '#8a8fc0', 7).replace('/>', ' stroke-dasharray="10 12"/>') + show(sparkles((120, 120, 1.5), (490, 110, 1.6), cyc=6), (.85, 1)) + veil(o=.35)


@scene(4)
def proofing():
	page = P('M110 380 H490 L530 610 H70 Z', '#fffdf6', INK, 3.8) + L(' '.join(f'M{150 - i * 5} {418 + i * 36} H{(450, 420, 456, 400, 460)[i] + i * 5}' for i in range(5)), '#b3adc8', 9)
	red = '#e0303f'
	marks = [L('M210 418 m-30 0 a34 15 0 1 0 68 0 a34 15 0 1 0 -68 0', red, 5), L('M300 446 q10 14 20 0 t20 0 t20 0 t20 0', red, 5), L('M170 494 l26 -16 M170 478 l26 16', red, 6), L('M380 508 l10 -20 l10 20', red, 6), L('M210 562 l12 14 l26 -34', '#2fae6a', 8)]
	pts = [(-58, 184), (-58, 184), (-20, 178), (50, 200), (-60, 230), (66, 236), (-40, 262), (-58, 184)]
	pen = G(R(-6, -70, 12, 74, red, INK, 3) + P('M-6 4 H6 L0 22 Z', '#fff1dc', INK, 3), -6, 8, 1, 28)
	who, arms = chara(300, 180, 1.1, hair='black', bangs='blunt', back='bun', eye='teal', face='half', mou='pout', brow='firm', top='shirt', c='#b8c9f0', c2='#ffffff', extra=glasses('#e0484f'), split=True, right=A([(x * .5 + 62, y - 26) for x, y in pts], hold=pen, times=[0, .06, .2, .36, .52, .68, .84, 1]), left=A((-104, 176), grip='flat'))
	return room('#f0e3d6', '#a8744f', 430, (420, 40, 140, 160)) + who + table(400, '#b9764c') + page + ''.join(show(m, (.1 + i * .16, .97)) for i, m in enumerate(marks)) + arms + cup(560, 470, .8, '#58b58c') + ''.join(G(R(-50, -10, 100, 11, '#ffffff', INK, 3), 60, 470 - i * 10, 1, (i * 5) % 7 - 3) for i in range(7)) + glow(300, 450, 220, '#fff6c9', .3) + veil(o=.25)


@scene(4)
def propagating():
	jar = lambda x, y, s, c, a, ph: G(P('M-34 -84 V-14 Q-34 0 -20 0 H20 Q34 0 34 -14 V-84 Z', '#eafaff', None, 0, .6) + P('M-33 -52 V-14 Q-33 0 -20 0 H20 Q33 0 33 -14 V-52 Q0 -44 -33 -52 Z', '#8fd8f5', o=.75) + M('s', [.1, .1, 1, 1, .1], L('M0 -40 C-8 -24 -14 -20 -16 -8 M0 -40 V-6 M0 -40 C8 -24 12 -18 16 -10', '#ffffff', 4), piv=(0, -40), times=[0, a, min(a + .3, .9), .95, 1]) + G(M('s', [.55, .55, 1.1, 1, 1, .55], sprout(0, 0, .85, c, 5, ph), times=[0, a, a + .18, a + .24, .95, 1]), 0, -44) + P('M-34 -84 V-14 Q-34 0 -20 0 H20 Q34 0 34 -14 V-84 Z', None, INK, 3.6) + R(-38, -92, 76, 12, '#ffffff', INK, 3.2, r=5, o=.8) + L('M-22 -66 V-20', '#ffffff', 6, .8), x, y, s)
	shelf = lambda y: R(20, y, 560, 16, '#c98455', INK, 3.6, r=4)
	who = chara(300, 300, 1.05, hair='green', bangs='side', back='bob', eye='green', face='star', mou='smile', top='overalls', c='#a8744f', c2='#fff1dc', extra=headband('#ffd34f'), left=A((-70, 150), hold=jar(0, 26, .8, '#6cd06a', 0, 0), grip='fist'), right=A([(102, 80), (96, 60), (102, 80)], grip='open'))
	jars = ''.join(jar(x, y, .95, c, .05 + i * .07, i * .13) for i, (x, y, c) in enumerate(((80, 200, '#6cc46c'), (190, 200, '#8fd97a'), (410, 200, '#58b86e'), (520, 200, '#a8e07a'), (76, 390, '#58b86e'), (526, 390, '#6cc46c'))))
	return room('#e3f5e0', '#b98a62', 500, (230, 30, 140, 150)) + shelf(200) + R(20, 390, 120, 16, '#c98455', INK, 3.6, r=4) + R(460, 390, 120, 16, '#c98455', INK, 3.6, r=4) + jars + who + table(540, '#c98455') + ''.join(jar(x, 580, 1, c, .5 + i * .08, i * .2) for i, (x, c) in enumerate(((90, '#8fd97a'), (190, '#6cc46c'), (420, '#a8e07a'), (520, '#58b86e')))) + sparkles((130, 100, 1), (470, 90, 1.1), (300, 470, .8), cyc=2) + veil(o=.15)


@scene(3)
def puttering():
	duster = L('M0 20 V-40', INK, 12) + L('M0 20 V-40', '#c98a52', 6) + P('M0 -30 C-34 -36 -34 -70 -20 -84 C-26 -110 24 -112 20 -84 C34 -70 34 -36 0 -30 Z', lin('#ffc2d6', '#ff8fb0'), INK, 3.4) + L('M-10 -44 V-90 M0 -40 V-98 M10 -44 V-90', '#d9507a', 3)
	shelf = lambda x, y, w: R(x, y, w, 14, '#c98455', INK, 3.4, r=3)
	pot_ = lambda x, y, c, k, ph: G(sprout(0, -40, .7, k, 5, ph) + P('M-26 -42 H26 L20 0 H-20 Z', c, INK, 3.4), x, y)
	who = chara(270, 200, .92, hair='silver', bangs='blunt', back='bun', eye='brown', face='closed', mou='o', top='apron', c='#8f6bd1', c2='#ffe98a', extra=glasses('#e0605a', shine=False), look=.7, legs=run('x', '#ff8fb0', 30, 14, 2, 414, bare=True), low=M('r', [-3, 3, -3], skirt('#8f6bd1', 0, 34) + P('M-36 196 H36 C52 206 60 240 64 292 Q0 312 -64 292 C-60 240 -52 206 -36 196 Z', '#ffe98a', INK, 4) + P('M-24 226 H24 V252 Q0 264 -24 252 Z', dk('#ffe98a', .08), INK, 2.6), piv=(0, 196)), right=A([(104, 40), (122, 20), (96, 10), (104, 40)], hold=duster, cyc=3), left=A((-100, 150), hold=G(cup(0, 26, .8, '#58b58c', '#c98a5c', -1)), cyc=2), bobs=4, bob=5)
	return room('#fff0cf', '#b9764c', 480, (40, 60, 170, 170)) + shelf(400, 170, 190) + pot_(430, 170, '#ff9d7a', '#6cc46c', 0) + G(book(0, 0, .01, flap=False), 0, 0) + ''.join(R(480 + i * 18, 170 - h, 16, h, c, INK, 2.8, r=2) for i, (h, c) in enumerate(((60, '#e0605a'), (72, '#5b8fe0'), (54, '#ffd34f'), (66, '#58b58c')))) + shelf(400, 310, 190) + G(R(-26, -54, 52, 54, '#7fb3f0', INK, 3.4, r=6) + C(0, -28, 14, '#fffaf0', INK, 3) + L('M0 -28 V-37 M0 -28 L6 -24', INK, 2.6), 440, 310) + pot_(530, 310, '#8fd6b0', '#8fd97a', .4) + E(270, 566, 170, 26, '#ff9d8a', INK, 3.4) + M('t', [(-26, 0), (26, 0), (-26, 0)], who) + G(cat(0, 0, .85, '#5a4f7a', kind='closed'), 520, 560) + ''.join(M('s', [0, 1, 0], C(x, y, 8, '#ffffff', None, 0, .8), piv=(x, y), cyc=3, ph=p) for x, y, p in ((400, 120, 0), (380, 160, .1), (420, 90, .2))) + note(200, 90, 1.2, '#ff8fb0') + note(110, 300, 1, '#5b8fe0', True, .4) + veil(o=.18)


@scene(3)
def puzzling():
	cols = ('#e0484f', '#ffd34f', '#58b86e', '#5b8fe0', '#ff9d4f', '#ffffff')
	def cube(k, off=0):
		out = ''
		for i in range(3):
			for j in range(3):
				u = lambda a, b, dx=0: (f'M{n(-70 + 23.3 * a + dx)} {n(-10 + 23.3 * b + 11.7 * a)} l23.3 11.7 v23.3 l-23.3 -11.7 Z')
				o = off if j == 0 else 0
				out += P(u(i, j, o * .4), cols[(i * 5 + j * 3 + k) % 6], INK, 3)
				out += P(f'M{n(0 + 23.3 * i - o * .4)} {n(25 + 23.3 * j - 11.7 * i)} l23.3 -11.7 v23.3 l-23.3 11.7 Z', dk(cols[(i * 2 + j * 5 + k + 2) % 6], .12), INK, 3)
				out += P(f'M{n(0 + 23.3 * (i - j))} {n(-45 + 11.7 * (i + j))} l23.3 11.7 l-23.3 11.7 l-23.3 -11.7 Z', lt(cols[(i * 3 + j * 4 + k + 4) % 6], .15), INK, 3)
		return out
	who, arms = chara(300, 220, 1.2, hair='blue', bangs='boy', back='bob', eye='amber', face='half', mou='wavy', brow='doubt', top='hoodie', c='#ff9d4f', split=True, tilt=7, nod=4, left=A([(-84, 156), (-72, 164), (-84, 156)], grip='flat', cyc=3), right=A([(84, 150), (72, 144), (84, 150)], grip='flat', cyc=3), over=sweat(100, -50, 1.1, 2))
	return pastel('#d3c4ff', '#ffe0ef', c='#ffffff', o=.5) + ''.join(M('r', [-12, 12, -12], pop(glyph('?', x, y, s, c), x, y, 2, i * .2), piv=(x, y), ph=i * .2) for i, (x, y, s, c) in enumerate(((90, 130, 1.7, '#8f6bd1'), (510, 110, 1.9, '#ff6f91'), (80, 330, 1.1, '#5b8fe0'), (530, 320, 1.2, '#ffb03f')))) + who + table(560, '#c9a0d8') + G(M('r', [-5, 5, -5], flip(*[cube(k, o) for k, o in ((0, 0), (0, 18), (1, 0), (1, -18), (3, 0), (3, 18))]), cyc=2), 300, 446, 1.15) + arms + L('M420 420 q22 12 20 38 M180 420 q-22 12 -20 38', '#ffffff', 7) + veil(o=.12)

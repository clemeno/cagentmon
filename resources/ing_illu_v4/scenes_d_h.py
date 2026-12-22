"""The scenes of the verbs from Deciphering to Hyperspacing."""
from kit import *


@scene(4)
def deciphering():
	runes = ['M-10 -16 V16 M-10 -16 L12 0 L-10 4', 'M0 -16 V16 M-12 -8 L0 -16 L12 -8', 'M-12 -14 H12 L0 4 Z M0 4 V16', 'M-12 0 A12 12 0 1 1 12 0 M-12 0 H12 M0 0 V16', 'M-12 -14 L12 14 M12 -14 L-12 14 M0 -16 V16', 'M-12 14 V-14 L12 14 V-14']
	page = P('M120 400 H480 L500 560 H100 Z', lin('#f7e3b4', '#e0bd80'), INK, 3.8) + R(104, 384, 392, 26, '#d9a866', INK, 3.8, r=13) + R(84, 548, 432, 26, '#d9a866', INK, 3.8, r=13)
	for i, d in enumerate(runes):
		x, a = 160 + i * 56, .1 + i * .12
		page += G(show(L(d, '#8a5a3a', 5), (0, a)) + show(L(d, '#ff8f3f', 13, .5) + L(d, '#fff6c9', 5), (a, 1)), x, 450, 1.1) + G(L(runes[(i * 2 + 1) % 6], '#a87a50', 4), x, 512, .9)
	glass = L('M0 0 L34 44', INK, 17) + L('M0 0 L34 44', '#8a5540', 9) + C(-26, -34, 42, '#dff3ff', None, 0, .35) + C(-26, -34, 42, None, INK, 14) + C(-26, -34, 42, None, '#f2b134', 7) + L('M-50 -44 Q-44 -60 -28 -62', '#ffffff', 5, .9)
	who, arms = chara(300, 200, 1.12, hair='brown', bangs='side', back='bob', eye='amber', face='star', mou='o', brow='up', top='suit', c='#a8743f', c3='#e0484f', extra=G(P('M-86 -40 C-86 -124 86 -124 86 -40 Q0 -66 -86 -40 Z', '#c9925a', INK, 3.8) + P('M-88 -42 Q0 -70 88 -42 Q100 -20 60 -28 Q0 -44 -60 -28 Q-100 -20 -88 -42 Z', '#a8743f', INK, 3.8) + L('M-40 -100 V-58 M0 -106 V-62 M40 -100 V-58 M-74 -76 Q0 -100 74 -76', '#a8743f', 3)), split=True,
		right=A([(-60, 172), (110, 172), (110, 172), (-60, 172)], hold=glass, times=[0, .75, .85, 1], ease=False), left=A((-116, 120), grip='open'))
	return library() + who + table(400, '#8a5540') + page + arms + show(sparkles((160, 400, 1), (300, 390, 1.3), (440, 400, 1), c='#fff3b0', cyc=4), (.7, 1)) + veil(o=.35)


@scene(4)
def deliberating():
	pan = lambda body: L('M0 0 L-44 74 M0 0 L44 74', INK, 3) + body + P('M-56 74 H56 Q46 104 0 104 Q-46 104 -56 74 Z', '#f2b134', INK, 3.6)
	beam = [-11, 11, -11]
	hang = lambda x, body: G(M('r', [11, -11, 11], pan(body)), x, 0)
	scale_ = R(-9, 0, 18, 300, lin('#ffd76e', '#c98a2f', x2=1, y2=0), INK, 3.8) + P('M-70 330 Q-60 296 0 292 Q60 296 70 330 Z', '#e0a02f', INK, 3.8) + M('r', beam, R(-150, -8, 300, 16, '#ffd76e', INK, 3.8, r=8) + hang(-140, heart(0, 48, 1.5)) + hang(140, G(star(0, 44, 32, '#7fd0ff'), 0, 0))) + C(0, 0, 16, '#fff3b0', INK, 3.6)
	who = chara(150, 290, 1.12, hair='black', bangs='part', back='bob', eye='violet', face='half', mou='pout', brow='doubt', top='robe', c='#3b3350', c2='#ffffff', c3='#ffd34f', look=.8, tilt=4, right=A((40, 88), grip='point'), left=A((-20, 190)))
	return library('#7a4a5a', None) + who + G(scale_, 410, 220) + flip(*[''.join(C(236 + i * 26, 110, 8, '#ffffff', INK, 3) for i in range(j)) for j in (1, 2, 3)], cyc=2) + veil(o=.35)


@scene(2)
def determining():
	fire = ''.join(flame(x, 640, s, 4) for x, s in ((40, 3.3), (560, 3.3), (150, 2.6), (450, 2.6), (300, 3.6)))
	who = chara(300, 270, 1.5, hair='black', bangs='boy', back='boy', spiky=True, eye='red', face='fierce', brow='angry', mou='teeth', top='kimono', c='#ffffff', c2='#e8ecf8', c3='#3b3350', extra=headband(), right=A([(74, 110), (70, 102), (74, 110)], cyc=4), left=A([(-74, 110), (-70, 102), (-74, 110)], cyc=4), nod=1, blink=False)
	return R(0, 0, 600, 600, lin('#5a1f3a', '#ff6f3f')) + focus('#ffd98a', r=250) + fire + glow(300, 300, 300, '#ffb347', .6, .15, 4) + cam(shake(who, 3, 6), [1, 1.09, 1.09, 1], [0, .15, .9, 1]) + ''.join(fly(C(0, 0, 5, '#fff3b0'), (x, 620), (x + 30, 60), p, 1) for x, p in ((60, 0), (180, .5), (420, .2), (520, .7), (90, .8), (490, .4))) + veil('#3a0f20', .4)


@scene(4)
def dilly_dallying():
	clock = C(0, 0, 66, '#fffaf0', INK, 4) + ''.join(G(L('M0 -56 V-48', INK, 4), r=i * 30) for i in range(12)) + spin(L('M0 0 V-46', INK, 5), 0, 0, 3) + spin(L('M0 0 V-30', '#e0484f', 7), 0, 0, 1) + C(0, 0, 6, INK) + L('M-46 -62 L-58 -76 M46 -62 L58 -76', INK, 9)
	puff = C(0, 0, 3, '#ffffff') + L('M0 0 L10 -12 M0 0 L16 -4 M0 0 L2 -16', '#ffffff', 2)
	dandy = L('M0 0 Q6 40 0 70', '#4a9a4f', 5) + C(0, -10, 20, '#ffffff', '#d9e6f5', 3, .9)
	who = chara(250, 250, 1, hair='orange', bangs='swept', back='twin', eye='green', face='closed', mou='o', top='sailor', c='#ffffff', c2='#5b8fe0', look=.7, tilt=8, legs=leg(-1, (-86, 300), 'x', bare=True, sock='#ffffff', bend=1) + leg(1, (90, 300), 'x', bare=True, sock='#ffffff', bend=-1), low=skirt('#5b8fe0', 0, -16), right=A((96, 74), hold=G(dandy, 0, -30)), left=A((-60, 226), grip='flat'))
	bag = R(-44, -60, 88, 60, '#a8643f', INK, 3.8, r=10) + P('M-44 -40 H44 V-20 Q0 -4 -44 -20 Z', '#8a4a30', INK, 3.2) + C(0, -18, 6, '#ffd34f', INK, 2.4)
	return field(y=420, sun=None, clouds=((150, 110, 1),)) + G(M('r', [-3, 3, -3], clock, cyc=2), 480, 110) + shade(260, 566, 150) + who + G(bag, 110, 560, 1, -8) + ''.join(fly(puff, (372, 316), (x, y), p) for x, y, p in ((640, 200, 0), (640, 260, .25), (620, 140, .5), (640, 320, .75))) + butterfly(480, 400, .9, '#ff8fb0', 4) + tufts(540, '#4fa85a', 7, 2) + ''.join(flower(x, y, .5, c, stem=50, ph=x % 7 / 7) for x, y, c in ((40, 500, '#ffffff'), (430, 560, '#ffd34f'), (550, 510, '#ff8fb0')))


@scene(3)
def discombobulating():
	spring = lambda k: L('M0 0 ' + ' '.join(f'Q{26 if i % 2 else -26} {-(i + .5) * k:g} 0 {-(i + 1) * k:g}' for i in range(6)), INK, 13) + L('M0 0 ' + ' '.join(f'Q{26 if i % 2 else -26} {-(i + .5) * k:g} 0 {-(i + 1) * k:g}' for i in range(6)), '#c9cbe0', 7)
	loose = lambda side, hx, hy, ph: M('t', [(0, 0), (side * 14, -20), (side * 4, 14), (0, 0)], arm(side, (hx, hy), '#58b58c', grip='open'), ph=ph)
	body = G(torso('hoodie', '#58b58c') + loose(-1, -130, 60, 0) + loose(1, 130, 170, .4), 300, 330, 1.15)
	hd = head(hair='purple', bangs='boy', spiky=True, face='spiral', mou='wavy', brow='sad', nod=0)
	jolt = [(0, 0), (30, -46), (-30, -8), (22, -34), (0, 0)]
	whole = body + flip(*[G(spring(k), 300 + d, 446) for k, d in ((16, 0), (24, 6), (18, -6), (22, 4))], cyc=2) + M('t', jolt, M('r', [0, 16, -18, 10, 0], G(hair_back('boy', HAIR['purple']) + hd, 300, 230, 1.15), piv=(300, 330)), cyc=1)
	stars = ''.join(M('t', [(170 * math.cos(2 * math.pi * (k / 16 + i / 4)), 40 * math.sin(2 * math.pi * (k / 16 + i / 4))) for k in range(17)], star(300, 100, 20, c), ease=False, cyc=1) for i, c in enumerate(('#ffd34f', '#ff8fc4', '#8ff0ff', '#b0ff9a')))
	return rays('#9f8ff0', '#8a78e0', turn=2) + whole + stars + ''.join(fall(R(-16, -20, 32, 40, '#ffffff', INK, 3) + L('M-9 -8 H9 M-9 2 H9 M-9 11 H4', '#b9bfd6', 3), 3, 1, seed=q, drift=120) for q in (1, 5)) + veil(o=.25)


@scene(2)
def doing():
	ham = G(L('M0 40 L0 -62', INK, 15) + L('M0 40 L0 -62', '#c98a52', 8) + P('M-34 -84 H22 L36 -72 L22 -58 H-34 Z', lin('#d9dcf0', '#8a86a8'), INK, 3.6), 0, 0, 1)
	strike = [(112, 22), (112, 22), (104, 128), (106, 110), (112, 22)]
	t = [0, .2, .34, .5, 1]
	who, arms = chara(210, 230, 1.18, hair='red', bangs='boy', back='boy', spiky=True, eye='green', face='fierce', brow='firm', mou='grin', top='apron', c='#fff1dc', c2='#5b8fe0', look=.8, split=True, right=A(strike, times=t, cyc=2, hold=M('r', [-26, -26, 66, 50, -26], ham, times=t, cyc=2), ease=False), left=A((40, 178), grip='flat'))
	house = R(-70, -120, 140, 120, '#ffd98a', INK, 3.8) + P('M-92 -112 L0 -196 L92 -112 Z', '#e0605a', INK, 3.8) + C(0, -70, 24, '#5a3a4a', INK, 3.4) + R(-6, -36, 12, 22, '#c98a52', INK, 2.6) + L('M-70 -90 H-30 M34 -40 H70 M-70 -20 H-40', '#d9a85a', 3)
	return room('#ffe3c9', '#a8683c', 430, (40, 50, 150, 150)) + G(L('M0 0 V60', '#8a86a8', 7) + R(-24, 50, 48, 18, '#e0484f', INK, 3, r=5), 330, 90) + G(L('M-20 0 L20 60 M20 0 L-20 60', '#8a86a8', 8), 430, 90) + R(300, 82, 260, 10, '#a8683c', INK, 3) + who + table(500) + G(house, 440, 500, 1.1) + arms + show(burst(364, 420, 48, cyc=8), (.16, .23), (.66, .73)) + show(L('M330 380 L300 350 M400 372 L420 340 M340 450 L300 460', '#ffffff', 7), (.17, .25), (.67, .75)) + R(60, 520, 130, 18, '#e0b070', INK, 3.4, r=3) + veil(o=.25)


@scene(4)
def doodling():
	page = P('M80 400 H520 L560 610 H40 Z', '#fffdf6', INK, 3.8) + ''.join(C(110 + i * 54, 408, 7, '#d9d3ea', INK, 2.6) for i in range(8))
	ink = '#5a4bb0'
	bits = [G(L('M-24 10 C-30 -14 -20 -20 -16 -30 L-4 -20 H8 L20 -30 C24 -18 32 -12 26 10 C18 26 -16 26 -24 10 M-10 -4 V0 M12 -4 V0 M-4 8 Q1 14 6 8', ink, 5), 130, 480), L('M250 510 C210 480 224 450 250 466 C276 450 290 480 250 510 Z', '#ff6f91', 6), G(L(starpath(0, 0, 32), '#ffb03f', 6), 380, 470), G(L('M0 0 V44 M0 0 C-24 -4 -24 -30 0 -22 C24 -30 24 -4 0 0 M0 30 Q18 14 24 26', '#58b58c', 5), 470, 500), L('M160 560 q14 -24 28 0 t28 0 t28 0 t28 0', '#5fb8f0', 6)]
	drawn = ''.join(show(b, (.06 + i * .17, .97)) for i, b in enumerate(bits))
	pen = G(R(-7, -60, 14, 66, '#ffd34f', INK, 3.2) + P('M-7 6 H7 L0 24 Z', '#fff1dc', INK, 3) + R(-7, -72, 14, 14, '#ff8fb0', INK, 3, r=3), -8, 8, 1, 30)
	spots = [(-122, 150), (-122, 150), (-40, 160), (60, 150), (128, 160), (-90, 196), (-122, 150)]
	who, arms = chara(300, 190, 1.12, hair='pink', bangs='swept', back='pony', eye='violet', face='calm', mou='cat', top='sweater', c='#7fc4a8', tilt=-5, split=True, right=A([(x * .6 + 60, y - 6) for x, y in spots], hold=pen, times=[0, .1, .28, .46, .62, .82, 1]), left=A((-90, 158), grip='flat'))
	return room('#d9e8ff', '#c98a5c', 430, (40, 40, 170, 170)) + who + table(380) + page + drawn + arms + heart(500, 130, 1.2) + twinkle(90, 300, 1) + veil(o=.18)


@scene(3)
def drizzling():
	stack = plate(300, 560, 190) + ''.join(P(f'M{300 - w} {y} C{300 - w - 20} {y - 34} {300 + w + 20} {y - 34} {300 + w} {y} C{300 + w + 16} {y + 28} {300 - w - 16} {y + 28} {300 - w} {y} Z', lin('#ffd98a', '#d9924a'), INK, 3.8) for w, y in ((136, 536), (130, 508), (126, 480)))
	syrup = P('M188 470 C200 440 400 440 412 470 C418 496 396 488 392 512 C388 530 372 524 370 500 C364 486 340 490 336 516 C334 546 312 546 308 516 C304 492 280 488 272 504 C268 522 250 520 250 500 C240 484 184 498 188 470 Z', lin('#ffc23f', '#e08a1f'), INK, 3.4) + L('M220 464 Q260 450 300 452', '#fff3b0', 7) + R(280, 432, 44, 30, '#fff6c9', INK, 3.4, r=5)
	string = lambda k: L(f'M398 330 C{398 + k} 360 {398 - k} 400 {380 + k} 452', INK, 13) + L(f'M398 330 C{398 + k} 360 {398 - k} 400 {380 + k} 452', '#ffc23f', 7)
	dip = G(R(-5, -80, 10, 84, '#c98a52', INK, 3.4, r=4) + P('M-16 0 H16 Q24 20 0 34 Q-24 20 -16 0 Z', '#ffc23f', INK, 3.4) + L('M-17 8 H17 M-18 17 H18', '#b97a2f', 3.4), 0, 0)
	who, arms = chara(300, 170, 1.08, hair='blond', bangs='blunt', back='long', eye='amber', face='star', mou='open', top='dress', c='#ff9dbd', split=True, right=A([(90, 104), (80, 100), (96, 108), (90, 104)], hold=dip), left=A((-100, 150), grip='open'))
	return kitchen(window=(400, 50, 150, 150)) + who + table(500, '#e0a878') + stack + syrup + flip(*map(string, (4, 12, -4, -12)), cyc=3) + arms + sparkles((170, 440, 1), (440, 450, 1.2), (400, 390, .8), c='#fff6c9', cyc=2) + veil(o=.2)


@scene(4)
def ebbing():
	wave = lambda c, y, k: P(f'M-40 {y} C60 {y - k} 120 {y + k} 220 {y} S400 {y - k} 500 {y} S640 {y + k} 700 {y} V-40 H-40 Z', c)
	sea = R(0, 250, 600, 120, lin('#ff9d8a', '#7a6fd0')) + ''.join(M('t', [(-10, 0), (10, 0), (-10, 0)], L(f'M{x} {y} h{w}', '#ffe9b8', 5, .8), ph=x % 5 / 5) for x, y, w in ((240, 270, 120), (200, 292, 190), (270, 314, 90), (90, 330, 70), (430, 340, 90)))
	ebb = M('t', [(0, 60), (0, -46), (0, 60)], wave('#c98a6a', 412, 16) + wave('#ffffff', 398, 16) + wave('#8f9be8', 382, 16) + L('M60 340 q40 -14 80 0 M330 352 q40 -14 80 0', '#ffffff', 5, .6))
	who = chara(420, 210, .86, hair='navy', bangs='side', back='long', eye='teal', face='calm', mou='smile', top='tee', c='#ffffff', c2='#7fd0ff', short=True, look=-.8, legs=stand('x', bare=True), low=skirt('#7fd0ff', 5, 20), left=A((-60, 226)), right=A((96, 26), grip='open'))
	shells = star(120, 540, 26, '#ff8f6b') + P('M250 560 C230 540 240 520 262 520 C286 520 294 542 274 560 Z', '#fff1dc', INK, 3.2) + L('M262 524 V556 M250 530 L256 554 M276 530 L268 554', '#e8b89a', 2.6) + ''.join(E(x, y, 9, 5, '#c98a6a', o=.6) for x, y in ((330, 520), (300, 548), (350, 566)))
	return sky('sunset', (300, 240, 54), [(110, 120, .9), (480, 100, .8)]) + sea + R(0, 360, 600, 260, lin('#f5c99a', '#e0a070')) + clip(ebb, 'M0 330 H600 V600 H0 Z') + shells + shade(420, 566, 80) + who + veil(o=.3)


@scene(4)
def effecting():
	press = [(-6, 110), (-6, 110), (-6, 158), (-6, 150), (-6, 110), (-6, 110)]
	t = [0, .22, .3, .5, .6, 1]
	who, arms = chara(200, 200, 1.12, hair='teal', bangs='boy', back='bob', eye='amber', face='star', mou='grin', brow='firm', top='lab', c='#ffffff', c2='#8f6bd1', look=.7, split=True, right=A(press, times=t, grip='flat'), left=A((-62, 200)))
	btn = R(130, 490, 150, 50, '#5a5478', INK, 3.8, r=10) + M('t', [0, 0, 18, 18, 0, 0], P('M150 490 V470 C150 440 260 440 260 470 V490 Z', lin('#ff7a7a', '#d9303f'), INK, 3.8) + E(188, 462, 18, 7, '#ffffff', o=.7), times=t)
	wire = 'M280 516 C360 516 340 380 420 380 H480 V352'
	spark = show(M('t', [(280, 516), (340, 490), (370, 410), (420, 380), (460, 360)], burst(0, 0, 24, cyc=8), times=[0, .3, .4, .47, 1], ease=False), (.3, .48))
	lamp = lambda on: G(bulb(0, 0, 1.6, on), 480, 300)
	on = glow(480, 250, 240, '#fff3a6', .95, .1, 6) + lamp(True) + ''.join(L(f'M{n(480 + 104 * math.cos(a))} {n(244 + 104 * math.sin(a))} L{n(480 + 136 * math.cos(a))} {n(244 + 136 * math.sin(a))}', '#fff3a6', 9) for a in (k * math.pi / 5 + .3 for k in range(-6, 2)))
	return lab('#3a3f7a') + show(R(0, 0, 600, 600, '#141030', o=.35), (0, .48)) + who + table(530, '#6a6488') + L(wire, INK, 11) + L(wire, '#e0484f', 5) + btn + show(lamp(False), (0, .48)) + show(on + confetti(12, 2), (.48, 1)) + arms + spark + show(burst(206, 440, 60, cyc=8), (.29, .33)) + veil(o=.3)


@scene(4)
def elucidating():
	board = R(230, 50, 340, 270, '#8a5a3a', INK, 3.8, r=8) + R(246, 66, 308, 238, lin('#2f6e58', '#235244'))
	w = '#f4fff4'
	steps = [G(C(0, 0, 26, None, w, 5) + L('M0 -12 V12 M-12 0 H12', w, 5), 310, 120), L('M350 120 H410 M396 106 L412 120 L396 134', w, 5), R(430, 94, 54, 52, None, w, 5), L('M456 160 V204 M442 190 L456 206 L470 190', w, 5), G(L(starpath(0, 0, 34), '#ffe98a', 6), 456, 250), L('M284 236 L310 262 L356 206', '#ffb0c4', 7)]
	stick = L('M0 10 L0 -110', INK, 11) + L('M0 10 L0 -110', '#e0b070', 6)
	who = chara(150, 280, 1.2, hair='brown', bangs='part', back='bun', eye='green', face='happy', top='blazer', c='#a8506a', c3='#ffd34f', extra=glasses('#5a4a6a'), look=.6, talk=(('open', 'smile', 'o', 'open', 'smile'), 2), right=A([(100, 60), (112, 30), (96, 50), (110, 74), (100, 60)], hold=G(stick, 0, 0, .8, 38)), left=A((-60, 196)))
	kids = ''.join(G(C(0, 0, 46, c, dk(c, .6), 3.6) + P('M-60 90 C-60 40 60 40 60 90 Z', k, INK, 3.6) + L('M-20 -30 Q0 -40 20 -28', lt(c, .5), 5, .7), x, 560) for x, c, k in ((300, '#3b3350', '#5b8fe0'), (420, '#d9553f', '#ffd34f'), (540, '#8a5540', '#8fd6b0')))
	return room('#ffe9c9', '#c98a5c', 470) + board + ''.join(show(s, (.05 + i * .13, .97)) for i, s in enumerate(steps)) + who + G(M('t', [0, -4, 0], kids, cyc=2)) + show(G(bulb(0, 0, .7), 420, 480) + glow(420, 460, 60), (.72, .97)) + veil(o=.2)


@scene(3)
def embellishing():
	gems = [(-72, -62, '#ff6f91'), (0, -78, '#5fc4ff'), (72, -62, '#8ee07a'), (-46, -14, '#c98fff'), (0, -10, '#ff9d4f'), (46, -14, '#ff6f91')]
	crown = P('M-110 10 L-124 -78 L-66 -40 L0 -112 L66 -40 L124 -78 L110 10 Q0 34 -110 10 Z', lin('#ffe98a', '#f2a52f'), INK, 3.8) + P('M-110 10 L-113 -16 Q0 8 113 -16 L110 10 Q0 34 -110 10 Z', '#ffd34f', INK, 3.4) + ''.join(C(x, y, 9, '#ffffff', INK, 3) for x, y in ((-124, -80), (0, -116), (124, -80)))
	for i, (x, y, c) in enumerate(gems):
		a = .04 + i * .13
		crown += show(P(f'M{x} {y - 13} L{x + 12} {y} L{x} {y + 13} L{x - 12} {y} Z', lin(lt(c, .7), c), INK, 3) , (a, 1)) + show(twinkle(x, y, 1.5, cyc=6), (a, a + .16))
	who, arms = chara(300, 190, 1.12, hair='silver', bangs='swept', back='twin', eye='pink', face='star', mou='smile', top='dress', c='#8f6bd1', split=True, right=A([(20, 150), (70, 140), (30, 160), (76, 156), (20, 150)], grip='point'), left=A((-112, 130), grip='open'))
	return pastel('#ffe3f1', '#e4dcff', 'stars', c='#ffffff', o=.7) + who + table(470, '#c98ac0') + P('M160 560 C160 500 440 500 440 560 C450 590 150 590 160 560 Z', '#d9434f', INK, 3.8) + L('M180 552 Q300 520 420 552', '#ff8f8f', 6, .7) + G(crown, 300, 516, 1.15) + arms + sparkles((130, 440, 1.2), (480, 430, 1.4), (90, 180, 1), (520, 160, 1.1)) + ''.join(G(P('M0 -12 L11 0 L0 12 L-11 0 Z', c, INK, 2.8), x, y) for x, y, c in ((60, 540, '#5fc4ff'), (96, 556, '#ff6f91'), (520, 550, '#8ee07a'))) + veil(o=.15)


@scene(4)
def enchanting():
	ring = C(0, 0, 150, None, '#ffd9ff', 5) + C(0, 0, 124, None, '#ffd9ff', 3) + L(' '.join(starpath(0, 0, 124).split(' ')[:0]) + 'M0 -124 L107 62 L-107 62 Z M0 124 L107 -62 L-107 -62 Z', '#ffd9ff', 4) + ''.join(G(L('M-6 -8 H6 L0 6 Z M0 6 V10', '#fff6c9', 3), 137 * math.cos(i * math.pi / 4), 137 * math.sin(i * math.pi / 4), 1, i * 45) for i in range(8))
	who = chara(300, 250, 1.2, hair='blond', bangs='swept', back='long', eye='violet', face='star', mou='open', top='robe', c='#b04a8a', c2='#ffe9ff', c3='#ffd34f', extra=witchhat('#8a2f6f', '#ffd34f'), right=A([(110, 30), (100, 0), (122, 40), (110, 30)], hold=G(wand(), 0, 0, 1.1, 24)), left=A((-108, 90), grip='open'))
	trail = ''.join(M('t', [(438, 226), (426, 190), (452, 238), (438, 226)], star(0, 0, 13 - i * 2, c, None), ph=.05 + i * .04) for i, c in enumerate(('#fff3a6', '#ffd1f0', '#c9f5ff', '#fff3a6')))
	return R(0, 0, 600, 600, rad('#8a4fc0', '#24104a', r=.75)) + glow(300, 300, 290, '#ff9df0', .6, .12, 2) + G(spin(ring, 0, 0, 1), 300, 300, 1.75) + G(spin(ring, 0, 0, -1), 300, 300, .95) + who + trail + sparkles((80, 120, 1.6), (520, 110, 1.4), (70, 420, 1.2), (540, 430, 1.7), (160, 540, 1), (440, 540, 1.2), c='#fff3c9', cyc=2) + rise(star(0, 0, 11, '#ffd1f0', None), 140, 560, -420, 3) + rise(star(0, 0, 11, '#c9f5ff', None), 460, 560, -420, 3) + veil(o=.4)


@scene(4)
def envisioning():
	castle = R(-70, -60, 140, 70, '#ffd9e8', INK, 3.4) + ''.join(R(x - 16, -110, 32, 120, '#ffc2dc', INK, 3.4) + P(f'M{x - 24} -108 L{x} -160 L{x + 24} -108 Z', '#8f7fe8', INK, 3.4) + R(x - 5, -86, 10, 18, '#8a5a8a') for x in (-70, 70)) + R(-22, -130, 44, 140, '#ffe3ef', INK, 3.4) + P('M-32 -128 L0 -190 L32 -128 Z', '#ff8fb0', INK, 3.4) + P('M-14 10 V-16 Q0 -36 14 -16 V10 Z', '#8a5a8a', INK, 3)
	bow = ''.join(L(f'M{-150 + i * 10} 20 A{150 - i * 10} {150 - i * 10} 0 0 1 {150 - i * 10} 20', c, 10) for i, c in enumerate(('#ff8f8f', '#ffc27a', '#fff08a', '#9fe89a', '#8fc4ff')))
	dream = P('M-190 60 C-250 50 -250 -30 -190 -40 C-200 -120 -90 -150 -50 -100 C-10 -160 110 -150 120 -80 C190 -100 240 -40 200 10 C230 60 170 90 130 66 C80 100 -20 100 -60 70 C-100 100 -170 100 -190 60 Z', lin('#cfeaff', '#fff1f7'), INK, 3.8) + G(bow, 0, 30, .85) + G(castle, 0, 46, .8) + cloud(-100, 50, .5) + cloud(100, 54, .55)
	who = chara(300, 400, 1.2, hair='pink', bangs='swept', back='bob', face='closed', mou='smile', top='hoodie', c='#7fb3f0', tilt=-4, left=A((-40, 106), grip='flat'), right=A((36, 110), grip='flat'))
	return sky('dawn', None, [(80, 420, .8), (540, 440, .8)], 0) + glow(300, 180, 290, '#ffffff', .7) + who + G(M('s', [.95, 1.04, .95], G(dream, 0, 0)), 300, 170, 1.12) + C(420, 330, 13, '#ffffff', INK, 3.4) + C(404, 362, 8, '#ffffff', INK, 3) + sparkles((90, 90, 1.2), (520, 90, 1.4), (500, 270, 1), cyc=2) + fall(PETAL, 5)


@scene(3)
def fermenting():
	pickle = lambda x, y, r, ph: G(M('t', [(0, 6), (0, -8), (0, 6)], P('M-18 -50 C-10 -70 14 -70 20 -48 C28 -10 26 30 14 50 C4 64 -14 62 -20 46 C-28 14 -28 -20 -18 -50 Z', lin('#a8e07a', '#4f9a4a'), INK, 3.4) + ''.join(C(px, py, 3.4, '#3f7d3a') for px, py in ((-6, -34), (8, -10), (-8, 14), (6, 34))), ph=ph), x, y, 1, r)
	jar = P('M330 190 H530 Q550 200 550 230 V520 Q550 552 520 552 H340 Q310 552 310 520 V230 Q310 200 330 190 Z', '#f5ffd9', None, 0, .75) + P('M312 260 Q430 246 548 260 V520 Q548 550 520 550 H340 Q312 550 312 520 Z', lin('#e8f5a0', '#c9d96a'), o=.85) + pickle(370, 420, -8, 0) + pickle(430, 400, 6, .3) + pickle(492, 424, 12, .6) + bubbles(360, 520, 4, -250) + bubbles(430, 530, 4, -260) + bubbles(500, 520, 4, -250) + P('M330 190 H530 Q550 200 550 230 V520 Q550 552 520 552 H340 Q310 552 310 520 V230 Q310 200 330 190 Z', None, INK, 3.8) + L('M330 240 V480', '#ffffff', 11, .7) + G(mug(0, 0, 1.7, 'happy', 22, 'cat'), 430, 292)
	cap = M('t', [0, 0, -30, 0, -18, 0, 0], M('r', [0, 0, 8, 0, -6, 0, 0], R(320, 158, 220, 40, '#e0605a', INK, 3.8, r=9) + L('M336 178 H524', '#ff9d8f', 5), piv=(430, 180), times=[0, .5, .6, .7, .78, .86, 1]), times=[0, .5, .6, .7, .78, .86, 1])
	who = chara(170, 260, 1.2, hair='green', bangs='blunt', back='twin', eye='brown', face='star', mou='o', brow='up', top='kimono', c='#e8a04f', c3='#58b58c', look=1, right=A((104, 120), grip='flat'), left=A((-24, 118), grip='flat'))
	return room('#e3f0d0', '#a8784f', 440, (50, 50, 150, 150)) + who + table(550, '#b9764c') + jar + cap + show(rise(C(0, 0, 9, '#f5ffd9', INK, 2.6), 430, 180, -110, 3) + L('M300 160 L270 136 M560 160 L588 136', '#ffffff', 8), (.55, .9)) + veil(o=.22)


@scene(3)
def fiddle_faddling():
	yo = [(0, 0), (0, 150), (0, 150), (0, 0)]
	pts = [(104, 74), (108, 90), (104, 82), (104, 74)]
	string = M('s', [(1, .1), (1, 1), (1, .98), (1, .1)], L('M0 0 V160', '#fff6e0', 4), piv=(0, 0), times=[0, .4, .55, 1])
	disk = M('t', yo, spin(C(0, 14, 26, '#ff5f7a', INK, 3.8) + C(0, 14, 12, '#ffd34f', INK, 3) + L('M-18 14 H-12 M12 14 H18', '#ffffff', 4), 0, 14, 4), times=[0, .4, .55, 1])
	pile = ''.join(G(R(-64, -12, 128, 13, '#ffffff', INK, 3) , 110 + (i * 13) % 17 - 8, 470 - i * 13, 1, (i * 7) % 7 - 3) for i in range(13))
	who = chara(330, 230, 1.18, hair='orange', bangs='boy', back='bob', spiky=True, eye='blue', face='half', mou='cat', brow='up', top='hoodie', c='#58b58c', look=.7, tilt=-6, split=True, right=A(pts, times=[0, .4, .55, 1], hold=string + disk), left=A((-30, 88), grip='fist'))
	clock = C(0, 0, 40, '#fffaf0', INK, 3.8) + spin(L('M0 0 V-28', INK, 4), 0, 0, 2) + L('M0 0 L14 8', '#e0484f', 5)
	return room('#cfe6ff', '#b98a62', 430, (380, 40, 150, 160)) + G(clock, 110, 90) + who[0] + table(470) + pile + G(M('r', [-4, 4, -4], '', cyc=2)) + who[1] + note(210, 130, 1.1, '#ff8fc4') + G(R(-50, -9, 100, 18, '#ffd34f', INK, 3.4, r=4), 300, 530, 1, -12) + veil(o=.2)


@scene(4)
def finagling():
	card = lambda s, c: R(-30, -44, 60, 88, '#ffffff', INK, 3.4, r=8) + (P('M0 18 C-30 -4 -18 -24 0 -10 C18 -24 30 -4 0 18 Z', c) if s == 'h' else P('M0 -22 L18 0 L0 22 L-18 0 Z', c) if s == 'd' else star(0, 0, 22, c, None))
	fan = ''.join(G(card(s, c), 0, -44, 1, 0).replace('<g transform="', f'<g transform="rotate({r}) ', 1) for r, s, c in ((-34, 'h', '#e0484f'), (-11, 'd', '#5b8fe0'), (12, 'h', '#e0484f'), (35, 's', '#f2b134')))
	sly = show(G(card('s', '#f2b134'), 0, 0, .8), (.2, .62))
	who, arms = chara(300, 210, 1.15, hair='black', bangs='side', back='pony', eye='red', face='half', mou='cat', brow='doubt', top='suit', c='#5a2f6b', c3='#e0484f', split=True, tilt=5, left=A([(-98, 116), (-94, 108), (-98, 116)], hold=G(fan, 0, 0, .9)), right=A([(96, 150), (96, 150), (60, 176), (96, 150), (96, 150)], hold=M('r', [0, 0, 80, 0, 0], sly), times=[0, .3, .5, .7, 1], grip='flat'))
	coins = lambda x, k: ''.join(E(x, 540 - i * 12, 32, 10, '#ffd34f', INK, 3.2) for i in range(k))
	return R(0, 0, 600, 600, lin('#2d1f4f', '#6a2f5a')) + P('M200 -10 H400 L520 460 H80 Z', lin((0, '#fff0b0', .5), (1, '#fff0b0', .05))) + P('M230 0 H370 L340 50 H260 Z', '#f2b134', INK, 3.8) + who + R(-10, 450, 620, 160, lin('#3fa86a', '#236b48'), INK, 3.8) + R(-10, 450, 620, 18, '#8a5540', INK, 3.8) + coins(90, 5) + coins(160, 3) + coins(520, 6) + G(card('d', '#5b8fe0'), 300, 540, .9, 74) + arms + show(twinkle(424, 60 + 340, 1.6, '#fff3b0', cyc=4), (.18, .3), (.6, .72)) + show(twinkle(352, 226, .9, cyc=4), (.62, .9)) + sweat(440, 160, .1) + veil(o=.4)


@scene(2)
def flambing():
	pan = P('M-96 0 Q-86 34 -50 34 H50 Q86 34 96 0 Z', lin('#6a6488', '#2d2747'), INK, 3.8) + E(0, 0, 96, 18, '#3b3558', INK, 3.8) + E(0, 2, 70, 10, '#ff9d3f')
	who, arms = chara(170, 250, 1.14, hair='blue', bangs='swept', back='bob', eye='teal', face='wide', mou='shout', brow='up', top='chef', c='#ffffff', c3='#5b8fe0', extra=chefhat(), look=.6, split=True, bobs=4, bob=3, right=A([(100, 142), (104, 134), (100, 142)], cyc=2, hold=L('M0 0 H70', INK, 17) + L('M0 0 H70', '#c98a52', 9) + G(pan, 158, -4)), left=A((-108, 70), grip='open'), over=sweat(-100, -30, 1.2, 2))
	fire = flame(460, 420, 3.2, 3) + flame(400, 420, 2, 4) + flame(520, 424, 2, 4)
	return kitchen('#ffd9a8', out='night', window=(60, 60, 1, 1)) + R(0, 0, 600, 600, '#3a1030', o=.35) + glow(460, 280, 340, '#ff9d3f', .9, .14, 4) + who + fire + arms + ''.join(fly(C(0, 0, 5, '#fff3b0'), (460, 380), (x, y), p, 2) for x, y, p in ((330, 60, 0), (560, 40, .3), (600, 200, .6), (420, 20, .8), (380, 160, .45))) + show(burst(460, 330, 130, cyc=8), (0, .06)) + veil('#3a0f20', .35)


@scene(2)
def flibbertigibbeting():
	inner = [heart(0, -6, 1.1), note(0, -4, 1.1, '#5b8fe0', True), glyph('!', 0, -4, .8, '#ff6f91'), G(cat(0, 34, .5)), G(star(0, -6, 26)), L('M-40 -14 q10 -12 20 0 t20 0 t20 0 t20 0 M-36 8 q10 -12 20 0 t20 0 t20 0', '#a59cc4', 6)]
	spots = [(105, 110, 1, -1), (490, 100, 1.05, 1), (90, 300, .85, -1), (515, 290, .9, 1), (300, 62, .8, -1), (110, 480, .85, -1)]
	pops = ''.join(G(M('s', [.1, 1.12, 1, 1, .1], bubble(0, 0, 1, b, tail=-t), times=[0, .14, .24, .8, 1], ph=i / 6), x, y, s) for i, (b, (x, y, s, t)) in enumerate(zip(inner, spots)))
	who = chara(300, 320, 1.4, hair='pink', bangs='swept', back='twin', eye='pink', face='happy', brow='up', top='hoodie', c='#ffd34f', c2='#ff6f91', talk=(('shout', 'smile', 'open', 'o', 'shout', 'cat'), 3), bobs=4, bob=6, nod=5, left=A([(-112, 84), (-104, 50), (-112, 84)], grip='open', cyc=4), right=A([(104, 50), (112, 84), (104, 50)], grip='open', cyc=4))
	return pastel('#bff0e4', '#fff1c9', c='#ffffff', o=.5) + pops + who + L('M196 250 L170 240 M192 284 H164 M404 250 L430 240 M408 284 H436', INK, 6) + veil(o=.12)


@scene(4)
def flowing():
	d = ''.join(f'M{x + q} {y} q30 -12 60 0 t60 0 ' for q in (0, 640) for x, y in ((20, 330), (260, 350), (470, 326), (120, 410), (380, 430), (560, 400), (40, 490), (300, 510), (500, 480), (180, 560), (430, 570)))
	stream = M('t', [(-640, 0), (0, 0)], L(d, '#ffffff', 5, .75), ease=False)
	koi = lambda c: P('M44 0 C30 -20 -20 -18 -40 0 C-20 18 30 20 44 0 Z', '#ffffff', INK, 3) + P('M30 -12 C10 -20 0 -8 6 0 C16 6 30 2 36 -8 Z M-12 -12 C-26 -10 -30 0 -22 4 C-8 6 -4 -6 -12 -12 Z', c) + M('r', [-16, 16, -16], P('M-38 0 L-66 -16 L-58 0 L-66 16 Z', c, INK, 3), piv=(-38, 0), cyc=6) + C(30, -4, 3, INK)
	boat = P('M-74 0 H74 L50 34 H-50 Z', '#ffffff', INK, 3.8) + P('M-30 0 L0 -62 L30 0 Z', '#ffffff', INK, 3.8) + P('M0 -62 L30 0 H8 Z', '#d6e0f5') + P('M50 34 L74 0 H40 L24 34 Z', '#d6e0f5')
	rider = G(chick(0, 0, .7, hop=0), 0, 2)
	return sky('day', (480, 90, 32), [(140, 110, .9), (380, 160, .7)]) + hills(240, '#8fd08a', 40, 30) + G(tree(0, 0, .9), 70, 268) + G(tree(0, 0, .75, '#ff9dbd', sway=2), 520, 262) + hills(276, '#6cc46c', 16) + R(0, 296, 600, 310, lin('#7fdcf5', '#2f7fd0')) + P('M0 290 C100 306 200 284 300 298 S500 284 600 300 V314 C500 300 400 316 300 310 S100 320 0 306 Z', '#4fa85a', INK, 3.4) + stream + fly(koi('#ff6f4f'), (-80, 460), (680, 520), .2) + fly(koi('#ffb03f'), (-80, 550), (680, 430), .7) + G(M('t', [(-24, 6), (24, -6), (-24, 6)], M('r', [-7, 7, -7], rider + boat, cyc=2)), 300, 400, 1.35) + fall(PETAL, 8, 1, drift=160) + sparkles((90, 370, .9), (520, 360, 1), (380, 540, .8), cyc=2)


@scene(4)
def flummoxing():
	bg = R(0, 0, 600, 600, lin('#c9d6f5', '#f5dcef')) + dots('#ffffff', .5, 9)
	chart = P('M-150 -76 L-52 -92 L52 -76 L150 -92 L156 76 L52 92 L-52 76 L-156 92 Z', '#fff3cf', INK, 3.8) + L('M-52 -92 V76 M52 -76 V92', '#d9c08a', 3.4) + P('M-130 -50 q30 -20 56 0 q-4 40 -40 36 q-26 -8 -16 -36 Z M70 10 q40 -20 60 6 q0 34 -36 34 q-30 -8 -24 -40 Z', '#a8dca0') + L('M-120 50 C-60 -30 -20 90 20 10 S60 -70 110 -50', '#e0484f', 5).replace('/>', ' stroke-dasharray="12 10"/>') + L('M100 -62 l18 22 M118 -62 l-18 22', '#e0484f', 6) + L('M-10 40 C40 60 60 0 30 -20 S-40 -40 -30 10', '#5b8fe0', 5)
	turn = M('r', [0, 0, 180, 180, 360], chart, times=[0, .3, .42, .8, 1])
	who = chara(300, 250, 1.25, hair='brown', bangs='swept', back='bob', eye='blue', face='wide', mou='wavy', brow='sad', top='jacket', c='#e07a3f', c2='#58b58c', tilt=9, nod=6, left=A((-92, 200)), right=A((92, 200)), split=True, over=sweat(104, -40, 1.3, 2))
	return bg + who[0] + G(turn, 300, 500, 1.05) + who[1] + ''.join(show(pop(glyph('?', x, y, s, c), x, y, 4), (a, 1)) for x, y, s, c, a in ((110, 140, 1.7, '#ffd34f', .1), (500, 120, 1.9, '#ff8fc4', .35), (540, 290, 1.1, '#8ff0ff', .55), (70, 300, 1.1, '#b0ff9a', .7)))


@scene(4)
def fluttering():
	flock = ''.join(M('t', [(x0, y0), (x1, y1), (x2, y2), (x0, y0)], butterfly(0, 0, s, c, 6 + i, i * .2), ph=i * .19 % 1) for i, (x0, y0, x1, y1, x2, y2, s, c) in enumerate(((90, 160, 190, 80, 130, 260, 1.2, '#ff9d4f'), (510, 120, 430, 60, 530, 230, 1.35, '#7fb3f0'), (70, 420, 150, 340, 100, 500, .9, '#ff8fb0'), (520, 420, 460, 350, 560, 330, 1, '#c98fff'), (300, 70, 360, 40, 250, 50, .8, '#ffd34f'))))
	who = chara(300, 290, 1.35, hair='blond', bangs='side', back='long', eye='pink', face='closed', mou='smile', top='dress', c='#ffb3c9', extra=''.join(G(''.join(E(8 * math.cos(k * 1.257), 8 * math.sin(k * 1.257), 7, 7, c) for k in range(5)) + C(0, 0, 5, '#ffd34f'), x, y) for x, y, c in ((-70, -62, '#ffffff'), (-44, -84, '#ff8fb0'), (-14, -96, '#ffffff'), (18, -98, '#c98fff'), (48, -86, '#ffffff'), (72, -62, '#ff8fb0'))), right=A((106, 76), grip='point'), left=A((-104, 110), grip='open'))
	return sky('mint', (300, 260, 80), [(90, 120, .7), (520, 520, .9)]) + hills(500, '#a8e08a') + ''.join(flower(x, y, 1, c, ph=x % 9 / 9) for x, y, c in ((40, 600, '#ff8fb0'), (130, 610, '#ffffff'), (490, 606, '#c98fff'), (570, 600, '#ff8fb0'))) + who + G(butterfly(0, 0, .8, '#7fd0ff', 3), 470, 334) + flock + fall(PETAL, 8, 1, drift=140) + sparkles((200, 130, .8), (400, 160, 1), cyc=2)


@scene(2)
def forging():
	ham = L('M0 30 L0 -58', INK, 16) + L('M0 30 L0 -58', '#8a5540', 9) + R(-38, -92, 76, 40, lin('#c9cbe0', '#7a76a0'), INK, 3.8, r=6)
	t = [0, .25, .36, .5, 1]
	who, arms = chara(200, 210, 1.18, hair='black', bangs='boy', back='boy', spiky=True, eye='amber', face='fierce', brow='angry', mou='teeth', top='apron', c='#8a5a6a', c2='#6b4a3a', short=True, extra=headband('#5b8fe0'), look=.7, split=True, right=A([(116, 20), (116, 20), (112, 138), (112, 120), (116, 20)], times=t, cyc=2, ease=False, hold=M('r', [-30, -30, 74, 60, -30], ham, times=t, cyc=2)), left=A((66, 176)))
	anvil = P('M250 470 H560 Q540 510 470 512 V560 H510 V596 H330 V560 H370 V512 Q290 510 250 470 Z', lin('#8a86a8', '#3f3a5a'), INK, 3.8) + L('M270 480 H540', '#d9dcf0', 5, .7)
	blade = P('M280 452 H520 L566 460 L520 470 H280 Z', lin('#fff3b0', '#ff9d3f', '#ff5f3f', x2=1, y2=0), INK, 3.4) + glow(430, 458, 150, '#ff9d3f', .6, .2, 4)
	sparks = ''.join(fly(L('M0 0 L14 -8', '#fff3a6', 6), (430, 450), (x, y), p, 2) for x, y, p in ((250, 300, .64), (330, 230, .6), (450, 220, .66), (560, 270, .62), (600, 380, .65), (300, 400, .67)))
	kiln = R(440, 90, 180, 250, '#6a3f5a', INK, 3.8) + P('M470 340 V200 Q530 130 590 200 V340 Z', rad('#ffe98a', '#ff6f3f'), INK, 3.8) + flame(530, 340, 1, 4)
	return R(0, 0, 600, 600, lin('#3a2048', '#8a3f4a')) + kiln + glow(530, 270, 240, '#ff8f3f', .6, .12, 4) + who + anvil + blade + arms + show(burst(420, 440, 84, cyc=8) + focus('#ffd98a', 420, 440, 190), (.18, .25), (.68, .75)) + sparks + veil('#2a0f28', .45)


@scene(3)
def forming():
	clay = M('s', [(1.25, .55), (.85, 1.1), (1.05, .95), (.78, 1.2), (1.25, .55)], P('M-52 0 C-84 -40 -70 -86 -34 -104 C-28 -118 -40 -126 -40 -136 H40 C40 -126 28 -118 34 -104 C70 -86 84 -40 52 0 Z', lin('#e8b08a', '#c97a54', x2=1, y2=0), INK, 3.6) + E(0, -136, 40, 9, '#8a4a34', INK, 3.4) + L('M-62 -44 Q0 -30 62 -44 M-56 -76 Q0 -62 56 -76', '#a85f40', 4, .7))
	wheel = E(300, 516, 170, 34, '#8a86a8', INK, 3.8) + E(300, 506, 170, 34, lin('#d9dcf0', '#a9a5c4'), INK, 3.8) + flip(*[L(f'M{300 - 150 + d} 506 q20 14 50 18 M{300 + 70 + d} 488 q40 2 60 12', '#ffffff', 5, .8) for d in (0, 14, 28)], cyc=5) + R(260, 548, 80, 70, '#6a6488', INK, 3.8)
	who, arms = chara(300, 200, 1.12, hair='orange', bangs='side', back='bun', eye='brown', face='calm', mou='cat', top='apron', c='#8fc4f0', c2='#e8dcc4', short=True, split=True, left=A([(-68, 178), (-44, 160), (-60, 168), (-40, 150), (-68, 178)], grip='flat'), right=A([(68, 178), (44, 160), (60, 168), (40, 150), (68, 178)], grip='flat'), mid=E(-30, 50, 8, 5, '#c97a54') + E(52, -2, 6, 4, '#c97a54'))
	pots = ''.join(G(P('M-22 0 C-34 -20 -26 -44 -12 -50 V-60 H12 V-50 C26 -44 34 -20 22 0 Z', c, INK, 3.4), x, 150) for x, c in ((60, '#e07a5f'), (130, '#8fd6b0'), (470, '#7fb3f0'), (540, '#ffd34f')))
	return room('#f5e3cf', '#a87a5a', 450, (230, 40, 140, 120)) + R(20, 150, 150, 12, '#a8683c', INK, 3) + R(430, 150, 150, 12, '#a8683c', INK, 3) + pots + who + wheel + G(clay, 300, 504) + arms + ''.join(fly(C(0, 0, 5, '#c97a54', INK, 2), (300, 480), (x, y), p, 2) for x, y, p in ((120, 420, .1), (480, 430, .5), (170, 560, .8))) + veil(o=.25)


@scene(2)
def frolicking():
	hop = M('t', [0, -84, 0], chara(300, 190, .92, hair='orange', bangs='swept', back='twin', eye='green', face='happy', mou='open', top='dress', c='#ff8fb0', bob=0, nod=5, legs=leg(-1, [(-34, 410), (-76, 370), (-34, 410)], 'x', '#e0484f', bare=True) + leg(1, [(34, 410), (84, 380), (34, 410)], 'x', '#e0484f', bare=True), low=skirt('#ff8fb0', 6, 6), left=A([(-124, 90), (-120, 10), (-124, 90)], grip='open'), right=A([(124, 90), (120, 10), (124, 90)], grip='open')), cyc=2)
	flowers = lambda y, k, s, q: ''.join(flower((i * 97 + q) % 620 - 10, y + (i * 23) % 24, s, c, stem=50, ph=i * .3 % 1) for i, c in zip(range(k), ('#ffffff', '#ffd34f', '#ff8fb0', '#c98fff', '#ff9d6b', '#8fd0ff', '#ffffff', '#ffd34f')))
	return field('day', '#8fdc78', 440, ((120, 130, 1.1), (470, 190, .9)), (80, 70, 30)) + flowers(470, 7, .55, 20) + M('s', [1, .5, 1], shade(300, 575, 100), piv=(300, 575), cyc=2) + hop + flowers(612, 8, .95, 40) + butterfly(120, 320, .8, '#7fb3f0') + G(M('t', [0, -22, 0], butterfly(500, 330, .7, '#ffb03f'))) + fall(PETAL, 9, 1, drift=120) + heart(460, 130, 1.1)


@scene(3)
def frosting():
	bag = G(P('M-26 -56 C-34 -20 -12 4 -8 22 H8 C12 4 34 -20 26 -56 Q0 -70 -26 -56 Z', '#ffffff', INK, 3.6) + P('M-8 20 H8 L4 40 H-4 Z', '#c9cbe0', INK, 3.2) + L('M-18 -50 L-4 14 M14 -50 L4 10', '#d9d3ea', 3), 0, 14)
	cake = plate(330, 560, 190, '#ffffff') + R(200, 430, 260, 120, lin('#ffe0b8', '#f0b98a'), INK, 3.8, r=14) + R(202, 480, 256, 16, '#ff8fb0') + P('M196 440 C196 404 464 404 464 440 V462 C458 484 440 484 434 464 C426 446 408 450 404 472 C398 492 380 490 376 468 C370 448 350 450 344 474 C338 492 318 490 314 468 C308 448 290 450 284 470 C278 490 258 488 254 466 C248 448 230 450 224 466 C216 482 198 480 196 462 Z', '#fff6fb', INK, 3.8)
	swirl = lambda x: P(f'M{x - 26} 420 C{x - 40} 396 {x - 20} 392 {x - 16} 390 C{x - 24} 374 {x - 4} 372 {x} 356 C{x + 8} 372 {x + 24} 374 {x + 16} 390 C{x + 24} 392 {x + 40} 396 {x + 26} 420 Z', '#ffd1e3', INK, 3.4) + L(f'M{x - 18} 404 Q{x} 412 {x + 20} 400 M{x - 10} 388 Q{x} 394 {x + 12} 386', '#ff9dbd', 3)
	xs = (240, 300, 360, 420)
	rows = ''.join(show(G(M('s', [.2, .2, 1.1, 1, 1], swirl(x), piv=(x, 420), times=[0, .04 + i * .2, .16 + i * .2, .2 + i * .2, 1])), (.05 + i * .2, .97)) + show(C(x, 352, 11, '#e0484f', INK, 3) + L(f'M{x} 342 q4 -10 12 -12', INK, 3), (.24 + i * .2, .97)) for i, x in enumerate(xs))
	who, arms = chara(250, 160, 1.02, hair='purple', bangs='swept', back='bun', eye='pink', face='star', mou='cat', top='apron', c='#ffffff', c2='#ff8fb0', look=.6, split=True, right=A([(4, 136), (22, 124), (60, 136), (80, 124), (112, 132), (124, 130), (4, 136)], hold=bag, times=[0, .15, .3, .45, .62, .85, 1]), left=A((-104, 130), grip='open'))
	return kitchen('#ffe0ea', window=(420, 40, 140, 140)) + who + table(500, '#e0a0b0') + cake + rows + arms + sparkles((150, 440, 1.1), (520, 400, 1.3), (500, 300, .9), cyc=2) + veil(o=.15)


@scene(2)
def gallivanting():
	roll = lambda body, w, cyc=1: M('t', [(0, 0), (-w, 0)], body + G(body, w, 0), ease=False)
	marks = G(P('M-50 0 L-12 -150 L-6 -220 L6 -220 L12 -150 L50 0 H26 Q0 -50 -26 0 Z M-30 -70 H30 M-18 -130 H18', '#c98a7a', dk('#c98a7a', .4), 3.4), 110, 440) + G(P('M-90 0 L0 -130 L90 0 Z', '#f0c98a', dk('#f0c98a', .4), 3.4) + P('M0 -130 L90 0 H30 Z', '#c99a5f'), 330, 440) + G(R(-14, -110, 28, 110, '#fff1dc', dk('#fff1dc', .5), 3.4) + P('M-26 -108 H26 L0 -150 Z', '#e0605a', INK, 3.4) + tree(70, 0, .6), 540, 440)
	case = G(L('M0 0 L-44 66', INK, 8) + R(-104, 62, 76, 96, '#ff6f91', INK, 3.8, r=11) + L('M-86 80 V142 M-46 80 V142', '#ffb3c9', 5) + star(-66, 108, 15) + spin(C(-90, 166, 9, '#5a4a6a', INK, 3) + L('M-90 160 V172', '#ffffff', 2), -90, 166, 4) + C(-42, 166, 9, '#5a4a6a', INK, 3), 0, 0)
	who = chara(320, 190, .9, hair='brown', bangs='swept', back='pony', eye='blue', face='happy', mou='open', top='tee', c='#ffffff', c2='#ff9d4f', short=True, extra=strawhat(), look=.9, legs=run('#5b8fe0', '#e0484f', 56, 34, 1, 414), left=A((-74, 214), hold=case, back=True), right=A([(116, 30), (108, 6), (116, 30)], grip='open', cyc=2), bobs=2, bob=7)
	plane = G(P('M-70 0 C-40 -16 40 -20 66 -4 C70 6 40 12 -40 12 Z', '#ffffff', INK, 3.4) + P('M-10 2 L-44 34 H-26 L20 6 Z M-64 0 L-84 -30 H-68 L-44 -6 Z', '#7fb3f0', INK, 3.2) + ''.join(C(x, -3, 3, '#5b8fe0') for x in (-10, 6, 22, 38)))
	return sky('day', (90, 90, 36), [(210, 160, .8), (500, 230, .9)]) + fly(plane + L('M-90 4 H-190', '#ffffff', 7, .8), (-120, 120), (820, 60)) + roll(marks, 660) + R(0, 440, 600, 170, lin('#ffe0a8', '#e0a868')) + R(0, 440, 600, 6, dk('#e0a868', .2)) + tag('translate', [(0, (0, 0)), (.5, (-330, 0)), (.5, (0, 0)), (1, (-330, 0))], L(''.join(f'M{x} {y} h50 ' for x in range(0, 1000, 110) for y in (500,)) + ''.join(f'M{x + 50} 580 h70 ' for x in range(0, 1000, 110)), '#ffffff', 7, .8)) + shade(310, 566, 110) + who


@scene(1)
def galloping():
	run_leg = lambda x, ph, c, front: G(limb((0, 0), [(60, 92), (10, 116), (-60, 96), (-40, 52), (30, 44), (60, 92)], 62, 62, 1 if front else -1, bone(62, 21, 13, c), bone(62, 12, 9, c), lambda lv: P('M-12 -8 H12 L16 14 H-14 Z', '#5a3f4a', INK, 3.4), ph=ph, ease=False, times=[0, .25, .5, .65, .85, 1]), x, 0)
	c = '#c98a52'
	mane = lambda k: P(f'M92 -128 C{50 + k} -120 {30 - k} -96 {34 + k} -70 C{10 - k} -72 {4 + k} -50 {12 - k} -40 C{-10 + k} -44 {-20} -24 -14 -14 L40 -20 L96 -90 Z', '#5a3a4a', INK, 3.4)
	tail = lambda k: P(f'M-120 -10 C-160 {-40 + k} -190 {-30 - k} -224 {-46 + k} C-204 {-20 + k} -214 {-4 - k} -236 {6 + k} C-190 {20 - k} -150 24 -118 14 Z', '#5a3a4a', INK, 3.6)
	horse = flip(tail(0), tail(14), tail(0), tail(-14)) + run_leg(-92, .45, dk(c, .2), False) + run_leg(78, .1, dk(c, .2), True) + P('M-124 -10 C-126 -50 -80 -56 -30 -44 C10 -36 30 -44 46 -76 C56 -104 76 -132 104 -134 L112 -158 L124 -136 C150 -126 176 -94 182 -80 C186 -64 166 -56 152 -66 C138 -74 126 -74 118 -68 C112 -30 120 0 98 26 C60 48 -80 50 -112 28 C-122 16 -124 4 -124 -10 Z', lin(lt(c, .2), dk(c, .12)), INK, 3.8) + flip(mane(0), mane(10), mane(0), mane(-8)) + E(134, -104, 7, 10, INK) + C(131, -108, 3.4, '#ffffff') + C(172, -78, 3, INK) + P('M130 -132 L150 -96 L160 -100 L138 -130 Z', '#ffffff', o=.9) + E(140, -84, 8, 5, '#ff8f8f', o=.5) + run_leg(-76, .55, c, False) + run_leg(92, .2, c, True) + L('M112 -84 Q60 -60 30 -50', '#e0484f', 6)
	rider = chara(-16, -186, .66, hair='red', bangs='swept', back='long', eye='green', face='fierce', mou='grin', brow='firm', top='jacket', c='#5b8fe0', c2='#ffd34f', bob=0, look=1, r=8, legs=leg(1, (74, 330), '#fff1dc', '#8a5540', toe=1), right=A((108, 190)), left=A((90, 200), back=True))
	return sky('sunset', (440, 300, 60), [(150, 130, 1), (470, 110, .8)]) + hills(430, '#a8607a', 30) + fly(G(tree(0, 0, 1.1, '#7a4a8a'), 0, 470), (760, 0), (-160, 0), .3) + R(0, 460, 600, 150, lin('#f0b070', '#c9704f')) + speed('#fff1dc', .6, 14, 2) + shade(300, 560, 180) + G(M('t', [0, -20, 0], M('r', [-4, 4, -4], rider + horse, cyc=1)), 280, 420) + ''.join(fly(M('s', [.3, 1.2, .3], C(0, 0, 26, '#ffe3c4', None, 0, .8)), (150, 556), (-70, 520 + 40 * i), i / 3, 1) for i in range(3)) + veil(o=.3)


@scene(4)
def garnishing():
	leaf_ = lambda: P('M0 24 C-22 10 -20 -14 0 -24 C20 -14 22 10 0 24 Z', '#58c46c', INK, 3) + L('M0 20 V-12', '#2f7a48', 2.6)
	path = [(40, 60), (40, 60), (16, 146), (16, 146), (40, 60), (40, 60)]
	t = [0, .2, .4, .5, .7, 1]
	tw = G(L('M-8 -40 L-3 24 M8 -40 L3 24', INK, 9) + L('M-8 -40 L-3 24 M8 -40 L3 24', '#d9dcf0', 4) + show(G(leaf_(), 0, 40, .9), (0, .46)), 0, 20)
	who, arms = chara(280, 170, 1.08, hair='silver', bangs='side', back='pony', eye='teal', face='calm', mou='smile', top='chef', c='#ffffff', c3='#3f4c86', extra=chefhat(), split=True, right=A(path, times=t, hold=tw), left=A((-86, 170)))
	dish = plate(300, 530, 230) + P('M230 516 C220 470 270 452 306 462 C350 450 390 480 376 516 C340 532 260 532 230 516 Z', lin('#e8926a', '#b95a48'), INK, 3.6) + L('M256 484 Q290 466 330 476 M258 502 Q300 486 350 496', '#ffc2a0', 5) + L('M150 524 q20 14 50 14 M410 540 q30 -2 46 -14', '#d9434f', 8) + ''.join(C(x, y, 7, c) for x, y, c in ((180, 510, '#ffd34f'), (420, 512, '#8ee07a'), (446, 520, '#ffd34f')))
	return R(0, 0, 600, 600, lin('#3a3560', '#7a5a7a')) + P('M220 -10 H380 L520 520 H80 Z', lin((0, '#fff3c9', .6), (1, '#fff3c9', .12))) + who + table(480, '#f2ecf7') + dish + show(G(leaf_(), 300, 450, 1.1, 14), (.46, 1)) + arms + show(sparkles((180, 440, 1.6), (420, 430, 1.8), (300, 390, 1.4), (500, 500, 1), cyc=4), (.46, .95)) + veil(o=.35)


@scene(2)
def generating():
	machine = R(30, 180, 270, 260, lin('#8fb3f0', '#5a6fc0'), INK, 3.8, r=20) + R(60, 210, 150, 90, '#1f2450', INK, 3.6, r=10) + flip(*[L(d, '#8effb0', 5) for d in ('M70 260 L96 240 L120 274 L150 226 L176 258 L200 246', 'M70 250 L96 270 L120 230 L150 264 L176 236 L200 258', 'M70 240 L96 252 L120 268 L150 240 L176 270 L200 232')], cyc=3) + ''.join(M('s', [.8, 1.25, .8], C(x, 236 + i * 0, 10, c, INK, 3), piv=(x, 236), cyc=2, ph=i * .3) for i, (x, c) in enumerate(((236, '#ff6f6f'), (266, '#ffd34f')))) + R(230, 262, 44, 36, '#c9d6ff', INK, 3.2, r=6) + P('M110 180 L80 110 H220 L190 180 Z', '#a9c4f5', INK, 3.8) + gear(120, 370, 44, '#ffb03f', 1) + gear(188, 384, 32, '#ff8fb0', -1, 7) + R(262, 340, 60, 90, '#3f4c86', INK, 3.8, r=8)
	things = [star(0, -30, 32), heart(0, -28, 1.7, cyc=1), G(cat(0, 0, .55)), G(P('M-28 0 V-44 L0 -58 L28 -44 V0 L0 14 Z', '#8ee07a', INK, 3.4) + L('M-28 -44 L0 -30 L28 -44 M0 -30 V14', INK, 3), 0, -8)]
	belt = R(280, 440, 340, 34, '#5a5478', INK, 3.8, r=16) + ''.join(spin(C(x, 457, 11, '#c9cbe0', INK, 3) + L(f'M{x} 449 V465', INK, 3), x, 457, 2) for x in (310, 390, 470, 550))
	out = ''.join(fly(b, (290, 438), (690, 438), i / 4) for i, b in enumerate(things))
	who = chara(470, 200, .82, hair='green', bangs='swept', back='bun', eye='violet', face='star', mou='open', brow='up', top='lab', c='#ffffff', c2='#ffb03f', look=-.8, left=A((-112, 70), grip='open'), right=A((104, 60), grip='open'), bobs=2)
	return room('#d9d3f5', '#8a7ac0', 470) + who + clip(out, 'M322 300 H610 V460 H322 Z') + belt + M('t', [(0, 0), (3, -3), (-3, 2), (0, 0)], machine, cyc=6, ease=False) + steam(150, 110, 1, 3) + show(L('M336 330 l24 -16 M340 360 h28', '#ffffff', 7), (0, .1), (.25, .35), (.5, .6), (.75, .85)) + R(0, 474, 600, 140, '#7a6ab0') + veil(o=.22)


@scene(4)
def germinating():
	soil = R(0, 300, 600, 310, lin('#a8683c', '#5a3040')) + P('M0 286 C120 300 220 280 320 292 S520 280 600 294 V320 C500 306 420 326 300 316 S100 326 0 314 Z', '#7a4a34', INK, 3.6) + ''.join(E(x, y, r, r * .7, '#8a7a94', INK, 3) for x, y, r in ((70, 400, 18), (530, 380, 24), (480, 540, 20), (120, 540, 26)))
	t = [0, .25, .45, 1]
	stem = M('s', [(1, .02), (1, .02), (1, .6), (1, 1)], L('M300 420 C288 360 312 320 300 200', INK, 21) + L('M300 420 C288 360 312 320 300 200', '#7fd06a', 13), piv=(300, 420), times=t)
	leaves = G(M('s', [0, 0, .25, 1.15, 1.05, 1.1], sprout(0, 56, 1.7, sway=4), times=[0, .5, .58, .78, .88, 1]), 300, 208)
	roots = M('s', [0, 0, 1, 1.05], L('M300 440 C296 480 306 500 298 540 M298 470 C270 490 260 500 246 530 M302 480 C330 496 340 506 352 536', '#fff1dc', 8), piv=(300, 440), times=[0, .1, .5, 1])
	seed = P('M240 430 C230 380 270 356 300 356 C330 356 370 380 360 430 C352 470 248 470 240 430 Z', lin('#f0b46a', '#b9743f'), INK, 3.8) + E(272, 384, 16, 9, '#ffffff', o=.6) + G(show(mug(0, 0, 1.5, 'closed', 17, 'smile', True), (0, .3)) + show(mug(0, 0, 1.5, 'tight', 17, 'o'), (.3, .5)) + show(mug(0, 0, 1.5, 'happy', 17, 'open'), (.5, 1)), 300, 414) + show(L('M300 356 L290 372 L304 380', INK, 4), (.24, 1))
	return sky('day', (490, 90, 40), [(130, 120, 1)]) + soil + roots + stem + shake(seed, 2, 5) + leaves + ''.join(fly(P('M0 -9 C6 0 6 8 0 8 C-6 8 -6 0 0 -9 Z', '#7fd0ff', '#3f8fd8', 2), (x, -20), (x - 20, 290), p, 3) for x, p in ((80, 0), (200, .4), (420, .7), (540, .2))) + show(sparkles((190, 160, 1.3), (410, 150, 1.5), (300, 70, 1), c='#fff6c9', cyc=4), (.72, 1)) + glow(490, 90, 180, '#fff6c9', .4)


@scene(2)
def gesticulating():
	L_ = [(-124, 60), (-60, 176), (-108, 20), (-126, 130), (-124, 60)]
	who = chara(300, 270, 1.35, hair='black', bangs='part', back='bob', eye='green', face='fierce', brow='up', top='shirt', c='#e0484f', c2='#ffffff', talk=(('shout', 'open', 'teeth', 'shout', 'o'), 2), nod=7, bobs=2, bob=7, left=A(L_, grip='open'), right=A([(-x, y) for x, y in L_[2:] + L_[1:3]], grip='open'), extra=P('M0 46 C-10 40 -26 42 -32 50 C-20 54 -10 52 0 49 C10 52 20 54 32 50 C26 42 10 40 0 46 Z', '#2d2440'))
	trails = ''.join(show(L(d, '#ffffff', 9, .85), s) for d, s in (('M84 190 Q60 260 96 330', (.1, .3)), ('M516 190 Q540 260 504 330', (.35, .55)), ('M60 380 Q90 440 150 470', (.6, .8)), ('M540 380 Q510 440 450 470', (.8, .98))))
	return rays('#ffb3a0', '#ff9d8a', 300, 300, 12, 2) + who + trails + pop(glyph('!', 110, 110, 1.5, '#ffd34f'), 110, 110, 3) + pop(glyph('!', 146, 104, 1.2, '#ffd34f'), 146, 104, 3) + anger(490, 110, 1.4) + veil(o=.2)


@scene(4)
def gitifying():
	main = 'M420 560 V60'
	b1, b2 = 'M420 460 C420 420 500 420 500 370 V280 C500 230 420 230 420 180', 'M420 380 C420 340 350 340 350 300 V250'
	line = lambda d, c, w=12: L(d, INK, w + 8) + L(d, c, w)
	node = lambda x, y, c, a: show(G(M('s', [0, 0, 1.4, 1, 1], C(0, 0, 18, c, INK, 4) + C(0, 0, 7, '#ffffff'), times=[0, a, a + .05, a + .1, 1]), x, y), (a, .98))
	graph = line(b2, '#ff8fb0') + line(b1, '#8ee07a') + line(main, '#ffb03f') + ''.join(node(x, y, c, .04 + i * .1) for i, (x, y, c) in enumerate(((420, 520, '#ffb03f'), (420, 460, '#ffb03f'), (420, 380, '#ffb03f'), (500, 340, '#8ee07a'), (350, 270, '#ff8fb0'), (500, 270, '#8ee07a'), (420, 180, '#ffb03f'), (420, 100, '#ffb03f'))))
	who = chara(160, 290, 1.2, hair='navy', bangs='blunt', back='bob', eye='amber', face='star', mou='cat', top='hoodie', c='#3b3558', c2='#ffb03f', look=.9, behind='', extra=ears('#3b3558', '#ff8fb0'), right=A([(112, 110), (118, 70), (106, 30), (118, 70), (112, 110)], grip='point'), left=A((-60, 196)))
	return R(0, 0, 600, 600, lin('#1f2450', '#4a3a8a')) + dots('#8f9be8', .16, 4, 40) + glow(420, 300, 280, '#ffb38a', .35) + graph + who + show(burst(420, 180, 56, cyc=16), (.64, .7)) + sparkles((560, 140, 1.1), (560, 480, 1), (290, 90, 1.2), cyc=2) + fly(G(L('M-12 0 H12 M0 -12 V12', '#8ee07a', 6)), (280, 520), (280, 60), .1) + fly(G(L('M-12 0 H12', '#ff6f91', 6)), (580, 580), (580, 40), .6) + veil(o=.35)


@scene(2)
def grooving():
	disc = spin(C(300, 290, 236, lin('#4a3a78', '#1f1840'), INK, 4) + ''.join(C(300, 290, r, None, '#6a5aa8', 2.4, .7) for r in (200, 176, 150, 124)) + C(300, 290, 78, '#ff6f91', INK, 3.6) + L('M300 224 A66 66 0 0 1 366 290 M300 110 A180 180 0 0 1 460 206 M300 470 A180 180 0 0 1 140 374', '#ffffff', 7, .4), 300, 290, 1)
	bars = ''.join(G(M('s', [(1, .3), (1, 1), (1, .5), (1, .85), (1, .3)], R(-17, -150, 34, 150, lin(c, dk(c, .25)), INK, 3, r=5), cyc=2, ph=i * .17 % 1), 24 + i * 50, 604) for i, c in enumerate(('#ff6f91', '#ff9d4f', '#ffd34f', '#8ee07a', '#5fd0c0', '#5fb8ff', '#8f8fff', '#c98fff', '#ff8fd0', '#ff6f91', '#ff9d4f', '#ffd34f')))
	who = chara(300, 170, .92, hair='red', bangs='boy', back='bob', spiky=True, face='closed', mou='smile', top='hoodie', c='#ffd34f', c2='#7a5fd3', extra=headphones('#5fd0ff'), bobs=4, bob=12, nod=7, legs=leg(-1, [(-46, 412), (-30, 404), (-46, 412)], '#5a4bb0', '#ffffff', cyc=2) + leg(1, [(40, 412), (62, 402), (40, 412)], '#5a4bb0', '#ffffff', cyc=2, ph=.25), left=A([(-114, 150), (-90, 110), (-114, 150)], cyc=4), right=A([(94, 110), (118, 60), (94, 110)], grip='point', cyc=4))
	return R(0, 0, 600, 600, lin('#ff8fc4', '#8f6bd1')) + dots('#ffffff', .2) + disc + bars + M('r', [-5, 5, -5], who, piv=(300, 550), cyc=2) + note(90, 130, 1.7, '#ffffff', True) + note(510, 120, 1.7, '#ffd34f', ph=.4) + veil(o=.2)


@scene(1)
def gusting():
	umb = M('r', [-7, 9, -7], L('M0 20 V-120', INK, 11) + L('M0 20 V-120', '#c98a52', 5) + P('M0 -110 C-50 -130 -96 -170 -104 -214 C-76 -196 -60 -196 -44 -206 C-30 -190 -10 -190 0 -204 C10 -190 30 -190 44 -206 C60 -196 76 -196 104 -214 C96 -170 50 -130 0 -110 Z', lin('#ff8f9d', '#d9434f'), INK, 3.8) + L('M0 -112 L-44 -204 M0 -112 V-202 M0 -112 L44 -204', '#8f2f3f', 3), piv=(0, 20), cyc=2)
	who = chara(270, 250, 1.02, r=12, hair='teal', bangs='swept', back='pony', eye='blue', face='tight', mou='teeth', brow='sad', top='raincoat', c='#ffd34f', c2='#ffffff', bobs=2, bob=5, legs=leg(-1, (-70, 408), '#5a5fa0', '#e0484f', toe=1) + leg(1, (20, 414), '#5a5fa0', '#e0484f', toe=1), right=A([(100, 50), (106, 40), (100, 50)], hold=G(umb, 0, 0, 1, 24), cyc=2), left=A((70, 90)), behind=M('r', [-8, 8, -8], P('M-40 104 C-90 96 -120 120 -176 100 C-160 122 -170 134 -186 146 C-130 158 -90 138 -40 134 Z', '#e0484f', INK, 3.6), piv=(-40, 118), cyc=3))
	swirl = ''.join(fly(L('M0 0 H150 C200 0 200 -50 160 -50 C130 -50 130 -20 154 -20', '#ffffff', 7, .8), (640, y), (-260, y + 20), p) for y, p in ((130, 0), (300, .35), (460, .7)))
	return sky('storm', None, [(120, 90, 1.2), (430, 60, 1.3)]) + hills(500, '#5a8a6a') + G(M('r', [-14, -8, -14], tree(0, 0, 1.3, '#4f9a6a', sway=6), cyc=2), 540, 540) + tufts(520, '#3f6f58') + speed('#dfe6ff', .55, 16, 2) + who + swirl + ''.join(fly(spin(LEAF, 0, 0, 2), (640, y), (-60, y + d), p) for y, d, p in ((80, 200, .1), (220, 160, .5), (380, 120, .8), (520, -60, .3), (180, 300, .65))) + veil(o=.3)


@scene(4)
def harmonizing():
	def singer(x, y, s, m, ph, **kw):
		return chara(x, y, s, face='closed', brow='up', talk=(m, 2), bob=5, bobs=2, nod=5, top='robe', c2='#ffffff', c3='#ffd34f', left=A((-26, 168), grip='flat'), right=A((26, 168), grip='flat'), **kw)
	waves = ''.join(M('t', [(-20 + i * 9, 0), (20 - i * 9, 0), (-20 + i * 9, 0)], L(f'M-40 {90 + i * 15} C80 {40 + i * 15} 180 {150 + i * 13} 300 {96 + i * 14} S520 {50 + i * 15} 640 {110 + i * 14}', c, 5, .9)) for i, c in enumerate(('#ff8fb0', '#ffd34f', '#8ee07a', '#7fd0ff', '#c98fff')))
	return R(0, 0, 600, 600, lin('#4a3f9a', '#c97ab0', '#ffc9a0')) + ''.join(P(f'M{x - 40} 600 V260 Q{x} 180 {x + 40} 260 V600 Z', lin(c, '#fff3c9'), '#5a3f7a', 5, .75) for x, c in ((80, '#7fb3ff'), (300, '#ff8fc4'), (520, '#8fe0c0'))) + waves + ''.join(fly(note(0, 0, 1.2, c, i % 2 == 0), (-50, 120 + i * 10), (650, 140 - i * 12), i / 4) for i, c in enumerate(('#ff8fb0', '#ffd34f', '#8ff0ff', '#b0ff9a'))) + singer(130, 330, .98, ('o', 'open', 'o', 'smile'), 0, hair='red', back='long', bangs='swept', c='#5b8fe0') + singer(470, 330, .98, ('open', 'o', 'smile', 'o'), .3, hair='navy', back='bob', bangs='side', c='#58b58c') + singer(300, 360, 1.1, ('open', 'o', 'open', 'smile'), .1, hair='blond', back='twin', bangs='blunt', c='#b04a8a') + veil(o=.25)


@scene(2)
def hashing():
	box = lambda c: R(-34, -68, 68, 68, lin(lt(c, .3), c), INK, 3.6, r=10) + G(L(GLYPHS['#'], '#ffffff', 8), 0, -34, 1.05)
	mach = P('M180 130 H420 L370 220 H230 Z', lin('#d9dcf0', '#9a96b8'), INK, 3.8) + R(170, 216, 260, 180, lin('#ff9d8a', '#d9505f'), INK, 3.8, r=22) + R(200, 240, 200, 74, '#2d2440', INK, 3.6, r=12) + flip(*[G(''.join(L(GLYPHS[g], '#8effb0', 7).join(('<g transform="translate(%d 0) scale(.8)">' % (i * 52 - 52), '</g>')) for i, g in enumerate(t)), 300, 277) for t in (('#', '0', '1'), ('1', '#', 'x'), ('0', '1', '#'), ('x', '0', '#'))], cyc=2) + gear(224, 356, 26, '#ffd34f', 2, 7) + gear(272, 356, 20, '#8fd0ff', -2, 7) + R(340, 336, 120, 74, '#6a6488', INK, 3.8, r=10)
	paper = fly(R(-30, -38, 60, 76, '#ffffff', INK, 3.4, r=4) + L('M-18 -20 H18 M-18 -6 H18 M-18 8 H18 M-18 22 H6', '#b9bfd6', 5), (300, -50), (300, 190), 0, 2)
	out = ''.join(fly(box(c), (400, 470), (720, 470), i / 4) for i, c in enumerate(('#ff8fb0', '#5fb8f0', '#ffb03f', '#8ec46c')))
	belt = R(330, 470, 290, 34, '#5a5478', INK, 3.8, r=16) + ''.join(spin(C(x, 487, 10, '#c9cbe0', INK, 3) + L(f'M{x} 480 V494', INK, 3), x, 487, 2) for x in (360, 430, 500, 570))
	who = chara(110, 330, .92, hair='blond', bangs='boy', back='boy', eye='teal', face='star', mou='grin', top='overalls', c='#5b8fe0', c2='#ffffff', extra=cap_('#ffb03f', '#d98a2f'), look=.9, right=A([(104, 60), (108, 110), (104, 60)], cyc=2, hold=''), left=A((-60, 196)), bobs=2)
	return room('#cfe3f5', '#8a86b0', 504) + paper + clip(out, 'M462 380 H610 V480 H462 Z') + belt + M('t', [(0, 0), (4, -3), (-4, 3), (0, 0)], mach, cyc=6, ease=False) + L('M176 330 H150', INK, 17) + M('r', [-20, 24, -20], L('M196 330 L166 262', INK, 15) + L('M196 330 L166 262', '#d9dcf0', 8) + C(166, 258, 15, '#e0484f', INK, 3.6), piv=(196, 330), cyc=2) + who + steam(400, 200, .9, 3) + R(0, 540, 600, 70, '#7a76a0') + veil(o=.2)


@scene(4)
def hatching():
	nest = P('M110 470 C130 560 220 580 300 580 C380 580 470 560 490 470 Q300 520 110 470 Z', lin('#c98a52', '#8a5a34'), INK, 3.8) + L('M130 490 L200 540 M170 484 L260 560 M230 500 L330 560 M300 500 L400 556 M370 500 L450 530 M460 484 L380 540 M400 494 L300 560 M330 500 L210 552', '#6b4226', 4)
	crack = [L('M224 380 L250 360 L270 384 L300 356 L330 384 L352 362 L376 380', INK, 5)]
	low = P('M212 392 L250 368 L272 394 L300 366 L330 394 L354 370 L388 392 C396 460 360 510 300 510 C240 510 204 460 212 392 Z', lin('#fffdf5', '#e8dcc9'), INK, 3.8) + ''.join(C(x, y, r, '#8fd0c0') for x, y, r in ((250, 440, 11), (340, 460, 14), (300, 486, 8), (360, 410, 8)))
	top = P('M212 392 L250 368 L272 394 L300 366 L330 394 L354 370 L388 392 C384 310 340 250 300 250 C260 250 216 310 212 392 Z', lin('#ffffff', '#f5ecd9'), INK, 3.8) + ''.join(C(x, y, r, '#8fd0c0') for x, y, r in ((270, 320, 12), (330, 340, 9), (310, 286, 8))) + L('M256 300 Q266 280 284 272', '#ffffff', 8)
	t = [0, .4, .48, .56, .94, 1]
	lidm = M('t', [(0, 0), (0, 0), (20, -96), (70, -30), (70, -30), (0, 0)], M('r', [0, 0, 22, 58, 58, 0], top, piv=(330, 380), times=t), times=t)
	chick_ = M('t', [0, 0, -132, -114, -114, 0], G(show(chick(0, 0, 1.75, kind='happy', hop=0), (.4, .96)), 300, 520), times=t)
	wob = lambda b: M('r', [0, 0, -7, 7, -7, 7, 0, 0, 0], b, piv=(300, 510), times=[0, .06, .1, .16, .22, .28, .34, .5, 1])
	return sky('dawn', (300, 330, 120), [(90, 150, .8), (520, 190, .8)]) + L('M-10 540 C160 500 440 600 610 530', INK, 38) + L('M-10 540 C160 500 440 600 610 530', '#a8683c', 30) + P('M60 520 q-40 -50 0 -80 q34 30 0 80 Z M540 530 q50 -40 40 -90 q-50 20 -40 90 Z', '#6cc46c', INK, 3.4) + nest.replace('#c98a52', '#a8743f') + chick_ + wob(low) + lidm + show(crack[0], (.14, .4)) + P('M130 484 Q300 540 470 484 Q470 540 300 580 Q130 540 130 484 Z', lin('#d99a5f', '#8a5a34'), INK, 3.8) + L('M150 508 L220 550 M210 520 L300 566 M290 526 L380 556 M370 520 L440 520 M430 506 L340 562', '#6b4226', 4) + show(focus('#ffffff', 300, 400, 190) + sparkles((160, 280, 1.7), (450, 260, 1.8), (120, 420, 1.1), cyc=4), (.42, .7)) + show(heart(190, 200, 1.4) + heart(420, 160, 1.1), (.6, .95))


def sheep(x, y, s=1, sx=1, ph=0, hop=16):
	b = L('M-26 -14 V8 M-10 -10 V12 M14 -10 V12 M28 -14 V8', INK, 11) + P('M-50 -30 C-70 -40 -60 -70 -40 -66 C-40 -90 -8 -94 2 -78 C20 -94 48 -84 46 -64 C66 -60 66 -34 48 -28 C48 -8 18 -4 8 -14 C-6 0 -34 -2 -34 -16 C-46 -14 -56 -20 -50 -30 Z', lin('#ffffff', '#e3e0f2'), INK, 3.6)
	b += P('M34 -84 C34 -100 78 -100 80 -78 C82 -56 70 -40 58 -40 C44 -40 34 -60 34 -84 Z', '#5a4a6a', INK, 3.4) + P('M34 -80 C16 -90 12 -74 34 -68 Z M80 -80 C98 -90 102 -74 80 -68 Z', '#5a4a6a', INK, 3) + C(48, -72, 5, '#ffffff') + C(68, -72, 5, '#ffffff') + C(49, -72, 2.6, INK) + C(69, -72, 2.6, INK) + P('M32 -92 C32 -112 54 -114 58 -102 C66 -112 86 -106 80 -90 C66 -82 44 -82 32 -92 Z', '#ffffff', INK, 3.2)
	return G(M('t', [0, -hop, 0], M('r', [-4, 4, -4], b, cyc=3), cyc=3, ph=ph), x, y, s, sx=sx if sx != 1 else None)


@scene(3)
def herding():
	crook = L('M0 200 V-110 C0 -160 56 -160 52 -112', INK, 14) + L('M0 200 V-110 C0 -160 56 -160 52 -112', '#c98a52', 7)
	who = chara(160, 190, .92, hair='brown', bangs='swept', back='twin', eye='green', face='happy', mou='shout', top='kimono', c='#7fb3f0', c3='#e0484f', extra=strawhat(), look=.7, legs=stand('#fff1dc', '#8a5540'), right=A([(100, 116), (106, 96), (100, 116)], hold=G(crook, 0, 0, .9), cyc=3), left=A((-104, 60), grip='open'))
	dog = G(M('t', [0, -14, 0], L('M-30 -20 L-46 8 M-16 -18 L-6 10 M18 -18 L6 10 M32 -20 L48 6', INK, 13) + L('M-30 -20 L-46 8 M-16 -18 L-6 10 M18 -18 L6 10 M32 -20 L48 6', '#ffffff', 7) + P('M-44 -30 C-44 -54 36 -54 42 -34 C42 -12 -40 -10 -44 -30 Z', '#5a4a6a', INK, 3.4) + P('M-42 -36 C-70 -50 -74 -70 -66 -78 C-56 -60 -40 -56 -36 -44 Z', '#ffffff', INK, 3.2) + P('M28 -60 L24 -88 L44 -76 L64 -88 L64 -58 C64 -36 30 -34 28 -60 Z', '#5a4a6a', INK, 3.4) + P('M40 -76 L50 -76 L54 -42 H36 Z', '#ffffff') + C(38, -62, 4, INK) + C(56, -62, 4, INK) + E(47, -48, 5, 4, INK), cyc=6), 0, 0)
	run_ = lambda y, s, p: fly(sheep(0, 0, s, ph=p), (250, y), (720, y - 20), p)
	return field(y=430, c='#8fdc78') + run_(440, .75, .1) + run_(446, .75, .6) + who + run_(510, 1, .35) + run_(516, 1, .85) + fly(G(dog, 0, 0, 1.1), (200, 580), (700, 560), .15) + run_(585, 1.2, .55) + tufts(560, '#4fa85a', 5, 3) + L('M250 150 l30 -14 M254 180 h34', '#ffffff', 7) + veil(o=.12)


@scene(2)
def honking():
	t = [0, .12, .2, .4, .5, 1]
	neck = [(0, 0), (0, 0), (-26, 10), (-26, 10), (0, 0), (0, 0)]
	closed = P('M150 -250 L84 -236 L150 -222 Z', '#ff9d3f', INK, 3.6)
	open_ = P('M150 -256 L70 -280 L146 -236 Z', '#ff9d3f', INK, 3.6) + P('M148 -232 L80 -206 L152 -218 Z', '#f0803a', INK, 3.6) + P('M148 -240 L104 -250 L146 -232 Z', '#c23b55')
	honk = ((.2, .4), (.55, .72), (.76, .92))
	quiet = ((0, .2), (.4, .55), (.72, .76), (.92, 1))
	hd = P('M196 -60 C176 -120 160 -170 150 -216 C146 -272 210 -290 226 -244 C236 -190 236 -130 260 -80 Z', lin('#ffffff', '#e8ecf8'), INK, 3.8) + show(E(178, -246, 8, 11, INK) + C(175, -250, 3.6, '#ffffff'), *quiet) + show(L('M166 -256 l18 8 l-18 8', INK, 5), *honk) + E(194, -228, 9, 6, '#ff8f8f', o=.6) + show(closed, *quiet) + show(open_, *honk) + L('M160 -266 L190 -262', INK, 5)
	body = P('M180 -70 C200 -120 300 -130 380 -84 C400 -100 430 -112 452 -106 C436 -40 400 20 300 24 C220 24 170 -10 180 -70 Z', lin('#ffffff', '#d6dcf0'), INK, 3.8) + M('r', [0, -16, 0], P('M250 -70 C290 -100 370 -80 400 -40 C360 -10 290 -6 250 -30 Z', '#eef1fb', INK, 3.6) + L('M300 -30 Q340 -30 372 -44 M290 -48 Q340 -50 380 -58', '#b9bfd6', 3), piv=(260, -50), cyc=4) + L('M270 22 V60 M320 22 V60', INK, 15) + L('M270 22 V60 M320 22 V60', '#ff9d3f', 8) + P('M240 70 L272 50 L296 70 Z M290 70 L322 50 L346 70 Z', '#ff9d3f', INK, 3.4)
	arcs = ''.join(L(f'M{100 - i * 34} {-300 - i * 14} Q{60 - i * 40} -244 {100 - i * 34} {-190 + i * 14}', c, 12 - i) for i, c in enumerate(('#ff4f5e', '#ffb03f', '#ffd34f')))
	arcs = L('M100 -300 Q60 -244 100 -190 M66 -314 Q20 -244 66 -176 M32 -328 Q-20 -244 32 -162', INK, 19) + arcs
	goose = body + M('t', neck, hd, times=t)
	return sky('day', None, [(480, 90, .9)]) + hills(420, '#8fd08a') + R(0, 470, 600, 140, lin('#ffe0b8', '#e0b080')) + show(focus('#ffffff', 300, 250, 200), *honk) + shade(360, 556, 150) + G(M('t', [0, -8, 0], goose, cyc=4), 60, 480) + show(shake(G(arcs, 60, 480), 5, 12) + pop(glyph('!', 60, 96, 1.8, '#ff6f91'), 60, 96, 8) + pop(glyph('!', 108, 80, 1.5, '#ff6f91'), 108, 80, 8), *honk) + tufts(560, '#6cb46c', 5)


@scene(1)
def hullaballooing():
	mega = P('M-6 -14 L70 -44 V44 L-6 14 Z', '#ff6f4f', INK, 3.6) + R(-28, -14, 24, 28, '#ffffff', INK, 3.4, r=5) + E(70, 0, 11, 44, '#ffd1c4', INK, 3.4)
	pan = L('M0 10 V-24', INK, 15) + L('M0 10 V-24', '#8a5540', 8) + C(0, -58, 38, lin('#d9dcf0', '#8a86a8'), INK, 3.6)
	mob = lambda x, y, s, ph, **kw: chara(x, y, s, bobs=2, bob=20, nod=8, blink=False, **kw)
	crowd = mob(100, 340, .78, 0, hair='blue', bangs='boy', back='boy', spiky=True, face='tight', mou='shout', c='#ff9d4f', left=A([(-104, 20), (-114, 50), (-104, 20)], grip='open', cyc=2), right=A([(104, 50), (96, 10), (104, 50)], hold=pan, cyc=4)) + mob(505, 340, .78, .3, hair='green', bangs='side', back='pony', face='happy', mou='shout', c='#8f6bd1', left=A([(-104, 20), (-114, 50), (-104, 20)], cyc=2), right=A([(104, 50), (112, 10), (104, 50)], grip='open', cyc=2))
	who = chara(300, 290, 1.25, hair='red', bangs='swept', back='twin', face='tight', mou='shout', brow='angry', top='tee', c='#5fc4a8', bobs=2, bob=14, nod=5, blink=False, right=A([(104, 60), (108, 44), (104, 60)], hold=G(mega, 0, 0, .9, -24), cyc=2), left=A([(-110, 40), (-114, 6), (-110, 40)], cyc=2))
	return rays('#ffd34f', '#ff9d4f', 300, 300, 14, 2) + focus('#ffffff', 300, 300, 230) + crowd + who + pop(glyph('!', 70, 90, 1.7, '#ff6f91'), 70, 90, 3) + pop(glyph('!', 120, 74, 1.4, '#5fc4ff'), 120, 74, 3, .3) + burst(520, 110, 64, cyc=3) + note(250, 80, 1.6, '#8f6bd1', True) + confetti(14)


@scene(1)
def hyperspacing():
	streak = lambda seed: P(''.join(f'M{n(300 + r * math.cos(a))} {n(240 + r * math.sin(a))} L{n(300 + r * 1.9 * math.cos(a - .012))} {n(240 + r * 1.9 * math.sin(a - .012))} L{n(300 + r * 1.9 * math.cos(a + .012))} {n(240 + r * 1.9 * math.sin(a + .012))} Z ' for i in range(26) for a, r in ((2 * math.pi * (i + seed * .4) / 26 + (i * 7 % 5) * .03, 60 + (i * 37 + seed * 11) % 70),)), ('#ffffff', '#8ff0ff', '#ff9df0')[seed])
	tunnel = ''.join(G(M('s', [.15, 6], streak(k), piv=(0, 0), ph=k / 3, ease=False).replace('<g transform="translate(0 0)">', '<g>') if False else M('s', [.15, 6], G(streak(k), -300, -240), ph=k / 3, ease=False), 300, 240) for k in range(3))
	who, arms = chara(300, 250, 1.15, hair='silver', bangs='swept', back='bob', eye='teal', face='star', mou='grin', brow='firm', top='space', c='#ffffff', c2='#5a6fc0', extra=headphones('#5fd0ff'), split=True, bobs=4, bob=3, left=A([(-70, 158), (-74, 154), (-70, 158)], cyc=4), right=A([(70, 158), (74, 154), (70, 158)], cyc=4))
	dash = P('M-10 610 V500 C120 440 480 440 610 500 V610 Z', lin('#5a5f9a', '#2a2a5a'), INK, 3.8) + P('M200 470 L220 540 H380 L400 470 Q300 452 200 470 Z', '#1b1a40', INK, 3.6) + flip(L('M232 510 L262 490 L290 520 L320 486 L350 510 L374 498', '#8effb0', 5), L('M232 500 L262 520 L290 490 L320 516 L350 488 L374 508', '#8effb0', 5), cyc=3) + ''.join(M('s', [.7, 1.2, .7], C(x, y, 11, c, INK, 3), piv=(x, y), cyc=2, ph=x % 5 / 5) for x, y, c in ((70, 530, '#ff6f6f'), (110, 516, '#ffd34f'), (150, 504, '#8ee07a'), (530, 530, '#ff6f6f'), (490, 516, '#5fc4ff'), (450, 504, '#ffd34f'))) + ''.join(L(f'M{x} 470 V426', INK, 14) + C(x, 424, 14, '#ff6f6f', INK, 3.6) for x in (212, 388))
	frame = P('M-10 -10 H610 V610 H-10 Z M40 90 C40 40 80 30 130 30 H470 C520 30 560 40 560 90 L590 480 H10 Z', '#3a3f7a', INK, 3.8).replace('<path', '<path fill-rule="evenodd"')
	return R(0, 0, 600, 600, rad('#c9f0ff', '#3f5fe0', '#120f3a', cy=.4, r=.7)) + tunnel + glow(300, 240, 150, '#ffffff', 1, .3, 3) + frame + shake(who, 3, 4) + dash + shake(arms, 3, 4) + veil(o=.4)

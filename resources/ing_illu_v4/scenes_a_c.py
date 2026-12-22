"""The scenes of the verbs from Accomplishing to Cultivating."""
from kit import *


@scene(3)
def accomplishing():
	peak = P('M-40 620 L170 420 L240 440 L300 372 L372 436 L430 424 L650 620 Z', lin('#8d86b8', '#4d4684'), INK, 3.8) + P('M300 372 L372 436 L344 470 L318 440 L296 476 L262 436 L240 440 Z', '#ffffff') + P('M372 436 L430 424 L650 620 H470 Z', '#3b2f6b', o=.4)
	cloth = lambda k: P(f'M0 -150 C30 {-166 + k} 60 {-134 - k} 104 {-150 + k} L104 {-84 + k} C60 {-68 - k} 30 {-100 + k} 0 -84 Z', '#ff9d3f', INK, 3.6) + L('M32 -118 L48 -100 L78 -136', '#ffffff', 11)
	flag = L('M0 40 V-154', INK, 11) + L('M0 40 V-154', '#d9a066', 5) + flip(cloth(0), cloth(9), cloth(-6), cyc=3)
	hero = chara(300, 160, .72, hair='orange', bangs='boy', back='boy', spiky=True, eye='amber', face='happy', mou='open', c='#5b8fe0', legs=stand('#3f4c86', w=34),
		right=A([(96, 2), (102, -14), (96, 2)], hold=flag), left=A((-62, 208)), bob=3)
	return sky('dawn', (300, 330, 60), [(90, 300, .9), (520, 250, .8)]) + _sunrise() + peak + hero + confetti() + veil(o=.22)


def _sunrise():
	d = ''.join(f'M300 330 L{n(300 + 600 * math.cos(math.radians(a)))} {n(330 + 600 * math.sin(math.radians(a)))} L{n(300 + 600 * math.cos(math.radians(a + 9)))} {n(330 + 600 * math.sin(math.radians(a + 9)))} Z ' for a in range(0, 360, 20))
	return M('r', [0, 20], P(d, '#fff6c9', o=.28), piv=(300, 330), ease=False)


@scene(3)
def actioning():
	board = R(40, 60, 270, 400, '#ffffff', INK, 3.8, r=14) + R(110, 42, 130, 34, '#ffb03f', INK, 3.6, r=10)
	for i in range(4):
		y = 120 + i * 84
		board += R(66, y, 44, 44, '#eef1ff', INK, 3.4, r=8) + L(f'M130 {y + 14} H{280 - i * 14} M130 {y + 32} H{240 + i * 8}', '#b9bfd6', 7)
		tick = L(f'M74 {y + 20} L88 {y + 36} L114 {y - 2}', INK, 15) + L(f'M74 {y + 20} L88 {y + 36} L114 {y - 2}', '#3fc47c', 9)
		board += show(tick, (.12 + i * .2, 1)) + show(burst(92, y + 20, 46, cyc=1), (.12 + i * .2, .18 + i * .2))
	pts = [(-122, 0), (-122, 0), (-126, 44), (-126, 78), (-122, 108), (-122, 0)]
	who = chara(440, 270, 1.15, hair='navy', bangs='side', back='pony', eye='teal', face='fierce', mou='grin', brow='firm', top='blazer', c='#4a56a8', look=-.8,
		left=A(pts, grip='point', times=[0, .12, .32, .52, .72, 1]), right=A((62, 196)))
	return rays('#ffd76e', '#ffc04a') + speed(o=.4) + board + who + veil(o=.2)


@scene(4)
def actualizing():
	idea = L(starpath(0, 0, 62), '#8f7fd8', 5).replace('stroke-width="5"', 'stroke-width="5" stroke-dasharray="12 11"')
	real = star(0, 0, 66, lin('#fff3a6', '#ffb03f'), w=3.8) + mug(0, 0, 1.2, 'happy')
	sky_ = pastel('#c9b8ff', '#ffe3ef', 'stars')
	who = chara(300, 330, 1.2, hair='purple', bangs='part', back='long', eye='violet', face='star', mou='open', brow='up', top='dress', c='#fff1dc', left=A((-112, 62), grip='open'), right=A((112, 62), grip='open'))
	magic = show(bubble(300, 110, 1.35, '', True) + G(spin(idea, 0, 0, .2), 300, 105), (0, .42)) + show(burst(300, 120, 150, cyc=6), (.42, .52))
	return sky_ + glow(300, 130, 230, '#ffffff', .8) + who + magic + show(glow(300, 120, 170, '#ffe98a') + G(M('t', [0, 12, 0], real, cyc=2), 300, 115) + sparkles((190, 70, 1), (410, 90, 1.2), (400, 190, .8), cyc=3), (.52, 1))


@scene(4)
def architecting():
	paper = P('M90 470 L150 380 H450 L510 470 Z', lin('#3f7fd8', '#2a5cb0'), INK, 3.8) + L('M130 440 H470 M144 414 H456 M200 384 L176 466 M300 384 V466 M400 384 L424 466', '#9fd0ff', 2, .7)
	line = lambda d: L(d, '#3fb8ff', 15, .45) + L(d, '#e8fbff', 5)
	house = [line('M210 420 H390 L372 444 H228 Z'), line('M216 420 V330 H384 V420 M300 420 V372 H330 V420'), line('M196 330 L300 252 L404 330 Z'), line('M238 384 V354 H270 V384 Z M348 354 h22 v30 h-22 Z M350 292 V262 H370 V306')]
	who = chara(300, 200, 1.1, hair='black', bangs='side', back='boy', eye='blue', face='calm', mou='smile', top='shirt', c='#3a3468', extra=glasses(), left=A([(-118, 110), (-110, 84), (-118, 110)], grip='open'), right=A([(118, 84), (110, 110), (118, 84)], grip='point'))
	return room('#5a5a9a', '#3f3a78', 440, (40, 50, 150, 170), out='night') + R(0, 0, 600, 600, '#1b1a50', o=.35) + who + R(-10, 372, 620, 240, lin('#e0a070', '#a8643f'), INK, 3.8) + paper + glow(300, 350, 190, '#8ff0ff', .55) + ''.join(show(M('t', [0, -5, 0], h, cyc=2), (.06 + i * .16, .96)) for i, h in enumerate(house)) + sparkles((190, 300, .8), (420, 270, 1)) + veil(o=.3)


@scene(3)
def baking():
	loaf = M('s', [(1, .5), (1.02, 1), (1.04, 1.12), (1, .5)], P('M-84 0 C-104 -30 -90 -64 -56 -62 C-46 -84 -10 -84 0 -68 C12 -86 50 -84 58 -62 C92 -64 104 -30 84 0 Z', lin('#ffc87a', '#d98238'), INK, 3.6) + L('M-44 -48 q10 12 4 26 M2 -54 q10 14 4 30 M46 -48 q10 12 4 26', '#fff1cf', 6), times=[0, .55, .85, 1])
	oven = R(330, 200, 240, 330, lin('#f2f2fa', '#c5c4dc'), INK, 3.8, r=16) + R(350, 280, 200, 170, '#4a2333', INK, 3.8, r=12) + R(362, 292, 176, 146, rad('#ffd34f', '#ff7a2f'), r=6) + glow(450, 370, 90, '#fff3a6', .8, .2, 2) + L('M362 414 H538 M362 424 H538', '#7a3a2f', 4) + G(loaf, 450, 412, .82) + L('M362 330 L420 292', '#ffffff', 8, .5) + R(370, 250, 160, 14, '#8a86a8', INK, 3.2, r=7) + ''.join(C(x, 226, 9, '#ff8f6b', INK, 3) for x in (370, 400, 530))
	who = chara(180, 280, 1.2, hair='brown', bangs='swept', back='bun', eye='green', face='star', mou='open', top='apron', c='#ffb3a0', c2='#ffffff', look=1, tilt=6, left=A((-22, 128), grip='flat'), right=A((20, 122), grip='flat'))
	return kitchen(window=(60, 60, 1, 1)) + oven + glow(450, 370, 230, '#ffb347', .45) + who + steam(450, 200, 1.1) + heart(318, 130, 1.1) + veil(o=.25)


@scene(3)
def beaming():
	who = chara(300, 330, 1.75, hair='blond', bangs='swept', back='twin', eye='amber', face='happy', mou='open', top='sailor', c='#ffffff', c2='#5b8fe0', c3='#ff6f91', tilt=-3, nod=3)
	return rays('#ffe27a', '#ffd04a', 300, 320, 16, 1) + glow(300, 300, 330, '#ffffff', .9, .15, 2) + who + sparkles((90, 120, 1.6), (510, 100, 1.9), (70, 330, 1), (540, 300, 1.2), (440, 50, .9), (170, 50, 1), cyc=2) + glow(300, 300, 300, '#fff6c9', .25, .15, 2)


@scene(3)
def beboppin():
	sax = L('M-6 -34 C14 -30 10 20 14 60 C18 100 62 104 66 62 L74 34', INK, 25) + L('M-6 -34 C14 -30 10 20 14 60 C18 100 62 104 66 62 L74 34', '#f2b134', 17) + P('M54 44 L98 22 L82 66 Z', '#ffd76e', INK, 3.4) + ''.join(C(11 + i, 0 + i * 19, 5, '#fff3b0', INK, 2.4) for i in range(4))
	who = chara(290, 180, .92, hair='black', bangs='side', back='bob', face='closed', mou='o', top='suit', c='#6a4bb8', c3='#ff6f91', legs=stand('#3b3350'), tilt=-8, nod=5, bobs=2, bob=9,
		extra=P('M-92 -50 C-84 -112 70 -120 88 -62 C60 -46 -60 -34 -92 -50 Z', '#d9434f', INK, 3.6) + L('M0 -104 v-10', INK, 7) + '', over=G(sax, 4, 100, 1.1) + G(hand('fist'), 0, 122, 1.1, -70) + G(hand('fist'), 46, 170, 1.1, 80, sx=-1), left=A((-24, 136), grip='none'), right=A((66, 176), grip='none'))
	return stage('#2a2260', ((160, '#ffb03f'), (470, '#ff6fb0'))) + shade(290, 575, 110) + M('r', [-3, 3, -3], who, piv=(290, 560), cyc=2) + note(96, 200, 1.7, '#ffd34f') + note(500, 160, 1.9, '#7fd0ff', True, .3) + note(520, 340, 1.4, '#ff8fc4', ph=.6) + veil(o=.4)


@scene(4)
def befuddling():
	swirl = 'M300 300 ' + ' '.join(f'L{n(300 + a * 1.15 * math.cos(a / 26))} {n(300 + a * 1.15 * math.sin(a / 26))}' for a in range(0, 420, 5))
	who = chara(300, 290, 1.4, hair='teal', bangs='boy', back='bob', face='spiral', mou='wavy', brow='sad', top='hoodie', c='#ff9d4f', left=A((-108, 34), grip='open'), right=A((108, 34), grip='open'), nod=7, over=sweat(98, -50, 1.2, 2))
	orbit = ''.join(M('t', [(210 * math.cos(2 * math.pi * (k / 24 + i / 5)), 46 * math.sin(2 * math.pi * (k / 24 + i / 5))) for k in range(25)], glyph('?', 300, 96, 1.1, c), ease=False) for i, c in enumerate(('#ffd34f', '#ff8fc4', '#8ff0ff', '#b0ff9a', '#ffb07a')))
	return R(0, 0, 600, 600, rad('#c9a8f5', '#7a5fd3', r=.7)) + spin(L(swirl, '#ffffff', 26, .28), 300, 300) + who + orbit + veil(o=.25)


@scene(2)
def billowing():
	def sheet(k):
		w = lambda x: 26 * math.sin(k * math.pi / 2 + x / 60)
		edge = ' '.join(f'L{x + 18} {n(350 + w(x))}' for x in range(330, -1, -30))
		return P(f'M20 150 L350 150 L{n(366 + w(300) * .4)} {n(350 + w(330))} {edge} Z', lin('#ffffff', '#dfe6fb'), INK, 3.8) + ''.join(P(f'M{x} 152 C{n(x + w(x) * .5)} 220 {n(x - 14 + w(x))} 280 {n(x + w(x))} {n(346 + w(x))} L{n(x + 24 + w(x))} {n(346 + w(x))} C{x + 20} 280 {x + 26} 220 {x + 10} 152 Z', '#b9c8f0', o=.6) for x in (90, 180, 270)) + ''.join(R(x, 138, 12, 28, '#ffb03f', INK, 3, r=4) for x in (46, 180, 312))
	who = chara(440, 250, 1.0, hair='brown', bangs='swept', back='long', eye='green', face='happy', mou='open', top='tee', c='#fff1dc', short=True, legs=stand('x', bare=True), low=skirt('#5b8fe0', 7, 20), left=A([(-124, 10), (-118, -6), (-124, 10)], grip='open'), right=A((70, -30), grip='open'), tilt=5)
	return field(y=460) + L('M-10 142 Q300 162 610 140', INK, 5) + speed(o=.55, k=10, cyc=1, left=False) + flip(*map(sheet, range(4)), cyc=2) + who + fall(LEAF, 5, 1, drift=200)


@scene(4)
def blanching():
	broc = lambda: G(P('M-8 18 L-6 0 H6 L8 18 Z', '#9fe07a', INK, 3) + P('M-26 0 C-36 -18 -14 -34 0 -26 C14 -36 38 -18 26 0 C14 8 -14 8 -26 0 Z', '#3fae5a', INK, 3.2), 0, 30)
	scoop = L('M0 6 L0 -60', INK, 10) + L('M0 6 L0 -60', '#c9cbe0', 5) + broc() + P('M-34 34 Q0 74 34 34 Z', '#c9cbe0', INK, 3.4)
	body, arms = chara(300, 200, 1.12, hair='black', bangs='blunt', back='bun', eye='green', mou='o', brow='up', face='open', top='chef', c='#ffffff', c3='#58b58c', split=True, look=-.4,
		right=A([(-60, 128), (-60, 128), (-50, 100), (74, 96), (84, 122), (84, 122), (20, 104), (-60, 128)], hold=scoop, times=[0, .18, .32, .5, .62, .74, .88, 1]))
	ice = ''.join(G(R(-15, -15, 30, 30, '#e8fbff', '#7fc4e8', 3, r=5) + L('M-8 -6 h8', '#ffffff', 4), x, y, 1, r) for x, y, r in ((400, 420, 20), (470, 416, -14), (436, 410, 40)))
	return kitchen() + body + table(500, '#a9b4d6') + pot(180, 540, 1, '#ff8f6b', '#d6f3ff') + bubbles(180, 450, 4, -50) + bowl(440, 540, 1.1, '#5b8fe0', '#bfeaff') + ice + arms + steam(170, 420) + show(burst(436, 420, 50, '#ffffff', '#8fd8ff', cyc=8), (.62, .68)) + veil(o=.22)


@scene(3)
def bloviating():
	words = L('M-46 -14 q12 -12 24 0 t24 0 t24 0 t20 0 M-40 8 q12 -12 24 0 t24 0 t24 0', '#a59cc4', 6)
	who = chara(210, 270, 1.15, hair='silver', bangs='part', back='boy', eye='brown', face='closed', brow='up', top='suit', c='#6a4a8a', c3='#ffd34f', talk=(('shout', 'open', 'grin', 'shout', 'o'), 2), tilt=-7, look=.5, nod=4,
		extra=P('M0 46 C-12 38 -34 40 -40 54 C-28 52 -14 58 0 50 C14 58 28 52 40 54 C34 40 12 38 0 46 Z', '#8d93b5', INK, 3), left=A((-50, 190)), right=A([(104, 20), (112, -14), (104, 20)], grip='point', cyc=2))
	puffs = ''.join(G(M('s', [.15, 1, 1.1, 1.1, .15], bubble(0, 0, 1, words), times=[0, .35, .8, .95, 1], ph=i / 3), x, y, s) for i, (x, y, s) in enumerate(((440, 120, 1.25), (470, 300, 1.05), (240, 70, .75))))
	return library(y=None) + who + R(60, 440, 300, 180, lin('#c98455', '#8a5540'), INK, 3.8, r=8) + R(40, 420, 340, 30, '#e0a070', INK, 3.8, r=6) + star(210, 520, 34) + puffs + veil(o=.25)


@scene(2)
def boogieing():
	ball = G(L('M300 -10 V40', INK, 5) + C(300, 90, 54, rad('#ffffff', '#8f9be0', cx=.35, cy=.3, r=.8), INK, 3.8) + _mirrors(), 100, -14)
	floor = ''.join(flip(P(f'M{x} {y} L{x + 100} {y} L{x + 100 + (x - 200) * .16} {y + 50} L{x + (x - 300) * .16} {y + 50} Z', a), P(f'M{x} {y} L{x + 100} {y} L{x + 100 + (x - 200) * .16} {y + 50} L{x + (x - 300) * .16} {y + 50} Z', b), cyc=2) for y in (480, 540) for x, a, b in ((0, '#ff5fa2', '#5fd0ff'), (100, '#5fd0ff', '#ffd34f'), (200, '#ffd34f', '#ff5fa2'), (300, '#8ee07a', '#ff9d3f'), (400, '#ff5fa2', '#8ee07a'), (500, '#ff9d3f', '#5fd0ff')))
	who = chara(300, 200, .86, hair='pink', bangs='side', back='pony', eye='teal', face='wink', mou='open', top='jacket', c='#ffd34f', c2='#7a5fd3', bobs=4, bob=10, nod=6,
		legs=leg(-1, [(-50, 414), (-20, 414), (-50, 414)], '#7a5fd3', cyc=2) + leg(1, [(26, 414), (76, 400), (26, 414)], '#7a5fd3', cyc=2), right=A([(90, -4), (10, 190), (90, -4)], grip='point', cyc=2), left=A([(-60, 190), (-100, 150), (-60, 190)], cyc=2))
	return stage('#43207a', ((90, '#ff5fa2'), (300, '#ffe98a'), (510, '#5fd0ff'))) + ball + floor + M('r', [-5, 5, -5], who, piv=(300, 540), cyc=2) + sparkles((120, 120, 1), (480, 170, 1.3), (80, 300, .8), (530, 330, 1), cyc=2) + veil(o=.35)


def _mirrors():
	return L('M250 72 Q300 60 350 72 M246 92 Q300 84 354 92 M250 112 Q300 114 350 112 M280 40 Q262 90 280 140 M320 40 Q338 90 320 140 M300 36 V144', '#6a6fc0', 2.4, .8) + flip(C(280, 70, 9, '#ffffff'), C(318, 100, 9, '#ffffff'), C(296, 118, 7, '#ffffff'), cyc=2)


@scene(3)
def boondoggling():
	patter = M('r', [0, 16, 0, 16, 0], L('M470 60 H320 V96', INK, 15) + L('M470 60 H320 V96', '#c9cbe0', 8) + G(hand('flat'), 320, 88, 1.6, 8), piv=(470, 60), cyc=2)
	who = chara(270, 310, 1.2, hair='green', bangs='boy', back='bob', eye='amber', face='calm', mou='cat', brow='up', top='overalls', c='#5b8fe0', c2='#ffd76e', look=.5, right=A([(116, 60), (140, 90), (116, 122), (92, 90), (116, 60)], cyc=2), left=A((-56, 200)))
	crank = spin(L('M430 420 L462 392', INK, 13) + L('M430 420 L462 392', '#e58a4f', 7), 430, 420, 2)
	return room('#d6efe4', '#b98a62', 470, (40, 70, 150, 150)) + gear(500, 250, 74, '#ffb03f') + gear(556, 356, 52, '#7fb3f0', -1, 7) + gear(430, 420, 62, '#ff8f8f', -1) + gear(520, 480, 54, '#8fd6b0', 1, 7) + gear(470, 90, 44, '#c9a8f5', 1, 7) + who + crank + patter + glyph('?', 130, 120, 1.2, '#ffd34f') + veil(o=.2)


@scene(3)
def booping():
	poke = [(112, 104), (112, 104), (163, 92), (120, 100), (163, 92), (112, 104)]
	t = [0, .25, .35, .5, .6, 1]
	who = chara(180, 270, 1.25, hair='blue', bangs='blunt', back='bob', eye='pink', face='happy', mou='cat', top='sweater', c='#ffb3c9', look=1, right=A(poke, grip='point', times=t), left=A((-40, 190)))
	pup = lambda k, m: P('M-90 120 C-104 40 -60 0 0 0 C60 0 104 40 90 120 Z', '#e0a060', INK, 3.8) + P('M-78 -110 C-120 -100 -130 -40 -104 -20 C-88 -30 -84 -60 -72 -80 Z M78 -110 C120 -100 130 -40 104 -20 C88 -30 84 -60 72 -80 Z', '#a8683c', INK, 3.8) + P('M-84 -50 C-84 -130 84 -130 84 -50 C84 10 44 26 0 26 C-44 26 -84 10 -84 -50 Z', '#e0a060', INK, 3.8) + P('M-44 4 C-44 -34 44 -34 44 4 C40 28 -40 28 -44 4 Z', '#fff1dc') + mug(0, -46, 1.7, k, 22, 'none') + E(0, -18, 15, 11, '#3b2436') + E(-4, -22, 5, 3, '#ffffff') + L('M0 -8 V2 M-14 6 Q-6 14 0 2 Q6 14 14 6', INK, 3.6)
	boops = show(burst(450, 376, 46, cyc=12) + focus('#ffffff', 450, 380, 230, 30), (.33, .42), (.58, .67))
	return pastel('#bfe8ff', '#ffe9f2') + who + G(M('s', [(1, 1), (1, 1), (1.05, .94), (1, 1), (1.05, .94), (1, 1)], show(pup('dot', ''), (0, .33), (.42, .58), (.72, 1)) + show(pup('tight', ''), (.33, .42), (.58, .72)), times=t), 450, 400, 1.2) + boops + heart(520, 150, 1.5) + heart(400, 110, 1, ph=.4)


@scene(3)
def bootstrapping():
	who = chara(300, 170, .85, hair='brown', bangs='boy', back='boy', spiky=True, eye='green', face='tight', mou='teeth', brow='angry', c='#58b58c', bob=0,
		legs=leg(-1, (-46, 356), '#5a5fa0', '#c9763f', bend=1) + leg(1, (46, 356), '#5a5fa0', '#c9763f', bend=-1), left=A((-62, 262)), right=A((62, 262)), over=L('M-62 292 V330 M62 292 V330', INK, 11) + L('M-62 292 V330 M62 292 V330', '#ffd34f', 6) + sweat(104, -40, 1.2, 3))
	lift = M('t', [0, -30, -60, -70, 0], M('t', [(-3, 0), (3, 0), (-3, 0)], who, cyc=9), times=[0, .25, .55, .85, 1])
	return field(y=490) + M('s', [1, .55, 1], shade(300, 552, 100), piv=(300, 552), times=[0, .8, 1]) + G(P('M-60 0 L-40 -90 H40 L60 0 Z', lin((0, '#ffffff', 0), (1, '#ffffff', .8))), 300, 552, 1.6) + lift + L('M130 260 V180 M150 300 V250 M470 260 V180 M450 300 V250', '#ffffff', 8, .9) + fly(L('M0 0 V60', '#ffffff', 6, .8), (90, 600), (90, -80)) + fly(L('M0 0 V60', '#ffffff', 6, .8), (512, 600), (512, -80), .4) + veil(o=.2)


@scene(4)
def brewing():
	kettle = G(P('M-52 0 C-66 -50 -40 -76 0 -76 C40 -76 66 -50 52 0 Z', lin('#ffffff', '#a9b0cc'), INK, 3.6) + L('M-50 -18 C-84 -20 -84 -58 -104 -62', INK, 13) + L('M-50 -18 C-84 -20 -84 -58 -104 -62', '#c9cbe0', 7) + L('M40 -60 C84 -70 84 -10 50 -10', INK, 12) + L('M40 -60 C84 -70 84 -10 50 -10', '#8a5540', 6) + C(0, -82, 7, '#8a5540', INK, 3), -56, 34, .82, -12)
	who, arms = chara(390, 220, 1.12, hair='brown', bangs='side', back='bob', eye='brown', face='calm', mou='smile', top='apron', c='#fff1dc', c2='#6b4a3a', look=-.9, split=True, left=A([(-100, 96), (-90, 92), (-96, 100), (-108, 96), (-100, 96)], hold=kettle, cyc=2), right=A((40, 190)))
	drip = L('M181 334 V384', '#8a5136', 9) + M('t', [0, 14], L('M181 318 V384', '#c98a5c', 4).replace('/>', ' stroke-dasharray="7 14"/>'), cyc=1, ease=False)
	jug = P('M142 430 L126 520 Q124 538 142 538 H222 Q240 538 238 520 L222 430 Z', '#eafaff', None, 0, .6) + P('M133 480 L126 520 Q124 538 142 538 H222 Q240 538 238 520 L231 480 Q182 490 133 480 Z', '#5a3226') + P('M142 430 L126 520 Q124 538 142 538 H222 Q240 538 238 520 L222 430 Z', None, INK, 3.8) + L('M236 450 q40 6 28 50 q-6 14 -26 14', INK, 10) + L('M182 428 V484', '#5a3226', 5) + P('M116 372 H248 L206 430 H158 Z', '#ffffff', INK, 3.8) + E(182, 374, 66, 13, '#ffffff', INK, 3.4) + E(182, 376, 52, 8, '#5a3226')
	return room('#e8c9a8', '#8a5540', 440, (60, 50, 170, 180), out='dawn') + R(420, 60, 170, 12, '#8a5540', INK, 3) + cup(460, 60, .6) + cup(510, 60, .6, '#8fd6b0') + cup(560, 60, .6, '#ffd76e') + who + table(500, '#a8683c') + jug + drip + arms + steam(180, 360, 1.2, 4) + veil(o=.32)


@scene(4)
def bunning():
	bun = lambda x, y, s=1, f='happy': G(P('M-46 0 C-56 -34 -26 -58 0 -62 C26 -58 56 -34 46 0 C30 10 -30 10 -46 0 Z', lin('#ffffff', '#f5e2d0'), INK, 3.4) + L('M0 -60 q-8 10 -4 18 M-4 -58 q-18 6 -20 18 M4 -58 q18 6 20 18', '#d9b9a0', 3) + mug(0, -20, .8, f), x, y, s)
	basket = R(150, 440, 300, 80, lin('#e8bd7c', '#c08a4a'), INK, 3.8, r=10) + L('M150 466 H450 M150 494 H450', '#8a5a34', 4) + ''.join(L(f'M{x} 442 V518', '#a8743f', 3, .6) for x in range(180, 450, 30)) + E(300, 440, 150, 26, '#f5dcae', INK, 3.8)
	who, arms = chara(300, 210, 1.15, hair='black', bangs='blunt', back='short', eye='red', face='star', mou='open', top='kimono', c='#e0484f', c2='#ffffff', c3='#ffd34f', split=True, behind=C(-74, -92, 34, '#3b3350', INK, 3.6) + C(74, -92, 34, '#3b3350', INK, 3.6), left=A((-96, 150), grip='open'), right=A((96, 150), grip='open'))
	hop = lambda b, ph: M('t', [0, 0, -34, 0, 0], b, times=[0, .3, .5, .7, 1], ph=ph)
	return room('#ffd9c9', '#a85f48', 430, (400, 50, 150, 160)) + C(90, 90, 40, '#e0484f', INK, 3.8) + L('M90 50 V20 M90 130 v26', INK, 4) + who + table(500, '#a8503f') + basket + hop(bun(212, 446, .95), 0) + hop(bun(388, 446, .95), .3) + hop(bun(300, 462, 1.1), .6) + arms + steam(110, 420, 1.3, 3) + steam(490, 420, 1.3, 3) + veil(o=.2)


@scene(2)
def burrowing():
	soil = R(0, 0, 600, 600, lin((0, '#a86a45'), (1, '#5a3040'))) + P('M0 0 H600 V84 C500 74 420 100 300 86 C200 76 100 98 0 86 Z', lin(*SKIES['day'])) + P('M0 80 C100 92 200 70 300 80 C420 94 500 68 600 78 V112 C520 104 420 126 300 114 C200 104 100 124 0 114 Z', '#6cc46c', INK, 3.6)
	stones = ''.join(E(x, y, r, r * .7, '#8a7a94', INK, 3) + E(x - r * .3, y - r * .3, r * .3, r * .14, '#ffffff', o=.5) for x, y, r in ((90, 220, 22), (520, 200, 28), (470, 530, 24), (60, 470, 18), (250, 560, 20)))
	tunnel = P('M150 60 C130 200 180 300 330 400 L440 330 C330 270 270 200 262 60 Z', '#3b2036') + P('M150 60 C130 200 180 300 330 400', None, '#2d1b33', 4)
	paw = lambda k: P('M0 0 C30 -14 56 -6 60 12 C54 30 24 34 0 24 Z', '#ffb3a0', INK, 3.6) + L('M56 4 l16 -4 M60 14 l17 2 M54 24 l14 8', '#fff1dc', 7)
	mole = P('M-130 10 C-140 -80 -40 -124 40 -98 C104 -78 124 -10 92 44 C40 92 -112 100 -130 10 Z', lin('#8a7aa8', '#54467a'), INK, 3.8) + P('M20 -6 C60 -34 118 -20 118 18 C112 50 40 60 20 30 Z', '#cbbbe0', o=.8)
	mole += show(E(40, -30, 9, 12, INK) + C(37, -35, 4, '#ffffff') + E(88, -28, 8, 11, INK) + C(85, -33, 3.6, '#ffffff'), (0, .7), (.8, 1)) + show(L('M28 -30 h22 M78 -28 h20', INK, 5), (.7, .8)) + E(112, 2, 22, 17, '#ff9d9d', INK, 3.6) + E(106, -4, 7, 5, '#ffffff', o=.8) + E(28, 0, 13, 8, '#ff8f8f', o=.7) + P('M66 26 Q84 40 100 24 Q98 48 82 48 Q68 46 66 26 Z', '#a8324a', INK, 3) + P('M-40 -96 C-40 -154 84 -154 92 -76 Q30 -112 -40 -96 Z', '#ffd34f', INK, 3.8) + C(60, -112, 14, '#fff6c9', INK, 3.4)
	mole += G(M('r', [-34, 30, -34], paw(0), piv=(0, 10), cyc=4), 30, 56) + G(M('r', [30, -34, 30], paw(1), piv=(0, 10), cyc=4), -20, 66)
	dirt = ''.join(fly(spin(P('M-12 -6 L4 -12 L13 2 L2 12 L-11 8 Z', c, INK, 2.6), 0, 0, k), (440, 400), (x, y), ph, 2) for c, k, x, y, ph in (('#c98455', 2, 300, 180, 0), ('#8a5a48', -2, 210, 300, .3), ('#b9764c', 3, 340, 120, .6), ('#8a7a94', 1, 160, 240, .8)))
	beam = P('M392 330 L640 300 L640 620 L480 560 Z', lin((0, '#fff3b0', .75), (1, '#fff3b0', 0), x2=1, y2=1))
	return soil + stones + tunnel + beam + G(M('t', [(0, 0), (9, 7), (0, 0)], mole, cyc=4), 320, 360, 1.2, 14) + dirt + G(E(0, 0, 40, 13, '#ff9d9d', INK, 3.4) + mug(24, 0, .5), 520, 420, .9, -14) + veil(o=.35)


@scene(4)
def calculating():
	marks = ''.join(M('t', [0, -16, 0], glyph(g, x, y, s, c), ph=i * .17 % 1) for i, (g, x, y, s, c) in enumerate((('pi', 90, 110, 1.4, '#ffd34f'), ('sum', 510, 120, 1.5, '#8ff0ff'), ('root', 80, 270, 1.3, '#ff8fc4'), ('=', 520, 280, 1.3, '#b0ff9a'), ('+', 210, 60, 1.1, '#8ff0ff'), ('%', 400, 60, 1.1, '#ffb07a'))))
	keys = ''.join(R(-34 + 24 * i, -10 + 24 * j, 18, 16, c, INK, 2, r=4) for j in range(3) for i, c in enumerate(('#ffffff', '#ffffff', '#ffb07a')))
	calc = R(-46, -76, 92, 146, '#5a5fa0', INK, 3.8, r=12) + R(-34, -62, 68, 36, '#c9f5d0', INK, 3, r=5) + flip(*[G(L('M-18 0 h' + str(w), '#2f6e48', 5), 0, y) for w, y in ((10, -48), (24, -40), (36, -48), (18, -36))], cyc=2) + keys
	who, arms = chara(300, 260, 1.3, hair='black', bangs='blunt', back='bob', eye='blue', face='fierce', mou='flat', brow='firm', top='blazer', c='#3f4c86', extra=glasses('#e0484f'), split=True, left=A((-30, 116), hold=G(calc, 6, 20, .9)), right=A([(34, 116), (22, 128), (40, 122), (26, 112), (34, 116)], grip='point', cyc=4))
	grid = L(' '.join(f'M{k} 0 V600 M0 {k} H600' for k in range(0, 601, 50)), '#8fb6ff', 1.6, .3)
	return R(0, 0, 600, 600, lin('#1d2a6b', '#4a3f9a')) + M('t', [(0, 0), (50, 50)], G(grid + L(' '.join(f'M{k} -60 V600 M-60 {k} H600' for k in (-50,)), '#8fb6ff', 1.6, .3), -0, -0), ease=False) + glow(300, 260, 280, '#8fb6ff', .5) + who + marks + arms + veil(o=.4)


@scene(3)
def caramelizing():
	torch = G(R(-16, 0, 32, 70, '#e0484f', INK, 3.6, r=8) + P('M-14 0 L-10 -26 H18 L16 0 Z', '#8a86a8', INK, 3.6) + R(14, -30, 44, 14, '#c9cbe0', INK, 3.4, r=4) + G(flame(0, 0, .74, 6, True), 58, -23, 1, 118), 0, 0)
	who, arms = chara(200, 220, 1.12, hair='red', bangs='swept', back='pony', eye='amber', face='star', mou='open', top='chef', c='#ffffff', c3='#e0484f', extra=chefhat(), look=.9, split=True, right=A([(96, 70), (118, 66), (96, 70)], hold=G(torch, 0, 0, 1, 42)), left=A((-30, 190)))
	dish = E(400, 520, 130, 26, '#ffffff', INK, 3.8) + P('M292 440 L310 520 Q400 544 490 520 L508 440 Z', lin('#ffffff', '#d9d3ea', x2=1, y2=0), INK, 3.8) + ''.join(L(f'M{x} 462 L{x + (400 - x) * .1} 524', '#c5bddb', 3) for x in range(320, 500, 26)) + E(400, 440, 108, 24, '#ffe9a8', INK, 3.8) + E(400, 440, 92, 17, rad('#ffb03f', '#c9641f')) + ''.join(M('s', [.6, 1.2, .6], E(x, y, 9, 4, '#fff3b0'), piv=(x, y), cyc=3, ph=x % 7 / 7) for x, y in ((360, 438), (400, 446), (440, 436), (416, 430)))
	return kitchen(out='sunset') + who + table(520) + dish + glow(400, 430, 130, '#ffb347', .7, .25, 4) + arms + sparkles((330, 380, .9), (490, 400, 1), (450, 340, .7), c='#fff3b0', cyc=2) + steam(420, 390) + veil(o=.3)


@scene(2)
def cascading():
	def fallw(x, y, w, h, k):
		d = ' '.join(f'M{n(x + (i * 37) % w)} {n(y - h + (i * 61) % h + q)} v{26 + i * 13 % 50}' for i in range(k) for q in (0, h))
		return R(x, y, w, h, lin('#c9f0ff', '#5fb8f0')), M('t', [(0, 0), (0, h)], L(d, '#ffffff', 6, .85), ease=False)
	a, al = fallw(206, 92, 188, 180, 14)
	b, bl = fallw(190, 270, 220, 200, 16)
	rock = lambda d, c: P(d, lin(lt(c, .2), dk(c, .25)), INK, 3.8)
	# the sheets of streaks run past their fall: rocks and pools drawn after hide what spills over
	top = sky('mint', (470, 80, 34), [(120, 90, .9)]) + G(tree(0, 0, 1.3), 90, 250) + G(tree(0, 0, 1.1, '#63bf7a'), 520, 250)
	top += rock('M120 260 C130 150 180 100 206 90 L230 270 Z', '#8d96b8') + rock('M480 260 C470 150 420 100 394 90 L370 270 Z', '#7d86a8') + P('M150 170 C160 130 186 96 212 84 L220 104 C196 112 180 140 172 176 Z M450 170 C440 130 414 96 388 84 L380 104 C404 112 420 140 428 176 Z', '#7ccf74', INK, 3.4)
	front = rock('M-20 240 L90 200 L240 236 L226 300 L200 620 H-20 Z', '#7d86a8') + rock('M620 230 L500 196 L360 236 L376 300 L404 620 H620 Z', '#6d7699') + P('M-20 240 L90 200 L240 236 L230 262 C150 240 60 260 -20 280 Z M620 230 L500 196 L360 236 L372 262 C450 240 540 256 620 270 Z', '#7ccf74', INK, 3.4)
	pool = P('M-10 470 C120 440 480 440 610 470 V610 H-10 Z', lin('#8fe0ff', '#3f8fd8'), INK, 3.8)
	mist = ''.join(M('s', [.8, 1.15, .8], E(x, y, 60, 24, '#ffffff', o=.75), piv=(x, y), ph=i * .3) for i, (x, y) in enumerate(((210, 474), (300, 484), (390, 474))))
	bow = ''.join(L(f'M{60 + i * 9} 470 A{250 - i * 9} {250 - i * 9} 0 0 1 {560 - i * 9} 470', c, 9, .4) for i, c in enumerate(('#ff6f6f', '#ffb347', '#ffe96a', '#7fe08a', '#6fb8ff')))
	return top + clip(a + al, 'M206 92 H394 L372 262 H228 Z') + clip(b + bl, 'M190 262 H410 V480 H190 Z') + P('M180 262 C250 236 350 236 420 262 L414 284 C350 262 250 262 186 284 Z', lin('#e8fbff', '#8fd8f8')) + front + pool + bow + mist + M('t', [0, 7, 0], P('M440 520 L520 520 L500 548 H458 Z', '#ffffff', INK, 3.4) + P('M480 516 V462 L516 512 Z', '#ff8f8f', INK, 3.4)) + sparkles((120, 540, 1), (330, 560, .8), (560, 500, 1))


@scene(3)
def catapulting():
	wood = lambda d, w=22: L(d, INK, w) + L(d, '#c98a52', w - 8)
	base = wood('M60 520 H280 M100 516 L170 400 L240 516') + spin(C(100, 530, 32, '#a8683c', INK, 3.8) + L('M100 502 V558 M72 530 H128', INK, 4), 100, 530, 0) + C(246, 530, 32, '#a8683c', INK, 3.8) + L('M246 502 V558 M218 530 H274', INK, 4)
	arm_ = M('r', [-62, -66, 24, 12, 18, -62], wood('M170 410 V230', 20) + P('M126 226 H214 Q208 264 170 264 Q132 264 126 226 Z', '#8a5540', INK, 3.8), piv=(170, 410), times=[0, .24, .32, .37, .5, 1])
	flying = lambda k: G(P('M-60 8 C-70 -26 -20 -40 30 -34 C60 -30 66 10 40 24 C0 36 -50 36 -60 8 Z', '#f0a04b', INK, 3.8) + L('M-56 0 C-100 -10 -110 20 -140 4', INK, 18) + L('M-56 0 C-100 -10 -110 20 -140 4', '#f0a04b', 11) + L('M50 14 L92 26 M36 22 L70 44 M-40 26 L-76 48', INK, 20) + L('M50 14 L92 26 M36 22 L70 44 M-40 26 L-76 48', '#f0a04b', 13) + P('M14 -52 L10 -92 L38 -76 Q56 -82 74 -76 L100 -94 L100 -52 C100 -18 80 -8 56 -8 C30 -8 14 -18 14 -52 Z', '#f0a04b', INK, 3.8) + mug(57, -46, 1, 'happy', 17, 'open') + P('M20 -10 L-60 -34 L-100 -20 L-86 6 L-30 8 Z', '#e0484f', INK, 3.6), 0, 0, 1, k)
	path = M('t', [(66, 330), (66, 330), (250, 180), (420, 130), (760, 60), (760, 60)], flying(-16), times=[0, .28, .4, .6, .78, 1], ease=False)
	waiting = show(G(cat(0, 0, .8, kind='wide', m='o'), 62, 404), (0, .28), (.9, 1))
	return field(y=490, clouds=((160, 130, 1), (450, 260, .9)), sun=None) + show(focus('#ffffff', 420, 130, 190), (.3, .75)) + G(arm_ + base + waiting + show(path, (.28, .8)) + show(burst(190, 250, 70, cyc=6), (.29, .38)), 45) + show(twinkle(560, 80, 1.8), (.76, .9)) + veil(o=.15)


@scene(4)
def cerebrating():
	nodes = [(110, 130), (200, 60), (310, 40), (420, 70), (500, 150), (150, 240), (460, 260), (260, 120), (370, 130), (60, 330), (545, 340)]
	links = [(0, 1), (1, 2), (2, 3), (3, 4), (0, 5), (4, 6), (1, 7), (2, 7), (2, 8), (3, 8), (7, 8), (5, 7), (6, 8), (5, 9), (6, 10)]
	net = L(' '.join(f'M{nodes[a][0]} {nodes[a][1]} L{nodes[b][0]} {nodes[b][1]}' for a, b in links), '#8ff0ff', 3.4, .6)
	run_ = ''.join(M('t', [nodes[a], nodes[b]], C(0, 0, 6, '#ffffff'), cyc=2, ph=i * .13 % 1, ease=False) for i, (a, b) in enumerate(links[:12]))
	dots_ = ''.join(M('s', [.8, 1.35, .8], C(x, y, 12, c, '#ffffff', 3), piv=(x, y), cyc=2, ph=i * .21 % 1) for i, ((x, y), c) in enumerate(zip(nodes, ('#ff8fc4', '#8ff0ff', '#ffd34f') * 4)))
	brain = P('M0 -50 C-20 -72 -66 -60 -66 -30 C-90 -16 -80 22 -52 24 C-40 44 -10 40 0 28 C10 40 40 44 52 24 C80 22 90 -16 66 -30 C66 -60 20 -72 0 -50 Z', lin('#ffc2d6', '#ff8fb0'), INK, 3.6) + L('M0 -48 V28 M-20 -40 q-24 4 -20 24 M-60 -8 q20 -4 26 14 M20 -40 q24 4 20 24 M60 -8 q-20 -4 -26 14 M-22 28 q4 -14 14 -14 M22 28 q-4 -14 -14 -14', '#d9507a', 3.4)
	who = chara(300, 330, 1.35, hair='purple', bangs='blunt', back='long', face='closed', mou='smile', top='sailor', c='#ffffff', c2='#5a4bb0', c3='#ff8fc4', left=A((-92, 26), grip='point'), right=A((92, 26), grip='point'))
	return R(0, 0, 600, 600, rad('#5a4bc0', '#1b1440', r=.75)) + net + run_ + dots_ + glow(300, 150, 190, '#ffb3d9', .6, .2, 2) + who + pop(G(brain, 300, 140, 1.1), 300, 140, 2, lo=.95) + veil(o=.35)


@scene(4)
def channeling():
	stream = lambda x0, c, ph: ''.join(M('t', [(x0, -40), (x0 + 40, 120), (x0 - 20, 240), (300, 385)], E(0, 0, 9 - i, 16 - i, c, o=.9 - i * .15), ph=ph + i * .025, cyc=2, ease=False) for i in range(5))
	ghost = lambda x, y, s, sx, ph: G(M('t', [(0, 0), (10, -22), (0, 0)], P('M-34 40 C-44 -50 44 -50 34 40 C26 28 18 28 12 44 C4 30 -4 30 -12 44 C-18 28 -26 28 -34 40 Z', '#e8fbff', '#8fb6ff', 3, .85) + mug(0, -8, .9, 'dot', 13, 'o'), ph=ph), x, y, s, sx=sx)
	who, arms = chara(300, 230, 1.2, hair='black', bangs='part', back='long', eye='violet', face='calm', mou='flat', top='robe', c='#5a3f94', c2='#ffd34f', c3='#ff6fb0', split=True, extra=P('M0 -52 L12 -36 L0 -18 L-12 -36 Z', '#ff6fb0', INK, 3) + L('M-76 -34 Q-40 -54 -12 -38 M76 -34 Q40 -54 12 -38', '#ffd34f', 5), left=A([(-86, 126), (-80, 112), (-86, 126)], grip='open', cyc=2), right=A([(86, 112), (80, 126), (86, 112)], grip='open', cyc=2))
	orb = glow(300, 440, 190, '#c98fff', .9, .15, 2) + C(300, 440, 70, rad('#ffffff', '#d9a8ff', '#7a4bd0', cx=.4, cy=.35, r=.75), INK, 3.8) + spin(L('M270 440 c0 -40 60 -40 60 0 c0 26 -36 26 -36 4', '#ffffff', 6, .85), 300, 440) + C(276, 414, 12, '#ffffff', o=.8) + P('M240 520 L262 490 H338 L360 520 Z', '#ffd34f', INK, 3.8)
	candle = lambda x: G(R(-11, -56, 22, 56, '#fff1dc', INK, 3.4, r=4) + flame(0, -54, .3, 5), x, 520)
	return R(0, 0, 600, 600, rad('#5f3a9a', '#1b1040', cy=.6, r=.8)) + ghost(90, 170, 1, 1, 0) + ghost(512, 210, .9, -1, .4) + who + stream(180, '#8ff0ff', 0) + stream(420, '#ff9de0', .25) + table(510, '#6a2f6b') + orb + arms + candle(90) + candle(510) + veil(o=.45)


@scene(2)
def choreographing():
	def dancer(x, y, s, hair, back, c, ph=0, **kw):
		return chara(x, y, s, hair=hair, back=back, top='tee', c=c, short=True, face='happy', mou='open', bobs=2, bob=10, legs=leg(-1, [(-50, 416), (-16, 416), (-50, 416)], '#3f4c86', '#ffffff') + leg(1, [(16, 416), (50, 416), (16, 416)], '#3f4c86', '#ffffff'),
			left=A([(-110, 10), (-120, 110), (-110, 10)], grip='open'), right=A([(120, 110), (110, 10), (120, 110)], grip='open'), nod=6, blink=False, **kw)
	lines = ''.join(L(f'M{x} 566 q26 -26 52 0', '#ffffff', 5, .8).replace('/>', ' stroke-dasharray="9 10"/>') + P(f'M{x + 58} 572 l-14 -4 l10 -10 Z', '#ffffff') for x in (90, 270, 450))
	return stage('#2f4f9a', ((120, '#ffd34f'), (300, '#ff8fc4'), (480, '#8ff0ff')), 450) + R(0, 60, 600, 8, '#ffffff', o=.3) + dancer(120, 190, .66, 'pink', 'twin', '#ff6f91') + dancer(480, 190, .66, 'teal', 'pony', '#43b3bd', bangs='side') + shade(300, 580, 110) + lines + dancer(300, 200, .84, 'blond', 'bob', '#7a5fd3', bangs='blunt') + note(70, 90, 1.4, '#ffd34f', True) + note(540, 100, 1.4, '#ff8fc4', ph=.5) + veil(o=.35)


@scene(2)
def churning():
	who, arms = chara(300, 150, 1, hair='blond', bangs='part', back='twin', eye='blue', face='tight', mou='teeth', brow='angry', top='dress', c='#5b8fe0', c2='#ffffff', split=True, bobs=2, bob=16,
		left=A([(-12, 176), (-12, 236), (-12, 176)], cyc=2), right=A([(12, 146), (12, 206), (12, 146)], cyc=2), over=sweat(100, -50, 1.2, 2))
	rod = M('t', [0, 74, 0], L('M300 282 V430', INK, 17) + L('M300 282 V430', '#e0b070', 10), cyc=2)
	tub = P('M206 420 L186 600 H414 L394 420 Z', lin('#e0a45f', '#b97a40', '#8a5230', x2=1, y2=0), INK, 3.8) + L('M240 424 L226 600 M282 424 L276 600 M322 424 L326 600 M362 424 L376 600', '#8a5230', 3.4) + L('M200 470 H400 M192 548 H408', INK, 18) + L('M200 470 H400 M192 548 H408', '#c9cbe0', 11) + E(300, 420, 96, 20, '#c98a52', INK, 3.8) + E(300, 420, 78, 13, '#fffbe0')
	drops = ''.join(fly(C(0, 0, 7, '#fffbe0', INK, 2.6), (300, 410), (x, y), ph, 2) for x, y, ph in ((190, 330, .1), (410, 320, .35), (240, 290, .6), (370, 280, .8)))
	return field(y=430, c='#8fd070') + G(R(-70, -110, 140, 110, '#e0605a', INK, 3.6) + P('M-86 -108 L0 -176 L86 -108 Z', '#a83a48', INK, 3.6) + R(-24, -64, 48, 64, '#fff1dc', INK, 3), 90, 420) + who + rod + tub + arms + drops + L('M180 340 q-20 -24 0 -48 M420 340 q20 -24 0 -48', '#ffffff', 6)


@scene(3)
def clauding():
	ray = ''.join(G(R(-15, -112, 30, 112, lin('#f2946b', '#d9724a'), INK, 3.6, r=15), r=i * 30) for i in range(12))
	fill = ''.join(G(R(-13, -104, 26, 104, '#e58560', r=13), r=i * 30) for i in range(12))
	face_ = G(E(-22, -2, 9, 13, INK) + E(22, -2, 9, 13, INK) + C(-25, -7, 4, '#ffffff') + C(19, -7, 4, '#ffffff'))
	face_ = show(face_, (0, .7), (.76, 1)) + show(L('M-32 0 q10 8 20 0 M12 0 q10 8 20 0', INK, 5), (.7, .76))
	sun = M('r', [-9, 9, -9], ray + fill, piv=(0, 0)) + C(0, 0, 58, '#e58560') + face_ + G(flip(mouth('smile'), mouth('open'), mouth('smile'), mouth('o')), 0, -36) + E(-40, 18, 11, 7, '#ff6f6f', o=.55) + E(40, 18, 11, 7, '#ff6f6f', o=.55)
	hands_ = ''.join(G(M('t', [0, 13, 0], C(0, 0, 17, '#e58560', INK, 3.6), cyc=6, ph=p / 6), x, 418) for x, p in ((236, 0), (364, .5)))
	code = ''.join(M('t', [(0, 0), (0, -120)], G(L(f'M{x} {y + q} h{w}', c, 9, .85), 0, 0), ease=False) for q in (0, 120) for x, y, w, c in ((40, 100, 70, '#ff9d6b'), (124, 100, 40, '#8ff0ff'), (40, 140, 50, '#b0ff9a'), (420, 120, 90, '#8ff0ff'), (460, 160, 80, '#ff9d6b'), (60, 180, 90, '#ffd34f'), (430, 200, 60, '#ff8fc4')))
	return R(0, 0, 600, 600, lin('#2b2140', '#6a3a4a')) + code + glow(300, 280, 280, '#ffb38a', .7) + G(M('t', [0, 8, 0], sun, cyc=2), 300, 235, 1.3) + table(500, '#a8643f') + laptop(300, 540, 1.1, '#e8e2f2') + hands_ + cup(500, 550, 1, '#fff1dc') + steam(500, 480, .7) + sparkles((120, 330, 1), (480, 330, 1.2), (300, 60, .9), cyc=2) + veil(o=.35)


@scene(3)
def coalescing():
	spots = ((70, 120), (520, 90), (110, 400), (530, 380), (300, 60), (40, 270), (560, 230), (300, 520))
	drop = lambda r: C(0, 0, r, rad('#d6f6ff', '#5fb8f0', '#3f7fe0', cx=.35, cy=.3, r=.8), INK, 3.4) + E(-r * .3, -r * .4, r * .26, r * .16, '#ffffff')
	come = ''.join(M('t', [(x, y), (x + (300 - x) * .15, y + (300 - y) * .15), (300, 300)], M('s', [0, 1, 1, .5], drop(18 + i * 7 % 16), times=[0, .2, .8, 1], ph=i / 8), times=[0, .5, 1], ph=i / 8) for i, (x, y) in enumerate(spots))
	big = P('M-128 40 C-140 -60 -60 -118 0 -122 C60 -118 140 -60 128 40 C120 92 60 104 0 104 C-60 104 -120 92 -128 40 Z', rad('#d6f6ff', '#6fc4f5', '#3f7fe0', cx=.35, cy=.25, r=.85), INK, 3.8) + E(-52, -56, 32, 20, '#ffffff', o=.9) + C(-14, -84, 9, '#ffffff', o=.9) + mug(0, 6, 2.4, 'dot', 20, 'cat')
	return R(0, 0, 600, 600, rad('#e8fbff', '#9fc4f5', r=.75)) + focus('#ffffff', r=240, o=.6) + come + G(M('s', [(1, 1), (1.09, .93), (.96, 1.05), (1, 1)], big, cyc=4), 300, 310, 1.25) + bubbles(120, 560, 3, -300) + bubbles(480, 560, 3, -260)


@scene(4)
def cogitating():
	who = chara(300, 320, 1.35, hair='brown', bangs='side', back='bob', eye='green', face='calm', mou='pout', brow='firm', top='sweater', c='#e07a5f', look=-.6, tilt=5, right=A((22, 82), grip='point'), left=A((40, 178), grip='flat'))
	g = gear(120, 160, 104, '#ffb84f', 1, 12) + gear(268, 74, 74, '#7fb3f0', -1, 9) + gear(424, 116, 92, '#ff8f8f', 1, 11) + gear(550, 246, 72, '#8fd6b0', -1, 9) + gear(46, 338, 78, '#c9a8f5', -1, 10) + gear(572, 420, 70, '#ffd76e', 1, 9)
	return R(0, 0, 600, 600, lin('#4a3a7a', '#8a5a8a')) + g + R(0, 0, 600, 600, '#3a2468', o=.3) + glow(300, 280, 260, '#ffd9a8', .6) + who + flip(*[''.join(C(400 + 26 * i, 200, 8, '#ffffff', INK, 3) for i in range(k)) for k in (1, 2, 3)]) + veil(o=.35)


@scene(4)
def combobulating():
	piece = lambda c: P('M-40 -40 H-12 C-22 -64 22 -64 12 -40 H40 V-12 C64 -22 64 22 40 12 V40 H12 C22 18 -22 18 -12 40 H-40 V12 C-18 22 -18 -22 -40 -12 Z', c, INK, 3.6) + L('M-30 -30 H-14', '#ffffff', 5, .8)
	jig = ''
	for i, (gx, gy, c, fx, fy, turn) in enumerate(((-40, -40, '#ff8f8f', -330, -260, -200), (40, -40, '#7fd0ff', 330, -280, 160), (-40, 40, '#ffd34f', -340, 60, 220), (40, 40, '#8ee07a', 340, 40, -180))):
		a = .08 + i * .15
		jig += M('t', [(gx + fx, gy + fy), (gx + fx, gy + fy), (gx, gy), (gx, gy), (gx + fx, gy + fy)], M('r', [turn, turn, 0, 0, turn], piece(c), times=[0, a, a + .13, .94, 1]), times=[0, a, a + .13, .94, 1])
	who, arms = chara(300, 180, 1.12, hair='orange', bangs='boy', back='bob', eye='green', face='star', mou='grin', brow='firm', top='hoodie', c='#8f6bd1', split=True, left=A([(-104, 120), (-92, 132), (-104, 120)], grip='open', cyc=3), right=A([(104, 120), (92, 132), (104, 120)], grip='open', cyc=3))
	return pastel('#ffe0b8', '#ffd1dc', 'stars') + who + table(420) + glow(300, 450, 180, '#ffffff', .7, .2, 2) + arms + G(jig, 300, 460, 1.15) + show(burst(300, 460, 190, cyc=8) + focus('#ffffff', 300, 460), (.67, .73)) + show(sparkles((180, 380, 1.4), (430, 390, 1.6), (300, 340, 1.1), cyc=4), (.7, .95))


def _chat(k):
	"""A pile of `k` chat messages, 40 high each, standing on 0,0."""
	out = ''
	for i in range(k):
		side, c, ink = (1, '#ff9d5c', '#fff1dc') if i % 2 else (-1, '#ffffff', '#b9bfd6')
		out += P(f'M{side * 84} {-40 * i - 26} L{side * 138} {-40 * i - 4} L{side * 70} {-40 * i - 6} Z', c, INK, 3.6) + R(-110 + side * 14, -40 * i - 38, 220, 36, c, INK, 3.6, r=15)
		out += L(f'M{side * 14 - 88} {-40 * i - 26} h{120 + i * 31 % 50} M{side * 14 - 88} {-40 * i - 14} h{70 + i * 47 % 80}', ink, 5)
	return out


@scene(3)
def compact():
	# two bounces shut the suitcase, it holds, and bursts open again
	t = [0, .1, .2, .25, .34, .44, .49, .54, .8, .88, 1]
	gap = [90, 94, 46, 54, 58, 0, 5, 0, 0, 104, 90]
	hop = [0, 44, 0, 0, 52, 0, 0, 0, 0, 40, 0]
	lift = lambda body: M('t', [(0, -g) for g in gap], body, times=t)
	c = '#5b8fe0'
	inside = G(M('s', [(1 + (90 - g) * .002, max(.04, g / 96)) for g in gap], G(_chat(3), 0, 0, .82), times=t), 300, 474)
	base = R(126, 466, 348, 104, lin(lt(c, .15), dk(c, .2)), INK, 3.8, r=16) + R(126, 466, 348, 14, lt(c, .4), INK, 3.4, r=6) + L('M262 512 V500 Q262 492 270 492 H330 Q338 492 338 500 V512', INK, 13) + L('M262 512 V500 Q262 492 270 492 H330 Q338 492 338 500 V512', '#ffd34f', 6)
	base += ''.join(R(x, 480, 22, 90, '#8a5540', INK, 3.4) for x in (168, 410)) + star(228, 540, 15, '#ffd34f') + heart(372, 540, .9, '#ff8fb0', 1)
	top = lift(R(120, 424, 360, 46, lin(lt(c, .3), c), INK, 3.8, r=16) + ''.join(R(x, 424, 22, 46, '#8a5540', INK, 3.4) for x in (168, 410)) + L('M206 437 H330', '#ffffff', 5, .6))
	locks = show(''.join(R(x, 456, 26, 26, '#ffd34f', INK, 3.4, r=5) + C(x + 13, 470, 3.4, INK) for x in (166, 408)), (.44, .82))
	arms_ = lambda side: A([(side * 62, 226)] * 5 + [(side * 62, 226), (side * 130, 180), (side * 150, 30), (side * 150, 30), (side * 156, 84), (side * 62, 226)], grip='flat', times=t)
	kick = lambda side: leg(side, [(side * 54, 338), (side * 78, 322), (side * 50, 344), (side * 54, 338), (side * 78, 322), (side * 50, 344), (side * 54, 338), (side * 54, 338), (side * 54, 338), (side * 84, 316), (side * 54, 338)], '#3f4c86', '#e0484f', times=t)
	girl = lambda face, mou, brow, extra='': chara(300, 239, .76, hair='blond', bangs='swept', back='pony', eye='green', face=face, mou=mou, brow=brow, top='sweater', c='#e0484f', c2='#ffffff', extra=extra, bob=0, blink=False, left=arms_(-1), right=arms_(1), legs=kick(-1) + kick(1))
	who = M('t', [(0, -g - h) for g, h in zip(gap, hop)], show(girl('tight', 'teeth', 'angry', sweat(-92, -26, 1, 3)), (0, .46)) + show(girl('happy', 'open', 'up'), (.46, .82)) + show(girl('wide', 'o', 'up'), (.82, 1)), times=t)
	bump = L('M104 440 l-46 -22 M96 484 h-52 M496 440 l46 -22 M504 484 h52', '#ffffff', 9)
	out = ''.join(M('t', [(0, 0), (0, 0), (x, y), (x, y)], G(M('s', [0, 0, 1, 1, 0, 0], G(_chat(1), 0, 8, .3), times=[0, .8, .83, .95, 1, 1]), 300 + x * .4, 440), times=[0, .8, .98, 1], ease=False) for x, y in ((-170, -150), (170, -170), (-190, -40), (190, -60)))
	return room('#ffb878', '#c9704f', 450, (40, 60, 130, 150), out='sunset') + show(focus('#ffffff', 300, 400, 240, o=.75), (.4, .54)) + shade(300, 572, 210) + inside + base + top + locks + who + show(bump, (.19, .27), (.43, .54)) + out + show(sparkles((90, 330, 1.4), (510, 320, 1.5), (180, 150, 1), (430, 130, 1.1), c='#fffbe0', cyc=3), (.5, .8)) + veil(o=.2)


@scene(3)
def compactingconversation():
	# the press goes down in two pushes, holds, and springs back
	t = [0, .16, .26, .42, .5, .78, .9, 1]
	size = [1, .66, .74, .34, .38, .36, 1.08, 1]
	lean = [0, 26, 20, 60, 56, 58, -8, 0]
	press = lambda body: M('t', [(0, 545 - 200 * k) for k in size], body, times=t)
	stack = G(M('s', [(1 + (1 - k) * .3, k) for k in size], _chat(5), times=t), 300, 545)
	plank = press(R(150, -18, 300, 20, lin('#e0a868', '#a8683c'), INK, 3.8, r=6) + L('M170 -9 h90 M300 -7 h120', '#8a5540', 2.6, .7))
	hands = lambda side: A([(side * 84, (515 - 200 * k - 150 - d) / 1.1) for k, d in zip(size, lean)], grip='flat', times=t)
	girl = lambda face, mou, brow, extra='': chara(300, 150, 1.1, hair='teal', bangs='side', back='twin', eye='amber', face=face, mou=mou, brow=brow, top='tee', c='#5b8fe0', c2='#ffffff', extra=headband('#e0484f') + extra, split=True, bob=0, blink=False, left=hands(-1), right=hands(1))
	moods = (girl('tight', 'teeth', 'angry', sweat(-92, -26, 1, 3)), (0, .44)), (girl('happy', 'open', 'up'), (.44, .8)), (girl('wide', 'o', 'up'), (.8, 1))
	down = lambda body: M('t', [(0, d) for d in lean], body, times=t)
	who, arms = down(''.join(show(g[0], s) for g, s in moods)), down(moods[0][0][1])
	words = ''.join(G(M('t', [(0, 0), (0, 0), (x, y), (x, y)], M('s', [0, 0, 1, 1, 0, 0], L(f'M-14 0 h{18 + i * 7 % 16}', INK, 12) + L(f'M-14 0 h{18 + i * 7 % 16}', '#ff9d5c' if i % 2 else '#ffffff', 6), times=[0, a, a + .05, a + .22, a + .3, 1]), times=[0, a, a + .3, 1]), 300 + (150 if x > 0 else -150), 500) for i, (x, y, a) in enumerate(((-120, -90, .06), (120, -110, .08), (-130, -20, .1), (130, -30, .12), (-110, -150, .3), (110, -160, .31), (-140, -70, .33), (140, -80, .34))))
	gauge = R(40, 60, 44, 230, '#fffaf0', INK, 3.8, r=20) + M('s', [(1, k) for k in size], R(50, 78, 24, 202, lin('#f2563f', '#ffb03f', '#8ee07a'), r=10), piv=(62, 280), times=t) + L('M66 110 h12 M66 160 h12 M66 210 h12', INK, 3)
	hit = show(L('M120 470 l-44 -22 M112 510 h-50 M480 470 l44 -22 M488 510 h50', '#ffffff', 9), (.4, .52))
	return rays('#ffcf3f', '#ffe38a') + show(focus('#ffffff', 300, 440, 220, o=.75), (.34, .5)) + gauge + who + table(520, '#c98455') + shade(300, 548, 180) + hit + stack + plank + arms + words + show(sparkles((130, 420, 1.4), (470, 410, 1.5), (180, 330, 1), (440, 320, 1.1), c='#fffbe0', cyc=3), (.46, .8)) + veil(o=.2)


@scene(4)
def composing():
	who, arms = chara(280, 230, 1.15, hair='silver', bangs='swept', back='long', eye='violet', face='closed', mou='smile', top='suit', c='#3f4c86', c3='#ff8fb0', split=True, tilt=-5, nod=5, left=A([(-70, 160), (-100, 150), (-60, 162), (-80, 146), (-70, 160)], grip='flat', cyc=2), right=A([(70, 150), (50, 162), (100, 148), (80, 160), (70, 150)], grip='flat', cyc=2))
	keys = R(-10, 460, 620, 150, '#fffaf0', INK, 3.8) + L(' '.join(f'M{x} 462 V600' for x in range(20, 600, 44)), INK, 3) + ''.join(R(x - 12, 460, 24, 84, '#2d1b33', r=3) for i, x in enumerate(range(20, 600, 44)) if i % 7 not in (2, 6)) + R(-10, 430, 620, 34, lin('#5a3a5a', '#2d1b33'), INK, 3.8)
	staff = ''.join(L(f'M-10 {110 + i * 18} C150 {60 + i * 18} 300 {190 + i * 14} 610 {70 + i * 20}', '#ffe9b8', 3, .8) for i in range(5))
	notes = ''.join(fly(note(0, 0, 1.2, c, i % 2 == 0), (640, 100 + i * 18), (-60, 140 - i * 10), i / 4) for i, c in enumerate(('#ffd34f', '#ff8fc4', '#8ff0ff', '#b0ff9a')))
	return sky('night', (490, 330, 44), stars=30) + staff + glow(280, 230, 260, '#ffd98a', .5) + who + keys + arms + notes + sparkles((90, 260, 1), (500, 220, .9)) + veil(o=.35)


@scene(3)
def computing():
	screen = lambda x, y, w, h, c: R(x, y, w, h, '#1b1a40', INK, 3.8, r=10) + glow(x + w / 2, y + h / 2, w * .8, c, .35)
	lines = lambda x, y, seed: flip(*[''.join(L(f'M{x} {y + i * 20} h{24 + (i * 31 + k * 17 + seed * 23) % 76}', ('#8ff0ff', '#ff8fc4', '#b0ff9a', '#ffd34f')[(i + k) % 4], 7) for i in range(5)) for k in range(4)], cyc=2)
	chart = L('M450 200 L476 168 L500 186 L530 132 L560 150', '#b0ff9a', 6)
	who, arms = chara(300, 260, 1.25, hair='navy', bangs='side', back='bob', eye='teal', face='fierce', mou='grin', brow='firm', top='hoodie', c='#5a4bb0', c2='#8ff0ff', extra=headphones('#ff6f91') + glasses('#8ff0ff', shine=True), split=True, left=A([(-62, 146), (-46, 152), (-70, 150), (-62, 146)], grip='flat', cyc=5), right=A([(62, 150), (74, 146), (48, 152), (62, 150)], grip='flat', cyc=5))
	return R(0, 0, 600, 600, lin('#161438', '#3a2a6a')) + screen(20, 70, 170, 150, '#8ff0ff') + lines(40, 98, 1) + screen(420, 90, 170, 150, '#ff8fc4') + chart + glow(300, 560, 340, '#6ff0ff', .55, .1, 3) + who + arms + table(500, '#3f3a78') + laptop(300, 560, 1.1, '#8a8ac0') + ''.join(fly(L('M0 0 h34', c, 5, .9), a, b, p, 2) for c, a, b, p in (('#8ff0ff', (-60, 300), (640, 300), 0), ('#ff8fc4', (640, 40), (-60, 40), .3), ('#b0ff9a', (-60, 380), (640, 380), .6))) + veil(o=.4)


@scene(3)
def concocting():
	ladle = L('M0 -40 L-14 70', INK, 14) + L('M0 -40 L-14 70', '#c98a52', 7)
	who, arms = chara(300, 210, 1.1, hair='green', bangs='blunt', back='long', eye='amber', face='fierce', mou='grin', brow='up', top='robe', c='#5a3f94', c2='#b0ff9a', c3='#ffd34f', extra=witchhat(), split=True, right=A([(50, 128), (20, 140), (-10, 130), (20, 118), (50, 128)], hold=ladle, cyc=2), left=A([(-104, 64), (-108, 54), (-104, 64)], hold=G(flask(0, 30, .5, '#ff6fb0'), 0, 0, 1, -50), cyc=2))
	caul = P('M150 440 C110 540 170 620 300 620 C430 620 490 540 450 440 Z', lin('#5a5478', '#2d2747'), INK, 3.8) + E(300, 440, 156, 34, '#3b3558', INK, 3.8) + E(300, 440, 134, 25, rad('#e8ffb0', '#7ae05a')) + L('M176 480 Q176 540 210 576', '#ffffff', 8, .35)
	return lab('#4a2f6b') + glow(300, 420, 280, '#a8ff7a', .55, .15, 2) + who + caul + arms + bubbles(250, 430, 4, -200, '#c9ff9a') + bubbles(360, 430, 4, -170, '#c9ff9a') + steam(130, 420, 1.5, 3, '#d6a8ff', .55) + steam(470, 420, 1.5, 3, '#d6a8ff', .55) + sparkles((90, 330, 1), (510, 300, 1.2), (470, 130, .9), c='#ffe98a', cyc=2) + veil(o=.4)


@scene(4)
def considering():
	cake = P('M-34 0 L-26 -34 H26 L34 0 Z', '#ffd9a8', INK, 3.4) + P('M-40 -30 C-44 -56 -16 -66 0 -62 C16 -66 44 -56 40 -30 C20 -22 -20 -22 -40 -30 Z', '#ff9dbd', INK, 3.4) + C(0, -70, 11, '#e0484f', INK, 3)
	apple = P('M0 -52 C-20 -66 -44 -50 -38 -22 C-34 0 -14 8 0 0 C14 8 34 0 38 -22 C44 -50 20 -66 0 -52 Z', '#e0484f', INK, 3.4) + L('M0 -52 q2 -16 10 -20', INK, 4.4) + P('M6 -62 q16 -16 28 -4 q-12 12 -28 4 Z', '#6cc46c', INK, 2.6) + L('M-24 -34 q2 -10 10 -12', '#ffffff', 5)
	who = M('r', [-3, 3, -3], chara(300, 280, 1.3, hair='blond', bangs='swept', back='bob', eye='green', face='half', mou='pout', brow='doubt', top='sweater', c='#5b8fe0', left=A([(-104, 40), (-108, 96), (-104, 40)], grip='open', hold=G(apple, 0, -8)), right=A([(108, 96), (104, 40), (108, 96)], grip='open', hold=G(cake, 0, -8)), nod=6), piv=(300, 600))
	half = R(0, 0, 600, 600, '#ffd6e0') + P('M0 0 H340 L260 600 H0 Z', '#c9f0d6') + dots(o=.4)
	return half + L('M340 0 L260 600', '#ffffff', 14) + who + G(M('s', [1, 0, 0, 1], glyph('?', 0, 0, 1.6, '#ffd34f')), 300, 72) + heart(130, 110, 1.2) + twinkle(490, 120, 1.5, ph=.5)


@scene(4)
def contemplating():
	roof = P('M-10 520 L120 440 H480 L610 520 V610 H-10 Z', lin('#5a5fa8', '#2f3570'), INK, 3.8) + L('M40 516 H560 M10 550 H590 M80 484 H520', '#3f478a', 4)
	who = chara(280, 250, 1.0, hair='navy', bangs='swept', back='long', eye='blue', face='calm', mou='smile', top='sweater', c='#c9a8f5', look=.8, tilt=6, legs=leg(-1, (-70, 316), '#3f4c86', bend=1) + leg(1, (50, 316), '#3f4c86', bend=-1), left=A((-16, 236), grip='flat'), right=A((30, 74), grip='fist'), bob=3)
	star_ = show(M('t', [(560, 30), (560, 30), (180, 210), (180, 210)], L('M0 0 L90 -42', '#ffffff', 6, .9) + C(0, 0, 6, '#ffffff'), times=[0, .5, .62, 1], ease=False), (.5, .62))
	return sky('night', stars=40) + glow(400, 210, 260, '#cfd8ff', .6) + C(400, 210, 130, rad('#fffdf0', '#f7e7b5')) + ''.join(C(x, y, r, '#e8d7a4', o=.6) for x, y, r in ((350, 160, 22), (440, 250, 28), (460, 160, 14), (370, 270, 14))) + star_ + sky_band() + roof + who + veil(o=.4)


def sky_band():
	return M('t', [(-12, 0), (12, 0), (-12, 0)], cloud(90, 330, 1, '#4a56a0') + cloud(540, 390, .9, '#4a56a0'))


@scene(2)
def cooking():
	rice = lambda i: G(C(0, 0, 7, ('#ffffff', '#ffd34f', '#8ee07a', '#ff8f6b')[i % 4], INK, 2.4))
	toss = ''.join(M('t', [(-50 + i * 15, 0), (-60 + i * 18, -70 - i * 23 % 70), (-20 + i * 9, -100 - i * 31 % 60), (30 + i * 4, 0), (-50 + i * 15, 0)], rice(i), times=[0, .25, .45, .7, 1], cyc=2) for i in range(9))
	wok = P('M-104 -6 C-90 50 -40 62 0 62 C40 62 90 50 104 -6 Z', lin('#6a6488', '#2d2747'), INK, 3.8) + E(0, -6, 104, 17, '#3b3558', INK, 3.8)
	who, arms = chara(200, 220, 1.12, hair='red', bangs='boy', back='bob', eye='amber', face='fierce', mou='grin', brow='angry', top='chef', c='#ffffff', c3='#e0484f', extra=headband('#ffffff'), look=.8, bobs=2, bob=8, split=True, left=A((-60, 196)), right=A([(76, 130), (92, 96), (84, 120), (76, 130)], hold=G(L('M0 0 L60 0', INK, 17) + L('M0 0 L60 0', '#c98a52', 9) + G(wok + toss, 156, -2)), cyc=2))
	return R(0, 0, 600, 600, lin('#7a2f4a', '#ff8a4f')) + focus('#ffd98a', 420, 330, 200, o=.5) + glow(440, 470, 250, '#ffd34f', .7, .2, 4) + who + ''.join(flame(x, 540, s) for x, s in ((350, 1.1), (520, 1.1), (435, 1.5))) + arms + R(260, 530, 360, 90, lin('#8a86a8', '#4a4668'), INK, 3.8, r=8) + R(-10, 550, 280, 70, '#5a5478', INK, 3.8) + sparkles((330, 120, 1), (540, 150, 1.2), c='#fff3b0', cyc=2) + steam(450, 260, 1.4, 3)


@scene(3)
def crafting():
	crane = lambda: P('M0 0 L-70 -30 L-24 26 Z', '#ff8fb0', INK, 3.4) + P('M0 0 L64 -54 L30 24 Z', '#ffb3c9', INK, 3.4) + P('M-24 26 L30 24 L4 52 Z', '#ff6f91', INK, 3.4) + P('M-24 26 L-86 6 L-96 22 L-78 16 L-10 40 Z', '#ffc9d9', INK, 3.2)
	fly_ = M('t', [(0, 0), (12, -26), (0, 0)], M('s', [(1, 1), (1, .8), (1, 1)], crane(), cyc=3))
	sc = flip(*[G(L(f'M0 0 L{34 - o} {-54} M0 0 L{-34 + o} {-54}', INK, 11) + L(f'M0 0 L{34 - o} {-54} M0 0 L{-34 + o} {-54}', '#d9dcf0', 6) + C(-13, 17, 13, None, '#e0484f', 8) + C(13, 17, 13, None, '#e0484f', 8), r=90) for o in (0, 28)], cyc=4)
	who, arms = chara(280, 210, 1.12, hair='pink', bangs='swept', back='bun', eye='green', face='star', mou='smile', top='apron', c='#fff1dc', c2='#58b58c', split=True, right=A([(60, 146), (40, 146), (60, 146)], hold=G(sc, -10, 6, sx=-1)), left=A((-70, 140), grip='flat'))
	strips = P('M150 500 H330 L340 540 H140 Z', '#ffd34f', INK, 3.4) + P('M330 510 l60 6 l-6 30 l-60 -4 Z', '#7fd0ff', INK, 3.4)
	return room('#d6ecff', '#c98a5c', 430, (50, 50, 160, 160)) + ''.join(L(f'M{x} 0 V{h}', '#b9a8d0', 2.4) + G(crane(), x, h, .5) for x, h in ((300, 60), (440, 90), (540, 40))) + who + table(480) + strips + arms + G(fly_, 460, 330, 1.1) + sparkles((400, 260, 1), (540, 270, 1.2), (520, 400, .8), cyc=2) + cup(80, 560, .9, '#8f6bd1', '#5a3f94') + L('M66 500 L58 440 M80 498 V430 M94 500 L104 446', '#e58a4f', 8) + veil(o=.2)


@scene(4)
def creating():
	swirls = [('#ff6f91', 'M400 330 C330 240 420 130 520 190 C590 240 540 330 470 300'), ('#ffd34f', 'M400 330 C280 300 260 170 350 90 C420 40 520 70 560 40'), ('#5fc4ff', 'M400 330 C460 420 580 400 590 300'), ('#8ee07a', 'M400 330 C300 380 330 480 470 470 C540 466 560 520 600 500')]
	paint = ''.join(show(L(d, INK, 32) + L(d, c, 25) + L(d, '#ffffff', 5, .5), (.05 + i * .17, .95)) for i, (c, d) in enumerate(swirls))
	brush = G(L('M0 20 L0 -46', INK, 13) + L('M0 20 L0 -46', '#c98a52', 7) + R(-8, -62, 16, 18, '#c9cbe0', INK, 3) + P('M-9 -60 C-16 -84 0 -98 2 -106 C10 -92 14 -78 9 -60 Z', '#ff6f91', INK, 3.2), r=40)
	who = chara(200, 270, 1.25, hair='purple', bangs='side', back='bob', eye='pink', face='star', mou='open', brow='up', top='overalls', c='#5b8fe0', c2='#fff1dc', look=.8, extra=P('M-96 -56 C-90 -124 66 -132 92 -70 C64 -50 -60 -36 -96 -56 Z', '#e0484f', INK, 3.6) + L('M0 -112 v-12', INK, 7),
		right=A([(96, 40), (112, 6), (84, 20), (116, 60), (96, 40)], hold=brush, cyc=2), left=A((-60, 180), hold=G(P('M-60 0 C-60 -40 60 -44 62 0 C62 30 20 20 6 30 C-20 44 -60 30 -60 0 Z', '#e0b070', INK, 3.4) + ''.join(C(x, y, 9, c) for x, y, c in ((-36, -4, '#ff6f91'), (-10, -18, '#ffd34f'), (18, -16, '#5fc4ff'), (40, -2, '#8ee07a'))), 0, 0, .9), bend=1))
	things = show(G(star(0, 0, 32, w=3.4), 500, 120) + heart(520, 420, 1.6) + butterfly(330, 130, .7, '#ff9d4f') + sparkles((440, 60, 1.2), (560, 260, 1.3), (380, 480, 1), cyc=4), (.72, .95))
	return R(0, 0, 600, 600, lin('#fffaf0', '#ffe9d6')) + dots('#ffd1b0', .4) + paint + who + things


@scene(2)
def crunching():
	def cookie(bite):
		edge = '' if not bite else C(-58, -30, 26, '#ffcf8a') + C(-68, 4, 24, '#ffcf8a') + C(-30, -56, 18, '#ffcf8a')
		return C(0, 0, 74, lin('#e8b06a', '#b97a3f'), INK, 3.8) + ''.join(C(x, y, 9, '#5a3226', INK, 2) for x, y in ((20, -34), (44, 6), (4, 14), (26, 44), (-20, 48), (-8, -14))) + edge + (P('M-52 -52 q4 18 22 14 q-4 22 -28 18 q8 20 -14 30', None, INK, 3.8) if bite else '')
	who = lambda f, m, x: chara(290 + x, 280, 1.6, hair='brown', bangs='swept', back='twin', eye='amber', face=f, mou=m, top='hoodie', c='#ffb03f', blink=False, right=A((60, 74), hold=''), nod=0)
	crumbs = ''.join(fly(spin(P('M-9 -6 L6 -9 L9 5 L-5 9 Z', '#d99a55', INK, 2.4), 0, 0, 2), (300, 380), (x, y), ph, 4) for x, y, ph in ((110, 260, 0), (170, 500, .3), (420, 560, .5), (90, 400, .7), (330, 200, .9)))
	a = who('star', 'open', 0) + G(cookie(False), 440, 400)
	b = shake(who('tight', 'full', -4) + G(cookie(True), 400, 392) + crumbs, 6, 4)
	return show(pastel('#ffe0a8', '#ffd1b8') + a, (0, .4)) + show(rays('#ffcf8a', '#ffb765', 330, 370) + focus('#ffffff', 330, 370, 220) + b, (.4, 1)) + show(burst(320, 390, 90, cyc=10), (.4, .47), (.62, .67), (.82, .87))


@scene(4)
def crystallizing():
	def gem(x, y, s, c, a, r=0):
		d = P('M-28 0 L-34 -110 L0 -160 L34 -110 L28 0 Z', lin(lt(c, .75), c, dk(c, .15), x2=1, y2=1), INK, 3.6) + P('M-34 -110 L-6 -98 L0 -160 Z M-6 -98 L28 0 L34 -110 Z', '#ffffff', o=.35) + L('M-34 -110 L-6 -98 L34 -110 M-6 -98 L-4 0', '#ffffff', 2.6, .8)
		return G(M('s', [.02, .02, 1.12, 1, 1, .02], d, times=[0, a, a + .1, a + .16, .95, 1]), x, y, s, r)
	who = chara(300, 260, 1.25, hair='silver', bangs='part', back='long', eye='blue', face='calm', mou='smile', top='robe', c='#6fa8e8', c2='#ffffff', c3='#8ff0ff', left=A([(-104, 40), (-108, 26), (-104, 40)], grip='open', cyc=2), right=A([(104, 40), (108, 26), (104, 40)], grip='open', cyc=2))
	flake = L('M0 -13 V13 M-11 -6.5 L11 6.5 M-11 6.5 L11 -6.5', '#ffffff', 3)
	return R(0, 0, 600, 600, lin('#26407a', '#7fb8f0', '#e8fbff')) + gem(60, 470, 1.6, '#8f9bff', .1, -8) + gem(540, 470, 1.7, '#6fd0ff', .16, 8) + glow(300, 280, 280, '#c9f5ff', .6) + who + gem(120, 600, 1.4, '#6fe0ff', .26, -16) + gem(480, 600, 1.4, '#a89bff', .32, 16) + gem(220, 620, 1.1, '#c9a8ff', .4, -6) + gem(385, 620, 1.1, '#8ff0ff', .46, 7) + fall(flake, 12) + sparkles((90, 300, 1.4), (520, 280, 1.6), (240, 470, 1), (380, 480, 1.2), cyc=3)


@scene(4)
def cultivating():
	can = G(P('M-34 -26 H30 L36 34 H-40 Z', lin('#8fd6b0', '#4fae88'), INK, 3.6) + L('M-36 20 L-84 -14', INK, 15) + L('M-36 20 L-84 -14', '#58b58c', 8) + P('M-100 -2 L-76 -30 L-70 -12 L-86 4 Z', '#8fd6b0', INK, 3.2) + L('M-20 -26 C-10 -60 30 -60 26 -22', INK, 11) + L('M-20 -26 C-10 -60 30 -60 26 -22', '#58b58c', 5), 6, 14, 1, -14)
	drops = ''.join(fly(P('M0 -8 C5 0 5 7 0 7 C-5 7 -5 0 0 -8 Z', '#7fd0ff', '#3f8fd8', 2), (238 - i * 13, 342 + i * 4), (220 - i * 20, 500), i * .23 % 1, 6) for i in range(5))
	who = chara(410, 180, .88, hair='orange', bangs='swept', back='twin', eye='green', face='happy', mou='open', top='overalls', c='#5b8fe0', c2='#ffd76e', extra=strawhat(), look=-.8, legs=stand('#5b8fe0', '#e0484f'), left=A([(-94, 150), (-98, 134), (-94, 150)], hold=can), right=A((56, 196)))
	rows = ''.join(P(f'M-10 {y} Q300 {y - 22} 610 {y} V{y + 40} H-10 Z', c, INK, 3) for y, c in ((470, '#a8683c'), (512, '#94583a'), (556, '#7d4836')))
	grow = lambda x, y, s, ph: G(M('s', [.8, 1.12, .8], sprout(0, 0, s, sway=5, ph=ph), ph=ph), x, y)
	return field(y=440, sun=(90, 90, 36)) + rows + shade(410, 556, 90) + who + ''.join(grow(x, y, s, i * .15) for i, (x, y, s) in enumerate(((60, 500, .8), (180, 498, .9), (270, 500, .8), (110, 560, 1.1), (230, 566, 1.2), (540, 560, 1.1)))) + drops + butterfly(150, 270, .7, '#ffb03f') + sparkles((100, 470, .8), (250, 460, .7), cyc=2)

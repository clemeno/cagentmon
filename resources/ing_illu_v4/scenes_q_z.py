"""The scenes of the verbs from Quantumizing to Zigzagging, and of Waiting for API response."""
from kit import *


@scene(4)
def quantumizing():
	wave = lambda k: L('M-20 ' + ' '.join(f'{"" if i == 0 else "L"}{y}' if i == 0 else f'L{-20 + i * 16} {y}' for i, y in enumerate(n(120 + 40 * math.sin(i * .5 + k) * math.exp(-((i - 20) / 9) ** 2) * 1.8) for i in range(41))), '#8ff0ff', 6)
	box = P('M-120 -90 H120 V70 H-120 Z', lin('#8f7fe8', '#5a4bb0'), INK, 3.8) + P('M-120 -90 L-170 -130 L-60 -126 L-20 -90 Z M120 -90 L170 -130 L60 -126 L20 -90 Z', '#a99cf5', INK, 3.8) + G(L('M0 -30 V28 M-20 -26 V-10 C-20 12 20 12 20 -10 V-26', '#ffe98a', 8), 0, -10)
	alive = cat(0, 0, 1.15, kind='happy', m='open')
	ghost = G(P('M-50 0 C-66 -90 -40 -160 0 -160 C40 -160 66 -90 50 0 C40 -12 30 -12 22 2 C12 -12 -4 -12 -12 2 C-22 -12 -40 -12 -50 0 Z', '#e8fbff', '#8fb6ff', 3.6, .85) + P('M-42 -130 L-40 -172 L-14 -152 Z M42 -130 L40 -172 L14 -152 Z', '#e8fbff', '#8fb6ff', 3.6, .85) + L('M-26 -108 l14 14 M-12 -108 l-14 14 M12 -108 l14 14 M26 -108 l-14 14', INK, 4) + L('M-8 -76 q4 6 8 0 q4 6 8 0', INK, 3))
	peep = lambda b, sp: show(M('t', [0, -8, 0], b, cyc=4), *sp)
	both = peep(alive, ((0, .22), (.44, .58), (.8, 1))) + peep(ghost, ((.22, .44), (.58, .8)))
	atoms = ''.join(G(G(E(0, 0, 46, 16, None, c, 4), r=0) + G(E(0, 0, 46, 16, None, c, 4), r=60) + G(E(0, 0, 46, 16, None, c, 4), r=120) + C(0, 0, 8, '#ffffff'), x, y) for x, y, c in ((80, 250, '#ff9df0'), (520, 230, '#ffd34f')))
	flash = show(R(0, 0, 600, 600, '#c9f5ff', o=.5), (.21, .235), (.43, .455), (.57, .595), (.79, .815))
	return sky('space', stars=40) + flip(wave(0), wave(1.57), wave(3.14), wave(4.71), cyc=5) + atoms + glow(300, 330, 230, '#c98fff', .8, .15, 4) + G(P('M-170 -130 L-60 -126 L-20 -90 H20 L60 -126 L170 -130 L120 -90 H-120 Z', '#3f3490'), 300, 460, 1.1) + clip(G(both, 300, 420), 'M60 0 H540 V362 H60 Z') + G(box, 300, 460, 1.1) + sparkles((190, 300, 1.3), (420, 290, 1.5), (110, 420, 1), (500, 420, 1.1), cyc=4) + flash + veil(o=.4)


@scene(2)
def razzle_dazzling():
	coat = ''.join(M('s', [.2, 1, .2], P(f'M{x} {y - 7} L{x + 2} {y - 2} L{x + 7} {y} L{x + 2} {y + 2} L{x} {y + 7} L{x - 2} {y + 2} L{x - 7} {y} L{x - 2} {y - 2} Z', '#fff6c9'), piv=(x, y), cyc=2, ph=(x * 7 + y) % 10 / 10) for x, y in ((-34, 150), (30, 140), (-24, 190), (34, 184), (6, 214), (-36, 230), (24, 240)))
	who = chara(300, 290, 1.25, hair='blond', bangs='side', back='long', eye='violet', face='wink', mou='grin', brow='up', top='suit', c='#c03f8a', c3='#ffd34f', first=coat, extra=tophat('#c03f8a', '#ffd34f'), nod=6, bobs=2, bob=8, left=A([(-116, 60), (-108, 26), (-116, 60)], grip='open', cyc=2), right=A([(108, 26), (116, 60), (108, 26)], grip='open', cyc=2))
	lights = ''.join(flip(C(x, y, 13, a, INK, 3), C(x, y, 13, b, INK, 3), cyc=4) for i, (x, y) in enumerate([(30 + 60 * k, 26) for k in range(10)] + [(26, 86 + 60 * k) for k in range(8)] + [(574, 86 + 60 * k) for k in range(8)]) for a, b in ((('#ffe98a', '#ff6fb0') if i % 2 else ('#ff6fb0', '#ffe98a')),))
	return rays('#7a2f94', '#b04fb0', 300, 290, 16, 2) + glow(300, 290, 270, '#ffe98a', .8, .15, 4) + sparkles((110, 160, 2), (490, 150, 2.2), (90, 430, 1.5), (520, 420, 1.8), (200, 90, 1.3), (410, 80, 1.5), c='#fff6c9', cyc=2) + who + confetti(16) + lights + sparkles((180, 260, 1.4), (430, 250, 1.4), (300, 500, 1.2), cyc=4) + veil(o=.25)


@scene(2)
def razzmatazzing():
	pom = lambda c: ''.join(G(L('M0 0 V-46', INK, 13), r=i * 30) for i in range(12)) + ''.join(G(L('M0 0 V-46', c if i % 2 else lt(c, .45), 8), r=i * 30) for i in range(12))
	boom = lambda x, y, c, ph, k=12: G(M('s', [0, 1, 1.15, 0], ''.join(G(L('M0 -34 V-84', c, 9) + C(0, -100, 6, '#ffffff'), r=i * 360 / k) for i in range(k)), times=[0, .35, .7, 1], ph=ph), x, y)
	jump = M('t', [0, -70, 0], chara(300, 210, .92, hair='red', bangs='swept', back='pony', eye='teal', face='happy', mou='shout', top='tee', c='#ffffff', c2='#5b8fe0', c3='#5b8fe0', bob=0, short=True, nod=5, first=star(0, 170, 26, '#ffd34f'), legs=leg(-1, [(-40, 410), (-120, 330), (-40, 410)], 'x', '#ffffff', bare=True, sock='#ffffff') + leg(1, [(40, 410), (120, 330), (40, 410)], 'x', '#ffffff', bare=True, sock='#ffffff'), low=skirt('#e0484f', 6), left=A([(-116, 90), (-108, 0), (-116, 90)], hold=pom('#ff6f91'), cyc=1), right=A([(116, 90), (108, 0), (116, 90)], hold=pom('#ffd34f'), cyc=1)))
	return sky('night', stars=26) + boom(100, 130, '#ff8fc4', 0) + boom(500, 110, '#8ff0ff', .35) + boom(480, 330, '#ffd34f', .65, 10) + boom(90, 360, '#b0ff9a', .8, 10) + P('M-10 480 H610 V610 H-10 Z', lin('#5fae6b', '#2f6e4a')) + ''.join(L(f'M{x} 480 L{x + (x - 300) * .4} 610', '#ffffff', 5, .6) for x in (60, 180, 300, 420, 540)) + M('s', [1, .5, 1], shade(300, 566, 110), piv=(300, 566)) + jump + confetti(16) + veil(o=.3)


@scene(4)
def recombobulating():
	t = [0, .12, .55, .68, .94, 1]
	part = lambda b, dx, dy, r_, piv: M('t', [(dx, dy), (dx, dy), (0, 0), (0, 0), (0, 0), (dx, dy)], M('r', [r_, r_, 0, 0, 0, r_], b, piv=piv, times=t), times=t)
	hd = lambda f, m: head(hair='purple', bangs='boy', spiky=True, eye='teal', face=f, mou=m, brow='up', nod=0)
	hpart = show(hair_back('boy', HAIR['purple']) + hd('spiral', 'wavy'), (0, .62)) + show(hair_back('boy', HAIR['purple']) + hd('star', 'grin'), (.62, 1))
	fig = part(torso('hoodie', '#58b58c'), 30, 70, 24, (0, 180)) + part(arm(-1, (-108, 60), '#58b58c', grip='open'), -90, 50, -70, (-60, 120)) + part(arm(1, (108, 60), '#58b58c', grip='thumb'), 100, -20, 80, (60, 120)) + part(hpart, -40, -90, -26, (0, 0))
	arrows = show(spin(L('M300 60 A240 240 0 0 1 540 300', '#ffffff', 13, .85) + P('M560 286 L540 326 L516 288 Z', '#ffffff') + L('M300 540 A240 240 0 0 1 60 300', '#ffffff', 13, .85) + P('M40 314 L60 274 L84 312 Z', '#ffffff'), 300, 300, 2), (0, .6))
	return rays('#8a78e0', '#9f8ff0', turn=-2) + glow(300, 300, 250, '#ffffff', .5) + arrows + G(fig, 300, 270, 1.3) + show(burst(300, 300, 270, '#ffffff', '#ffe98a', 13, cyc=16), (.6, .64)) + show(focus('#ffffff', r=250) + sparkles((90, 120, 1.8), (510, 130, 1.8), (100, 460, 1.3), (510, 470, 1.4), c='#ffe98a', cyc=4), (.64, .95)) + sparkles((60, 60, .8)) + veil(o=.22)


@scene(4)
def reticulating():
	def h(x, z, k):
		return 26 * math.sin(x / 74 + k) + 22 * math.cos(z * 1.1 + k)
	def net(k):
		pt = lambda i, j: ((300 + (i - 7) * (30 + j * 9)), 260 + j * j * 4.2 + j * 14 + h((i - 7) * 44, j, k) * (.5 + j * .09))
		row = ''.join('M' + ' L'.join(f'{n(x)} {n(y)}' for x, y in (pt(i, j) for i in range(15))) for j in range(8))
		col = ''.join('M' + ' L'.join(f'{n(x)} {n(y)}' for x, y in (pt(i, j) for j in range(8))) for i in range(15))
		return L(row + col, '#8ff0ff', 9, .22) + L(row + col, '#c9fbff', 3) + ''.join(C(*pt(i, j), 5, c) for i, j, c in ((2, 3, '#ff8fc4'), (7, 4, '#ffd34f'), (11, 2, '#b0ff9a'), (9, 6, '#ff8fc4'), (4, 6, '#b0ff9a')))
	who = chara(300, 160, .86, hair='navy', bangs='side', back='bob', eye='teal', face='fierce', mou='smile', brow='firm', top='lab', c='#ffffff', c2='#8f6bd1', extra=glasses('#8ff0ff'), left=A([(-114, 110), (-110, 80), (-114, 110)], grip='open'), right=A([(110, 80), (114, 110), (110, 80)], grip='open'))
	return R(0, 0, 600, 600, lin('#1b1a50', '#5a2f8a', '#ff8fb0')) + ''.join(L(f'M0 {y} H600', '#ffffff', 2, .12) for y in range(20, 260, 24)) + glow(300, 210, 230, '#ff9df0', .7) + who + P('M-10 300 C150 260 450 260 610 300 V610 H-10 Z', lin((0, '#2a1f6b', .55), (1, '#1b1440'))) + flip(*[net(2 * math.pi * k / 24) for k in range(24)]) + ''.join(M('t', [0, -330], L(f'M{x} 560 v-26', '#8ff0ff', 5, .8), ph=p, ease=False) for x, p in ((70, 0), (180, .4), (420, .2), (540, .7))) + sparkles((90, 120, 1.2), (510, 110, 1.4), cyc=2) + veil(o=.4)


@scene(4)
def roosting():
	def hen(x, y, s, c, ph, sx=1):
		b = P('M-60 -30 C-92 -50 -100 -86 -84 -100 C-70 -84 -50 -76 -36 -70 Z', dk(c, .15), INK, 3.6) + P('M-66 -20 C-70 -70 -30 -70 0 -84 C4 -130 60 -130 62 -86 C74 -40 50 4 0 4 C-40 4 -62 0 -66 -20 Z', lin(lt(c, .2), dk(c, .08)), INK, 3.8) + P('M-44 -24 C-40 -54 0 -56 16 -34 C6 -8 -34 -6 -44 -24 Z', dk(c, .12), INK, 3.2) + P('M14 -118 C8 -138 24 -140 26 -128 C28 -144 46 -142 44 -126 C56 -134 62 -120 52 -110 Z', '#e0484f', INK, 3.2) + P('M58 -92 L82 -84 L58 -76 Z', '#ffb03f', INK, 3) + P('M58 -74 q10 12 0 22 q-10 -10 0 -22 Z', '#e0484f', INK, 2.6) + show(L('M28 -92 q8 8 16 0', INK, 4), (0, .8), (.9, 1)) + show(E(36, -92, 5, 7, INK) + C(34, -95, 2, '#ffffff'), (.8, .9)) + E(28, -80, 7, 4, '#ff8f8f', o=.6)
		return G(M('s', [(1, 1), (1.03, .96), (1, 1)], b, cyc=2, ph=ph), x, y, s, sx=sx if sx != 1 else None)
	wall = R(0, 0, 600, 600, lin('#4a3a5a', '#7a5060')) + L(' '.join(f'M0 {y} H600' for y in range(60, 600, 66)), '#33264a', 4, .6)
	win = R(60, 50, 190, 160, lin(*SKIES['night']), '#8a5a4a', 12) + C(190, 104, 30, '#fdf6d8') + C(203, 96, 26, '#27377a') + L('M155 50 V210 M60 130 H250', '#8a5a4a', 7) + ''.join(twinkle(x, y, .5, ph=p) for x, y, p in ((90, 84, 0), (110, 170, .4), (220, 180, .7)))
	perch = L('M-10 400 H610', INK, 28) + L('M-10 400 H610', '#a8744f', 20) + L('M80 400 V610 M520 400 V610', INK, 26) + L('M80 400 V610 M520 400 V610', '#8a5a40', 18)
	straw = ''.join(L(f'M{x} {590 - (i * 13) % 26} l{(i * 17) % 40 - 20} -{20 + (i * 7) % 16}', '#e8c06a', 6) for i, x in enumerate(range(10, 600, 22)))
	zz = ''.join(rise(glyph('z', 0, 0, s, '#ffffff'), x, y, -110, 2, dx=30) for x, y, s in ((200, 270, .7), (380, 260, .8), (560, 280, .6)))
	return wall + win + P('M60 210 L250 210 L460 600 H150 Z', lin((0, '#cfd8ff', .3), (1, '#cfd8ff', 0))) + perch + hen(140, 392, 1.05, '#d9824f', 0) + hen(300, 392, 1.25, '#ffffff', .2) + hen(470, 392, 1.05, '#8a7a9a', .4) + G(chick(0, 0, .5, kind='closed', hop=0), 386, 394) + R(0, 560, 600, 50, '#c99a4a') + straw + zz + veil('#120f33', .5)


@scene(3)
def ruminating():
	jaw = [(0, 0), (12, 6), (0, 12), (-12, 6), (0, 0)]
	hd = P('M-110 -60 C-160 -80 -176 -40 -120 -24 Z M110 -60 C160 -80 176 -40 120 -24 Z', '#ffffff', INK, 3.8) + P('M-66 -120 C-90 -140 -92 -170 -78 -178 C-74 -154 -50 -146 -40 -134 Z M66 -120 C90 -140 92 -170 78 -178 C74 -154 50 -146 40 -134 Z', '#f0dcb8', INK, 3.6) + P('M-104 -30 C-110 -110 -60 -140 0 -140 C60 -140 110 -110 104 -30 C100 30 70 60 0 60 C-70 60 -100 30 -104 -30 Z', '#ffffff', INK, 3.8) + P('M20 -138 C74 -134 108 -100 104 -30 C100 -4 70 -6 50 -26 C26 -50 10 -100 20 -138 Z', '#4a3f5a') + P('M-34 -138 C-20 -160 20 -160 34 -138 C20 -110 -20 -110 -34 -138 Z', '#4a3f5a', INK, 3)
	hd += L('M-62 -44 q16 14 32 0', INK, 5) + L('M32 -44 q16 14 32 0', '#ffffff', 5) + E(-76, -14, 14, 8, '#ff8f8f', o=.6)
	muzzle = M('t', jaw, P('M-76 30 C-80 -10 80 -10 76 30 C76 84 -76 84 -76 30 Z', '#ffb8c4', INK, 3.8) + E(-28, 22, 8, 11, '#a84f68') + E(28, 22, 8, 11, '#a84f68') + L('M-34 52 Q0 66 34 52', '#a84f68', 4.4) + L('M40 54 C70 50 90 60 110 40 M96 48 l12 14', '#4fa85a', 6), cyc=4, ease=False)
	body = P('M-190 200 C-210 20 -120 -10 0 0 C130 -10 220 20 200 200 Z', '#ffffff', INK, 3.8) + P('M-190 160 C-150 100 -100 120 -110 200 H-190 Z M90 4 C80 60 150 90 196 60 C180 10 130 -2 90 4 Z M20 200 C10 150 70 130 90 200 Z', '#4a3f5a') + R(-46, 0, 92, 18, '#e0484f', INK, 3.4, r=8) + C(0, 30, 21, '#ffd34f', INK, 3.6) + L('M-10 34 H10', INK, 3)
	ideas = flip(G(L('M0 24 V-14 M0 0 q-24 -4 -26 -26 q24 0 26 26 M0 -6 q22 -4 26 -28 q-22 0 -26 28', '#4fa85a', 7)), glyph('?', 0, -4, 1, '#8f6bd1'), G(star(0, -4, 27)))
	return field('dawn', '#8fcf78', 440, ((120, 120, .9), (300, 60, .6)), None) + tufts(500, '#4fa85a', 9, 2) + G(body, 270, 420) + G(M('t', [0, 6, 0], M('r', [-2, 3, -2], hd + muzzle)), 270, 330) + bubble(480, 120, 1.15, ideas, True, -1) + ''.join(flower(x, y, .8, c, stem=50, ph=x % 7 / 7) for x, y, c in ((40, 580, '#ffffff'), (520, 590, '#ffd34f'), (570, 560, '#ff8fb0'))) + butterfly(90, 330, .7, '#ffb03f', 3) + veil(o=.15)


@scene(1)
def sauting():
	bits = [P('M-8 16 L-6 0 H6 L8 16 Z', '#9fe07a', INK, 2.6) + P('M-20 0 C-28 -14 -10 -26 0 -20 C10 -28 28 -14 20 0 Z', '#3fae5a', INK, 3), P('M-18 6 C-20 -16 20 -16 18 6 Z M-6 6 H6 V20 H-6 Z', '#f0dcb8', INK, 3), C(0, 0, 14, None, INK, 12) + C(0, 0, 14, None, '#e0484f', 7), E(0, 0, 16, 11, '#ff9d4f', INK, 3), C(0, 0, 13, '#ffd34f', INK, 3) + C(0, 0, 5, '#fff6c9'), P('M-16 -4 C-6 -20 20 -10 16 8 C6 18 -14 12 -16 -4 Z', '#ff8f8f', INK, 3)]
	toss = ''.join(G(M('t', [(-50 + i * 14, 0), (-66 + i * 14, -110 - i * 23 % 60), (-10 + i * 8, -190 - i * 37 % 60), (60 - i * 6, -90), (-50 + i * 14, 0)], spin(b, 0, 0, 1 if i % 2 else -1), ph=i * .02, ease=False), 400, 400) for i, b in enumerate(bits))
	pan = P('M-110 -8 Q-96 40 -56 40 H56 Q96 40 110 -8 Z', lin('#6a6488', '#2d2747'), INK, 3.8) + E(0, -8, 110, 21, '#3b3558', INK, 3.8) + E(0, -6, 90, 14, '#5a5478')
	who, arms = chara(150, 230, 1.1, hair='teal', bangs='swept', back='pony', eye='amber', face='fierce', mou='grin', brow='firm', top='apron', c='#ffffff', c2='#e0605a', extra=headband('#ffd34f'), look=.9, bobs=2, bob=8, split=True, right=A([(106, 150), (112, 118), (106, 150)], hold=M('r', [0, -9, 0], L('M0 0 H80', INK, 17) + L('M0 0 H80', '#c98a52', 9) + G(pan, 178, 2))), left=A((-60, 200)))
	return kitchen('#ffd9b8', window=(60, 60, 1, 1), out='sunset') + R(0, 0, 600, 600, '#8a2f3f', o=.14) + glow(420, 420, 260, '#ffb347', .7, .2, 2) + who + ''.join(flame(x, 566, .9, 3) for x in (330, 400, 470)) + R(250, 552, 360, 70, '#5a5478', INK, 3.8, r=8) + toss + arms + steam(520, 330, 1.2, 3) + sparkles((330, 120, 1.1), (530, 170, 1.3), c='#fff3b0', cyc=2) + veil(o=.28)


@scene(1)
def scampering():
	c = '#d9824f'
	l = lambda x, y, ph, k: G(limb((0, 0), [(40, 40), (0, 50), (-44, 38), (-20, 12), (24, 14), (40, 40)], 30, 28, k, bone(30, 12, 9, c), bone(28, 9, 7, c), lambda lv: E(6, 2, 15, 8, lt(c, .3), INK, 3), cyc=2, ph=ph, ease=False, times=[0, .25, .5, .65, .85, 1]), x, y)
	tail = lambda k: P(f'M-70 10 C-130 {20 + k} -190 {-20 - k} -180 {-90 + k} C-176 {-140} -110 {-150 + k} -104 {-104} C-100 -70 -130 -60 -118 -40 C-104 -24 -80 -30 -60 -24 Z', lin(lt(c, .35), c), INK, 3.8) + L(f'M-150 {-100 + k} C-150 -60 -130 -30 -90 -10', lt(c, .6), 9, .8)
	sq = flip(tail(0), tail(9), tail(0), tail(-7), cyc=2) + l(-44, 24, .3, -1) + l(52, 24, .05, 1) + P('M-80 10 C-80 -40 -20 -50 30 -40 C70 -34 90 0 70 26 C40 50 -70 50 -80 10 Z', lin(lt(c, .15), c), INK, 3.8) + P('M-30 36 C0 14 50 14 66 28 C40 46 -10 48 -30 36 Z', '#fff1dc') + P('M44 -60 L40 -104 L66 -84 Q80 -88 94 -82 L116 -102 L114 -54 C124 -20 100 0 78 0 C54 0 36 -24 44 -60 Z', c, INK, 3.8) + mug(82, -44, 1.1, 'dot', 17, 'cat') + l(-30, 28, .38, -1) + l(62, 26, .13, 1) + G(P('M-16 -4 C-18 20 -4 30 0 34 C4 30 18 20 16 -4 Z', '#c98a4f', INK, 3) + P('M-20 -4 C-20 -20 20 -20 20 -4 Z', '#8a5a3a', INK, 3) + L('M0 -16 v-8', INK, 5), 118, -8, 1, 14)
	return sky('day', None, [(150, 110, .9), (470, 160, .7)]) + hills(380, '#a8dc8a') + fly(G(tree(0, 0, 1.5, '#f0a04b'), 0, 470), (780, 0), (-180, 0), 0) + fly(G(tree(0, 0, 1.2, '#e0705a'), 0, 460), (760, 0), (-160, 0), .5) + R(0, 460, 600, 150, lin('#c9a05f', '#8a6a44')) + R(0, 456, 600, 14, '#8fc46a') + speed('#fff6e0', .6, 12, 2) + shade(300, 548, 130) + G(M('t', [0, -30, 0], M('r', [-6, 7, -6], sq, cyc=2), cyc=2), 300, 480, 1.2) + ''.join(fly(spin(LEAF, 0, 0, 2), (640, y), (-60, y + 90), p) for y, p in ((90, 0), (240, .4), (340, .75))) + ''.join(fly(M('s', [.2, 1.2, .2], C(0, 0, 20, '#fff1dc', None, 0, .8)), (190, 546), (-40, 530), p, 2) for p in (0, .5)) + veil(o=.2)


@scene(2)
def schlepping():
	bag = lambda c, w=66, h=78: L(f'M{-w * .3} 0 q{w * .3} -34 {w * .6} 0', INK, 9) + R(-w / 2, 0, w, h, c, INK, 3.8, r=5) + R(-w / 2, h * .3, w, 12, lt(c, .5))
	box = lambda y, w, h, c, r_: G(R(-w / 2, -h, w, h, lin(lt(c, .2), c), INK, 3.8, r=4) + R(-9, -h, 18, h, '#fff1dc', INK, 2.4), 0, y, 1, r_)
	load = M('r', [-3, 3, -3], box(196, 170, 96, '#d9a066', -3) + box(100, 140, 86, '#8fc4f0', 4) + box(14, 110, 70, '#ff9dbd', -5) + box(-56, 80, 54, '#ffd34f', 6) + G(cat(0, 0, .55, kind='closed'), 0, -108), piv=(0, 200), cyc=2)
	who = chara(330, 260, .84, r=13, hair='brown', bangs='swept', back='bob', eye='green', face='tight', mou='teeth', brow='sad', top='hoodie', c='#58b58c', nod=3, bobs=2, bob=9, behind=G(load, -78, 20), legs=run('#5a5fa0', '#e0484f', 40, 20, 1, 404), left=A((-72, 226), hold=G(bag('#ff8f6b'), 0, 8)), right=A((80, 222), hold=G(bag('#8f6bd1'), 0, 8)), over=sweat(104, -46, 1.2, 2) + sweat(-100, 10, .9, 2, .3))
	return city('day', 470) + cloud(450, 90, .8) + R(0, 470, 600, 140, lin('#e3d3e8', '#b39cc4')) + fly(L('M0 0 H90', '#ffffff', 9, .8), (660, 540), (-160, 540)) + fly(L('M0 0 H90', '#ffffff', 9, .8), (660, 540), (-160, 540), .5) + shade(300, 588, 130) + who + L('M120 480 q-14 -10 -10 -26 M500 470 q14 -10 8 -28', '#ffffff', 6) + veil(o=.18)


@scene(1)
def scurrying():
	def mouse(c, ph):
		legs_ = flip(L('M-30 0 l-12 14 M-14 2 l8 14 M16 2 l-8 14 M32 0 l14 12', INK, 9), L('M-30 0 l10 14 M-14 2 l-10 14 M16 2 l12 14 M32 0 l-8 14', INK, 9), cyc=5)
		return M('t', [0, -9, 0], legs_ + M('r', [-8, 8, -8], L('M-50 -14 C-84 -10 -90 -40 -118 -30', INK, 10) + L('M-50 -14 C-84 -10 -90 -40 -118 -30', '#ffb3c1', 5), piv=(-50, -14), cyc=3) + P('M-54 -4 C-60 -50 0 -62 34 -44 C58 -34 74 -16 72 -4 C50 8 -40 8 -54 -4 Z', lin(lt(c, .3), c), INK, 3.6) + C(16, -52, 19, c, INK, 3.4) + C(16, -52, 11, '#ffb3c1') + E(46, -26, 5, 7, INK) + C(44, -29, 2.2, '#ffffff') + C(73, -8, 6, '#ff8fa0', INK, 2.6) + E(40, -12, 6, 4, '#ff8f8f', o=.6) + L('M62 -4 l18 8 M62 -10 l20 0', INK, 2.2), cyc=5, ph=ph)
	cheese = P('M-34 0 L30 -34 Q44 -20 40 0 Z M-34 0 H40 V22 H-34 Z', '#ffd34f', INK, 3.4) + C(-6, 11, 6, '#e0a02f') + C(20, 10, 5, '#e0a02f') + C(20, -10, 4, '#e0a02f')
	run_ = lambda y, s, c, p, x=G(''): fly(G(mouse(c, p) + x, 0, 0, s), (-150, y), (720, y), p)
	hole = P('M470 440 V390 C470 340 560 340 560 390 V440 Z', '#2d1b33', INK, 4)
	return room('#ffe3b8', '#c98a5c', 440, (70, 60, 170, 170)) + G(R(-60, -50, 120, 100, '#ffffff', '#8a5a4a', 9) + G(cat(0, 0, .6, kind='happy'), 0, 44), 390, 160) + R(0, 410, 600, 30, '#fff6e0', INK, 3.4) + hole + E(300, 550, 280, 40, '#8fc4e8', INK, 3.4) + E(300, 550, 230, 28, '#c9e4f8') + speed('#ffffff', .5, 8, 2, 430, 600, False) + run_(490, .85, '#a9a5c4', .05) + run_(500, .85, '#c9a58a', .45) + run_(545, 1.1, '#8a86a8', .7, G(cheese, 0, -66, .8)) + run_(556, 1.1, '#c9a58a', .25) + run_(590, 1.25, '#a9a5c4', .95) + flip(L('M160 380 l-10 -24 M190 376 v-26', '#ffffff', 7), '', cyc=3) + veil(o=.2)


@scene(2)
def seasoning():
	hold_ = [(100, 14), (104, 2), (100, 14)]
	salt = ''.join(fly(R(-3.4, -3.4, 6.8, 6.8, '#ffffff', INK, 1.4), (x0, 250), (x1, 470), p, 3) for x0, x1, p in ((418, 380, 0), (424, 420, .15), (430, 460, .3), (420, 400, .45), (426, 440, .6), (432, 480, .75), (422, 360, .88)))
	who, arms = chara(280, 230, 1.18, hair='black', bangs='boy', back='pony', eye='teal', face='closed', mou='cat', brow='up', top='tee', c='#ffffff', c2='#ffffff', short=True, extra='', tilt=-7, look=.5, split=True, right=A(hold_, cyc=4, hold='', grip='flat'), left=A((-62, 196)))
	shades = G(R(-62, -4, 52, 32, '#2d2440', INK, 3.4, r=12) + R(10, -4, 52, 32, '#2d2440', INK, 3.4, r=12) + L('M-10 6 H10 M-62 4 L-78 0 M62 4 L78 0', INK, 5) + L('M-52 18 l12 -14 M20 18 l12 -14', '#ffffff', 5, .8), 282, 246, 1.18, -7)
	steak = plate(410, 530, 170, '#ffffff') + P('M290 510 C280 470 340 450 400 456 C460 446 540 460 530 504 C520 540 300 544 290 510 Z', lin('#c9704f', '#8a3f33'), INK, 3.8) + P('M306 508 C300 480 350 466 402 470 C458 462 520 474 514 502', None, '#ffd9b8', 8) + L('M350 490 l30 -14 M400 498 l34 -16 M450 502 l30 -14', '#5a2a2a', 6) + L('M300 536 q-20 -20 -36 -10', '#58b86e', 9)
	return R(0, 0, 600, 600, lin('#3a2a4f', '#8a4a5a')) + P('M340 -10 H500 L600 520 H260 Z', lin((0, '#fff3c9', .65), (1, '#fff3c9', .1))) + who + shades + table(490, '#6a4a5f') + steak + arms + salt + sparkles((330, 420, 1.4), (490, 410, 1.6), (410, 390, 1.1), c='#fff6c9', cyc=3) + steam(410, 430, 1.1, 3) + veil(o=.4)


@scene(3)
def shenaniganing():
	bucket = M('r', [0, 0, 0, 118, 118, 0], P('M-34 -50 H34 L26 20 H-26 Z', '#7fb3f0', INK, 3.8) + L('M-34 -50 C-30 -90 30 -90 34 -50', INK, 6), piv=(0, 0), times=[0, .5, .54, .66, .94, 1])
	water = show(M('s', [(1, .1), (1, 1), (1, 1)], P('M-30 0 C-44 60 -40 120 -52 190 H52 C40 120 44 60 30 0 Z', lin('#c9f0ff', '#7fc8f5'), INK, 3.4) + L('M-10 30 V160 M12 50 V170', '#ffffff', 6), piv=(0, 0), times=[0, .3, 1]), (.64, .8))
	pull = lambda f, m: chara(150, 280, .98, hair='orange', bangs='boy', back='boy', spiky=True, eye='green', face=f, mou=m, brow='doubt', top='hoodie', c='#ffd34f', look=.8, blink=False, legs=stand('#5a5fa0', '#e0484f'), right=A([(104, 60), (104, 60), (108, 120), (108, 120), (104, 60)], times=[0, .48, .54, .92, 1]), left=A((-20, 66), grip='flat'), bobs=6, bob=6)
	vict = lambda f, m, x='': chara(450, 330, .8, hair='navy', bangs='blunt', back='bob', eye='blue', face=f, mou=m, top='sweater', c='#ff8fb0', blink=False, legs=stand('#5a4bb0'), left=A((-96, 150) if f == 'calm' else (-108, 40), grip='open'), right=A((60, 200) if f == 'calm' else (108, 40), grip='open'), over=x)
	rope = flip(L('M240 340 C260 200 380 60 440 56', INK, 4), L('M240 344 C270 200 380 64 440 56', INK, 4), cyc=6)
	wet = ''.join(sweat(x, y, .8, 3, x % 5 / 5) for x, y in ((-104, -40), (100, -60), (-60, -130), (70, -124)))
	return room('#c9e8dc', '#b98a62', 500, (40, 60, 150, 150)) + G(R(-80, 0, 160, 330, '#c98455', INK, 3.8, r=4) + R(-60, 20, 120, 120, '#b3714a', INK, 3) + R(-60, 160, 120, 150, '#b3714a', INK, 3), 450, 172) + rope + show(pull('half', 'cat'), (0, .54)) + show(pull('tight', 'shout'), (.54, 1)) + show(vict('calm', 'smile'), (0, .66), (.97, 1)) + show(vict('wide', 'shout', wet), (.66, .97)) + G(water, 450, 90) + G(bucket, 450, 96) + show(burst(450, 270, 80, '#ffffff', '#8fd8ff', cyc=8) + focus('#ffffff', 450, 270, 190), (.68, .8)) + show(E(450, 566, 120, 18, '#a9defa', INK, 3), (.72, .97)) + veil(o=.18)


@scene(1)
def shimmying():
	fringe = lambda k: ''.join(L(f'M{x} {y} q{k * (1 if (i + j) % 2 else -1)} 12 {k} 24', '#ffe98a', 5) for j, y in enumerate((150, 182, 214)) for i, x in enumerate(range(-44, 50, 11)))
	who = chara(300, 230, 1.16, hair='red', bangs='side', back='long', eye='green', face='happy', mou='open', top='dress', c='#e0a02f', nod=6, bobs=2, bob=6, blink=False, legs=stand('x', '#e0484f', bare=True), low=skirt('#e0a02f', 8), extra=headband('#ffd34f') + G(P('M0 0 C-20 -30 0 -60 14 -66 C24 -40 20 -14 0 0 Z', '#ff8fb0', INK, 3.2), -62, -42), first=flip(fringe(9), fringe(-9), cyc=4), left=A([(-112, 120), (-116, 90), (-112, 120)], grip='open', cyc=4), right=A([(116, 90), (112, 120), (116, 90)], grip='open', cyc=4))
	swing_ = M('t', [(-15, 0), (15, 0), (-15, 0)], M('r', [4, -4, 4], who, piv=(300, 420), cyc=2), cyc=2)
	marks = flip(L('M150 330 q-22 24 0 50 M450 330 q22 24 0 50', '#ffffff', 7), L('M130 320 q-28 34 0 70 M470 320 q28 34 0 70', '#ffffff', 7), cyc=3)
	return stage('#8a2f5a', ((120, '#ffd34f'), (300, '#ff9df0'), (480, '#ffb07a')), 500) + ''.join(flip(C(30 + i * 60, 30, 12, a, INK, 3), C(30 + i * 60, 30, 12, b, INK, 3), cyc=2) for i in range(10) for a, b in ((('#fff6c9', '#ff9d6b') if i % 2 else ('#ff9d6b', '#fff6c9')),)) + shade(300, 570, 140) + swing_ + marks + sparkles((110, 160, 1.4), (490, 170, 1.5), (90, 450, 1), (520, 440, 1.1), c='#fff3b0', cyc=2) + note(90, 270, 1.3, '#8ff0ff') + note(520, 290, 1.3, '#ff8fc4', True) + veil(o=.35)


@scene(3)
def simmering():
	pot_ = pot(300, 500, 1.5, '#e0605a', '#ffb765')
	lid_ = M('t', [0, -9, 0, -5, 0, 0], M('r', [0, 3, 0, -3, 0, 0], lid(300, 366, 1.5, '#e0605a'), piv=(300, 366), cyc=2), cyc=2)
	face_ = mug(300, 446, 2.1, 'closed', 24, 'smile')
	foam = ''.join(G(M('t', [(0, 0), (d, 44)], M('s', [1, 1, 0], C(0, 0, 10, '#fff1dc', INK, 2.6), ph=p, cyc=2), ph=p, cyc=2, ease=False), x, 372) for x, d, p in ((172, -6, 0), (428, 6, .3)))
	c = cat(0, 0, 1, '#8a86b8', kind='closed')
	return kitchen('#ffd9b8', out='night', window=(400, 40, 150, 140)) + glow(300, 460, 280, '#ffb347', .45, .06, 2) + R(-10, 520, 620, 100, lin('#6a6488', '#3b3558'), INK, 3.8) + ''.join(flame(x, 528, .36, 5, True) for x in range(210, 400, 30)) + R(150, 498, 300, 14, '#2d2747', INK, 3, r=6) + pot_ + face_ + foam + lid_ + ''.join(steam(x, 320, 1.3, 3) for x in (200, 300, 400)) + G(M('s', [(1, 1), (1.03, .97), (1, 1)], c, cyc=1), 520, 524) + rise(glyph('z', 0, 0, .6, '#ffffff'), 560, 380, -110, 2) + ''.join(C(x, 574, 15, '#c9cbe0', INK, 3.4) + L(f'M{x} 574 v-11', INK, 4) for x in (90, 150, 420, 480)) + G(L('M0 0 L30 -96', INK, 14) + L('M0 0 L30 -96', '#c98a52', 8), 70, 522) + veil(o=.35)


@scene(1)
def skedaddling():
	bee_ = lambda s: G(M('s', [(1, 1), (1, .3), (1, 1)], E(-4, -20, 11, 15, '#e8f8ff', INK, 2.6), piv=(0, -8), cyc=8) + E(0, 0, 21, 15, '#ffd34f', INK, 3) + L('M-6 -13 V13 M5 -13 V13', INK, 6) + L('M8 -8 l10 5', INK, 3.4) + C(14, 0, 3, INK), 0, 0, s)
	swarm = ''.join(G(M('t', [(-8, 0), (10, -14), (-6, 8), (-8, 0)], bee_(s), cyc=2, ph=p), x, y) for x, y, s, p in ((70, 180, 1.2, 0), (130, 260, 1, .3), (60, 320, 1.1, .5), (150, 150, .9, .7), (40, 420, 1, .2)))
	who = chara(350, 180, .92, r=14, hair='green', bangs='boy', back='boy', spiky=True, face='blank', mou='shout', brow='up', top='tee', c='#ff8f6b', short=True, look=1, nod=4, bobs=4, bob=12, legs=run('#5b8fe0', '#ffffff', 86, 80, 2, 408), left=A([(96, 60), (112, 20), (96, 60)], grip='open', back=True, cyc=4), right=A([(116, 60), (124, 100), (116, 60)], grip='open', cyc=4), over=sweat(-90, -70, 1.1, 4) + sweat(-110, -10, .9, 4, .4))
	return sky('day', None, [(200, 90, .8)]) + hills(420, '#8fd08a', 20) + fly(G(tree(0, 0, 1.3), 0, 470), (760, 0), (-160, 0), .2) + R(0, 460, 600, 150, lin('#f0d59a', '#d0a060')) + speed('#ffffff', .8, 20, 3) + shade(330, 566, 100) + swarm + who + ''.join(fly(M('s', [.3, 1.5, .2], C(0, 0, 26, '#fff6e0', INK, 2.6, .9)), (230, 552), (-60, 530 - 20 * i), i / 3, 2) for i in range(3)) + veil(o=.12)


@scene(4)
def sketching():
	pad = G(R(-130, -100, 260, 210, '#fffdf6', INK, 3.8, r=6) + ''.join(C(-110 + i * 27, -100, 7, '#d9d3ea', INK, 2.4) for i in range(9)), 0, 0)
	g = '#5a5478'
	strokes = [C(0, 0, 58, None, g, 5), L('M-52 -28 L-54 -72 L-22 -54 M52 -28 L54 -72 L22 -54', g, 5), E(-22, -6, 7, 10, g) + E(22, -6, 7, 10, g) + C(-24, -10, 2.6, '#ffffff') + C(20, -10, 2.6, '#ffffff'), L('M-12 16 q6 8 12 0 q6 8 12 0', g, 4.4), L('M-44 10 H-84 M-44 20 L-80 30 M44 10 H84 M44 20 L80 30', g, 3.4) + P('M-40 26 q10 8 18 0 M24 26 q8 8 16 0', None, '#ff8fb0', 5)]
	pic = ''.join(show(s, (.08 + i * .16, .97)) for i, s in enumerate(strokes))
	pencil = G(R(-6, -68, 12, 74, '#ffd34f', INK, 3) + P('M-6 6 H6 L0 22 Z', '#fff1dc', INK, 2.8) + R(-6, -80, 12, 13, '#ff8fb0', INK, 2.8, r=3), -6, 8, 1, 32)
	who, arms = chara(280, 200, 1.14, hair='purple', bangs='side', back='bun', eye='teal', face='calm', mou='cat', brow='firm', top='shirt', c='#ffb765', c2='#ffffff', tilt=6, split=True, extra=G(R(-5, -44, 10, 62, '#8fd6b0', INK, 2.8) + P('M-5 -44 H5 L0 -58 Z', '#fff1dc', INK, 2.6), 84, -30, 1, 30), right=A([(50, 190), (90, 176), (46, 166), (86, 206), (40, 214), (50, 190)], hold=pencil, cyc=2), left=A((-108, 206)))
	model = cat(0, 0, 1, kind='dot')
	return field('day', '#8fdc78', 450, ((110, 110, .8), (470, 90, .9)), None) + G(tree(0, 0, 1.7, '#ff9dbd', sway=1), 560, 500) + G(model, 510, 480) + who + G(pad + G(pic, -10, 16), 280, 490, 1.05, -3) + arms + fall(PETAL, 8, 1, drift=-140) + show(sparkles((180, 430, 1.1), (400, 420, 1.2), cyc=6), (.8, .97)) + veil(o=.14)


@scene(2)
def slithering():
	def snake(k):
		pts = [(70 + i * 9.2, 440 + 46 * math.sin(i * .28 - k) * min(1, (46 - i) / 14 + .25)) for i in range(47)]
		d = 'M' + ' L'.join(f'{n(x)} {n(y)}' for x, y in pts)
		x, y = pts[-1]
		spots = ''.join(E(*pts[i], 10, 7, '#ffe98a') for i in range(6, 42, 5))
		hd = P('M-26 -4 C-30 -70 70 -70 74 -20 C76 14 30 26 0 22 C-16 20 -26 12 -26 -4 Z', lin('#a8e87a', '#5cb45a'), INK, 3.8) + E(6, -38, 14, 17, '#ffffff', INK, 3.2) + E(42, -38, 14, 17, '#ffffff', INK, 3.2) + E(10, -36, 6, 9, INK) + E(46, -36, 6, 9, INK) + C(8, -40, 2.6, '#ffffff') + C(44, -40, 2.6, '#ffffff') + L('M10 2 Q34 14 60 -6', INK, 3.6) + E(-4, -8, 8, 5, '#ff8f8f', o=.7)
		return L(d, INK, 52) + L(d, '#6cc45f', 44) + L(d, '#a8e87a', 14, .8) + spots + G(hd, x - 6, y - 14, 1.2)
	tongue = lambda y: show(L('M584 0 h20', '#e0484f', 5), (0, .1))
	seq = [snake(2 * math.pi * k / 20) + (G(L('M74 -10 h26 l10 -7 M100 -10 l10 7', INK, 9) + L('M74 -10 h26 l10 -7 M100 -10 l10 7', '#ff5f7a', 5), 70 + 46 * 9.2 - 10, 426 + 46 * math.sin(46 * .28 - 2 * math.pi * k / 20) * .25, 1.05) if k % 10 in (2, 3, 4, 6, 7) else '') for k in range(20)]
	grass = lambda y, c: M('t', [(0, 0), (-600, 0)], ''.join(P(f'M{x} {y} l8 -{34 + (x * 7) % 26} l8 {34 + (x * 7) % 26} Z', c) for x in range(-20, 1220, 24)), ease=False)
	return sky('mint', (470, 100, 40), [(150, 110, .9)]) + fly(G(tree(0, 0, 1.4, '#58b56e'), 0, 380), (760, 0), (-160, 0), .3) + hills(360, '#8fd97a', 14) + R(0, 376, 600, 240, lin('#8fd97a', '#4f9a52')) + grass(400, '#6cbc62') + E(300, 500, 250, 20, '#2a4a3a', o=.25) + flip(*seq) + grass(600, '#3f8a4a') + butterfly(480, 230, .8, '#ffb03f', 4) + veil(o=.18)


@scene(2)
def smooshing():
	t = [0, .3, .5, .7, 1]
	jelly = M('s', [(1, 1), (.72, 1.2), (.78, 1.15), (.72, 1.2), (1, 1)], P('M-130 70 C-150 -50 -80 -110 0 -110 C80 -110 150 -50 130 70 C116 110 -116 110 -130 70 Z', lin('#ffc9dc', '#ff8fb8'), INK, 3.8) + E(-60, -56, 30, 18, '#ffffff', o=.85), piv=(0, 90), times=t)
	fc = show(mug(0, 10, 2.2, 'dot', 20, 'smile'), (0, .15), (.85, 1)) + show(mug(0, 0, 2.2, 'tight', 15, 'o'), (.15, .85))
	who, arms = chara(300, 190, 1.14, hair='blue', bangs='swept', back='twin', face='happy', mou='cat', top='hoodie', c='#ffd34f', c2='#ffffff', tilt=8, split=True, left=A([(-116, 210), (-86, 200), (-90, 204), (-86, 200), (-116, 210)], grip='flat', times=t), right=A([(116, 210), (86, 200), (90, 204), (86, 200), (116, 210)], grip='flat', times=t))
	return pastel('#ffd9ec', '#d9e4ff', 'dots', c='#ffffff', o=.6) + who + shade(300, 566, 160) + G(jelly + fc, 300, 460, 1.05) + arms + show(L('M130 380 l-26 -16 M120 430 h-32 M470 380 l26 -16 M480 430 h32', '#ff6f91', 8), (.22, .4), (.6, .78)) + heart(100, 150, 1.7) + heart(500, 130, 1.4, ph=.3) + heart(530, 260, .9, ph=.6) + heart(80, 290, .9, ph=.5) + veil(o=.12)


@scene(1)
def sock_hopping():
	record = spin(C(0, 0, 62, '#2d2440', INK, 3.8) + C(0, 0, 44, None, '#5a4f7a', 2.4) + C(0, 0, 22, '#ff6f91', INK, 3) + C(0, 0, 5, '#ffffff') + L('M0 -52 A52 52 0 0 1 48 -20', '#ffffff', 5, .6), 0, 0, 1)
	dancer = lambda x, y, s, hair, back, bangs, ph, girl: M('t', [0, -54, 0], chara(x, y, s, hair=hair, back=back, bangs=bangs, face='happy', mou='open', nod=6, bob=0, top='sweater' if girl else 'jacket', c='#ff9dbd' if girl else '#e0484f', c2='#ffffff', legs=leg(-1, [(-28, 404), (-70, 350), (-28, 404)], 'x' if girl else '#5a5fa0', '#ffffff', bare=girl, sock='#ffffff', cyc=2) + leg(1, [(28, 404), (40, 380), (28, 404)], 'x' if girl else '#5a5fa0', '#ffffff', bare=girl, sock='#ffffff', cyc=2), low=skirt('#7fd0e8', 10, 10) if girl else '', left=A([(-114, 80), (-104, 10), (-114, 80)], grip='open', cyc=2), right=A([(114, 80), (104, 10), (114, 80)], grip='open', cyc=2)), cyc=2, ph=ph)
	checks = ''.join(P(f'M{300 + (i - 5) * 62} 460 L{300 + (i - 4) * 62} 460 L{300 + (i - 4) * 80} 530 L{300 + (i - 5) * 80} 530 Z', '#ffffff' if i % 2 else '#ff8f9d') + P(f'M{300 + (i - 5) * 80} 530 L{300 + (i - 4) * 80} 530 L{300 + (i - 4) * 104} 620 L{300 + (i - 5) * 104} 620 Z', '#ff8f9d' if i % 2 else '#ffffff') for i in range(10))
	return R(0, 0, 600, 600, lin('#4fc0c4', '#bff0e4')) + dots('#ffffff', .25, 9) + ''.join(P(f'M{x} -4 l40 44 l40 -44 Z', c, INK, 3) for x, c in zip(range(0, 600, 80), ('#ff8f9d', '#ffd34f', '#ffffff', '#8f9bff') * 2)) + checks + G(record, 90, 150) + G(record, 510, 150) + shade(200, 566, 80) + shade(410, 566, 80) + dancer(200, 210, .8, 'blond', 'pony', 'swept', 0, True) + dancer(410, 210, .8, 'black', 'boy', 'side', .25, False) + note(300, 90, 1.8, '#ffd34f', True) + note(70, 330, 1.3, '#ff6f91') + note(540, 330, 1.3, '#8f6bd1', ph=.5) + veil(o=.12)


@scene(3)
def spelunking():
	wall = lambda d, c: P(d, c, INK, 3.8)
	beam = M('r', [-10, 9, -10], P('M0 0 L420 -190 L420 170 Z', lin((0, '#fff3b0', .85), (1, '#fff3b0', .08), x2=1, y2=0)), piv=(0, 0))
	gems = ''.join(G(P('M-13 0 L-17 -34 L0 -56 L17 -34 L13 0 Z', lin(lt(c, .7), c), INK, 3) + L('M-17 -34 H17', '#ffffff', 2.4), x, y, s, a) for x, y, s, a, c in ((500, 330, 1.1, -20, '#8ff0ff'), (540, 350, 1.3, 14, '#c98fff'), (470, 480, .9, -8, '#ff8fc4'), (80, 520, 1, -12, '#8ff0ff'), (560, 500, 1.1, 10, '#ffd34f')))
	bat = lambda s: G(M('s', [(1, 1), (1, -.4), (1, 1)], P('M0 0 C-10 -24 -40 -40 -64 -26 C-54 -20 -50 -8 -52 4 C-40 -4 -30 -2 -24 8 C-16 0 -8 0 0 6 Z M0 0 C10 -24 40 -40 64 -26 C54 -20 50 -8 52 4 C40 -4 30 -2 24 8 C16 0 8 0 0 6 Z', '#5a4a8a', INK, 3), piv=(0, 0), cyc=6) + C(0, 2, 13, '#5a4a8a', INK, 3) + P('M-10 -8 L-9 -20 L-2 -11 Z M10 -8 L9 -20 L2 -11 Z', '#5a4a8a', INK, 2.4) + C(-4, 1, 2.6, '#ffe98a') + C(5, 1, 2.6, '#ffe98a'), 0, 0, s)
	who = chara(190, 230, .96, hair='orange', bangs='swept', back='pony', eye='green', face='star', mou='o', brow='up', top='jacket', c='#e0705a', c2='#ffd34f', look=.9, extra=helmet('#ffd34f', True), behind=R(-60, 116, 110, 108, '#58907a', INK, 3.8, r=20), legs=leg(-1, (-44, 408), '#6a5a84', '#8a5540', toe=1) + leg(1, (46, 396), '#6a5a84', '#8a5540', toe=1), right=A([(116, 110), (120, 96), (116, 110)], grip='open'), left=A((-40, 216)))
	return R(0, 0, 600, 600, lin('#2a2050', '#4a3a6a')) + wall('M-10 -10 H610 V130 L560 100 L530 200 L500 96 L440 120 L410 230 L376 104 L300 84 L270 170 L236 90 L150 110 L120 240 L84 110 L-10 160 Z', lin('#5a4a7a', '#3f3260')) + wall('M-10 610 V480 L60 500 L90 420 L124 510 L330 560 L400 500 L430 410 L462 506 L520 520 L550 440 L580 520 L610 500 V610 Z', lin('#6a5a8a', '#3f3260')) + G(beam, 190, 164) + gems + sparkles((500, 280, 1.4), (550, 300, 1.2), (480, 440, 1), (90, 470, .8), cyc=2) + E(210, 610, 170, 40, '#5a4a7a', INK, 3.6) + who + fly(bat(1), (660, 150), (-80, 230), 0) + fly(bat(.7), (660, 240), (-80, 90), .5) + ''.join(fly(P('M0 -9 C6 0 6 8 0 8 C-6 8 -6 0 0 -9 Z', '#8fd0ff', INK, 2), (x, y), (x, 540), p, 2) for x, y, p in ((410, 235, 0), (270, 175, .5))) + veil('#0f0a28', .55)


@scene(1)
def spinning():
	skirt_ = lambda k: P(f'M-46 196 C-90 230 -160 {262 + k} -170 {284 + k} C-110 {316 - k} -60 {290 + k} 0 {306 - k} C60 {290 + k} 110 {316 - k} 170 {284 - k} C160 {262 - k} 90 230 46 196 Z', lin('#ff9dbd', '#e0507f'), INK, 3.8) + L(f'M-24 204 C-50 240 -90 270 -110 {298 - k} M0 206 V{300 - k} M24 204 C50 240 90 270 110 {298 - k}', '#b8406a', 3)
	who = lambda sx: chara(300, 200, .98, sx=sx, hair='pink', bangs='swept', back='twin', eye='violet', face='happy', mou='open', top='tee', c='#ffffff', c2='#ff8fb0', nod=0, bob=0, legs=leg(-1, (-10, 416), 'x', '#e0484f', bare=True) + leg(1, (26, 372), 'x', '#e0484f', bare=True), low=flip(skirt_(0), skirt_(10), skirt_(0), skirt_(-10), cyc=2), left=A((-130, 96), grip='open'), right=A((130, 96), grip='open'))
	turn = M('s', [(1, 1), (.16, 1), (.16, 1), (1, 1)], who(1), piv=(300, 300), cyc=2, times=[0, .45, .55, 1])
	flipped = show(M('s', [(1, 1), (.12, 1), (1, 1)], who(1), piv=(300, 300), cyc=2), (0, .25), (.75, 1)) + show(M('s', [(1, 1), (.12, 1), (1, 1)], who(-1), piv=(300, 300), cyc=2), (.25, .75))
	swirl = ''.join(M('t', [(rx * math.cos(2 * math.pi * k / 24), ry * math.sin(2 * math.pi * k / 24)) for k in range(25)], G(b, 300, y), ease=False, ph=p) for rx, ry, y, p, b in ((220, 40, 480, 0, G(spin(PETAL, 0, 0, 2), 0, 0, 1.4)), (250, 46, 420, .3, G(spin(PETAL, 0, 0, 2), 0, 0, 1.2)), (200, 40, 340, .6, star(0, 0, 13)), (240, 44, 260, .8, G(spin(PETAL, 0, 0, 2), 0, 0, 1.3)), (180, 34, 540, .5, star(0, 0, 13, '#8ff0ff')), (260, 40, 180, .15, star(0, 0, 11, '#ffffff'))))
	loops = ''.join(flip(*[L(f'M{300 - rx * math.cos(a):.1f} {y + 34 * math.sin(a):.1f} A{rx} 34 0 0 {0} {300 + rx * math.cos(a - .6):.1f} {y + 34 * math.sin(a + .5):.1f}', '#ffffff', 8, .8) for a in (0, .5, 1, .5)], cyc=3) for rx, y in ((190, 470), (150, 380)))
	return rays('#c9b8ff', '#d9ccff', 300, 300, 14, 3) + glow(300, 300, 280, '#ffffff', .6) + shade(300, 610, 130) + loops + flipped + swirl + sparkles((80, 100, 1.4), (520, 110, 1.5), cyc=2) + veil(o=.12)


@scene(4)
def sprouting():
	grow = lambda x, y, s, a, c: G(M('s', [0, 0, 1.2, .94, 1, 1, 0], sprout(0, 0, s, c, 5), times=[0, a, a + .09, a + .14, a + .19, .96, 1]), x, y)
	mound = lambda x, y, a: P(f'M{x - 40} {y + 8} Q{x} {y - 26} {x + 40} {y + 8} Z', '#7a4a34', INK, 3.2) + show(L(f'M{x - 26} {y - 26} l-12 -14 M{x} {y - 34} v-18 M{x + 26} {y - 26} l12 -14', '#ffffff', 6), (a, a + .08))
	seeds = [(110, 420, 1.1, .08), (230, 430, 1.1, .2), (400, 424, 1.1, .32), (520, 420, 1, .44), (170, 540, 1.6, .14), (330, 550, 1.9, .5), (480, 540, 1.6, .26)]
	soil = P('M-10 400 C150 376 450 376 610 400 V610 H-10 Z', lin('#a8683c', '#6a3f38'), INK, 3.8) + L('M-10 450 Q300 424 610 450 M-10 510 Q300 480 610 510 M-10 572 Q300 540 610 572', '#8a5234', 5, .7)
	faces_ = show(G(mug(0, 0, 1.5, 'happy', 16, 'open'), 330, 545), (.6, .96))
	girl = chara(300, 215, .92, hair='orange', bangs='blunt', back='twin', eye='green', face='star', mou='open', brow='up', top='overalls', c='#5b8fe0', c2='#ffd34f', extra=strawhat(), left=A((-60, 172), grip='flat'), right=A((60, 172), grip='flat'))
	return sky('day', (90, 90, 36), [(260, 90, .9), (500, 160, .9)]) + hills(380, '#8fd97a') + girl + soil + ''.join(mound(x, y, a) + grow(x, y, s, a, c) for (x, y, s, a), c in zip(seeds, ('#6cc46c', '#8fd97a', '#58b86e', '#8fd97a', '#7fd06a', '#6cd06a', '#58b86e'))) + G(P('M-46 0 C-46 -20 46 -20 46 0 C46 16 -46 16 -46 0 Z', '#7a4a34'), 330, 562) + faces_ + ''.join(fly(P('M0 -9 C6 0 6 8 0 8 C-6 8 -6 0 0 -9 Z', '#7fd0ff', '#3f8fd8', 2), (x, -20), (x - 20, 420), p, 4) for x, p in ((60, 0), (180, .5), (420, .25), (560, .75))) + show(sparkles((220, 430, 1.3), (440, 420, 1.4), (110, 330, 1), cyc=6), (.6, .96)) + veil(o=.12)


@scene(3)
def stewing():
	puff = lambda x, sx, ph: G(M('t', [(0, 0), (40, -26)], M('s', [.2, 1.3, 0], P('M0 26 C-26 26 -30 -4 -10 -10 C-8 -30 22 -30 24 -8 C40 0 32 26 12 26 Z', '#ffffff', INK, 3), cyc=2, ph=ph), cyc=2, ph=ph, ease=False), x, 180, 1, sx=sx)
	who, arms = chara(300, 250, 1.12, hair='red', bangs='swept', back='bun', eye='amber', face='half', mou='pout', brow='angry', top='sweater', c='#8a4a6a', nod=1, split=True, left=A((30, 176), grip='fist'), right=A((-30, 168), grip='fist'), extra=E(0, 20, 60, 30, '#ff6f5f', o=.25))
	pot_ = P('M90 420 C90 540 150 580 210 584 H390 C450 580 510 540 510 420 Z', lin('#6a6488', '#8a86a8', '#3b3558', x2=1, y2=0), INK, 3.8) + L('M92 446 H40 M508 446 H560', INK, 25) + L('M92 446 H40 M508 446 H560', '#6a6488', 16)
	rim = E(300, 420, 210, 42, '#8a86a8', INK, 3.8) + E(300, 422, 186, 31, lin('#d9703f', '#a8482f'))
	frontlip = P('M90 420 A210 42 0 0 0 510 420 L486 422 A186 31 0 0 1 114 422 Z', '#8a86a8', INK, 3.4)
	veg = lambda b, x, y, ph: G(M('t', [0, -9, 0], M('r', [-10, 10, -10], b, ph=ph), cyc=2, ph=ph), x, y)
	carrot = P('M-18 -14 H18 L12 14 H-12 Z', '#ff9d4f', INK, 3) + C(0, 0, 5, '#ffc28a')
	potato = E(0, 0, 25, 17, '#f0d59a', INK, 3)
	return kitchen('#f0b890', out='sunset', window=(420, 40, 130, 130)) + R(0, 0, 600, 600, '#7a2f2f', o=.18) + glow(300, 520, 280, '#ff8f3f', .7, .1, 3) + rim + clip(who, 'M0 0 H600 V436 H0 Z') + bubbles(170, 430, 3, -70, '#ffb07a') + bubbles(430, 430, 3, -70, '#ffb07a') + clip(arms, 'M0 0 H600 V436 H0 Z') + veg(carrot, 170, 436, 0) + veg(potato, 410, 440, .4) + veg(carrot, 460, 428, .7) + veg(P('M-20 6 C-20 -20 20 -20 20 6 Z', '#58b86e', INK, 3), 220, 446, .2) + pot_ + frontlip + ''.join(flame(x, 612, .55, 5) for x in (190, 245, 300, 355, 410)) + puff(196, -1, 0) + puff(404, 1, .1) + G(M('t', [0, -6, 0], P('M-60 20 C-90 18 -84 -20 -54 -18 C-50 -50 0 -56 14 -32 C40 -48 76 -24 62 4 C74 22 50 28 40 20 Z', '#6a6488', INK, 3.6) + flip(P('M6 24 L-12 52 H4 L-6 80 L26 44 H8 L20 24 Z', '#ffd34f', INK, 3), '', cyc=3)), 300, 70) + anger(410, 110, 1.3) + veil('#3a0f20', .35)


@scene(3)
def sublimating():
	block = P('M-90 -20 L0 -60 L90 -20 V60 L0 104 L-90 60 Z', lin('#ffffff', '#9fdcff'), INK, 3.8) + P('M-90 -20 L0 20 V104 L-90 60 Z', '#d6f3ff') + P('M90 -20 L0 20 V104 L90 60 Z', '#8fc8f0') + P('M-90 -20 L0 -60 L90 -20 V60 L0 104 L-90 60 Z', None, INK, 3.8) + L('M-90 -20 L0 20 L90 -20 M0 20 V104', '#ffffff', 5) + mug(-2, 44, 1.6, 'happy', 16, 'cat')
	shrink = M('s', [1.1, .82, 1.1], block, piv=(0, 104))
	fog = ''.join(G(M('t', [(0, 0), (dx * .5, -90), (dx, -230)], M('s', [.2, 1.4, 2.1, 0], P('M0 30 C-32 30 -36 -4 -12 -12 C-10 -36 26 -36 28 -10 C48 0 38 30 14 30 Z', '#ffffff', None, 0, .75), times=[0, .4, .85, 1], ph=p), ph=p, ease=False), 300 + x, 380) for x, dx, p in ((-70, -60, 0), (60, 70, .12), (-10, -20, .25), (90, 110, .37), (-90, -120, .5), (30, 20, .62), (0, 60, .75), (-40, -70, .87)))
	low = ''.join(G(M('t', [(-14, 0), (14, 0), (-14, 0)], P('M-90 24 C-120 22 -110 -14 -76 -12 C-60 -40 -10 -36 0 -16 C20 -40 76 -34 80 -8 C116 -8 112 24 88 24 Z', '#ffffff', None, 0, .8), ph=p), x, y, s) for x, y, s, p in ((140, 520, 1.1, 0), (460, 520, 1.1, .4), (300, 548, 1.4, .7)))
	who = chara(110, 280, .86, hair='silver', bangs='swept', back='bob', eye='blue', face='star', mou='o', brow='up', top='lab', c='#ffffff', c2='#5fb8f0', extra=glasses('#5fb8f0'), look=1, left=A((-60, 190)), right=A((104, 90), grip='open'))
	return lab('#2f4f8a') + glow(300, 380, 260, '#c9f5ff', .7, .08) + who + table(520, '#5a6fa8') + E(300, 530, 170, 24, '#c9d6f5', INK, 3.6) + G(shrink, 300, 426) + fog + low + sparkles((420, 200, 1.3), (480, 340, 1.1), (240, 160, 1), cyc=2) + veil(o=.35)


@scene(3)
def swirling():
	back_, front_ = [], []
	for f in range(18):
		k = 2 * math.pi * f / 18
		segs_b = segs_f = ''
		for i in range(96):
			q = i / 4
			p = lambda q: (300 + (60 + 8 * q) * math.cos(q * .62 + k), 520 - q * 18 + (14 + q) * math.sin(q * .62 + k))
			(x0, y0), (x1, y1) = p(q), p(q + .28)
			seg = f'M{n(x0)} {n(y0)} L{n(x1)} {n(y1)}'
			if math.sin(q * .62 + k) > 0:
				segs_f += seg
			else:
				segs_b += seg
		back_.append(L(segs_b, INK, 25) + L(segs_b, '#d94f8a', 18))
		front_.append(L(segs_f, INK, 25) + L(segs_f, '#ff8fc4', 18) + L(segs_f, '#ffd9ec', 5))
	who = chara(300, 200, .9, hair='blue', bangs='swept', back='pony', eye='pink', face='happy', mou='smile', top='dress', c='#ffffff', c2='#8f6bd1', legs=leg(-1, (-8, 418), 'x', '#ff8fb0', bare=True) + leg(1, (30, 390), 'x', '#ff8fb0', bare=True), low=skirt('#c9b8ff', 7, 8), left=A((-126, 110), grip='open'), right=A([(104, 6), (112, 30), (104, 6)]), nod=5)
	return R(0, 0, 600, 600, rad('#fff1f8', '#c9a8f5', '#7a6fe0', r=.8)) + spin(L('M300 300 ' + ' '.join(f'L{n(300 + a * 1.2 * math.cos(a / 30))} {n(300 + a * 1.2 * math.sin(a / 30))}' for a in range(0, 380, 6)), '#ffffff', 22, .35), 300, 300, 1) + shade(300, 580, 110) + flip(*back_, cyc=2) + who + flip(*front_, cyc=2) + sparkles((90, 120, 1.4), (510, 100, 1.5), (80, 430, 1.1), (530, 440, 1.2), cyc=2) + fall(PETAL, 6) + veil(o=.18)


@scene(2)
def swooping():
	c = '#3f6fc0'
	bird_ = P('M-60 6 L-160 -30 L-128 4 L-170 34 L-60 24 Z', dk(c, .2), INK, 3.8) + M('s', [(1, 1), (1, .72), (1, 1)], P('M-4 -6 C-40 -70 -110 -150 -190 -176 C-170 -110 -110 -30 -46 14 Z', lin(dk(c, .25), c), INK, 3.8), piv=(-10, 0), cyc=4) + P('M-76 14 C-60 -24 10 -34 56 -26 C94 -22 96 20 66 32 C30 48 -50 46 -76 14 Z', lin(c, dk(c, .1)), INK, 3.8) + P('M-50 26 C-10 34 50 26 78 4 C86 26 40 44 4 42 C-20 42 -40 36 -50 26 Z', '#ffffff') + P('M44 14 C60 24 84 18 88 2 C76 -4 50 0 44 14 Z', '#ff8f5f') + P('M90 -10 L122 2 L90 10 Z', '#ffd34f', INK, 3.2) + E(66, -10, 6, 8, INK) + C(64, -13, 2.6, '#ffffff') + M('s', [(1, 1), (1, .7), (1, 1)], P('M6 0 C-20 -60 -70 -120 -150 -150 C-140 -80 -80 0 -30 22 Z', lin(lt(c, .15), c), INK, 3.8) + L('M-20 -16 Q-60 -60 -110 -116 M-32 -2 Q-74 -36 -120 -76', dk(c, .4), 3), piv=(0, 6), cyc=4)
	path = [(-190, 60), (70, 200), (260, 400), (440, 330), (590, 120), (820, -60)]
	turn = [30, 38, 14, -30, -42, -40]
	t = [0, .22, .45, .64, .82, 1]
	dive = M('t', path, M('r', turn, bird_, times=t, ease=False), times=t, ease=False)
	wash = show(P('M180 500 q60 -50 120 0 Z', '#ffffff', o=.9) + ''.join(L(f'M{x} 480 l{d} -40', '#ffffff', 7) for x, d in ((210, -26), (250, -8), (300, 10), (340, 30))), (.42, .62))
	return sky('sunset', (440, 190, 60), [(140, 120, 1), (330, 260, .7)]) + hills(420, '#6a5a9a', 30) + R(0, 470, 600, 140, lin('#ff9d8a', '#6a5fc0')) + ''.join(M('t', [(-12, 0), (12, 0), (-12, 0)], L(f'M{x} {y} h{w}', '#ffe9b8', 6, .7), ph=x % 7 / 7) for x, y, w in ((60, 500, 110), (380, 510, 150), (180, 550, 160), (440, 570, 90))) + show(speed('#ffffff', .7, 14, 2, left=True), (.2, .7)) + wash + dive + P('M-10 610 C20 520 40 500 60 470 M20 610 C50 540 70 520 100 500', None, '#3a2f6a', 9) + P('M560 610 C552 540 560 500 548 460 M590 610 C584 550 594 520 584 490', None, '#3a2f6a', 9) + E(60, 462, 9, 24, '#3a2f6a') + E(548, 450, 9, 24, '#3a2f6a') + veil(o=.3)


@scene(4)
def symbioting():
	fish = lambda c, s=1: G(M('r', [-14, 14, -14], P('M-40 0 L-76 -26 L-68 0 L-76 26 Z', c, INK, 3.6), piv=(-40, 0), cyc=5) + P('M52 0 C40 -40 -20 -42 -48 0 C-20 42 40 40 52 0 Z', c, INK, 3.8) + P('M14 -33 C4 -12 4 12 14 33 L30 26 C22 8 22 -8 30 -26 Z M-22 -26 C-30 -8 -30 8 -22 26 L-36 14 C-40 6 -40 -6 -36 -14 Z', '#ffffff', INK, 2.6) + P('M-10 -34 C0 -56 20 -50 22 -32 Z', c, INK, 3.2) + E(38, -6, 6, 8, INK) + C(36, -9, 2.6, '#ffffff') + L('M44 10 q-6 6 -12 2', INK, 3) + E(28, 8, 6, 4, '#ff6f6f', o=.6), 0, 0, s)
	tent = lambda x, h_, c, ph, w=30: M('r', [-7, 9, -7], L(f'M{x} 520 C{x - 14} {520 - h_ * .4} {x + 18} {520 - h_ * .7} {x} {520 - h_}', INK, w + 7) + L(f'M{x} 520 C{x - 14} {520 - h_ * .4} {x + 18} {520 - h_ * .7} {x} {520 - h_}', c, w) + C(x, 520 - h_, w * .62, lt(c, .5), INK, 3.2), piv=(x, 520), ph=ph)
	backt = ''.join(tent(x, h_, '#b45fd0', p) for x, h_, p in ((190, 190, 0), (250, 230, .15), (320, 236, .3), (390, 210, .45), (440, 170, .6)))
	frontt = ''.join(tent(x, h_, '#e08fd9', p) for x, h_, p in ((160, 130, .5), (220, 120, .65), (290, 110, .8), (360, 116, .1), (420, 124, .3), (470, 110, .45)))
	base = P('M130 520 C150 480 480 480 500 520 L480 600 H150 Z', lin('#8f4fb8', '#5a2f8a'), INK, 3.8) + mug(315, 548, 2, 'happy', 22, 'cat')
	rays_ = ''.join(M('r', [-3, 3, -3], P(f'M{x} -20 H{x + 50} L{x + 140} 600 H{x - 40} Z', lin((0, '#ffffff', .4), (1, '#ffffff', 0))), piv=(x, -20), ph=x / 600) for x in (60, 240, 430))
	return R(0, 0, 600, 600, lin('#7fe0f5', '#3f9fe0', '#2a4fa8')) + rays_ + P('M-10 560 C150 530 420 580 610 546 V610 H-10 Z', '#f0d59a', INK, 3.6) + backt + M('t', [(230, 330), (380, 300), (400, 350), (250, 370), (230, 330)], M('s', [(1, 1), (1, 1), (-1, 1), (-1, 1), (1, 1)], fish('#ff8f3f', 1.15), times=[0, .46, .5, .96, 1], ease=False)) + frontt + base + M('t', [(110, 180), (150, 160), (110, 180)], fish('#ffd34f', .7)) + heart(330, 190, 1.3) + heart(390, 150, .8, ph=.4) + bubbles(90, 540, 4, -420) + bubbles(530, 540, 4, -420) + G(M('t', [0, -6, 0], P('M-26 0 C-30 -30 30 -30 26 0 Z', '#ff6f6f', INK, 3.2) + L('M-20 2 l-8 10 M20 2 l8 10 M-28 -10 l-14 -10 M28 -10 l14 -10', INK, 5) + mug(0, -10, .7, 'dot', 11, 'smile'), cyc=4), 80, 570) + veil('#0f1f5a', .35)


@scene(2)
def synthesizing():
	board = P('M30 430 H570 L590 600 H10 Z', lin('#4a4480', '#2a2550'), INK, 3.8) + ''.join(P(f'M{38 + i * 35} 520 h33 l{(i - 7) * .7:.1f} 76 h-35 Z', '#fffaf0', INK, 2.8) for i in range(15)) + ''.join(R(60 + i * 35, 520, 20, 42, '#2d1b33', r=3) for i in range(14) if i % 7 not in (2, 6)) + ''.join(M('r', [-60, 70, -60], C(x, 474, 17, '#8a86b8', INK, 3.4) + L(f'M{x} 474 v-14', '#ffe98a', 5), piv=(x, 474), ph=p) for x, p in ((80, 0), (130, .3), (180, .6))) + R(220, 450, 160, 52, '#16331f', INK, 3.4, r=6) + clip(M('t', [(0, 0), (-80, 0)], L('M220 476 ' + ' '.join(f'q10 -36 20 0 t20 0' for _ in range(6)), '#8effb0', 5), ease=False), 'M222 452 H378 V500 H222 Z') + ''.join(flip(R(410 + i * 32, 456, 22, 40, a, INK, 3, r=4), R(410 + i * 32, 456, 22, 40, b, INK, 3, r=4), cyc=4) for i, (a, b) in enumerate((('#ff6f91', '#7a3a5a'), ('#7a6a3a', '#ffd34f'), ('#8ee07a', '#3f6a4a'), ('#3f5a7a', '#5fc4ff'), ('#c98fff', '#5a3f7a'))))
	waves = ''.join(M('t', [(0, 0), (-120, 0)], L(d, INK, 13, .5) + L(d, c, 7), ease=False, cyc=1) for d, c in (('M-10 80 ' + 'q30 -50 60 0 t60 0 ' * 7, '#ff8fc4'), ('M-10 150 ' + 'v-34 h60 v34 h60 ' * 7, '#8ff0ff'), ('M-10 220 ' + 'l60 -34 v34 l60 -34 v34 ' * 7, '#ffd34f')))
	who, arms = chara(300, 250, 1.14, hair='purple', bangs='side', back='bob', eye='pink', face='closed', mou='grin', top='jacket', c='#2f9ab0', c2='#ffd34f', extra=headphones('#ffd34f'), split=True, nod=8, bobs=4, bob=9, left=A([(-90, 188), (-60, 196), (-104, 190), (-90, 188)], grip='flat', cyc=3), right=A([(60, 196), (100, 188), (80, 194), (60, 196)], grip='flat', cyc=3))
	return R(0, 0, 600, 600, lin('#2a1f6b', '#c04f9a')) + ''.join(L(f'M0 {y} H600', '#ff9df0', 2, .25) for y in range(260, 440, 22)) + glow(300, 240, 260, '#ff9df0', .6, .15, 4) + waves + who + board + arms + note(80, 340, 1.4, '#8ff0ff') + note(530, 330, 1.5, '#ffd34f', True) + veil(o=.4)


@scene(3)
def tempering():
	slab = P('M60 480 H540 L590 600 H10 Z', lin('#f2f0fa', '#c9c4dc'), INK, 3.8) + L('M120 500 q60 20 90 60 M400 490 q30 40 110 60', '#a9a4c4', 4, .6)
	pool = M('s', [(1, 1), (1.14, .86), (.9, 1.1), (1, 1)], P('M150 540 C140 500 220 490 280 502 C340 484 440 496 446 536 C452 570 380 584 300 576 C220 588 160 576 150 540 Z', lin('#9a5a3f', '#5a2f28'), INK, 3.8) + L('M190 530 Q260 506 330 520 M230 556 Q310 540 400 550', '#c98a66', 7), piv=(300, 540))
	blade = P('M-34 0 H34 L42 46 H-42 Z', lin('#ffffff', '#a9a5c4'), INK, 3.6) + R(-10, -50, 20, 54, '#8a5540', INK, 3.4, r=5)
	path = [(-70, 172), (30, 178), (70, 166), (-20, 162), (-70, 172)]
	who, arms = chara(300, 200, 1.14, hair='brown', bangs='part', back='bun', eye='amber', face='calm', mou='smile', brow='firm', top='chef', c='#ffffff', c3='#8a4a3a', split=True, right=A([(x * .8 + 50, y) for x, y in path], hold=G(blade, 0, 34, .9)), left=A([(x * .8 - 50, y) for x, y in path], hold=G(blade, 0, 34, .9)))
	bars = ''.join(G(P('M0 0 h70 v44 h-70 Z', '#7a4030', INK, 3.4) + L('M23 0 V44 M46 0 V44 M0 22 H70', '#4a2420', 3) + L('M6 6 h10 M30 6 h10', '#c98a66', 4), x, y, 1, a) for x, y, a in ((20, 520, -12), (506, 512, 14)))
	thermo = G(R(-9, -90, 18, 96, '#ffffff', INK, 3.4, r=9) + C(0, 12, 17, '#e0484f', INK, 3.4) + M('s', [(1, .4), (1, .95), (1, .4)], R(-4, -76, 8, 82, '#e0484f', r=4), piv=(0, 6)), 540, 130, 1.1)
	return kitchen('#ffe3d1', window=(400, 60, 1, 1)) + thermo + who + slab + pool + bars + arms + sparkles((210, 490, 1.2), (400, 500, 1.4), (300, 460, 1), c='#fff6e0', cyc=2) + heart(120, 300, 1.1) + veil(o=.24)


@scene(3)
def thinking():
	who = chara(270, 310, 1.45, hair='brown', bangs='blunt', back='long', eye='green', face='calm', mou='pout', brow='doubt', top='sailor', c='#ffffff', c2='#58907a', c3='#ffb03f', look=.8, tilt=6, nod=1.5, right=A((24, 86), grip='point'), left=A((36, 180), grip='flat'))
	dots_ = ''.join(M('t', [0, 0, -22, 0, 0], C(-40 + 40 * i, 0, 14, c, INK, 3.4), times=[0, .1 + i * .12, .25 + i * .12, .4 + i * .12, 1], cyc=2) for i, c in enumerate(('#ff8fb0', '#ffd34f', '#7fb3f0')))
	return pastel('#d6ecff', '#ffe9f2', 'dots', c='#ffffff', o=.6) + who + bubble(450, 120, 1.3, G(dots_, 0, -2), True, -1) + G(M('r', [-8, 8, -8], glyph('?', 0, 0, 1.3, '#c98fff')), 90, 130) + G(gear(0, 0, 30, '#ffd98a'), 90, 270) + sparkles((190, 70, 1), (560, 290, 1.1), (60, 420, .8), cyc=2) + veil(o=.14)


@scene(3)
def thundering():
	bolt = lambda d: L(d, INK, 24) + L(d, '#ffd34f', 16) + L(d, '#ffffff', 6)
	storm = G(M('t', [(-8, 0), (8, 0), (-8, 0)], G(P('M-110 30 C-140 28 -140 -10 -106 -12 C-104 -46 -62 -58 -42 -38 C-30 -76 32 -80 42 -40 C62 -58 100 -44 98 -12 C134 -12 138 28 108 30 Z', lin('#8a8fc0', '#4a4a80'), INK, 2), 0, 0, 2.1) + mug(0, 6, 2.6, 'tight', 22, 'open', False) + L('M-86 -26 L-44 -8 M86 -26 L44 -8', INK, 9)), 300, 100)
	hit = ((.1, .16), (.2, .25), (.55, .62), (.66, .7))
	calm = ((0, .1), (.16, .2), (.25, .55), (.62, .66), (.7, 1))
	who = lambda f, m, a: chara(300, 370, 1.05, hair='blue', bangs='swept', back='twin', eye='violet', face=f, mou=m, brow='sad', top='raincoat', c='#ffd34f', c2='#ffffff', blink=False, left=A((-104, a), grip='open'), right=A((104, a), grip='open'), bobs=6, bob=5)
	rain = ''.join(fly(L('M0 0 L-9 34', '#bfd6ff', 5, .7), (x, 100), (x - 110, 620), p, 4) for x, p in ((60, 0), (150, .5), (230, .2), (340, .7), (430, .35), (520, .85), (600, .1), (650, .6), (690, .4)))
	return sky('storm') + show(R(0, 0, 600, 600, lin('#fff6d0', '#c9b8ff')), *hit) + hills(520, '#3f4a6b') + who_shake(show(who('wide', 'wavy', 40), *calm) + show(who('tight', 'shout', 24), *hit)) + rain + show(bolt('M130 180 L80 300 H130 L70 440'), (.1, .16), (.2, .25)) + show(bolt('M470 180 L520 290 H466 L530 450'), (.55, .62), (.66, .7)) + storm + show(focus('#ffffff', 300, 330, 230), *hit) + veil('#10123a', .45)


def who_shake(b):
	return shake(b, 3, 8)


@scene(2)
def tinkering():
	bot = R(-60, -150, 120, 90, lin('#ffffff', '#b9c4ea'), INK, 3.8, r=20) + R(-44, -134, 88, 52, '#1f2450', INK, 3.4, r=12) + show(L('M-26 -108 h16 M10 -108 h16', '#8ff0ff', 7), (0, .3), (.4, .5)) + show(R(-28, -120, 18, 24, '#8ff0ff', r=6) + R(10, -120, 18, 24, '#8ff0ff', r=6), (.3, .4), (.5, 1)) + L('M0 -150 V-172', INK, 8) + M('s', [.7, 1.3, .7], C(0, -178, 10, '#ff6f91', INK, 3), piv=(0, -178), cyc=4) + R(-52, -56, 104, 76, lin('#ffd98a', '#f0a04b'), INK, 3.8, r=12) + C(0, -18, 20, '#5a5478', INK, 3.4) + gear(0, -18, 15, '#c9cde8', 2, 7) + M('r', [0, -30, 0], L('M-54 -40 C-90 -40 -96 -10 -86 14', INK, 17) + L('M-54 -40 C-90 -40 -96 -10 -86 14', '#8fb3f0', 10), piv=(-54, -40), cyc=2) + L('M54 -40 C84 -30 90 -10 84 14', INK, 17) + L('M54 -40 C84 -30 90 -10 84 14', '#8fb3f0', 10) + L('M-24 20 V44 M24 20 V44', INK, 19) + L('M-24 20 V44 M24 20 V44', '#8fb3f0', 12)
	driver = R(-9, -46, 18, 44, '#e0484f', INK, 3.4, r=6) + L('M0 0 V44', INK, 9) + L('M0 0 V44', '#d9dcf0', 4)
	who, arms = chara(190, 240, 1.14, hair='orange', bangs='boy', back='bob', eye='teal', face='star', mou='cat', brow='firm', top='overalls', c='#6a5fa8', c2='#ffffff', look=.8, extra=G(R(-64, -14, 58, 40, '#c9f0ff', INK, 4, r=14) + R(6, -14, 58, 40, '#c9f0ff', INK, 4, r=14) + L('M-6 4 H6', INK, 6) + L('M-52 14 l14 -18 M18 14 l14 -18', '#ffffff', 5) + L('M-64 2 H-84 M64 2 H84', '#8a5540', 9), 0, -62), split=True, right=A([(112, 120), (118, 114), (112, 120)], cyc=4, hold=G(M('r', [-8, 8, -8], driver, cyc=4), 14, 0, .9, -88)), left=A((-30, 184), hold='', grip='flat'))
	return room('#e8d9c9', '#a8683c', 440, (430, 40, 130, 130)) + R(40, 70, 220, 130, '#c98455', INK, 3.6, r=5) + ''.join(L(d, c, 11) for d, c in (('M76 100 V170', '#8a86a8'), ('M116 100 V150 M104 100 H128', '#8a86a8'), ('M160 100 C146 130 174 150 160 176', '#e0484f'), ('M206 96 V176 M196 96 H216', '#8a86a8'))) + who + table(500, '#c98455') + G(M('t', [0, -4, 0], bot, cyc=4), 430, 470, 1.2) + arms + ''.join(fly(star(0, 0, 9, '#ffe98a', None), (372, 420), (x, y), p, 3) for x, y, p in ((300, 340, 0), (320, 490, .3), (290, 420, .6))) + gear(80, 552, 24, '#ffd34f', 1, 7) + gear(140, 566, 17, '#8fd6b0', -1, 7) + G(L('M-20 0 H20', INK, 16) + L('M-20 0 H20', '#c9cde8', 9), 220, 560, 1, 20) + veil(o=.22)


@scene(2)
def tomfoolering():
	hat = P('M-84 -46 C-130 -60 -150 -120 -120 -150 C-100 -110 -60 -110 -40 -104 C-40 -150 -10 -180 0 -190 C10 -180 40 -150 40 -104 C60 -110 100 -110 120 -150 C150 -120 130 -60 84 -46 Q0 -74 -84 -46 Z', '#8f4fd0', INK, 3.8) + P('M-40 -104 C-40 -150 -10 -180 0 -190 C10 -180 40 -150 40 -104 C34 -80 20 -62 0 -62 C-20 -62 -34 -80 -40 -104 Z', '#ffd34f', INK, 3.6) + P('M40 -104 C60 -110 100 -110 120 -150 C150 -120 130 -60 84 -46 C60 -54 40 -60 24 -62 Z', '#ff6f91', INK, 3.6) + ''.join(M('r', [-14, 14, -14], C(x, y + 10, 13, '#ffe98a', INK, 3.4) + L(f'M{x - 5} {y + 13} h10', INK, 2.4), piv=(x, y), cyc=4) for x, y in ((-122, -152), (0, -194), (122, -152)))
	coat = P('M0 98 C28 106 50 104 61 121 C66 150 47 178 46 202 L54 262 H0 Z', '#ff6f91', INK, 3.6) + ''.join(P(f'M{x} {y - 16} l13 16 l-13 16 l-13 -16 Z', c, INK, 2.6) for x, y, c in ((-26, 160, '#ffd34f'), (26, 200, '#8f4fd0'), (-26, 236, '#ffd34f'))) + P('M-50 104 L-34 134 L-16 110 L0 140 L16 110 L34 134 L50 104 C24 92 -24 92 -50 104 Z', '#ffd34f', INK, 3.4)
	who = chara(300, 270, 1.12, hair='teal', bangs='boy', back='boy', eye='amber', face='wink', mou='shout', brow='up', top='tee', c='#8f4fd0', first=coat, extra=hat + P('M-60 34 l9 11 l-9 11 l-9 -11 Z', '#ff6f91'), nod=8, bobs=2, bob=9, left=A([(-106, 100), (-100, 70), (-106, 100)], grip='open', cyc=4), right=A([(100, 70), (106, 100), (100, 70)], grip='open', cyc=4))
	arc = [(-150 * math.cos(math.pi * k / 10), -210 * math.sin(math.pi * k / 10)) for k in range(11)] + [(150 - 30 * k, 40 * math.sin(math.pi * k / 10)) for k in range(1, 11)]
	balls = ''.join(G(M('t', arc, b, ease=False, ph=i / 5), 300, 330) for i, b in enumerate((C(0, 0, 21, '#ff6f91', INK, 3.6) + E(-6, -8, 6, 4, '#ffffff'), C(0, 0, 21, '#5fc4ff', INK, 3.6) + E(-6, -8, 6, 4, '#ffffff'), G(chick(0, 18, .55, hop=0)), C(0, 0, 21, '#8ee07a', INK, 3.6) + E(-6, -8, 6, 4, '#ffffff'), star(0, 0, 25))))
	return rays('#ffe08a', '#ffc95a', 300, 300, 12, 2) + who + balls + confetti(14) + L('M130 420 q-20 16 -10 40 M470 420 q20 16 10 40', INK, 6) + veil(o=.15)


@scene(4)
def topsy_turvying():
	who = chara(300, 250, 1.05, hair='pink', bangs='swept', back='twin', eye='teal', face='star', mou='open', brow='up', top='hoodie', c='#ffb03f', c2='#ffffff', left=A((-112, 60), grip='open'), right=A((112, 60), grip='open'), nod=5)
	inner = R(-100, -100, 800, 800, '#ffe3ef') + R(-100, 500, 800, 220, lin('#d99a6c', '#a86a4a'), INK, 3.8) + R(-100, 484, 800, 18, '#ffffff', INK, 3) + R(50, 60, 150, 160, lin(*SKIES['day']), '#ffffff', 14) + G(cloud(0, 0, .35), 130, 150) + L('M450 -100 V60', INK, 6) + P('M400 110 C400 56 500 56 500 110 Z', '#e0605a', INK, 3.8) + C(450, 112, 13, '#fff6c9', INK, 3) + G(P('M-26 -50 H26 L20 0 H-20 Z', '#7fb3f0', INK, 3.4) + sprout(0, -50, .8), 90, 500) + G(cat(0, 0, .8, kind='wide', m='o'), 500, 500)
	things = ''.join(M('t', [(0, 0), (dx, dy), (0, 0)], spin(b, x, y, k)) for b, x, y, dx, dy, k in ((G(cup(0, 26, .8), 110, 330), 110, 330, 20, -40, 1), (G(book(0, 10, .4, flap=False), 490, 270), 490, 270, -20, 40, -1), (star(400, 60, 20), 400, 60, 30, 20, 1), (star(200, 440, 16, '#8ff0ff'), 200, 440, -20, -30, -1)))
	world = M('r', [0, 0, 180, 180, 360, 360], inner + shade(300, 540, 110) + who + things, piv=(300, 300), times=[0, .16, .42, .62, .9, 1])
	arrows = show(L('M60 200 C60 110 120 60 200 56', INK, 21) + L('M60 200 C60 110 120 60 200 56', '#ffffff', 13) + P('M196 28 L240 58 L196 84 Z', '#ffffff', INK, 3.6) + L('M540 400 C540 490 480 540 400 544', INK, 21) + L('M540 400 C540 490 480 540 400 544', '#ffffff', 13) + P('M404 516 L360 542 L404 572 Z', '#ffffff', INK, 3.6), (.16, .42), (.62, .9))
	return R(0, 0, 600, 600, '#ffe3ef') + world + arrows + veil(o=.2)


@scene(4)
def transfiguring():
	mouse = P('M-60 0 C-66 -60 60 -60 60 0 Z', '#b9b5d6', INK, 3.8) + C(-34, -52, 22, '#b9b5d6', INK, 3.6) + C(-34, -52, 12, '#ffb3c1') + C(34, -52, 22, '#b9b5d6', INK, 3.6) + C(34, -52, 12, '#ffb3c1') + mug(0, -22, 1.3, 'dot', 16, 'cat') + L('M58 -6 C90 -4 90 -40 110 -34', INK, 8)
	goblet = P('M-44 -110 H44 C44 -60 26 -44 10 -40 V-16 H34 V0 H-34 V-16 H-10 V-40 C-26 -44 -44 -60 -44 -110 Z', lin('#fff3b0', '#ffc23f', '#d98a1f', x2=1, y2=0), INK, 3.8) + C(0, -84, 11, '#ff6f91', INK, 3) + L('M-32 -98 V-76', '#ffffff', 6)
	owl = P('M-46 0 C-60 -60 -50 -110 -40 -122 L-20 -108 H20 L40 -122 C50 -110 60 -60 46 0 Z', '#c98a5c', INK, 3.8) + C(-18, -80, 19, '#ffffff', INK, 3.4) + C(18, -80, 19, '#ffffff', INK, 3.4) + C(-16, -80, 8, INK) + C(20, -80, 8, INK) + C(-19, -84, 3, '#ffffff') + C(17, -84, 3, '#ffffff') + P('M-7 -68 L0 -54 L7 -68 Z', '#ffb03f', INK, 2.6) + L('M-20 -34 q6 8 12 0 M-2 -34 q6 8 12 0 M-10 -18 q6 8 12 0', '#8a5540', 4)
	poofs = ''.join(show(burst(430, 430, 120, '#ffffff', '#ff9df0', 12, cyc=20) + sparkles((330, 340, 1.8), (530, 350, 1.8), (430, 280, 1.5), c='#ffe98a', cyc=10), (max(0, a - .02), a + .035)) for a in (.33, .66)) + show(burst(430, 430, 120, '#ffffff', '#ff9df0', 12, cyc=20), (.98, 1))
	zap = [(112, 74), (104, 40), (118, 96), (112, 74)]
	who = chara(180, 270, 1.14, hair='navy', bangs='side', back='long', eye='violet', face='fierce', mou='grin', brow='firm', top='robe', c='#3f3a7a', c2='#ffffff', c3='#ffd34f', look=.9, extra=witchhat('#3f3a7a', '#ff8fc4'), right=A(zap, cyc=3, hold=G(wand(), 0, 0, .95, 62)), left=A((-104, 110), grip='open'))
	return library('#5a4a8a', None) + glow(430, 400, 220, '#ff9df0', .7, .15, 3) + who + P('M320 440 H540 L520 610 H340 Z', '#7a4fb0', INK, 3.8) + R(306, 424, 248, 26, '#ffd34f', INK, 3.8, r=6) + G(show(mouse, (0, .33)) + show(goblet, (.33, .66)) + show(owl, (.66, 1)), 430, 424, 1.1) + ''.join(M('t', [(330, 290), (380, 330 + d), (430, 390)], M('s', [.3, 1, .3], star(0, 0, 10, c, None), cyc=4, ph=p), cyc=4, ph=p, ease=False) for d, c, p in ((-20, '#ffe98a', 0), (10, '#ff9df0', .08), (24, '#8ff0ff', .16))) + poofs + veil(o=.4)


@scene(4)
def transmogrifying():
	box = P('M150 250 H450 V560 H150 Z', lin('#e0a868', '#b97a45'), INK, 3.8) + P('M150 250 L110 200 H280 L300 250 Z M450 250 L490 200 H320 L300 250 Z', '#d09455', INK, 3.8) + G(spin(L('M0 0 V-34', '#e0484f', 9), 0, 0, 4) + C(0, 0, 46, None, INK, 5) + ''.join(G(C(0, -46, 7, c, INK, 2.6), r=i * 60) for i, c in enumerate(('#ff6f91', '#ffd34f', '#8ee07a', '#5fc4ff', '#c98fff', '#ff9d4f'))), 230, 350) + R(310, 310, 110, 40, '#1f2450', INK, 3.4, r=6) + flip(*[L(d, '#8effb0', 5) for d in ('M320 330 l20 -10 l20 20 l20 -20 l28 10', 'M320 330 l20 10 l20 -20 l20 20 l28 -10')], cyc=10) + ''.join(M('s', [.7, 1.2, .7], C(x, 390, 11, c, INK, 3), piv=(x, 390), cyc=4, ph=x % 7 / 7) for x, c in ((330, '#ff6f6f'), (365, '#ffd34f'), (400, '#8ee07a'))) + L('M170 540 H430', '#8a5a34', 3, .5) + L('M190 470 l22 -30 l-10 40 l24 -28', '#e0484f', 8)
	kid = chara(300, 130, .92, hair='blond', bangs='boy', back='boy', spiky=True, eye='green', face='happy', mou='grin', top='tee', c='#e0484f', c2='#ffffff', left=A((-106, 40), grip='open'), right=A((106, 40), grip='open'))
	tiger = chara(300, 130, .92, hair='orange', bangs='boy', back='bob', eye='amber', face='star', mou='cat', top='hoodie', c='#ff9d4f', c2='#ffffff', extra=ears('#ff9d4f') + L('M-30 -104 l6 22 M0 -108 v24 M30 -104 l-6 22', '#5a3a2f', 8) + L('M-60 34 h-34 M-60 44 l-32 8 M60 34 h34 M60 44 l32 8', INK, 3), left=A((-106, 40), grip='fist'), right=A((106, 40), grip='fist'))
	robo = G(R(-90, -96, 180, 150, lin('#ffffff', '#b9c4ea'), INK, 3.8, r=36) + R(-66, -66, 132, 84, '#1f2450', INK, 3.6, r=20) + R(-40, -44, 20, 32, '#8ff0ff', r=8) + R(20, -44, 20, 32, '#8ff0ff', r=8) + L('M-10 0 q10 8 20 0', '#8ff0ff', 5) + L('M0 -96 v-24', INK, 8) + C(0, -126, 12, '#ff6f91', INK, 3.4) + R(-60, 54, 120, 80, '#8fb3f0', INK, 3.8, r=14) + L('M-60 80 L-110 30 M60 80 L110 30', INK, 24) + L('M-60 80 L-110 30 M60 80 L110 30', '#8fb3f0', 16) + C(-112, 26, 17, '#ffffff', INK, 3.4) + C(112, 26, 17, '#ffffff', INK, 3.4), 300, 146)
	rise_ = lambda b, a, s: show(M('t', [260, 260, -14, 0, 0, 260, 260], b, times=[0, a + .04, a + .1, a + .14, a + .27, a + .32, 1]), s)
	return room('#cfe6ff', '#c98a5c', 480, (30, 50, 110, 140)) + P('M110 200 H490 L450 250 H150 Z', '#7a4a30') + clip(rise_(kid, 0, (0, .33)) + rise_(tiger, .33, (.33, .66)) + rise_(robo, .66, (.66, 1)), 'M0 0 H600 V252 H0 Z') + shake(box, 3, 10) + ''.join(show(burst(300, 220, 150, '#fff6c9', '#8ff0ff', 13, cyc=20) + focus('#ffffff', 300, 220, 200) + sparkles((160, 110, 1.6), (450, 120, 1.7), cyc=10), (max(0, a - .025), a + .045)) for a in (0, .33, .66)) + steam(130, 210, .9, 3, '#e3d3ff') + steam(470, 210, .9, 3, '#e3d3ff') + veil(o=.2)


@scene(4)
def transmuting():
	circle = lambda c: E(300, 470, 250, 84, None, c, 6) + E(300, 470, 214, 70, None, c, 3) + L('M300 400 L486 506 L114 506 Z M300 540 L486 434 L114 434 Z', c, 4) + ''.join(C(x, y, 11, None, c, 3) for x, y in ((300, 400), (486, 506), (114, 506), (300, 540), (486, 434), (114, 434)))
	lead = P('M-66 0 L-46 -46 H46 L66 0 Z', lin('#a9a5c4', '#5a5478'), INK, 3.8) + P('M-46 -46 H46 L36 -58 H-36 Z', '#c9c5dc', INK, 3.4) + mug(0, -20, 1, 'closed', 15, 'smile')
	gold = P('M-66 0 L-46 -46 H46 L66 0 Z', lin('#fff3a6', '#ffb52f'), INK, 3.8) + P('M-46 -46 H46 L36 -58 H-36 Z', '#fffbe0', INK, 3.4) + mug(0, -20, 1, 'happy', 15, 'open')
	flash = (.42, .54)
	who = chara(300, 190, 1.05, hair='blond', bangs='part', back='pony', eye='amber', face='fierce', mou='smile', brow='firm', top='robe', c='#c0393f', c2='#3b3350', c3='#ffd34f', left=A([(-104, 160), (-110, 140), (-104, 160)], grip='flat', cyc=2), right=A([(104, 160), (110, 140), (104, 160)], grip='flat', cyc=2))
	bolts = flip(*[L(d, '#8ff0ff', 14, .5) + L(d, '#ffffff', 5) for d in ('M120 460 L150 380 L130 330 L170 270 M480 460 L450 390 L474 340 L440 280 M220 520 L240 460 L226 420', 'M110 450 L136 370 L160 340 L140 280 M490 450 L470 380 L440 350 L466 270 M380 520 L360 470 L376 420', 'M130 440 L110 380 L150 340 L130 260 M470 440 L490 370 L450 330 L480 260 M300 530 L320 480 L296 440')], cyc=8)
	return R(0, 0, 600, 600, lin('#1f1a45', '#5a2f5f')) + glow(300, 440, 300, '#5fd0ff', .5, .12, 4) + who + E(300, 470, 264, 92, '#2a2050', INK, 3.6, .92) + circle('#8ff0ff') + show(circle('#fff6c9') + glow(300, 440, 280, '#ffe98a', .8), (.42, 1)) + show(bolts, (.12, .54)) + G(M('t', [0, 0, -34, -34, 0, 0], show(lead, (0, .48)) + show(gold, (.48, 1)), times=[0, .1, .3, .6, .75, 1]), 300, 484, 1.15) + show(burst(300, 440, 150, '#ffffff', '#ffd34f', 13, cyc=16) + focus('#ffffff', 300, 440, 210), flash) + show(sparkles((200, 400, 1.6), (410, 390, 1.8), (300, 330, 1.3), (150, 470, 1), (460, 480, 1.2), c='#ffe98a', cyc=6), (.54, .98)) + ''.join(rise(C(0, 0, 6, '#8ff0ff'), x, 480, -330, 3) for x in (120, 480)) + veil('#0f0a28', .45)


@scene(1)
def twisting():
	who = chara(300, 200, .92, hair='teal', bangs='swept', back='bob', eye='pink', face='happy', mou='grin', top='dress', c='#ff9d4f', nod=8, bobs=4, bob=9, legs=leg(-1, [(-46, 414), (-10, 414), (-46, 414)], '#ffffff', '#e0484f', cyc=2) + leg(1, [(10, 414), (46, 414), (10, 414)], '#ffffff', '#e0484f', cyc=2), low=M('r', [-9, 9, -9], skirt('#ff9d4f', 0, -10), piv=(0, 196), cyc=2), left=A([(-104, 160), (-60, 190), (-104, 160)], cyc=2), right=A([(60, 190), (104, 160), (60, 190)], cyc=2), extra=headband('#ffffff'))
	swirl = ''.join(flip(L(f'M{300 - r} {y} A{r} {r * .2:.0f} 0 0 0 {300 + r} {y}', c, 9, .9), L(f'M{300 - r * .7:.0f} {y + r * .14:.0f} A{r} {r * .2:.0f} 0 0 0 {300 + r * .95:.0f} {y - 6}', c, 9, .9), L(f'M{300 - r * .95:.0f} {y - 6} A{r} {r * .2:.0f} 0 0 0 {300 + r * .7:.0f} {y + r * .14:.0f}', c, 9, .9), cyc=3) for r, y, c in ((150, 420, '#ffffff'), (120, 510, '#ffe98a')))
	tile = ''.join(P(starpath(x, y, 40), c, o=.5) for x, y, c in ((90, 120, '#ff8fc4'), (510, 140, '#8ff0ff'), (80, 400, '#ffe98a'), (520, 390, '#b0ff9a')))
	return rays('#5fc4b8', '#7fd6c8', 300, 300, 16, 2) + tile + E(300, 570, 210, 34, '#3f9a94', INK, 3.6) + E(300, 566, 160, 22, '#8fe0d4') + M('r', [-5, 5, -5], who, piv=(300, 560), cyc=2) + swirl + note(100, 210, 1.7, '#ff6f91', True) + note(500, 250, 1.6, '#ffd34f', ph=.4) + note(480, 90, 1.2, '#8f6bd1', ph=.7) + veil(o=.14)


@scene(4)
def undulating():
	def serpent(k):
		out = ''
		for i in range(4):
			x = 380 - i * 105
			h_ = 60 + 34 * math.sin(k - i * 1.1)
			out += P(f'M{x - 48} 420 C{x - 50} {n(420 - h_ * 1.7)} {x + 50} {n(420 - h_ * 1.7)} {x + 48} 420 L{x + 16} 420 C{x + 16} {n(420 - h_ * .7)} {x - 16} {n(420 - h_ * .7)} {x - 16} 420 Z', lin('#7fe0b8', '#3fa88a'), INK, 3.8) + ''.join(P(f'M{x + q - 11} {n(420 - h_ * (1.28 - abs(q) * .008))} l11 -22 l11 22 Z', '#ffd34f', INK, 3) for q in (-20, 6))
		return out
	hd = P('M-40 150 C-50 60 -46 0 -10 -20 C-20 -60 60 -84 100 -50 C130 -30 130 10 96 18 C60 26 40 24 34 50 C30 90 36 120 40 150 Z', lin('#8fe8c4', '#3fa88a'), INK, 3.8) + P('M8 -52 L-6 -96 L30 -66 Z', '#ffd34f', INK, 3.4) + P('M-30 0 l-26 -8 l16 28 l-26 4 l22 22 l-22 14 l24 14 Z', '#ffd34f', INK, 3.2) + P('M20 60 C10 90 14 120 18 150 H40 C36 120 30 90 34 50 Z', '#fff6d9') + E(52, -32, 11, 14, INK) + C(48, -38, 5, '#ffffff') + C(56, -26, 2.4, '#ffffff') + L('M66 4 Q90 10 112 -4', INK, 4) + E(48, -8, 11, 7, '#ff8f8f', o=.7) + C(108, -26, 3, INK)
	wave = lambda y, c, a, p, s=1: M('t', [(0, 0), (-240 * s, 0)], P(f'M-20 {y} ' + ' '.join(f'q30 {-a} 60 0 t60 0' for _ in range(9)) + ' V620 H-20 Z', c), ease=False)
	return sky('sunset', (300, 300, 74), [(120, 110, .9), (500, 140, .8)]) + wave(380, lin('#ff9d9a', '#8f6fd0'), 14, 0) + flip(*[serpent(2 * math.pi * k / 20) for k in range(20)], cyc=2) + G(M('t', [10, -16, 10], M('r', [-4, 4, -4], hd, piv=(0, 150))), 455, 290, 1.05) + wave(420, lin('#8f7fe0', '#4a4aa8'), 18, 0) + wave(490, lin('#6a6fd0', '#33378a'), 22, 0, 2) + G(M('t', [(0, 0), (0, -12), (0, 0)], M('r', [-6, 6, -6], P('M-40 0 H40 L26 26 H-26 Z', '#ffffff', INK, 3.4) + L('M0 0 V-50', INK, 5) + P('M4 -50 L34 -14 H4 Z', '#ff8f8f', INK, 3.2)), cyc=2), 110, 500) + bird(140, 210, .5, '#ffffff', 5) + sparkles((330, 460, 1), (460, 540, 1.1), (200, 560, .9), cyc=2) + veil(o=.25)


@scene(4)
def unfurling():
	def fern(x, y, s, c, ph, sx=1):
		stem = L('M0 0 C-10 -80 10 -150 0 -220', INK, 19) + L('M0 0 C-10 -80 10 -150 0 -220', c, 12)
		leaves = ''.join(G(M('s', [0, 0, 1, 1, 0], ''.join(G(P('M0 0 C20 -30 60 -40 86 -26 C66 0 26 10 0 0 Z', c if i % 2 else lt(c, .2), INK, 3) + L('M6 -2 Q40 -14 70 -22', dk(c, .35), 2.4), sx=k) for k in (-1, 1)), times=[0, .1 + i * .08, .28 + i * .08, .94, 1]), -3 + 3 * math.sin(i), -36 - i * 36, 1 - i * .12) for i in range(5))
		curl = G(M('r', [0, 0, -250, -250, 0], M('s', [1, 1, .45, .45, 1], L('M0 0 C-6 -40 40 -60 54 -26 C62 2 22 14 18 -10 C18 -24 34 -24 36 -14', INK, 17) + L('M0 0 C-6 -40 40 -60 54 -26 C62 2 22 14 18 -10 C18 -24 34 -24 36 -14', c, 10), times=[0, .1, .55, .94, 1]), times=[0, .1, .6, .94, 1]), 0, -218)
		return G(M('s', [(1, .45), (1, .45), (1, 1), (1, 1), (1, .45)], M('r', [-3, 3, -3], stem + leaves + curl, cyc=1), times=[0, .08, .55, .94, 1]), x, y, s, sx=sx if sx != 1 else None)
	shafts = ''.join(M('r', [-2, 3, -2], P(f'M{x} -20 H{x + 60} L{x + 220} 620 H{x + 40} Z', lin((0, '#fff9d0', .55), (1, '#fff9d0', 0))), piv=(x, 0), ph=x / 600) for x in (20, 220, 420))
	fairy = G(M('t', [(0, 0), (30, -24), (0, 0)], M('s', [(1, 1), (.4, 1), (1, 1)], P('M0 0 C-30 -40 -60 -30 -54 0 C-50 20 -20 16 0 4 Z M0 0 C30 -40 60 -30 54 0 C50 20 20 16 0 4 Z', '#e8fbff', INK, 2.8, .85), cyc=10) + G(head(hair='pink', bangs='swept', face='happy', mou='open', nod=0), 0, -26, .24) + P('M-12 0 L-20 40 H20 L12 0 Z', '#ff9dbd', INK, 2.8)), 440, 170, 1.2)
	return R(0, 0, 600, 600, lin('#c9f5d0', '#6cc48a', '#2f7a5a')) + ''.join(C(x, y, r, '#ffffff', o=.22) for x, y, r in ((100, 160, 50), (520, 330, 60), (330, 90, 34), (60, 380, 40))) + shafts + fern(110, 590, 1.2, '#4fae6b', 0) + fern(500, 590, 1.25, '#4fae6b', 0, -1) + P('M-10 560 C120 530 460 530 610 560 V610 H-10 Z', '#3f7a48', INK, 3.6) + fern(300, 580, 1.75, '#7fd67a', 0) + fairy + ''.join(M('t', [(0, 0), (12, -30), (0, 0)], M('s', [.4, 1.2, .4], C(x, y, 7, '#fff9c9'), piv=(x, y), cyc=2, ph=p), ph=p) for x, y, p in ((180, 260, 0), (420, 340, .3), (90, 440, .6), (540, 200, .8), (240, 130, .45))) + tufts(560, '#2f6a40', 6) + veil('#0f3a2a', .3)


@scene(3)
def unraveling():
	rows = lambda k: P(f'M60 40 H260 V{300 - k} ' + ' '.join(f'l-12.5 {12 if i % 2 == 0 else -12}' for i in range(16)) + ' Z', lin('#ff8f8f', '#d9485a'), INK, 3.8) + L(' '.join(f'M64 {y} ' + 'q8 10 16 0 ' * 12 for y in range(62, 290 - k, 20)), '#b8344a', 3.4) + ''.join(P(f'M{x} 120 l14 18 l-14 18 l-14 -18 Z', '#fff1dc') for x in (100, 160, 220))
	th = lambda k, w: f'M{250 - k} {300 - k} C{230 + w} 380 {330 - w} 360 330 440 C330 500 {250 + w} 480 {300} 530'
	knit = flip(*[rows(k) + L(th(q, w), INK, 10) + L(th(q, w), '#ff6f7f', 5) for k, q, w in ((0, 0, 0), (0, 60, 14), (0, 120, 0), (24, 180, -14), (24, 120, 0), (24, 60, 14), (48, 0, 0), (48, 60, -14), (48, 120, 0), (72, 170, 14), (72, 100, 0), (72, 40, -14))])
	yarn = spin(C(0, 0, 44, lin('#ff9d9d', '#d9485a'), INK, 3.8) + L('M-38 -16 Q0 -38 38 -18 M-42 6 Q0 -16 42 6 M-30 30 Q0 8 34 26 M-14 -40 Q-26 0 -8 42 M14 -40 Q28 0 16 40', '#ffc2c2', 3.6), 0, 0, 2)
	who = lambda f, m: G(cat(0, 0, 1.5, '#b9b5d6', sx=-1, kind=f, m=m))
	paw = M('r', [-16, 20, -16], L('M0 0 L-60 -34', INK, 36) + L('M0 0 L-60 -34', '#b9b5d6', 28) + E(-60, -36, 18, 15, '#ffffff', INK, 3.2), cyc=4)
	return room('#ffe9c9', '#c98a5c', 440, (400, 50, 150, 160)) + L('M30 40 H290', INK, 21) + L('M30 40 H290', '#a8683c', 13) + knit + E(400, 550, 220, 34, '#8fc4e8', INK, 3.4) + show(G(who('dot', 'cat'), 440, 550), (0, .6)) + show(G(who('happy', 'open'), 440, 550), (.6, 1)) + G(paw, 386, 500) + G(M('t', [(-16, 0), (16, 0), (-16, 0)], yarn, cyc=2), 290, 540) + L('M120 540 C160 500 200 580 240 540', INK, 9) + L('M120 540 C160 500 200 580 240 540', '#ff6f7f', 4) + pop(glyph('!', 520, 290, 1.1, '#ffd34f'), 520, 290, 3) + veil(o=.18)


@scene(4)
def vibing():
	win = R(40, 40, 260, 220, lin(*SKIES['sunset'])) + ''.join(R(x, 260 - h, 44, h, '#6a3f7c') + ''.join(R(x + 8 + 16 * a, 260 - h + 12 + 22 * b, 9, 11, '#ffe08a') for a in range(2) for b in range(int(h / 30))) for x, h in ((40, 80), (90, 130), (140, 60), (190, 110), (240, 90))) + C(230, 90, 24, '#ffe9b0') + R(40, 40, 260, 220, None, '#fff1dc', 12) + L('M170 40 V260', '#fff1dc', 7)
	drink = cup(0, 30, .95, '#8fd6b0', '#ffb07a', -1)
	who, arms = chara(300, 270, 1.24, hair='green', bangs='swept', back='bob', eye='amber', face='closed', mou='smile', top='hoodie', c='#c9a8f5', c2='#ffffff', extra=headphones('#ff9d6b'), nod=6, bobs=4, bob=6, split=True, left=A((-60, 146), hold=drink), right=A((64, 164), grip='flat'))
	couch = P('M40 420 C40 330 140 330 160 380 H440 C460 330 560 330 560 420 V610 H40 Z', lin('#ff9d8a', '#d9605f'), INK, 3.8)
	player = G(R(-70, -20, 140, 62, '#c98455', INK, 3.6, r=6) + E(0, -20, 70, 18, '#8a5a40', INK, 3.4) + M('s', [(1, .24)] * 2, spin(C(0, 0, 58, '#2d2440', INK, 6) + C(0, 0, 20, '#ff6f91') + L('M0 -44 A44 44 0 0 1 40 -16', '#ffffff', 7, .7), 0, 0, 2)).join(('<g transform="translate(0 -22)">', '</g>')) + L('M56 -34 L20 -20', INK, 6), 510, 330)
	return R(0, 0, 600, 600, lin('#7a4f94', '#e08a8a')) + win + ''.join(M('s', [.7, 1.25, .7], C(x, y, 8, '#ffe98a'), piv=(x, y), cyc=2, ph=p) for x, y, p in ((330, 40, 0), (380, 62, .2), (430, 70, .4), (480, 62, .6), (530, 44, .8), (580, 20, .1))) + L('M310 24 Q440 110 600 10', '#ffe9c9', 2.6) + R(430, 372, 170, 14, '#8a5a40', INK, 3.4) + player + G(sprout(0, -34, 1.1) + P('M-30 -40 H30 L24 0 H-24 Z', '#7fb3f0', INK, 3.4), 60, 420) + couch + who + P('M40 470 C20 430 110 420 124 470 V610 H40 Z M560 470 C580 430 490 420 476 470 V610 H560 Z', lin('#ffb09a', '#d9605f'), INK, 3.8) + arms + G(cat(0, 0, .85, '#6a5f94', kind='closed'), 500, 470) + note(110, 340, 1.3, '#ffd34f') + note(380, 150, 1.4, '#8ff0ff', True, .3) + steam(222, 400, .7) + veil(o=.32)


@scene(2)
def waddling():
	def pen(s, ph, scarf=None, baby=False):
		c = '#8a8fb0' if baby else '#3f4468'
		b = P('M-24 -6 C-40 4 -34 12 -12 8 Z M24 -6 C40 4 34 12 12 8 Z', '#ffb03f', INK, 3.4) + P('M-62 -60 C-66 -140 -40 -190 0 -190 C40 -190 66 -140 62 -60 C60 -10 30 0 0 0 C-30 0 -60 -10 -62 -60 Z', c, INK, 3.8) + P('M-42 -56 C-46 -110 -20 -124 0 -112 C20 -124 46 -110 42 -56 C40 -16 20 -8 0 -8 C-20 -8 -40 -16 -42 -56 Z', '#ffffff') + P('M-44 -134 C-44 -166 -12 -172 0 -150 C12 -172 44 -166 44 -134 C40 -110 12 -108 0 -116 C-12 -108 -40 -110 -44 -134 Z', '#ffffff') + mug(0, -140, 1.15, 'dot', 19, 'none') + P('M-10 -130 L0 -116 L10 -130 Q0 -138 -10 -130 Z', '#ffb03f', INK, 2.8)
		b += ''.join(G(M('r', [0, 28, 0], P('M58 -110 C90 -90 96 -50 80 -34 C66 -40 58 -60 56 -80 Z', dk(c, .12), INK, 3.6), piv=(58, -108), cyc=2), sx=k) for k in (-1, 1))
		if scarf:
			b += P('M-54 -112 Q0 -84 54 -112 L52 -92 Q0 -64 -52 -92 Z', scarf, INK, 3.4) + P('M26 -88 L40 -40 L58 -46 L48 -96 Z', scarf, INK, 3.2)
		return G(M('t', [(-10, 0), (0, -9), (10, 0), (0, -9), (-10, 0)], M('r', [-11, 11, -11], b, piv=(0, 0), ph=ph), ph=ph), 0, 0, s)
	flake = C(0, 0, 6, '#ffffff', None, 0, .9)
	return sky('dawn', (450, 200, 50), [(140, 110, .9)]) + P('M-10 380 L70 270 L120 330 L190 230 L270 350 L340 290 L420 380 Z M380 380 L470 280 L540 340 L610 260 V380 Z', lin('#ffffff', '#b9d0f0'), '#7fa0d0', 3.4) + R(0, 376, 600, 50, lin('#7fb8e8', '#5a8fd0')) + P('M-10 420 C160 400 440 400 610 424 V610 H-10 Z', lin('#ffffff', '#c9dcf5'), INK, 3.8) + ''.join(L(f'M{x} {y} l10 5 M{x + 16} {y - 6} l10 5', '#a9c0e8', 6) for x, y in ((40, 560), (100, 540), (170, 566))) + shade(330, 566, 80, 14) + G(pen(1.45, 0, '#e0484f'), 330, 564) + shade(170, 540, 40, 8) + G(pen(.62, .1, None, True), 170, 540) + shade(80, 520, 36, 7) + G(pen(.52, .22, '#ffd34f', True), 80, 520) + shade(490, 530, 40, 8) + G(pen(.6, .35, '#5fc4ff', True), 490, 530) + fall(flake, 14, 1, False) + veil(o=.14)


@scene(4)
def waitingforapiresponse():
	cloud_ = G(M('t', [0, -8, 0], cloud(0, 0, 1.05, '#ffffff') + L('M-116 32 C-146 28 -144 -12 -110 -14 C-106 -50 -62 -62 -42 -42 C-30 -80 34 -84 44 -44 C64 -62 104 -48 102 -14 C140 -14 142 30 112 32 Z', INK, 3.8) + mug(0, 2, 1.8, 'closed', 20, 'o') + rise(C(0, 0, 13, '#bfe6ff', '#7fb8e8', 2.6, .8), 34, 26, -16, 1, big=1.4)), 440, 120)
	signal = ''.join(M('t', [(418, 400), (440, 180)], M('s', [0, 1, 1, 0], C(0, 0, 8, c, INK, 2.6), times=[0, .2, .85, 1], cyc=2, ph=i / 4 % 1), cyc=2, ph=i / 4 % 1, ease=False) for i, c in enumerate(('#ff8fb0', '#ffd34f', '#7fd0ff', '#8ee07a')))
	glass = G(M('r', [0, 0, 180, 180], R(-34, -54, 68, 12, '#c98455', INK, 3.4, r=4) + R(-34, 42, 68, 12, '#c98455', INK, 3.4, r=4) + P('M-26 -42 H26 C26 -14 6 -8 4 0 C6 8 26 14 26 42 H-26 C-26 14 -6 8 -4 0 C-6 -8 -26 -14 -26 -42 Z', '#e8fbff', INK, 3.4) + M('s', [(1, 1), (1, .1), (1, .1)], P('M-19 -26 H19 C16 -12 4 -8 0 -2 C-4 -8 -16 -12 -19 -26 Z', '#ffd34f'), piv=(0, 0), times=[0, .88, 1]) + M('s', [(1, .1), (1, 1), (1, 1)], P('M-22 41 C-20 26 -8 18 0 16 C8 18 20 26 22 41 Z', '#ffd34f'), piv=(0, 41), times=[0, .88, 1]) + L('M0 0 V36', '#ffd34f', 3), times=[0, .9, .98, 1]), 150, 460, 1.05)
	tap = [(60, 176), (60, 168), (60, 176)]
	who, arms = chara(270, 260, 1.2, hair='brown', bangs='swept', back='long', eye='blue', face='half', mou='pout', brow='sad', top='hoodie', c='#5b8fe0', c2='#ffffff', look=.8, tilt=-9, nod=1.5, split=True, left=A((-48, 84), grip='fist'), right=A(tap, cyc=8, grip='flat'))
	return room('#c9d9f5', '#a8744f', 440, (40, 50, 140, 150), out='sunset') + who + table(490, '#c98455') + glass + laptop(460, 520, .82, '#d9dcec', False, '#22264a', flip(*[''.join(C(-36 + 36 * i, -70, 10, '#8ff0ff') for i in range(k)) for k in (1, 2, 3)], cyc=2)) + arms + signal + cloud_ + cup(70, 560, .85, '#ff8f6b') + rise(glyph('z', 0, 0, .7, '#ffffff'), 520, 80, -60, 2) + veil(o=.24)


@scene(3)
def wandering():
	lantern = L('M0 -20 V4', INK, 6) + P('M-22 4 H22 L26 50 H-26 Z', lin('#fff6c9', '#ffc23f'), INK, 3.6) + R(-28, 48, 56, 10, '#8a5540', INK, 3.2, r=3) + P('M-22 4 Q0 -14 22 4 Z', '#8a5540', INK, 3.2) + flame(0, 46, .22, 4)
	pine = lambda x, y, s, c: G(R(-8, -20, 16, 24, '#4a3a5a') + P('M0 -210 L46 -130 H24 L62 -70 H34 L78 -10 H-78 L-34 -70 H-62 L-24 -130 H-46 Z', c), x, y, s)
	who = chara(290, 200, .92, hair='purple', bangs='swept', back='long', eye='amber', face='calm', mou='smile', brow='soft', top='robe', c='#b0484f', c2='#ffe9c9', c3='#ffd34f', look=.7, legs=run('#5a4a84', '#8a5540', 44, 22, 1, 414), right=A([(104, 80), (108, 74), (104, 80)], hold=G(M('r', [-9, 9, -9], lantern, cyc=1), 0, 18), cyc=1), left=A((-72, 196), hold=L('M0 90 V-150', INK, 13) + L('M0 90 V-150', '#a8683c', 7) + C(0, -156, 12, '#a8683c', INK, 3.4)), bobs=2, bob=6, nod=3)
	return sky('night', (120, 110, 46), [], 46) + fly(pine(0, 440, .8, '#2a3468'), (700, 0), (-100, 0), 0) + fly(pine(0, 440, .95, '#2a3468'), (700, 0), (-100, 0), .33) + fly(pine(0, 440, .7, '#2a3468'), (700, 0), (-100, 0), .66) + hills(430, '#2f4a6a', 14) + fly(pine(0, 500, 1.4, '#1c2450'), (760, 0), (-160, 0), .15) + fly(pine(0, 500, 1.2, '#1c2450'), (760, 0), (-160, 0), .65) + R(0, 480, 600, 130, lin('#4a5a7a', '#2a3050')) + E(330, 560, 260, 40, '#ffd98a', o=.25) + shade(290, 570, 90) + glow(404, 320, 200, '#ffd98a', .75, .1, 3) + who + ''.join(M('t', [(0, 0), (22, -26), (-10, -40), (0, 0)], M('s', [.2, 1.2, .2], C(x, y, 7, '#e8ff9a'), piv=(x, y), cyc=2, ph=p), ph=p) for x, y, p in ((80, 420, 0), (500, 380, .3), (540, 470, .55), (150, 330, .75), (440, 230, .15))) + G(cat(0, 0, .75, '#3b3558', kind='dot'), 500, 566) + veil('#0a0f2e', .4)


@scene(1)
def warping():
	ring = lambda c: ''.join(P(f'M{n(300 + r * math.cos(a))} {n(300 + r * math.sin(a))} A{r} {r} 0 0 1 {n(300 + r * math.cos(a + 1.6))} {n(300 + r * math.sin(a + 1.6))}', None, c, w) for r, a, w in ((100, 0, 9), (100, 3.1, 9)))
	tunnel = ''.join(G(M('s', [.08, 4.6], M('r', [0, 120], G(E(0, 0, 100, 100, None, c, 7, .9) + ''.join(L(f'M{n(100 * math.cos(q * .785))} {n(100 * math.sin(q * .785))} L{n(142 * math.cos(q * .785 + .22))} {n(142 * math.sin(q * .785 + .22))}', c, 5, .8) for q in range(8))), ease=False, ph=k / 6), ph=k / 6, ease=False), 300, 300) for k, c in enumerate(('#8ff0ff', '#c98fff', '#ff8fd0', '#8f9bff', '#6fe0c8', '#ffb07a')))
	rocket = G(flip(*[P(f'M-22 70 Q-26 {104 + k} 0 {140 + k} Q26 {104 + k} 22 70 Z', '#ff9d3f', '#ffe98a', 5) for k in (0, 26, 10)], cyc=4) + P('M-36 40 L-74 84 L-30 74 Z M36 40 L74 84 L30 74 Z', '#e0484f', INK, 3.8) + P('M0 -120 C46 -80 48 10 30 74 H-30 C-48 10 -46 -80 0 -120 Z', lin('#ffffff', '#d9e0f5', '#a9b4dc', x2=1, y2=0), INK, 3.8) + P('M0 -120 C22 -100 34 -76 39 -52 H-39 C-34 -76 -22 -100 0 -120 Z', '#e0484f', INK, 3.6) + C(0, -14, 27, '#8fd8f5', INK, 4) + G(head(hair='orange', bangs='swept', face='star', mou='open', nod=0, blink=False), 0, -12, .23) + L('M-16 -30 Q-8 -36 2 -36', '#ffffff', 4), 0, 0, 1.05)
	return R(0, 0, 600, 600, rad('#ffffff', (.1, '#c9b8ff'), (.4, '#4a3fb0'), (1, '#120f3a'), r=.75)) + tunnel + glow(300, 300, 120, '#ffffff', .9, .3, 3) + focus('#ffffff', r=230, o=.5) + G(M('t', [(0, 0), (9, -7), (-8, 5), (0, 0)], M('r', [-8, 6, -8], rocket), cyc=2), 290, 340, 1.15, 28) + veil('#0a0828', .5)


@scene(3)
def whatchamacalliting():
	gizmo = R(-60, -30, 96, 60, lin('#ffd34f', '#f0a04b'), INK, 3.8, r=12) + gear(-24, 0, 21, '#8fd0ff', 1, 7) + P('M36 -14 L78 -30 V30 L36 14 Z', '#ff8fb0', INK, 3.6) + L('M-40 -30 V-54 Q-40 -66 -26 -66', INK, 11) + L('M-40 -30 V-54 Q-40 -66 -26 -66', '#58b58c', 5) + M('s', [.6, 1.3, .6], C(-18, -66, 11, '#ff6f6f', INK, 3), piv=(-18, -66), cyc=4) + G(spin(P('M-5 0 C-26 -30 26 -30 5 0 C26 30 -26 30 -5 0 Z', '#c98fff', INK, 3), 0, 0, 3), 88, 0) + L('M10 30 c0 16 20 10 14 26 c-4 12 12 14 18 8', INK, 9) + L('M10 30 c0 16 20 10 14 26 c-4 12 12 14 18 8', '#e0484f', 4) + R(-6, -14, 26, 12, '#ffffff', INK, 2.6, r=3) + L('M0 8 h14 M0 16 h14', INK, 4)
	guess = flip(G(cup(0, 24, .7)), G(bulb(0, 14, .55)), G(chick(0, 26, .7, hop=0)), G(L('M-20 18 L16 -18', INK, 14) + L('M-20 18 L16 -18', '#c9cde8', 7) + C(18, -20, 12, None, INK, 9)), glyph('?', 0, 0, .9, '#8f6bd1'), glyph('?', 0, 0, .9, '#ff6f91'))
	who = chara(260, 290, 1.24, hair='blond', bangs='side', back='pony', eye='teal', face='half', mou='wavy', brow='doubt', top='jacket', c='#58b58c', c2='#ffd34f', look=.7, tilt=8, nod=3, left=A([(-100, 30), (-94, 14), (-100, 30)], grip='point', cyc=6), right=A((104, 116), grip='flat', hold=G(M('t', [0, -8, 0], M('r', [-7, 7, -7], gizmo, cyc=2)), 34, -44, 1.15)))
	return pastel('#c9f0e8', '#fff1c9', 'stars', c='#ffffff', o=.6) + who + bubble(450, 120, 1.2, G(guess, 0, -4), True, -1) + G(M('r', [-10, 10, -10], glyph('?', 0, 0, 1.6, '#ff9d4f')), 90, 120) + steam(500, 330, .5, 2) + flip(L('M540 400 l22 -12 M548 430 h26', INK, 6), '', cyc=4) + veil(o=.14)


@scene(2)
def whirlpooling():
	spiral = lambda w, c, o, a0: L('M' + ' L'.join(f'{n(t_ * 8.4 * math.cos(t_ * .42 + a0))} {n(t_ * 8.4 * math.sin(t_ * .42 + a0))}' for t_ in (k / 2 for k in range(4, 84))), c, w, o)
	pool = spin(spiral(26, '#8fd8f8', .9, 0) + spiral(26, '#2f7fd0', .8, 2.1) + spiral(13, '#ffffff', .85, 4.2), 0, 0, 1)
	flat = f'<g transform="translate(300 380) scale(1 .5)">{C(0, 0, 400, rad("#1f3f94", "#3f8fd8", "#5fb8f0"))}{pool}{C(0, 0, 44, rad("#0f1f5a", (.7, "#1f3f94"), (1, "#1f3f94", 0)))}</g>'
	ride = lambda b, r0, ph, cyc=1: M('t', [(300 + r0 * math.cos(2 * math.pi * k / 24), 380 + r0 * .5 * math.sin(2 * math.pi * k / 24)) for k in range(25)], b, ease=False, ph=ph, cyc=cyc)
	duck = G(P('M-56 0 C-66 -30 -40 -34 -20 -30 C-10 -30 -4 -34 0 -44 C-10 -90 60 -96 60 -50 C60 -34 50 -24 48 -14 C46 14 -40 22 -56 0 Z', '#ffd95a', INK, 3.8) + P('M54 -58 L82 -50 L56 -40 Z', '#ff9d3f', INK, 3.2) + E(36, -58, 6, 8, INK) + C(34, -61, 2.6, '#ffffff') + P('M-34 -14 C-20 -28 10 -24 14 -10 C0 4 -26 2 -34 -14 Z', '#f0bf3f', INK, 3) + E(26, -42, 7, 4, '#ff8f8f', o=.7), 0, 0, 1.15)
	boat = P('M-44 0 H44 L28 26 H-28 Z', '#ffffff', INK, 3.4) + P('M0 0 V-46 L30 -6 Z', '#ff8f8f', INK, 3.2)
	return sky('dawn', (300, 120, 40), [(110, 110, .9), (490, 130, .9)]) + clip(flat, 'M-10 220 C140 196 460 196 610 220 V610 H-10 Z') + L('M-10 220 C140 196 460 196 610 220', '#ffffff', 9, .9) + ride(G(M('r', [-16, 16, -16], duck, cyc=2)), 190, 0) + ride(G(M('r', [14, -14, 14], boat, cyc=2)), 250, .5) + ride(G(star(0, 0, 18, '#ff8f6b')), 120, .3, 2) + ride(G(R(-34, -7, 68, 14, '#c98a52', INK, 3.2, r=7)), 290, .25) + ''.join(M('s', [.3, 1.2, .3], E(x, y, 22, 8, '#ffffff', o=.8), piv=(x, y), cyc=2, ph=p) for x, y, p in ((90, 300, 0), (520, 320, .3), (120, 500, .6), (490, 500, .8))) + veil(o=.28)


@scene(1)
def whirring():
	blade = lambda: M('s', [(1, 1), (.1, 1), (1, 1)], E(0, 0, 84, 9, '#e8f4ff', INK, 3, .85), cyc=8) + E(0, 0, 84, 13, '#ffffff', None, 0, .4)
	body = L('M-60 -10 L-170 -44 M60 -10 L170 -44', INK, 21) + L('M-60 -10 L-170 -44 M60 -10 L170 -44', '#8f9be8', 13) + ''.join(R(x - 16, -66, 32, 30, '#5a5fa8', INK, 3.6, r=6) + G(blade(), x, -76) for x in (-170, 170)) + P('M-90 0 C-96 -70 96 -70 90 0 C86 60 -86 60 -90 0 Z', lin('#ffffff', '#c9d6ff', '#8f9be8'), INK, 3.8) + P('M-62 -4 C-62 -44 62 -44 62 -4 C62 34 -62 34 -62 -4 Z', '#1f2450', INK, 3.6) + show(R(-36, -22, 20, 28, '#8ff0ff', r=8) + R(16, -22, 20, 28, '#8ff0ff', r=8), (0, .8), (.88, 1)) + show(L('M-38 -8 h24 M14 -8 h24', '#8ff0ff', 6), (.8, .88)) + L('M-9 14 q9 8 18 0', '#8ff0ff', 4.4) + L('M-50 44 L-66 84 M50 44 L66 84 M-84 86 H-46 M46 86 H84', INK, 10)
	parcel = L('M0 40 V74', INK, 5) + R(-44, 74, 88, 70, lin('#f0c08a', '#c98a52'), INK, 3.8, r=5) + R(-9, 74, 18, 70, '#ff8fb0', INK, 2.6) + P('M0 74 C-34 40 -44 74 0 74 C34 40 44 74 0 74 Z', '#ff8fb0', INK, 3)
	roofs = ''.join(P(f'M{x - 70} 610 V{y} L{x} {y - 56} L{x + 70} {y} V610 Z', c, INK, 3.4) + P(f'M{x - 86} {y + 6} L{x} {y - 66} L{x + 86} {y + 6} Z', r_, INK, 3.4) + R(x - 16, y + 24, 32, 34, '#ffe9a8', INK, 3) for x, y, c, r_ in ((70, 530, '#fff1dc', '#e0605a'), (240, 556, '#ffe0c4', '#5b8fe0'), (400, 540, '#fff1dc', '#58b58c'), (550, 524, '#ffe0c4', '#e0705a')))
	hum = flip(*[L(f'M{70 - k} 150 q-16 24 0 48 M{530 + k} 150 q16 24 0 48 M{44 - k} 140 q-22 34 0 68 M{556 + k} 140 q22 34 0 68', '#ffffff', 7, .9) for k in (0, 9)], cyc=6)
	return sky('day', (100, 80, 30), [(160, 330, .8), (470, 380, .9), (420, 90, .6)]) + speed('#ffffff', .4, 8, 1, 60, 480) + roofs + hum + G(M('t', [(0, 0), (7, -12), (0, 0)], M('r', [-3, 3, -3], G(parcel, 0, 0) + body)), 300, 250, 1.12) + veil(o=.14)


@scene(1)
def whisking():
	whisk = L('M0 20 V-60', INK, 15) + L('M0 20 V-60', '#c98a52', 8) + G(E(0, 34, 25, 40, None, INK, 8) + E(0, 34, 12, 40, None, INK, 8) + E(0, 34, 25, 40, None, '#d9dcf0', 3.6) + E(0, 34, 12, 40, None, '#d9dcf0', 3.6), 0, 14)
	path = [(20 * math.cos(2 * math.pi * k / 8) + 40, 150 + 9 * math.sin(2 * math.pi * k / 8)) for k in range(9)]
	who, arms = chara(300, 190, 1.14, hair='blond', bangs='swept', back='twin', eye='pink', face='tight', mou='cat', top='apron', c='#8fd0ff', c2='#ffffff', split=True, nod=4, bobs=4, bob=5, right=A(path, cyc=4, ease=False, hold=G(whisk, -8, 26, 1, 12)), left=A((-90, 178)))
	foam = lambda k: P(f'M174 452 C190 {430 - k} 230 {440 + k} 250 {428 - k} C290 {440 + k} 330 {420 - k} 356 {432 + k} C390 {424 - k} 420 {440 + k} 428 452 C420 474 180 474 174 452 Z', '#fff9e0', INK, 3.2)
	swirl = flip(*[L(d, '#ffe9a8', 6) for d in ('M230 452 q40 14 90 2', 'M260 456 q50 6 100 -6', 'M240 446 q60 -8 120 4', 'M220 450 q30 -10 90 -4')], cyc=4)
	splat = ''.join(fly(C(0, 0, r, '#fff9e0', INK, 2.6), (300 + d * .3, 440), (300 + d, y), p, 2) for r, d, y, p in ((8, -170, 330, 0), (6, 180, 300, .3), (9, 130, 250, .55), (6, -110, 270, .75)))
	return kitchen('#ffe3ea', window=(400, 50, 150, 150)) + who + table(520, '#e0a878') + bowl(300, 560, 1.55, '#ff9dbd', '#fff6d6') + flip(foam(0), foam(8), foam(0), foam(-8), cyc=3) + swirl + arms + splat + flip(L('M140 430 q-20 -20 0 -46 M460 430 q20 -20 0 -46', '#ffffff', 7), L('M124 440 q-26 -30 0 -66 M476 440 q26 -30 0 -66', '#ffffff', 7), cyc=4) + E(80, 560, 32, 40, '#fff1dc', INK, 3.6) + E(530, 556, 32, 40, '#fff1dc', INK, 3.6) + heart(110, 200, 1.1) + veil(o=.18)


@scene(1)
def wibbling():
	jelly = P('M-130 0 C-120 -60 -112 -130 -96 -160 C-80 -186 80 -186 96 -160 C112 -130 120 -60 130 0 C120 24 -120 24 -130 0 Z', lin('#ff9db0', '#e0405f'), INK, 3.8) + P('M-96 -160 C-80 -186 80 -186 96 -160 C100 -140 60 -130 40 -136 C30 -110 6 -112 0 -134 C-20 -120 -40 -126 -46 -138 C-66 -128 -98 -140 -96 -160 Z', '#fff6e0', INK, 3.4) + E(-66, -100, 13, 34, '#ffffff', o=.7) + C(0, -190, 22, '#e0303f', INK, 3.6) + L('M0 -210 q6 -22 24 -26', INK, 5) + E(-7, -197, 6, 4, '#ffffff', o=.9) + mug(0, -64, 2.3, 'happy', 22, 'open')
	lean = lambda b: M('r', [-9, 9, -9], M('s', [(1.06, .93), (.95, 1.07), (1.06, .93)], b, cyc=4), cyc=2)
	mini = lambda x, y, c, ph: G(M('r', [-13, 13, -13], M('s', [(1.08, .9), (.92, 1.1), (1.08, .9)], P('M-38 0 C-36 -30 -30 -54 -24 -60 C-10 -68 10 -68 24 -60 C30 -54 36 -30 38 0 C30 8 -30 8 -38 0 Z', lin(lt(c, .4), c), INK, 3.6) + mug(0, -24, .85, 'dot', 14, 'smile'), cyc=4), cyc=2, ph=ph), x, y)
	marks = flip(L('M110 220 q-22 40 0 80 M490 220 q22 40 0 80', '#ffffff', 9), L('M80 210 q-30 50 0 100 M520 210 q30 50 0 100', '#ffffff', 9), cyc=4)
	return pastel('#ffe9a8', '#ffc9d9', 'dots', c='#ffffff', o=.55) + marks + table(470, '#c9e0f5') + plate(300, 500, 210) + G(lean(jelly), 300, 490, 1.25) + plate(90, 560, 70) + mini(90, 556, '#8ee07a', .2) + plate(510, 560, 70) + mini(510, 556, '#7fb8ff', .6) + sparkles((160, 130, 1.4), (450, 120, 1.5), (520, 380, 1), (80, 400, 1), cyc=1) + veil(o=.1)


@scene(2)
def working():
	keys = [(-58, 148), (-48, 156), (-66, 150), (-58, 148)]
	who, arms = chara(300, 250, 1.2, hair='navy', bangs='boy', back='bob', eye='blue', face='fierce', mou='teeth', brow='angry', top='shirt', c='#ffffff', c2='#ffffff', sleeve='#ffffff', extra=headband('#ffd34f') + sweat(-94, -20, 1, 4), split=True, nod=3, bobs=4, bob=5, left=A(keys, grip='flat', cyc=6), right=A([(-x, y) for x, y in keys], grip='flat', cyc=6, ph=.05))
	stack = lambda x, k, s: ''.join(G(R(-52, -12, 104, 13, '#ffffff', INK, 3) + L('M-40 -5 H20', '#b9bfd6', 3), x + (i * 13 + s) % 15 - 7, 500 - i * 13, 1, (i * 7 + s) % 7 - 3) for i in range(k))
	paper = lambda x0, y0, x1, y1, p, k: fly(spin(R(-26, -34, 52, 68, '#ffffff', INK, 3) + L('M-14 -16 H14 M-14 -2 H14 M-14 12 H4', '#b9bfd6', 4), 0, 0, k), (x0, y0), (x1, y1), p, 2)
	clock = C(0, 0, 46, '#fffaf0', INK, 3.8) + spin(L('M0 0 V-34', INK, 5), 0, 0, 4) + spin(L('M0 0 V-22', '#e0484f', 6), 0, 0, 1) + C(0, 0, 5, INK)
	return R(0, 0, 600, 600, lin('#ffb07a', '#ff8f8f')) + focus('#ffffff', 300, 260, 230, o=.7) + G(clock, 90, 100) + paper(300, 420, -40, 80, 0, -1) + paper(300, 420, 640, 60, .35, 1) + paper(300, 420, 560, -50, .7, -1) + who + table(500, '#c98455') + stack(80, 13, 2) + stack(510, 17, 5) + laptop(300, 540, 1.1, '#d9dcec') + arms + ''.join(show(L(f'M{x} 452 l{d} -22', '#ffffff', 7), (p, p + .12), (p + .5, p + .62)) for x, d, p in ((210, -14, 0), (390, 14, .2), (230, -6, .3))) + cup(430, 580, .8, '#e0484f') + steam(430, 520, .6) + veil(o=.18)


@scene(2)
def wrangling():
	loop = lambda rx: E(0, 0, rx, 26, None, INK, 13) + E(0, 0, rx, 26, None, '#e8c48a', 6)
	lasso = G(M('t', [(-6, 0), (6, -4), (-6, 0)], flip(loop(96), loop(88), loop(96), loop(104), cyc=3) + flip(*[C(96 * math.cos(a), 26 * math.sin(a), 9, '#c98a52', INK, 3) for a in (0, 1.05, 2.1, 3.14, 4.2, 5.25)], cyc=4), cyc=2), 330, 70)
	hat = P('M-58 -66 C-66 -130 -30 -140 0 -122 C30 -140 66 -130 58 -66 Z', lin('#fff1dc', '#e0c09a'), INK, 3.8) + P('M-134 -76 C-110 -46 110 -46 134 -76 C110 -96 90 -70 58 -72 H-58 C-90 -70 -110 -96 -134 -76 Z', '#f0d9b8', INK, 3.8) + L('M-58 -78 Q0 -62 58 -78', '#e0484f', 8)
	who = chara(230, 230, .9, hair='red', bangs='swept', back='twin', eye='green', face='fierce', mou='grin', brow='firm', top='shirt', c='#5b8fe0', c2='#e0484f', extra=hat, look=.7, legs=leg(-1, (-50, 410), '#8a6a94', '#8a5540', toe=-1) + leg(1, (60, 410), '#8a6a94', '#8a5540', toe=1), right=A([(104, 14), (112, 0), (104, 14)], cyc=4), left=A((-62, 200)), bobs=2)
	rope = flip(L('M330 236 C360 190 300 130 330 96', INK, 9) + L('M330 236 C360 190 300 130 330 96', '#e8c48a', 4), L('M330 236 C310 190 370 130 326 96', INK, 9) + L('M330 236 C310 190 370 130 326 96', '#e8c48a', 4), cyc=4)
	c = '#c9825a'
	bull = G(M('t', [0, -26, 0], M('r', [-6, 6, -6], L('M-50 20 L-66 60 M-26 26 L-18 62 M30 26 L18 62 M54 20 L70 58', INK, 21) + L('M-50 20 L-66 60 M-26 26 L-18 62 M30 26 L18 62 M54 20 L70 58', c, 13) + L('M76 -10 C110 -30 100 -60 120 -66', INK, 10) + P('M-70 10 C-84 -40 -40 -50 0 -46 C50 -54 90 -40 80 14 C70 44 -60 44 -70 10 Z', lin(lt(c, .2), c), INK, 3.8) + P('M10 -46 C0 -20 30 -10 50 -24 C56 -40 40 -50 10 -46 Z', '#fff1dc') + P('M-120 -40 C-150 -46 -150 -76 -136 -84 C-134 -66 -116 -60 -106 -58 Z M-50 -44 C-24 -54 -26 -82 -40 -88 C-42 -70 -56 -64 -66 -60 Z', '#fff1dc', INK, 3.4) + P('M-124 -30 C-128 -80 -46 -80 -48 -30 C-46 10 -66 24 -86 24 C-108 24 -126 10 -124 -30 Z', c, INK, 3.8) + P('M-114 4 C-114 -14 -58 -14 -58 4 C-58 26 -114 26 -114 4 Z', '#ffc9b0', INK, 3.2) + C(-96, 4, 4, INK) + C(-76, 4, 4, INK) + L('M-112 -36 l16 8 M-60 -36 l-16 8', INK, 5) + C(-100, -22, 5, INK) + C(-72, -22, 5, INK)), cyc=4), 475, 480, 1.05)
	return sky('sunset', (470, 230, 56), [(110, 150, .8)]) + P('M-10 430 V330 H60 V300 H150 V340 H190 V430 Z M430 430 V350 H480 V330 H560 V370 H610 V430 Z', '#a85f6b') + R(0, 420, 600, 190, lin('#f5b87a', '#c9704f')) + ''.join(R(x, 400, 13, 70, '#8a5540', INK, 3) for x in range(10, 600, 96)) + L('M0 420 H600 M0 446 H600', INK, 13) + L('M0 420 H600 M0 446 H600', '#a8683c', 7) + shade(230, 594, 100) + shade(470, 560, 90) + bull + who + rope + lasso + ''.join(fly(M('s', [.3, 1.4, .2], C(0, 0, 20, '#ffe0b8', None, 0, .8)), (540, 550), (650, 520 - 20 * i), i / 3, 2) for i in range(3)) + veil(o=.26)


@scene(1)
def zesting():
	grater = G(P('M-26 -90 H26 L34 60 H-34 Z', lin('#ffffff', '#b9bfd6', x2=1, y2=0), INK, 3.8) + ''.join(E(-14 + 14 * (i % 3), -66 + 19 * (i // 3), 3.6, 5.4, '#6a6488') for i in range(18)) + R(-15, -130, 30, 42, '#e0484f', INK, 3.6, r=9), 0, 0)
	lemon = P('M-44 0 C-50 -30 -20 -40 0 -36 C20 -40 40 -26 44 -8 L58 -2 L46 10 C38 36 -36 40 -44 0 Z', lin('#fff08a', '#ffc72f'), INK, 3.8) + E(-14, -14, 12, 7, '#ffffff', o=.8) + ''.join(C(x, y, 2.2, '#e0a02f') for x, y in ((6, 6), (22, -10), (-8, 16), (20, 14)))
	who, arms = chara(260, 200, 1.14, hair='green', bangs='side', back='bun', eye='amber', face='tight', mou='grin', top='apron', c='#fff1dc', c2='#ffd34f', look=.5, split=True, bobs=4, bob=4, right=A([(86, 104), (94, 150), (86, 104)], cyc=4, hold=G(lemon, 24, 0, .95)), left=A((-60, 196)))
	flakes = ''.join(fly(spin(P('M-9 -3 q9 -8 18 0 q-9 8 -18 0 Z', '#ffe04f', '#c9a01f', 2), 0, 0, 2), (x0, 420), (x1, 540), p, 3) for x0, x1, p in ((390, 360, 0), (400, 420, .2), (396, 390, .4), (404, 450, .6), (388, 340, .8)))
	burst_ = ''.join(fly(G(L('M0 -12 V12 M-12 0 H12', '#ffffff', 5)), (430, 330), (x, y), p, 2) for x, y, p in ((560, 200, 0), (580, 330, .3), (500, 130, .6)))
	tart = P('M300 540 L320 580 H480 L500 540 Z', '#e0a868', INK, 3.6) + E(400, 540, 102, 20, '#f5cf94', INK, 3.6) + E(400, 540, 86, 14, '#ffe98a') + ''.join(C(x, y, 3.4, '#ffc72f') for x, y in ((360, 540), (390, 545), (420, 537), (446, 543)))
	return kitchen('#fff3c4', window=(420, 40, 140, 150)) + who + table(510, '#e0b080') + tart + G(grater, 408, 390, 1.05, 14) + arms + flakes + burst_ + G(E(0, 0, 44, 40, '#ffe04f', INK, 3.8) + E(0, 0, 34, 30, '#fff9d9') + L('M0 -28 V28 M-30 -12 L30 12 M-30 12 L30 -12', '#ffd34f', 6), 90, 560) + sparkles((330, 260, 1), (520, 420, 1.2), (180, 460, .9), c='#fffbe0', cyc=1) + veil(o=.14)


@scene(2)
def zigzagging():
	t = [0, .25, .5, .75, 1]
	ski = L('M-90 0 H80 Q104 -2 110 -18', INK, 17) + L('M-90 0 H80 Q104 -2 110 -18', '#ff5f7a', 9)
	pole = L('M0 -8 L-16 120', INK, 9) + L('M0 -8 L-16 120', '#d9dcf0', 4) + E(-15, 108, 13, 5, None, INK, 4)
	rider = chara(0, -330, .84, hair='orange', bangs='swept', back='twin', face='open', eye='teal', mou='grin', brow='firm', top='jacket', c='#5b8fe0', c2='#ffd34f', nod=3, bob=0, look=.6, extra=G(P('M-80 -44 C-84 -120 84 -120 80 -44 Q0 -66 -80 -44 Z', '#ffd34f', INK, 3.8) + C(0, -112, 15, '#ffffff', INK, 3.4) + P('M-82 -50 Q0 -74 82 -50 L80 -32 Q0 -56 -80 -32 Z', '#ffffff', INK, 3.4)), legs=leg(-1, (-26, 370), '#3f4c86', '#5a4a6a', bend=-1, toe=1) + leg(1, (36, 370), '#3f4c86', '#5a4a6a', bend=-1, toe=1), left=A((-100, 190), hold=pole), right=A((104, 180), hold=pole))
	sway = M('t', [(-130, -10), (130, 10), (-130, -10)], M('r', [13, 13, -13, -13, 13], G(ski, -14, 0, .92) + G(ski, 24, 8, .92) + rider, piv=(0, 0), times=[0, .3, .5, .8, 1]))
	slope = P('M-10 300 L610 250 V610 H-10 Z', lin('#ffffff', '#c9dcf8'))
	gate = lambda x, c, p: fly(G(L('M0 0 V-90', INK, 10) + L('M0 0 V-90', c, 5) + P('M3 -88 L54 -74 L3 -56 Z', c, INK, 3.2)), (x, 700), (x + (300 - x) * .5, 240), p)
	track = fly(L('M-130 0 L130 90 L-130 180 L130 270 L-130 360 L130 450', '#a9c4ee', 12, .8), (300, 470), (300, 110))
	spray = ''.join(M('t', [(-130, -10), (130, 10), (-130, -10)], fly(C(0, 0, r, '#ffffff', '#a9c4ee', 2), (300 + dx, 520), (300 + dx * 3, 460 + dy), p, 5)) for r, dx, dy, p in ((11, -50, 0, 0), (8, 60, -20, .3), (13, -30, 30, .5), (9, 70, 30, .7)))
	return sky('day', (90, 80, 32), [(470, 90, .8)]) + P('M-10 320 L90 180 L160 250 L270 120 L390 270 L470 190 L610 300 V340 H-10 Z', lin('#ffffff', '#9fb8e8'), '#7f9fdc', 3.4) + slope + ''.join(fly(G(P('M0 -110 L26 -64 H14 L38 -28 H20 L48 0 H-48 L-20 -28 H-38 L-14 -64 H-26 Z', '#4f9a7a', INK, 3.4) + P('M0 -110 L26 -64 L0 -74 L-26 -64 Z', '#ffffff', INK, 3)), (x, 760), (x + (300 - x) * .45, 260), p) for x, p in ((-10, 0), (620, .35), (30, .55), (590, .8))) + clip(track, 'M0 280 H600 V600 H0 Z') + gate(110, '#ff5f7a', .15) + gate(490, '#5b8fe0', .6) + G(sway, 300, 540, .98) + spray + speed('#ffffff', .5, 8, 2, 0, 260) + fall(C(0, 0, 5, '#ffffff'), 10, 1, False, -100) + veil(o=.12)

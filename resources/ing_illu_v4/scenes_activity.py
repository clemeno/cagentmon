"""The scenes of what a session is at (reading, editing, running a command, idle…), whatever its spinner's verb:
one operator plays them all, so that they read as a set apart from the verbs'."""
from kit import *
from scenes_states import _wrench


def _op(x, y, s=1.15, **kw):
	look = {'hair': 'orange', 'bangs': 'swept', 'back': 'bob', 'eye': 'teal', 'top': 'hoodie', 'c': '#3f4c86', 'c2': '#ffb03f', 'extra': headphones('#43b3bd')}
	return chara(x, y, s, **{**look, **kw})


def _win(x, y, w, h, inner='', c='#22264a', bar='#8a86c8'):
	"""An app window, its top left corner at x, y, where `inner` is drawn from."""
	lights = ''.join(C(20 + i * 20, 17, 6, k) for i, k in enumerate(('#ff6f6f', '#ffd34f', '#6fdc8f')))
	return G(R(0, 0, w, h, c, INK, 3.8, r=12) + P(f'M0 34 V12 Q0 0 12 0 H{w - 12} Q{w} 0 {w} 12 V34 Z', bar, INK, 3.4) + lights + inner, x, y)


def _code(rows, x, y, gap=34):
	"""Lines of code, each an indent then its words (length, color)."""
	out = ''
	for i, (indent, *words) in enumerate(rows):
		at = x + indent
		for length, c in words:
			out += L(f'M{at} {y + i * gap} h{length}', c, 12)
			at += length + 22
	return out


BLUE, PINK, GOLD, MINT, GRAY = '#7fd0ff', '#ff8fc4', '#ffd34f', '#8ee07a', '#8a86c8'
ROWS = [(0, (50, PINK), (110, BLUE)), (26, (80, GRAY), (70, GOLD)), (26, (120, BLUE)), (52, (40, PINK), (90, MINT)), (26, (60, GOLD), (60, GRAY)), (0, (30, PINK))]


@scene(2)
def activity_reading():
	# the page scrolls line by line under a band that stays at the finger's height
	steps = [(0, -34 * ((i + 1) // 2)) for i in range(13)]
	page = M('t', steps, _code(ROWS * 3, 34, 64))
	inner = R(12, 216, 306, 36, '#ffd34f', o=.32, r=8) + clip(page, 'M4 38 H326 V436 H4 Z')
	who = _op(150, 200, 1.2, look=.9, tilt=3, nod=1, extra=headphones('#43b3bd') + glasses('#5a4a6a', .9), left=A((-40, 200)), right=A([(164, 82), (170, 82), (164, 82)], grip='point', cyc=2))
	return R(0, 0, 600, 600, lin('#3f7fd8', '#9fd8ff')) + dots(o=.14) + glow(420, 280, 300, '#ffffff', .5) + _win(250, 50, 330, 440, inner) + who + sparkles((560, 530, 1), (300, 540, .8), cyc=2) + veil(o=.2)


@scene(3)
def activity_searching():
	card = lambda c: P('M-44 -30 H-12 L-2 -18 H44 V34 H-44 Z', c, INK, 3.4) + R(-34, -6, 68, 30, lt(c, .6), r=4) + L('M-26 4 H16 M-26 15 H4', dk(c, .2), 4)
	files = ''.join(G(card(('#5f6fc0', '#7a5fb8', '#4f8fb8')[(i + j) % 3]), 60 + i * 120, 70 + j * 104) for j in range(5) for i in range(5))
	found = G(pop(card('#ffd34f'), 0, 0, 3, lo=.95), 540, 70) + sparkles((500, 40, 1), (578, 112, 1), (590, 30, .8), c='#fff6c9', cyc=2)
	face = {'hair': 'orange', 'eye': 'teal', 'nod': 0, 'mou': 'none', 'blush': False}
	lens = C(0, 0, 70, '#dff3ff') + clip(G(head(**face), -67, -31, 1.9), 'M-68 0 A68 68 0 1 0 68 0 A68 68 0 1 0 -68 0 Z') + C(0, 0, 70, None, INK, 20) + C(0, 0, 70, None, '#ffb03f', 12) + L('M-44 -30 Q-32 -48 -14 -52', '#ffffff', 7, .85)
	glass = L('M44 62 L74 104', INK, 26) + L('M44 62 L74 104', '#a8643f', 17) + lens
	who = _op(290, 300, 1.35, mou='o', brow='up', tilt=0, nod=0, blink=False, over=G(glass, 35, 16) + G(hand('fist'), 108, 116, 1.25, 150), left=A((-66, 196)), right=A((112, 128), grip='none'))
	return R(0, 0, 600, 600, lin('#1f2560', '#3f3a8a')) + files + R(0, 0, 600, 600, '#1b1a50', o=.35) + found + M('t', [(-52, 0), (-52, 0), (46, 0), (46, 0), (-52, 0)], who, times=[0, .2, .45, .75, 1]) + veil(o=.35)


@scene(3)
def activity_editing():
	pencil = G(R(-9, -120, 18, 122, '#ffd34f', INK, 3.6) + R(-3, -118, 6, 118, '#ffb03f') + P('M-9 -120 L0 -146 L9 -120 Z', '#ffe0b8', INK, 3.4) + P('M-3.5 -136 L0 -146 L3.5 -136 Z', INK) + R(-10, 0, 20, 16, '#ff8fb0', INK, 3.4, r=4), 0, 0, .75, 68)
	drawn = [0, .3, .72, .86, 1]
	old = R(14, 172, 292, 40, '#ff6f6f', o=.3, r=6) + L('M26 192 h16', '#ff8f8f', 7) + _code([(0, (70, '#ffb0b0'), (110, '#ffb0b0'))], 62, 192)
	strike = M('s', [(0, 1), (0, 1), (1, 1), (1, 1)], L('M58 192 H276', '#ff4f5e', 6), piv=(58, 192), times=[0, .08, .26, 1])
	new = R(14, 222, 292, 40, '#6fdc8f', o=.3, r=6) + L('M26 242 h16 M34 234 v16', '#8ee07a', 7)
	line = M('s', [(0, 1), (0, 1), (1, 1), (1, 1), (0, 1)], L('M92 242 H222', '#b8f5a8', 12), piv=(86, 242), times=[0, .3, .72, .97, 1])
	inner = _code(ROWS[:3], 34, 72) + old + strike + new + line + _code(ROWS[3:], 34, 296)
	hand_ = [(62, 130), (62, 130), (170, 130), (62, 130), (62, 130)]
	who = _op(150, 200, 1.2, look=.7, face='fierce', mou='grin', brow='firm', nod=1.5, bob=0, left=A((-46, 200)), right=A(hand_, hold=pencil, times=drawn))
	return R(0, 0, 600, 600, lin('#ff9d7a', '#ffd98a')) + dots(o=.16) + _win(250, 50, 330, 440, inner) + who + show(sparkles((520, 290, 1.4), (470, 250, .9), (560, 330, 1), cyc=3), (.7, .97)) + veil(o=.2)


@scene(2)
def activity_running():
	prompt = L('M28 66 l18 16 l-18 16', '#8ee07a', 10)
	typed = L('M70 82 h120', '#ffffff', 11) + flip(R(206, 68, 14, 28, '#8ee07a'), '', cyc=4)
	rows = ''.join(show(L(f'M30 {126 + i * 30} h{w}', c, 10), (.34 + i * .1, .97)) for i, (w, c) in enumerate(((190, GRAY), (250, BLUE), (150, GRAY), (220, GOLD), (120, MINT))))
	press = [(134, 30), (134, 18), (146, 132), (146, 132), (134, 30)]
	who, arms = _op(170, 300, 1.15, look=.6, face='fierce', mou='shout', brow='angry', nod=3, bobs=2, split=True, left=A((-52, 196)), right=A(press, grip='flat', bend=-1, times=[0, .18, .27, .5, 1]))
	key = M('t', [(0, 0), (0, 0), (0, 16), (0, 16), (0, 0), (0, 0)], P('M-62 0 V-30 Q-62 -46 -46 -46 H46 Q62 -46 62 -30 V0 Z', lin('#8ee07a', '#3fae5a'), INK, 3.8) + P('M-14 -38 L18 -24 L-14 -10 Z', '#ffffff', INK, 3), times=[0, .24, .28, .5, .58, 1])
	button = G(key + R(-82, -4, 164, 30, '#d9dcec', INK, 3.8, r=8), 346, 512)
	back = R(0, 0, 600, 600, lin('#161438', '#3a2a6a')) + speed('#8ff0ff', .35, 14, 2)
	return back + _win(250, 44, 330, 290, prompt + typed + rows, '#10122c') + who + table(520, '#4a4584') + show(burst(346, 480, 110, '#eaffd8', '#8ee07a', cyc=4), (.26, .42)) + button + arms + show(focus('#ffffff', 346, 470, 200, o=.6), (.26, .42)) + veil(o=.3)


@scene(3)
def activity_browsing():
	land = 'M-90 -70 C-60 -110 -10 -96 0 -60 C10 -30 -30 -20 -40 10 C-60 30 -100 -20 -90 -70 Z M40 20 C70 0 110 20 100 60 C90 100 50 110 40 70 Z M80 -110 C110 -120 140 -90 120 -70 C100 -60 70 -80 80 -110 Z'
	turn = M('t', [(0, 0), (-320, 0)], ''.join(G(P(land, '#6cc98a', dk('#6cc98a', .4), 3), x) for x in (0, 320, 640)), ease=False)
	frames = 6

	def meridians(k):
		out = ''
		for i in range(6):
			q = math.pi * (i + k / frames) / 6
			rx, right = 150 * math.cos(q), q < math.pi / 2
			out += f'M0 -150 A{n(abs(rx))} 150 0 0 {int(right)} 0 150 '
		return L(out, '#ffffff', 3, .55)
	# the meridians go left as the land does: the later ones first
	ball = C(0, 0, 150, rad('#8fd8ff', '#3f8fe8', cx=.35, cy=.3, r=.8)) + clip(turn, 'M-150 0 A150 150 0 1 0 150 0 A150 150 0 1 0 -150 0 Z') + flip(*[meridians(k) for k in range(frames)], cyc=3) + L('M-150 0 H150 M-130 -75 H130 M-130 75 H130', '#ffffff', 3, .55) + C(0, 0, 150, None, INK, 4.4) + L('M-110 -66 Q-84 -108 -40 -124', '#ffffff', 9, .7)
	pointer = P('M0 0 L0 74 L18 58 L30 86 L46 79 L34 52 L58 50 Z', '#ffffff', INK, 4.4)
	tab = lambda c: _win(-50, -36, 100, 76, L('M14 48 H70 M14 62 H48', c, 5), '#ffffff', c)
	tabs = ''.join(fly(G(tab(c), 0, y, s), (680, 0), (-80, 0), p) for c, y, s, p in ((PINK, 70, .95, 0), (GOLD, 540, 1.05, .35), (MINT, 480, .7, .7)))
	who = _op(130, 280, 1.15, look=.9, face='star', mou='open', left=A((-52, 196)), right=A([(116, 30), (124, 14), (116, 30)], grip='open', cyc=2))
	return R(0, 0, 600, 600, lin('#231b57', '#4f5ad0')) + sparkles((60, 80, 1), (240, 60, .8), (560, 420, 1.1), (300, 500, .7)) + glow(400, 270, 270, '#8fd8ff', .6) + G(ball, 400, 270) + tabs + who + M('t', [(0, 0), (70, -60), (70, -60), (-30, 40), (0, 0)], G(pop(pointer, 0, 0, 3, lo=.94), 410, 260), times=[0, .3, .5, .8, 1]) + veil(o=.3)


@scene(2)
def activity_delegating():
	task = R(-30, -44, 60, 46, '#ffffff', INK, 3.4, r=5) + L('M-18 -30 h8 M0 -30 H18 M-18 -14 h8 M0 -14 H14', '#8f6bd1', 5)
	helper = lambda sx: chick(0, 0, 1.25, '#c9a8f5', sx, 'happy', 16, 4) + G(M('t', [0, -16, 0], task, cyc=4), 0, -88)
	runs = ''.join(fly(helper(1 if x > 300 else -1), (300, y), (x, y + 24), p) for x, y, p in ((720, 500, .05), (-120, 500, .3), (720, 540, .55), (-120, 540, .8)))
	who = _op(300, 190, 1.05, face='fierce', mou='open', brow='firm', bobs=2, legs=stand('#3a3468', w=30), left=A([(-100, 40), (-124, 100), (-100, 40)], grip='point', cyc=2), right=A([(124, 100), (100, 40), (124, 100)], grip='point', cyc=2))
	return rays('#aa78e6', '#9a66da', 300, 260) + R(0, 480, 600, 120, lin('#7a4fc0', '#4f2f8a')) + shade(300, 596, 120) + who + runs + veil(o=.28)


@scene(2)
def activity_using():
	x, y, k = 420, 230, 16
	turn = [22 * math.cos(2 * math.pi * i / k) for i in range(k + 1)]
	# the hand holds the wrench where its handle ends, 170 from the nut, down and to the left
	grips = [(x + 170 * math.cos(math.radians(128 + a)), y + 170 * math.sin(math.radians(128 + a))) for a in turn]
	wrench = M('r', turn, G(G(_wrench(), 0, 42), x, y, 1.9, 38), piv=(x, y), ease=False)
	nut = P(poly([(x + 23 * math.cos(math.pi * i / 3), y + 23 * math.sin(math.pi * i / 3)) for i in range(6)]), '#ffb03f', INK, 4.4) + C(x, y, 8, INK)
	who, arms = _op(170, 280, 1.15, look=.8, face='fierce', mou='teeth', brow='firm', bob=0, split=True, left=A((-52, 196)), right=A([((a - 170) / 1.15, (b - 280) / 1.15) for a, b in grips], ease=False), over=sweat(-92, -20, 1, 2))
	tools = ''.join(R(30 + i * 62, 70 - h / 2, 18, h, c, INK, 3.2, r=6) + R(24 + i * 62, 60 + h / 2, 30, 44, c2, INK, 3.2, r=7) for i, (h, c, c2) in enumerate(((60, '#d9dcec', '#e0484f'), (80, '#d9dcec', '#5b8fe0'), (50, '#d9dcec', '#58b58c'))))
	return room('#ffd9a8', '#a8643f', 500) + tools + gear(420, 230, 128, '#7fb3f0', 1, 9) + gear(560, 420, 86, '#ff8f8f', -1, 9) + gear(300, 60, 56, '#8fd6b0', -1, 9) + who + nut + wrench + arms + sparkles((500, 130, 1.2), (350, 130, 1), c='#fff6c9', cyc=2) + veil(o=.22)


@scene(3)
def activity_receiving():
	tick = 'M-30 2 L-10 22 L32 -22'
	box = P('M-80 -60 H80 V60 H-80 Z', lin('#f0b878', '#c98455'), INK, 3.8) + R(-16, -60, 32, 120, '#ffe0b0') + L('M-80 -30 H80', dk('#c98455', .3), 3, .6) + R(-80, -60, 160, 120, None, INK, 3.8)
	fallen = M('t', [(0, -520), (0, 0), (0, -14), (0, 0), (0, 0), (0, 0)], M('s', [(1, 1), (1, 1), (1.12, .84), (1, 1), (1, 1), (0, 0)], box, piv=(0, 60), times=[0, .2, .24, .32, .93, 1]), times=[0, .2, .27, .33, .93, 1])
	seal = C(0, 0, 64, '#4fb87a', INK, 5) + C(0, 0, 53, None, '#a8e8c0', 4) + L(tick, INK, 27) + L(tick, '#ffffff', 16)
	badge = G(M('s', [0, 0, 1.2, 1, 1, 0], seal, times=[0, .36, .46, .54, .93, 1]), 470, 130)
	who = _op(300, 215, 1.25, face='star', mou='open', brow='up', bobs=2, left=A((-68, 206), grip='open'), right=A((68, 206), grip='open'), over=G(fallen, 0, 212, .85))
	streaks = ''.join(fly(L('M0 0 V70', '#ffffff', 7, .5), (x, -90), (x, 640), p, 2) for x, p in ((60, 0), (140, .5), (220, .25), (390, .7), (460, .1), (545, .45)))
	return R(0, 0, 600, 600, lin('#3fb8a0', '#c8f5d8')) + streaks + glow(300, 440, 240, '#fff6c9', .7) + who + badge + show(sparkles((110, 300, 1.3), (500, 330, 1.4), (150, 440, 1), (460, 470, 1), cyc=3), (.3, .93)) + veil(o=.18)


@scene(2)
def activity_asking():
	ask = M('r', [-10, 10, -10], glyph('?', 0, 0, 1.45, '#ff8f3f'), piv=(0, 30))
	who = _op(230, 330, 1.5, face='open', mou='o', brow='up', tilt=-6, nod=2, left=A((-54, 210)), right=A([(116, 20), (92, 6), (116, 20)], grip='open', cyc=2))
	return rays('#ffd76e', '#ffc648', 300, 320, 14) + who + G(bubble(0, 0, 1.75, '', tail=-1), 440, 130) + G(ask, 440, 127) + sparkles((70, 90, 1.2), (560, 330, 1.2), (60, 420, .9), cyc=2) + veil(o=.16)


@scene(4)
def activity_waiting():
	dots = ''.join(show(C(76 + i * 24, 82, 7, '#ffffff'), (.15 + i * .2, .97)) for i in range(3))
	inner = L('M28 66 l18 16 l-18 16', '#8ee07a', 10) + dots + hourglass(215, 172, 1.7)
	# its chin on a hand, the fingers of the other tapping the table
	taps = [(80, 184), (80, 172), (80, 184), (80, 172), (80, 184), (80, 184)]
	who, arms = _op(170, 300, 1.2, look=.9, face='calm', mou='flat', tilt=-6, nod=1, bob=2, split=True, left=A((-20, 100), grip='flat', bend=1), right=A(taps, grip='flat', cyc=2, times=[0, .1, .2, .3, .4, 1]))
	return room('#a9dfe0', '#5a93a5', 440) + _win(250, 44, 330, 290, inner, '#10122c') + who + table(500, '#c98455') + arms + cup(440, 575, 1.1, '#ff8f6b') + steam(440, 490, .6) + veil(o=.25)


@scene(4)
def activity_idle():
	who, arms = _op(290, 300, 1.25, face='closed', mou='smile', brow='soft', tilt=11, nod=1.5, bob=5, split=True, left=A((34, 176), grip='flat'), right=A((-30, 182), grip='flat'))
	screen = _win(-86, -120, 172, 116, flip(R(20, 62, 12, 24, '#8ee07a'), '', cyc=3), '#161a3c', '#4f4a84') + P('M-20 -4 H20 L26 14 H-26 Z', '#6a669a', INK, 3.4) + R(-46, 12, 92, 10, '#6a669a', INK, 3.4, r=5)
	zs = rise(glyph('z', 0, 0, .95, '#cfd8ff'), 420, 200, -140, 3, 60)
	back = room('#4a4f8f', '#3a3468', 440, (40, 60, 170, 170), light='#cfd8ff', out='night')
	return back + R(0, 0, 600, 600, '#1b1a50', o=.25) + who + table(500, '#8a5a6a') + G(screen, 480, 506, .95) + arms + cup(100, 560, 1.05, '#ff8f6b') + steam(100, 480, .6) + G(cat(0, 0, .8, '#7a6fa8', kind='closed'), 520, 590) + zs + veil('#10123a', .42)

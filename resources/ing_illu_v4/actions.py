"""What the character of any verb's scene can do there instead of its own gesture: the scenes_activity.py activities, in
its hands. Each function returns (its hand on side `d`, its other hand, what is drawn over them), None for an arm that
hangs. 0,0 is the middle of its face; `d`: the side with the most room, 1 or -1; `h`: the height of its chest, higher
when the canvas ends below; `top`: the room above its face; `m`: -1 for a mirrored character, whose signs it turns back."""
from kit import *
from scenes_states import _wrench

GRAY, RED, GREEN, BLUE = '#8a86c8', '#ff4f5e', '#3fc47c', '#7fd0ff'
TERM = R(-68, -56, 136, 108, '#161a3c', INK, 3.8, r=9) + P('M-68 -36 V-47 Q-68 -56 -59 -56 H59 Q68 -56 68 -47 V-36 Z', GRAY, INK, 3) + ''.join(C(-56 + i * 13, -46, 4, c) for i, c in enumerate(('#ff6f6f', '#ffd34f', '#6fdc8f')))


@act
def reading(d, h, top, m):
	half = lambda k: P(f'M0 -36 L{k * 62} -46 V32 L0 44 Z', '#e0484f' if k < 0 else '#c93a48', INK, 3.8)
	page = P('M0 -40 Q30 -66 56 -56 V-30 L0 -20 Z', '#ffffff', INK, 3)
	turning = M('s', [(1, 1), (0, 1.2), (-1, 1), (-1, 1)], page, times=[0, .3, .6, 1])
	pages = P('M0 -40 Q-30 -60 -58 -50 V-30 H58 V-50 Q30 -60 0 -40 Z', '#fffaf0', INK, 3)
	mark = L('M-38 -14 l-10 10 l10 8 M-22 -12 l10 6 l-10 12', '#ffe0b0', 5)
	return A((d * 56, h + 14)), A((-d * 56, h + 14)), G(pages + turning + half(-1) + half(1) + mark, 0, h)


@act
def searching(d, h, top, m):
	lens = L('M0 6 V-30', INK, 17) + L('M0 6 V-30', '#a8643f', 9) + C(0, -66, 36, '#dff3ff', INK, 4) + E(0, -64, 21, 23, '#ffffff', INK, 3.4) + C(0, -62, 13, '#3f6fd8') + C(0, -62, 7, INK) + C(5, -68, 4.5, '#ffffff')
	lens += C(0, -66, 36, None, INK, 13) + C(0, -66, 36, None, '#ffb03f', 7) + L('M-20 -76 Q-14 -88 -4 -90', '#ffffff', 4, .85)
	return A([(d * 56, 66), (-d * 26, 72), (d * 56, 66)], hold=lens, bend=d), None, ''


@act
def editing(d, h, top, m):
	pencil = G(R(-6, -70, 12, 78, '#ffd34f', INK, 3.4) + P('M-6 8 L0 24 L6 8 Z', '#ffe0b8', INK, 3) + R(-6, -80, 12, 12, '#ff8fb0', INK, 3, r=3), -d * 4, 4, 1, d * 60)
	line = lambda y, w, c, x=-34: L(f'M{x} {y} h{w}', c, 7)
	new = M('s', [(0, 1), (1, 1), (1, 1), (0, 1)], line(0, 66, GREEN, 0), times=[0, .5, .95, 1])
	page = R(-48, -58, 96, 116, '#ffffff', INK, 3.8, r=6) + line(-38, 50, GRAY) + line(-18, 60, '#ffb0b0') + L('M-40 -18 H34', RED, 4) + G(new, -34, 26) + line(4, 40, GRAY)
	# the pencil's tip is 34 below the hand's wrist and 25 to its inside, and the page 22 to that side
	path = [(x + d * 3, h - 8) for x in (-34, 32, 32, -34)]
	# the page goes under the hand that writes
	return A(path, hold=pencil, bend=-d if h > 100 else d, times=[0, .5, .95, 1], under=G(page, -d * 22, h)), A((-d * 72, h + 34)), ''


@act
def running(d, h, top, m):
	rows = ''.join(show(L(f'M-52 {y} h{w}', c, 6), (.36 + i * .14, .97)) for i, (y, w, c) in enumerate(((2, 70, BLUE), (16, 48, '#ffd34f'), (30, 60, GRAY))))
	term = TERM + G(L('M-52 -26 l10 9 l-10 9', '#8ee07a', 6) + L('M-32 -15 h40', '#ffffff', 6) + rows, sx=m)
	key = show(burst(0, 0, 40, '#eaffd8', '#8ee07a', cyc=4), (.24, .4)) + M('s', [1, 1, .7, .7, 1, 1], C(0, 0, 18, GREEN, INK, 3.4) + G(P('M-5 -8 L9 0 L-5 8 Z', '#ffffff'), sx=m), times=[0, .18, .24, .32, .4, 1])
	return A((d * 70, h + 14)), A((-d * 70, h + 14)), G(term, 0, h) + G(key, 38 * m, h + 26)


@act
def browsing(d, h, top, m):
	land = P('M-34 -22 C-20 -38 0 -34 2 -20 C4 -8 -12 -6 -14 4 C-22 12 -40 -8 -34 -22 Z M10 8 C24 0 38 8 34 22 C30 34 14 36 10 24 Z', '#6cc98a')
	turn = M('t', [(0, 0), (-110, 0)], ''.join(G(land, x) for x in (0, 55, 110, 165)), cyc=2, ease=False)
	ball = C(0, 0, 44, rad('#8fd8ff', '#3f8fe8', cx=.35, cy=.3, r=.8)) + clip(turn, 'M-44 0 A44 44 0 1 0 44 0 A44 44 0 1 0 -44 0 Z') + L('M-44 0 H44 M-38 -22 H38 M-38 22 H38', '#ffffff', 2, .6) + E(0, 0, 20, 44, None, '#ffffff', 2, .6) + C(0, 0, 44, None, INK, 4) + L('M-30 -20 Q-22 -34 -8 -37', '#ffffff', 5, .75)
	cursor = M('t', [(6, 6), (0, 0), (6, 6)], G(P('M0 0 V36 L9 28 L15 42 L23 38 L17 25 H28 Z', '#ffffff', INK, 3.6), 16, 14), cyc=2)
	return A((d * 98, 66), grip='point'), None, G(M('t', [0, -6, 0], ball + cursor, cyc=2), d * 106, max(-34, 60 - top))


@act
def delegating(d, h, top, m):
	task = R(-19, -30, 38, 32, '#ffffff', INK, 3, r=4) + L('M-11 -20 h4 M0 -20 H11 M-11 -9 h4 M0 -9 H8', '#8f6bd1', 4)
	helper = chick(0, 0, .85, '#c9a8f5', 1, 'happy', 14, 4) + G(M('t', [0, -11, 0], task, cyc=4), 0, -62)
	return A([(d * 126, 92), (d * 100, 50), (d * 126, 92)], grip='point', cyc=2), A((-d * 58, 206)), fly(M('s', [0, 1, 1, 0], helper, times=[0, .12, .85, 1]), (d * 60, h + 50), (d * 290, h + 60))


@act
def using(d, h, top, m):
	tool = G(_wrench(), 0, -8, 1.15, -d * 14)
	return A([(d * 92, 104), (d * 112, 92), (d * 92, 104)], hold=tool, cyc=2, under=gear(d * 112, 16, 46, '#7fb3f0', d, 9)), A((-d * 58, 206)), sparkles((d * 74, -30, .8), (d * 160, 56, .9), c='#fff6c9', cyc=2)


@act
def receiving(d, h, top, m):
	box = P('M-46 -34 H46 V34 H-46 Z', lin('#f0b878', '#c98455'), INK, 3.8) + R(-9, -34, 18, 68, '#ffe0b0') + R(-46, -34, 92, 68, None, INK, 3.8)
	fallen = M('t', [(0, -640), (0, 0), (0, -10), (0, 0), (0, 0)], box, times=[0, .2, .27, .34, 1])
	tick = 'M-11 1 L-3 9 L12 -8'
	seal = C(0, 0, 25, '#4fb87a', INK, 4) + G(L(tick, INK, 12) + L(tick, '#ffffff', 7), sx=m)
	return A((d * 42, h + 28), grip='open'), A((-d * 42, h + 28), grip='open'), G(fallen, 0, h) + G(M('s', [0, 0, 1.3, 1, 1, 0], seal, times=[0, .32, .42, .5, .95, 1]), d * 52, h - 36)


@act
def asking(d, h, top, m):
	sign = M('r', [-12, 12, -12], G(glyph('?', 0, 0, 1.05, '#ff8f3f'), sx=m), cyc=2)
	return None, A([(-d * 104, 34), (-d * 82, 16), (-d * 104, 34)], grip='open', cyc=2), G(bubble(0, 0, .95, '', tail=-1) if d > 0 else G(bubble(0, 0, .95, '', tail=-1), sx=-1), d * 112, max(-80, 56 - top)) + G(sign, d * 112, max(-84, 52 - top))


@act
def waiting(d, h, top, m):
	dots = ''.join(show(C(-28 + i * 14, -17, 4, '#ffffff'), (.15 + i * .2, .97)) for i in range(3))
	term = TERM + G(L('M-52 -26 l10 9 l-10 9', '#8ee07a', 6) + dots, sx=m)
	return A((d * 70, h + 14)), A((-d * 70, h + 14)), G(term, 0, h) + hourglass(34 * m, h + 8, .75)


@act
def idle(d, h, top, m):
	return None, None, rise(G(glyph('z', 0, 0, 1, '#cfd8ff'), sx=m), d * 88, -30, -min(130, max(60, top - 40)), 3, d * 44)

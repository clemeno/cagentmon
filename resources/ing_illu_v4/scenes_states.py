"""The badges of the spinner's states (thinking, still thinking…), shown over a corner of any verb's scene:
on nothing, and drawn large, as they show at under half the size of a scene."""
from kit import *


def _badge(body):
	return G(body, 310, 260, 2.3)


def _cloud(inside, c='#ffffff', edge=INK, big=1):
	"""A thought cloud around 0,0, its trail going down to the left, toward the character."""
	puffs = [(74 * math.cos(a), 40 * math.sin(a), 30 + i % 3 * 4) for i, a in ((i, i * math.pi / 4.5) for i in range(9))]
	trail = ''.join(M('s', [.85, 1.12, .85], C(x, y, r, c, edge, 5), piv=(x, y), ph=p) for x, y, r, p in ((-74, 84, 13, .15), (-100, 106, 8, 0)))
	cloud_ = ''.join(C(x, y, r + 5, edge) for x, y, r in puffs) + ''.join(C(x, y, r, c) for x, y, r in puffs) + E(0, 0, 80, 44, c)
	return _badge(trail + G(M('s', [1, 1.04, 1], cloud_), 0, 0, big) + inside)


def _wrench(c='#d9dcec'):
	return P('M-9 -8 V50 Q-9 60 0 60 Q9 60 9 50 V-8 C24 -14 30 -32 20 -50 L10 -56 V-34 L0 -27 L-10 -34 V-56 L-20 -50 C-30 -32 -24 -14 -9 -8 Z', lin(lt(c, .4), dk(c, .2), x2=1, y2=0), INK, 5) + C(0, 46, 4, INK)


def _disc(c, inside):
	return _badge(C(0, 0, 92, c, INK, 6) + C(0, 0, 78, None, lt(c, .5), 4) + inside)


@scene(2)
def state_thinking():
	return _cloud(''.join(M('t', [(0, 9), (0, -11), (0, 9)], C(x, 0, 14, c, INK, 5), ph=i * .16) for i, (x, c) in enumerate(((-42, '#7fd0ff'), (0, '#5b8fe0'), (42, '#8f6bd1')))))


@scene(2)
def state_stillthinking():
	marks = ''.join(G(L('M0 -34 V-28', INK, 5), r=i * 90) for i in range(4))
	return _cloud(C(0, 0, 44, '#fffaf0', INK, 6) + marks + spin(L('M0 0 V-27', INK, 7), 0, 0, 2) + L('M0 0 L16 10', '#e0484f', 7) + C(0, 0, 5, INK))


@scene(2)
def state_thinkingmore():
	ask = lambda x, y, s, c, ph: M('r', [-13, 13, -13], glyph('?', x, y, s, c), piv=(x, y + 30 * s), ph=ph)
	return _cloud(ask(-46, 6, 1.05, '#ff8fb0', .2) + ask(46, 6, 1.05, '#7fd0ff', .5) + ask(0, -6, 1.6, '#ffd34f', 0), big=1.06)


@scene(2)
def state_thinkingsomemore():
	puff = ''.join(rise(C(0, 0, 13, '#ffffff', INK, 4), x, -62, -44, 2, dx) for x, dx in ((-54, -22), (46, 22)))
	return _cloud(gear(-28, 8, 40, '#ffb03f', 1, 8) + gear(38, -8, 32, '#7fd0ff', -1, 8), '#ffe9e0', big=1.1) + _badge(puff)


@scene(4)
def state_deepinthought():
	arm_ = lambda q: 'M0 0 L' + ' L'.join(f'{n(1.32 * i * math.cos(i / 6 + q))} {n(.8 * i * math.sin(i / 6 + q))}' for i in range(1, 37))
	frames = 12
	galaxy = flip(*[L(' '.join(arm_(q - 2 * math.pi * k / frames / 2) for q in (0, math.pi)), '#c9b8ff', 9) + L(' '.join(arm_(q - 2 * math.pi * k / frames / 2) for q in (0, math.pi)), '#ffffff', 3) for k in range(frames)], cyc=2)
	return _cloud(G(galaxy, s=1.35) + C(0, 0, 13, '#fff6c9') + sparkles((-72, -22, .8), (66, 28, .9), (58, -34, .6), (-54, 34, .6), c='#ffe98a', cyc=2), '#2f2a6b', '#120f3a', 1.12)


@scene(2)
def state_thoughtfor():
	beams = M('s', [.86, 1.1, .86], ''.join(G(L('M0 -66 V-82', '#ffb03f', 9), r=a) for a in (-100, -62, -28, 28, 62, 100)), cyc=2)
	return _cloud(beams + pop(bulb(0, 22, 1.02), 0, 0, 2, lo=.92), '#fff6c9', big=1.06)


@scene(2)
def state_pickingthethoughtbackup():
	turn = 'M-34 -22 A41 41 0 0 1 38 -14 M34 22 A41 41 0 0 1 -38 14'
	tips = P('M50 -22 L38 4 L20 -18 Z M-50 22 L-38 -4 L-20 18 Z', '#58b58c', INK, 4)
	return _cloud(spin(L(turn, INK, 17) + tips + L(turn, '#58b58c', 9), 0, 0, 1) + pop(bulb(0, 10, .42), 0, 0, 1), '#e8f7ee')


@scene(2)
def state_runningtoolfor():
	nut = P(poly([(24 * math.cos(math.pi * i / 3), 24 * math.sin(math.pi * i / 3)) for i in range(6)]), '#ffb03f', INK, 5) + C(0, 0, 9, INK)
	sparks = ''.join(M('t', [(0, 0), (x, y)], M('s', [0, 1, 0], P(starpath(0, 0, 13), '#ffe98a', INK, 3)), cyc=2, ease=False) for x, y in ((-46, -40), (50, -34), (40, 44)))
	return _disc('#3f8fe8', M('r', [-24, 34, -24], G(_wrench(), 0, 33, .82), cyc=2) + nut + sparks)


@scene(2)
def state_rantoolfor():
	tick = 'M-38 2 L-12 28 L40 -28'
	return _disc('#4fb87a', pop(L(tick, INK, 31) + L(tick, '#ffffff', 18), 0, 0, 1, lo=.88) + sparkles((-58, -44, 1), (60, 40, 1), c='#fff6c9', cyc=2))

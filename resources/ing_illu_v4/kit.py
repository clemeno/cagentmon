"""The drawing kit of ing_illu_v4: motions, colors, anime characters, backgrounds and effects.
Every function returns SVG text; scenes*.py puts them together, one function per spinner verb."""
import math

INK = '#2d1b33'
SKIN, SKIN_SHADE = '#ffe0cc', '#f2a994'
DUR = 3.0  # seconds per cycle of the scene being drawn, set by start()
_defs = {}
SCENES = {}
ACTS = {}  # what the characters can do besides their scene's own gesture (actions.py)
_acting = False


def scene(dur):
	"""Registers the scene of the verb its function is named after, looping every `dur` seconds."""
	def add(f):
		SCENES[f.__name__.replace('_', '-')] = (dur, f)
		return f
	return add


def act(f):
	"""Registers what characters do under the name of its function."""
	ACTS[f.__name__] = f
	return f


def start(dur, acting=False):
	"""Begins a scene that loops every `dur` seconds; `acting`: its characters can do each of `ACTS` too."""
	global DUR, _acting
	DUR, _acting = dur, acting
	_defs.clear()


def alt(usual, **acts):
	"""`usual`, and hidden beside it what the app draws in its place while the character does one of `acts` (src/art.rs `pick`)."""
	if not _acting:
		return usual
	assert '<!--' not in usual + ''.join(acts.values()), 'pick reads no layer inside another'
	return f'<!--not {",".join(acts)}-->{usual}<!--/-->' + ''.join(f'<!--for {k}--><g display="none">{v}</g><!--/-->' for k, v in acts.items())


def finish(body):
	"""The whole SVG of the scene begun last."""
	if _acting:
		if '<!--for reading' not in body:
			# a creature or a thing: two arms come from below the canvas to do it
			body += alt('', **{k: G(back + front, 300, 440, 1.5) for k, (back, front) in _acts(300, 440, 1.5, 1, '#3f4c86').items()})
		# night falls on an idle one
		body += alt('', idle=R(0, 0, 600, 600, '#1b1a50', o=.32))
	defs = ''.join(_defs.values())
	return ('<svg xmlns="http://www.w3.org/2000/svg" width="600" height="600" viewBox="0 0 600 600">\n'
		f'<defs>{defs}</defs>\n{body}\n</svg>\n')


# --- numbers and colors

def n(x):
	return f'{round(x, 2):g}'


def mix(a, b, t):
	"""Color `a` moved toward `b` by `t`, 0 to 1."""
	c = [int(a[i:i + 2], 16) + (int(b[i:i + 2], 16) - int(a[i:i + 2], 16)) * t for i in (1, 3, 5)]
	return '#' + ''.join(f'{round(x):02x}' for x in c)


def dk(c, t=.3):
	"""A shadow of `c`: darker and toward violet, as anime shades."""
	return mix(c, '#2a1247', t)


def lt(c, t=.4):
	return mix(c, '#fffaf0', t)


def lin(*stops, x1=0, y1=0, x2=0, y2=1):
	"""A linear gradient, top to bottom unless said; a stop is a color, (offset, color) or (offset, color, opacity)."""
	return _grad(f'<linearGradient id="@" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">', stops, 'linearGradient')


def rad(*stops, cx=.5, cy=.5, r=.5):
	return _grad(f'<radialGradient id="@" cx="{cx}" cy="{cy}" r="{r}">', stops, 'radialGradient')


def _grad(head, stops, tag):
	out = ''
	for i, s in enumerate(stops):
		if isinstance(s, str):
			s = (i / max(1, len(stops) - 1), s)
		out += f'<stop offset="{n(s[0])}" stop-color="{s[1]}"' + (f' stop-opacity="{n(s[2])}"' if len(s) > 2 else '') + '/>'
	key = head + out
	if key not in _defs:
		_defs[key] = key.replace('@', f'g{len(_defs)}') + f'</{tag}>'
	return 'url(#' + _defs[key].split('id="')[1].split('"')[0] + ')'


def clip(body, d):
	"""`body` inside the path `d` only; slow to draw, so for a scene's one or two uses."""
	i = f'c{len(_defs)}'
	_defs[i] = f'<clipPath id="{i}"><path d="{d}"/></clipPath>'
	return f'<g clip-path="url(#{i})">{body}</g>'


# --- shapes: fill, then stroke (none by default for a fill, `s`) and its width

def _a(f, s, w, o):
	out = f' fill="{f or "none"}"'
	if s:
		out += f' stroke="{s}" stroke-width="{n(w)}" stroke-linecap="round" stroke-linejoin="round"'
	if o < 1:
		out += (f' fill-opacity="{n(o)}"' if f else '') + (f' stroke-opacity="{n(o)}"' if s else '')
	return out


def P(d, f=None, s=None, w=4, o=1):
	return f'<path d="{d}"{_a(f, s, w, o)}/>'


def L(d, s=INK, w=4, o=1):
	return P(d, None, s, w, o)


def C(x, y, r, f=None, s=None, w=4, o=1):
	return f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}"{_a(f, s, w, o)}/>'


def E(x, y, rx, ry, f=None, s=None, w=4, o=1):
	return f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="{n(rx)}" ry="{n(ry)}"{_a(f, s, w, o)}/>'


def R(x, y, w_, h, f=None, s=None, w=4, o=1, r=0):
	return f'<rect x="{n(x)}" y="{n(y)}" width="{n(w_)}" height="{n(h)}"' + (f' rx="{n(r)}"' if r else '') + f'{_a(f, s, w, o)}/>'


def poly(pts):
	return 'M' + ' L'.join(f'{n(x)} {n(y)}' for x, y in pts) + ' Z'


def G(body, x=0, y=0, s=1, r=0, sx=None):
	"""`body` moved to x, y, turned by r degrees and scaled by s (sx: across alone, -1 mirrors)."""
	t = f'translate({n(x)} {n(y)})' if x or y else ''
	t += f' rotate({n(r)})' if r else ''
	if sx is not None:
		t += f' scale({n(sx * s)} {n(s)})'
	elif s != 1:
		t += f' scale({n(s)})'
	return f'<g transform="{t.strip()}">{body}</g>' if t else body


# --- motions, all in the one form cagentmon plays (src/art.rs)

def tag(kind, keys, body):
	vals = ';'.join(' '.join(n(x) for x in v) for _, v in keys)
	times = ';'.join(f'{round(t, 4):g}' for t, _ in keys)
	return (f'<g><animateTransform attributeName="transform" type="{kind}" values="{vals}" keyTimes="{times}" '
		f'dur="{n(DUR)}s" repeatCount="indefinite"/>{body}</g>')


def curve(vals, times=None, ease=True):
	"""The function of 0..1 reaching each of `vals` (numbers or tuples) at `times`, slowing at each when `ease`."""
	vals = [v if isinstance(v, tuple) else (v,) for v in vals]
	times = times or [i / (len(vals) - 1) for i in range(len(vals))]

	def f(u):
		i = max(j for j in range(len(times) - 1) if times[j] <= u) if u < 1 else len(times) - 2
		span = times[i + 1] - times[i]
		k = (u - times[i]) / span if span else 0
		if ease:
			k = (1 - math.cos(math.pi * k)) / 2
		return tuple(a + (b - a) * k for a, b in zip(vals[i], vals[i + 1]))
	return f, times


def M(kind, vals, body, piv=None, cyc=1, ph=0, times=None, ease=True):
	"""`body` moving: kind r(otate), t(ranslate) or s(cale) through `vals`, `cyc` times a loop, `ph` of a loop late."""
	f, ts = curve(vals, times, ease)
	steps = 4 if ease else 1
	marks = {round((c + a + (b - a) * k / steps) / cyc, 5) for c in range(cyc) for a, b in zip(ts, ts[1:]) for k in range(steps)}
	at = lambda t: f(((t - ph) * cyc) % 1)
	marks = sorted({0.0, 1.0} | {round((m + ph) % 1, 5) for m in marks})
	keys = [(t, at(t if t < 1 or ph else 0) if t < 1 or ph else f(1)) for t in marks]
	if kind == 'r':
		px, py = piv or (0, 0)
		return tag('rotate', [(t, (v[0], px, py)) for t, v in keys], body)
	if kind == 's':
		out = tag('scale', [(t, v if len(v) > 1 else v * 2) for t, v in keys], G(body, -piv[0], -piv[1]) if piv else body)
		return G(out, *piv) if piv else out
	return tag('translate', [(t, v if len(v) > 1 else (0, v[0])) for t, v in keys], body)


def spin(body, x, y, turns=1):
	return tag('rotate', [(0, (0, x, y)), (1, (360 * turns, x, y))], body)


def show(body, *spans):
	"""`body` only during `spans`, (from, to) fractions of the loop: elsewhere it is off the canvas."""
	# diagonal, for a mirrored parent hidden too: across alone, the two shifts would cancel out
	keys, away = [], (9000, 9000)
	t = 0
	for a, b in spans:
		if a > t or a > 0:
			keys += [(t, away), (a, away)]
		keys += [(a, (0, 0)), (b, (0, 0))]
		t = b
	if t < 1:
		keys += [(t, away), (1, away)]
	return tag('translate', keys, body)


def flip(*frames, cyc=1):
	"""The drawings one after the other, `cyc` times a loop."""
	k = len(frames) * cyc
	return ''.join(show(f, *[((i + c * len(frames)) / k, (i + 1 + c * len(frames)) / k) for c in range(cyc)]) for i, f in enumerate(frames))


def cam(body, vals, times=None, at=(300, 300)):
	"""The camera zooming on `at`."""
	return M('s', vals, body, piv=at, times=times)


def shake(body, amp=5, cyc=6):
	return M('t', [(0, 0), (amp, -amp * .6), (-amp * .7, amp * .5), (amp * .4, amp), (0, 0)], body, cyc=cyc, ease=False)


# --- faces: 0,0 is the middle of the face, 150 wide; x > 0 is the viewer's right

def _eye_open(c, lash, wide=False, lid=0):
	"""The viewer's right eye without its lights; `lid` lowers the upper lid, 0 to 1."""
	top = -22 + 30 * lid
	if lid:
		half = 15 * math.sqrt(max(0, 1 - ((top + 3 - 1.5) / 20) ** 2))
		white = P(f'M-18 {n(top + 5)} L20 {n(top + 1)} C20 12 14 23 2 23 C-10 23 -17 14 -18 {n(top + 5)} Z', '#ffffff')
		iris = P(f'M{n(-half)} {n(top + 3)} A15 20 0 1 0 {n(half)} {n(top + 3)} Z' if top < 0 else f'M{n(-half)} {n(top + 3)} A15 20 0 0 0 {n(half)} {n(top + 3)} Z',
			lin((0, dk(c, .72)), (.5, c), (1, lt(c, .55))), dk(c, .7), 2.2)
		iris += E(0, max(3, top + 11), 5.5, 7, dk(c, .85)) + E(0, 15, 8, 4, lt(c, .75), o=.75)
		upper = P(f'M-22 {n(top + 8)} Q0 {n(top - 5)} 22 {n(top)} L29 {n(top + 1)} L24 {n(top + 5)} Q2 {n(top + 2)} -20 {n(top + 9)} Z', lash, lash, 1.5)
		crease = L(f'M-12 {n(top - 4)} Q6 {n(top - 11)} 20 {n(top - 6)}', dk(SKIN_SHADE, .25), 2)
	else:
		white = P('M-18 -7 C-12 -22 10 -24 20 -9 C21 6 15 21 2 23 C-10 23 -17 10 -18 -7 Z', lin((0, '#cfc4dd'), (.35, '#ffffff'), (1, '#ffffff')))
		if wide:
			iris = E(0, 0, 8, 10, c, dk(c, .6), 2) + C(0, 0, 3.6, dk(c, .85))
		else:
			iris = E(0, 1.5, 15, 20, lin((0, dk(c, .72)), (.45, c), (1, lt(c, .55))), dk(c, .7), 2.2)
			iris += E(0, 1, 6, 9, dk(c, .85)) + E(0, 14, 9, 5, lt(c, .75), o=.75)
		upper = P('M-21 -4 C-15 -24 9 -29 21 -13 L29 -16 L25 -8 L28 -3 L20 -4 C11 -19 -9 -18 -18 -3 Z', lash, lash, 1)
		crease = '' if wide else L('M-9 -28 Q7 -35 21 -22', dk(SKIN_SHADE, .25), 2)
	return white + iris + upper + L('M7 24 Q15 21 18 12', lash, 2.2) + crease


def _lights(star=False, wide=False, lid=0):
	if wide:
		return ''
	if star:
		return P('M-3 -14 L0 -5 L9 -3 L1 1 L2 11 L-4 3 L-13 6 L-7 -2 L-12 -10 L-4 -7 Z', '#fff8c9')
	return (E(-5, -8, 5.4, 6.8, '#ffffff') if not lid else E(-6, -11 + 30 * lid, 4.6, 3.8, '#ffffff')) + C(6, 10, 3, '#ffffff', o=.95)


def _eye(kind, side, c, lash):
	"""One eye: side 1 is the viewer's right."""
	m = lambda b: G(b, sx=side) if side < 0 else b
	if kind == 'wink':
		kind = 'happy' if side > 0 else 'open'
	if kind == 'happy':
		return m(P('M-20 10 C-14 -10 12 -13 22 8 L26 12 L18 11 C10 -3 -8 -2 -16 10 Z', lash, lash, 2.5))
	if kind == 'closed':
		return m(L('M-19 4 C-10 16 10 16 20 3', lash, 5) + L('M20 3 l6 3 M14 10 l5 5', lash, 2.6))
	if kind == 'tight':
		return m(L('M20 -8 L-10 4 L20 14', lash, 5.5))
	if kind == 'spiral':
		return C(0, 2, 20, '#ffffff', lash, 4) + spin(L('M0 2 c4 -6 11 0 7 6 c-5 8 -17 3 -15 -7 c2 -11 17 -13 22 -3', lash, 3.4), 0, 2, 2 * side)
	if kind == 'blank':
		return C(0, 2, 18, '#ffffff', lash, 4)
	lid = {'half': .6, 'calm': .38, 'fierce': .32}.get(kind, 0)
	body = _eye_open(c, lash, wide=kind == 'wide', lid=lid)
	if kind == 'fierce':
		return G(m(body), r=8 * side) + _lights(lid=lid)
	return m(body) + _lights(kind == 'star', kind == 'wide', lid)


BROWS = {'soft': (0, 0), 'up': (-4, -9), 'angry': (17, 5), 'sad': (-16, -1), 'firm': (8, 3)}


def eyes(kind, c, lash, look, brow, gap=35):
	"""Both eyes and brows; `look` moves the irises' side of the face."""
	out = ''
	for side in (-1, 1):
		squeeze = 1 - .1 * max(0, side * look)
		out += G(_eye(kind, side, c, lash), side * gap + look * 7, 16, sx=squeeze)
		a, y = BROWS['up' if side > 0 else 'firm'] if brow == 'doubt' else BROWS[brow]
		out += G(P('M-17 3 Q2 -8 19 1 Q2 -3 -17 3 Z', lash, lash, 2.6), side * gap + look * 7, -26 + y, r=a * side, sx=side)
	return out


def mouth(kind, look=0):
	k = '#8c2f45'
	draw = {
		'smile': L('M-13 0 Q0 11 13 0', k, 3.4),
		'grin': P('M-19 -5 Q0 1 19 -5 Q16 17 0 18 Q-16 17 -19 -5 Z', '#ffffff', k, 3.2) + L('M-15 5 Q0 9 15 5', '#d9b9c4', 2),
		'open': P('M-17 -5 Q0 1 17 -5 Q15 22 0 23 Q-15 22 -17 -5 Z', '#a8324a', k, 3.2) + P('M-14 -2.6 Q0 2 14 -2.6 L12 3 Q0 6 -12 3 Z', '#ffffff') + P('M-10 15 Q0 7 10 15 Q6 21.5 0 21.5 Q-6 21.5 -10 15 Z', '#ff8b98'),
		'shout': P('M-22 -10 Q0 -4 22 -10 Q24 30 0 32 Q-24 30 -22 -10 Z', '#a8324a', k, 3.4) + P('M-18 -7 Q0 -2 18 -7 L16 1 Q0 5 -16 1 Z', '#ffffff') + P('M-13 21 Q0 9 13 21 Q8 30 0 30 Q-8 30 -13 21 Z', '#ff8b98'),
		'o': E(0, 4, 6.5, 8.5, '#a8324a', k, 3),
		'flat': L('M-9 3 H9', k, 3.4),
		'frown': L('M-11 6 Q0 -4 11 6', k, 3.4),
		'cat': L('M-15 -1 Q-8 10 0 1 Q8 10 15 -1', k, 3.4),
		'wavy': L('M-16 3 q5 -7 10 0 t10 0 t10 0', k, 3.4),
		'pout': L('M-7 3 Q0 -4 7 3', k, 3.4) + L('M-4 10 Q0 12 4 10', SKIN_SHADE, 2.4),
		'teeth': P('M-18 -4 Q0 -8 18 -4 Q19 13 0 13 Q-19 13 -18 -4 Z', '#ffffff', k, 3.2) + L('M-17 4 H17 M-7 -5 V12 M7 -5 V12', k, 1.8),
		'full': L('M-7 4 Q0 0 7 4', k, 3.4),
		'none': '',
	}[kind]
	return G(draw, look * 9, 58)


# --- hair

def _locks(pts, bulge=.16):
	"""Pointed locks through valley, tip, valley, tip…: each side bends the same way."""
	d = ''
	for i, ((ax, ay), (bx, by)) in enumerate(zip(pts, pts[1:])):
		k = bulge if i % 2 == 0 else -bulge * .75
		if i >= len(pts) // 2:
			k = -bulge * .75 if i % 2 == 0 else bulge
		mx, my = (ax + bx) / 2 - (by - ay) * k, (ay + by) / 2 + (bx - ax) * k
		d += f' Q{n(mx)} {n(my)} {n(bx)} {n(by)}'
	return d


CROWN = 'M-87 14 C-106 -62 -62 -113 2 -113 C66 -113 106 -60 87 14'
BANGS = {
	'swept': [(87, 14), (79, 82), (63, -10), (55, 2), (38, -38), (18, 10), (4, -44), (-22, 6), (-32, -40), (-55, 2), (-63, -10), (-79, 82), (-87, 14)],
	'part': [(87, 14), (82, 90), (66, -4), (58, 14), (40, -26), (8, -74), (2, -78), (-4, -74), (-40, -24), (-58, 14), (-66, -4), (-82, 90), (-87, 14)],
	'blunt': [(87, 14), (84, 96), (64, 60), (64, -8), (42, -14), (38, -4), (22, -14), (14, -3), (0, -14), (-14, -3), (-22, -14), (-38, -4), (-42, -14), (-64, -8), (-64, 60), (-84, 96), (-87, 14)],
	'side': [(87, 14), (80, 72), (66, -20), (44, -56), (30, -64), (34, 4), (8, -40), (-4, 12), (-26, -34), (-44, 10), (-58, -18), (-78, 84), (-87, 14)],
	'boy': [(87, 14), (78, 46), (68, -12), (58, 6), (44, -34), (30, 4), (18, -40), (-2, 14), (-14, -42), (-32, 8), (-44, -34), (-60, 8), (-68, -12), (-78, 46), (-87, 14)],
}
SPIKES = [(-87, 14), (-118, -4), (-94, -30), (-126, -62), (-84, -72), (-96, -116), (-48, -104), (-40, -144), (-4, -112), (24, -148), (40, -108), (86, -126), (78, -78), (122, -70), (92, -34), (116, -6), (87, 14)]
# the ring of light around the crown
RING = 'M-72 -44 C-62 -76 -34 -88 -6 -89 L-8 -76 L-16 -84 L-22 -66 L-30 -80 L-40 -58 L-46 -70 L-58 -42 L-62 -54 Z M12 -89 C40 -86 62 -72 72 -44 L62 -54 L57 -44 L48 -68 L40 -58 L32 -78 L24 -68 L18 -82 Z'


def hair_front(style, c, spiky=False, ahoge=False):
	line = dk(c, .62)
	fill = lin((0, lt(c, .06)), (.55, c), (1, lt(mix(c, '#ff9ec4', .12), .22)))
	if spiky:
		d = 'M-87 14' + _locks(SPIKES, .1)
	else:
		d = CROWN
	d += _locks(BANGS[style]) + ' Z'
	out = P(d, fill, line, 3.6)
	# shadowed roots and strands running from the crown to the locks
	out += P('M-86 8 C-98 -40 -78 -84 -46 -100 C-72 -66 -78 -30 -70 8 L-79 60 Z', dk(c, .22), o=.75)
	out += P('M87 8 C99 -40 82 -80 56 -96 C78 -62 80 -30 72 8 L79 60 Z', dk(c, .3), o=.75)
	if style != 'part':
		out += L('M10 -108 C24 -92 36 -70 38 -42 M0 -108 C2 -88 6 -66 4 -48 M-10 -106 C-24 -88 -32 -66 -32 -44', line, 2.2, .7)
	else:
		out += L('M4 -110 C4 -98 3 -90 2 -80 M14 -80 C34 -64 48 -44 56 -14 M-12 -80 C-32 -64 -48 -44 -56 -14', line, 2.2, .7)
	if not spiky:
		out += L('M-84 -6 C-94 -58 -58 -102 -14 -107', lt(c, .6), 4, .55)
	out += P(RING, lt(c, .62), o=.75)
	if ahoge and not spiky:
		out += M('r', [-5, 6, -5], P('M0 -110 C-6 -132 12 -146 30 -134 C18 -134 9 -126 12 -109 Z', c, line, 3.6), piv=(6, -110))
	return out


def shadow_of_bangs(style):
	return G(P('M-74 -30 C-74 -74 74 -74 74 -30 L74 0' + _locks([(74, 0)] + BANGS[style][2:-2] + [(-74, 0)]) + ' Z', SKIN_SHADE, o=.85), 0, 9)


def hair_back(style, c, sway=2.5):
	"""What hangs behind the head and the body."""
	line, d = dk(c, .62), dk(c, .28)
	fill = lin((0, dk(c, .38)), (1, dk(c, .1)))
	s = lambda body, piv, ph=0, k=1: M('r', [-sway * k, sway * k, -sway * k], body, piv=piv, ph=ph)
	cap = P('M-88 0 C-104 -70 -60 -112 0 -112 C60 -112 104 -70 88 0 C94 40 84 70 62 84 L-62 84 C-84 70 -94 40 -88 0 Z', fill, line, 3.6)
	if style == 'short':
		return cap
	if style == 'boy':
		return P('M-86 0 C-100 -70 -60 -108 0 -108 C60 -108 100 -70 86 0 L78 50 L64 34 L56 66 L-56 66 L-64 34 L-78 50 Z', fill, line, 3.6)
	if style == 'bob':
		return s(P('M-90 -10 C-112 40 -112 84 -96 104 C-80 100 -70 112 -56 100 L56 100 C70 112 80 100 96 104 C112 84 112 40 90 -10 C90 -80 -90 -80 -90 -10 Z', fill, line, 3.6), (0, -40), k=.4)
	if style == 'long':
		body = P('M-90 -10 C-116 60 -122 150 -112 250 C-100 238 -92 262 -78 246 C-66 270 -50 246 -36 258 L36 258 C50 246 66 270 78 246 C92 262 100 238 112 250 C122 150 116 60 90 -10 C90 -80 -90 -80 -90 -10 Z', fill, line, 3.6)
		return s(body + L('M-96 60 C-104 120 -102 180 -94 226 M96 60 C104 120 102 180 94 226 M-74 90 C-80 150 -76 200 -72 230 M74 90 C80 150 76 200 72 230', line, 2.2, .6), (0, -40), k=.45)
	tail = P('M0 0 C34 -14 66 14 72 64 C78 120 58 168 40 206 C36 184 28 178 18 172 C22 186 16 196 8 206 C-6 150 -20 60 0 0 Z', lin((0, c), (1, lt(mix(c, '#ff9ec4', .15), .25))), line, 3.6)
	tail += P('M8 10 C24 60 26 120 18 168 C2 120 -8 60 8 10 Z', d, o=.7) + L('M34 20 C52 70 50 120 38 170', line, 2.2, .6)
	tail += P('M46 34 C60 60 62 90 58 116 C52 90 46 64 38 42 Z', lt(c, .6), o=.6)
	if style == 'twin':
		return cap + G(s(tail, (0, 0), k=2.4), 78, -58) + G(s(tail, (0, 0), ph=.08, k=2.4), -78, -58, sx=-1)
	if style == 'pony':
		return cap + G(s(tail, (0, 0), k=3), 62, -78, s=1.1)
	if style == 'bun':
		return C(0, -124, 34, fill, line, 3.6) + L('M-18 -132 Q0 -150 20 -130 M-12 -116 Q4 -128 18 -112', line, 2.4, .7) + cap
	return ''


# --- the whole character: head at 0,0, shoulders at y 116, hips at 246, feet at 415

HAIR = {'black': '#3b3350', 'brown': '#8a5540', 'blond': '#f2c161', 'red': '#d9553f', 'pink': '#f58fb0', 'blue': '#5b8fe0',
	'silver': '#b9bfd6', 'green': '#58b58c', 'purple': '#8f6bd1', 'orange': '#ee8c45', 'teal': '#43b3bd', 'navy': '#3f4c86'}
EYES = {'blue': '#3f8fe8', 'green': '#35b37e', 'violet': '#8a5fe0', 'amber': '#e59a2f', 'red': '#e0484f', 'teal': '#22aab5', 'brown': '#a5633c', 'pink': '#ea5f95'}

UP, FORE = 76, 70  # lengths of the upper arm and the forearm
THIGH, SHIN = 88, 86


def _ik(x, y, a, b, bend):
	"""Angles (degrees, from straight down) of two bones a, b reaching x, y; `bend` 1 or -1 picks the side of the joint."""
	d = min(max(math.hypot(x, y), abs(a - b) + 1), a + b - .5)
	to = math.atan2(-x, y)
	inner = math.acos((a * a + d * d - b * b) / (2 * a * d))
	knee = math.pi - math.acos((a * a + b * b - d * d) / (2 * a * b))
	return math.degrees(to + bend * inner), math.degrees(-bend * knee)


def _unwrap(vals):
	out = [vals[0]]
	for v in vals[1:]:
		while v - out[-1] > 180:
			v -= 360
		while v - out[-1] < -180:
			v += 360
		out.append(v)
	return out


def limb(root, target, a, b, bend, upper, lower, tip=None, cyc=1, times=None, ph=0, ease=True):
	"""Two bones from `root` following `target`, one x, y or the list it goes through in a loop.
	upper/lower: (outline, fill) drawn pointing down; tip(counter-turn) draws what the end holds."""
	path = target if isinstance(target, list) else [target]
	if bend is None:
		# the elbow hangs down and away from the body
		out = 1 if root[0] >= 0 else -1

		def fits(k):
			return sum(-a * math.sin(q) * out + .7 * a * math.cos(q) for q in (math.radians(_ik(x - root[0], y - root[1], a, b, k)[0]) for x, y in path))
		bend = max((1, -1), key=fits)
	if len(path) == 1:
		a1, a2 = _ik(path[0][0] - root[0], path[0][1] - root[1], a, b, bend)
		turn = lambda ang, body: G(body, r=ang)
		angs = (a1, a2, -(a1 + a2))
	else:
		f, _ = curve(path, times, ease)
		steps = max(12 * cyc, 24)
		us = [i / steps for i in range(steps + 1)]
		pos = [f(((u - ph) * cyc) % 1 if u < 1 or ph else 1) for u in us]
		raw = [_ik(x - root[0], y - root[1], a, b, bend) for x, y in pos]
		one, two = _unwrap([r[0] for r in raw]), [r[1] for r in raw]
		turn = lambda ang, body: tag('rotate', [(u, (v, 0, 0)) for u, v in zip(us, ang)], body)
		angs = (one, two, [-(p + q) for p, q in zip(one, two)])
	def both(i, extra=''):
		return turn(angs[0], upper[i] + G(turn(angs[1], lower[i] + extra), 0, a))
	end = G(tip(lambda body: turn(angs[2], body)), 0, b) if tip else ''
	return G(both(0) + both(1, end), *root)


def bone(length, w0, w1, c, shade_c=None):
	"""(outline, fill) of a tapered sleeve or leg."""
	d = f'M{n(-w0)} 0 C{n(-w0)} {n(length * .4)} {n(-w1)} {n(length * .6)} {n(-w1)} {n(length)} A{n(w1)} {n(w1)} 0 0 0 {n(w1)} {n(length)} C{n(w1)} {n(length * .6)} {n(w0)} {n(length * .4)} {n(w0)} 0 A{n(w0)} {n(w0)} 0 0 0 {n(-w0)} 0 Z'
	shade = f'M{n(-w0)} 0 C{n(-w0)} {n(length * .4)} {n(-w1)} {n(length * .6)} {n(-w1)} {n(length)} L{n(-w1 * .3)} {n(length)} C{n(-w1 * .3)} {n(length * .6)} {n(-w0 * .3)} {n(length * .4)} {n(-w0 * .3)} 0 Z'
	return P(d, c, INK, 7), P(d, c) + P(shade, shade_c or dk(c, .2), o=.8)


def hand(kind):
	"""A right hand pointing down, wrist at 0,0."""
	k, s = '#8a4a4a', SKIN
	if kind == 'none':
		return ''
	if kind == 'open':
		out = ''
		for x, y, r, l in ((-9, 16, 14, 18), (-3, 19, 4, 21), (4, 19, -6, 20), (10, 15, -18, 16)):
			out += G(R(-4, 0, 8, l, s, k, 3, r=4), x, y - 3, r=r)
		out += G(R(-4.5, 0, 9, 18, s, k, 3, r=4.5), 12, 6, r=-58)
		return out + P('M-13 0 C-17 10 -14 20 -8 23 L9 22 C16 16 15 6 12 0 Z', s, k, 3) + P('M-11 14 L-9 20 L9 19 L12 12 Z', s)
	if kind == 'point':
		return R(-9, 16, 9.5, 26, s, k, 3, r=4.7) + P('M-14 4 C-16 18 -10 26 0 26 C12 26 16 16 13 4 Z', s, k, 3) + L('M2 18 v7 M8 16 v7', k, 2.2)
	if kind == 'peace':
		return G(R(-4.5, 0, 9, 26, s, k, 3, r=4.5), -6, 15, r=14) + G(R(-4.5, 0, 9, 26, s, k, 3, r=4.5), 5, 15, r=-14) + P('M-14 4 C-16 18 -10 25 0 25 C12 25 16 16 13 4 Z', s, k, 3)
	if kind == 'thumb':
		return G(R(-5, 0, 10, 22, s, k, 3, r=5), 8, 12, r=-88) + P('M-13 3 C-17 18 -10 27 0 27 C12 27 15 16 13 3 Z', s, k, 3) + L('M-12 12 H0 M-12 18 H0', k, 2.2)
	if kind == 'flat':
		return P('M-12 0 C-16 14 -13 32 -4 38 C6 40 12 30 13 0 Z', s, k, 3) + P('M12 2 C22 8 22 20 14 22 L10 14 Z', s, k, 3) + L('M-4 24 v12 M3 24 v11', k, 2)
	return P('M-13 1 C-18 14 -14 27 0 28 C14 27 18 14 13 1 Z', s, k, 3) + L('M-5 19 v8 M2 19 v8', k, 2.2) + P('M13 5 C18 12 12 20 3 17 C6 14 8 8 8 4 Z', s, k, 2.6)


def arm(side, target, c, hold='', grip='fist', bend=None, cuff=None, bare=False, fixed=False, back=False, **kw):
	"""An arm from the shoulder of `side` to a hand at `target`; `hold` is drawn in the hand, upright unless `fixed`."""
	u = bone(UP, 18, 14, c)
	f = bone(FORE, 12, 9.5, SKIN, SKIN_SHADE) if bare else bone(FORE, 14, 13, c)
	if bare:
		f = (f[0] + P('M-16 -16 H16 V8 H-16 Z', c, INK, 7), f[1] + P('M-16 -16 H16 V8 Q0 13 -16 8 Z', c))
	else:
		f = (f[0], f[1] + R(-15, FORE - 7, 30, 13, cuff or dk(c, .12), INK, 3, r=5))
	mirrored = lambda b: G(b, sx=-1) if side < 0 else b
	def tip(level):
		held = (G(hold, 0, 18) if fixed else G(level(hold), 0, 18)) if hold else ''
		return held + G(mirrored(hand(grip)), 0, 2, 1.15)
	out = limb((side * 45, 124), target, UP, FORE, bend, u, f, tip, **kw)
	# the sleeve's seam melts into the body
	return out if back else out + P(f'M{side * 26} 112 Q{side * 44} 106 {side * 53} 116 L{side * 40} 140 L{side * 27} 142 Z', c)


def A(target, **kw):
	"""An arm for chara(l=…, r=…), which knows its side and sleeve."""
	return target, kw


def leg(side, target, c, shoe='#5a4a6a', bend=None, bare=False, sock=None, toe=None, **kw):
	bend, toe = bend if bend is not None else -side, toe or side
	if bare:
		u, f = bone(THIGH, 20, 15, SKIN, SKIN_SHADE), bone(SHIN, 15, 11, SKIN, SKIN_SHADE)
		if sock:
			f = (f[0], f[1] + P(f'M-13.5 36 L-11 {SHIN} H11 L13.5 36 Z', sock) + L('M-13.5 37 H13.5', dk(sock, .25), 3))
	else:
		u, f = bone(THIGH, 24, 18, c), bone(SHIN, 18, 14, c)
	def tip(level):
		shape = P('M-14 -10 H13 C15 0 38 2 40 16 C40 22 36 23 32 23 H-14 C-19 14 -18 0 -14 -10 Z', shoe, INK, 4) + P('M-15 17 H39 Q39 23 32 23 H-14 Z', lt(shoe, .7), INK, 2.4) + L('M8 -4 l8 -3 M14 1 l8 -3', lt(shoe, .6), 2.6)
		return G(shape, sx=.82 * toe, s=1) if toe == side else G(shape, sx=toe)
	return limb((side * 21, 250), target, THIGH, SHIN, bend, u, f, tip, **kw)


TORSO = 'M-17 98 C-28 106 -50 104 -61 121 C-66 150 -47 178 -46 202 L-54 262 H54 L46 202 C47 178 66 150 61 121 C50 104 28 106 17 98 Z'


def torso(kind, c, c2='#ffffff', c3='#d9553f'):
	"""The clothes on the body: c the main color, c2 the shirt or trim, c3 the accent."""
	fill = lin((0, lt(c, .1)), (1, dk(c, .06)))
	base = P(TORSO, fill, INK, 3.8)
	side = P('M61 121 C66 150 47 178 46 202 L54 262 H26 L22 202 C22 170 36 146 40 110 C50 110 57 114 61 121 Z', dk(c, .24), o=.7)
	folds = L('M-44 196 Q-30 190 -20 196 M44 200 Q32 192 24 198 M-40 176 L-30 170', dk(c, .4), 2.4, .7)
	skin = P('M-14 96 L0 128 L14 96 Z', SKIN_SHADE)
	b = base + side + folds
	if kind == 'tee':
		return b + P('M-20 99 Q0 126 20 99 Q0 112 -20 99 Z', c2, INK, 3)
	if kind == 'hoodie':
		return b + P('M-34 104 C-20 138 20 138 34 104 C22 96 -22 96 -34 104 Z', dk(c, .16), INK, 4) + skin + L('M-10 128 V160 M10 128 V156', c2, 4) + P('M-30 216 H30 L36 250 H-36 Z', dk(c, .1), INK, 3)
	if kind == 'sailor':
		return b + skin + P('M-19 97 L-52 112 L-46 136 L0 150 L46 136 L52 112 L19 97 L0 134 Z', c2, INK, 3.6) + L('M-46 128 L0 142 L46 128', c3, 3) + P('M0 140 L-26 160 L-20 186 L0 156 L20 186 L26 160 Z', c3, INK, 3.4) + C(0, 148, 7, dk(c3, .2), INK, 3)
	if kind == 'blazer':
		return b + P('M-15 97 L0 170 L15 97 Z', c2, INK, 3) + P('M-7 114 H7 L9 158 L0 170 L-9 158 Z', c3, INK, 3) + P('M-17 97 L-34 112 L0 178 L34 112 L17 97 L0 164 Z', dk(c, .14), INK, 3.6) + L('M0 178 V262', INK, 3) + C(9, 206, 4, '#f2c161') + C(9, 230, 4, '#f2c161')
	if kind == 'shirt':
		return b + skin + P('M-19 96 L-32 112 L-12 126 L0 116 L12 126 L32 112 L19 96 L0 114 Z', c2, INK, 3.4) + L('M0 120 V262', dk(c, .35), 2.6) + ''.join(C(0, y, 3, dk(c, .45)) for y in (142, 172, 202, 232))
	if kind == 'apron':
		return b + skin + P('M-17 97 L-32 110 L-12 124 L0 114 L12 124 L32 110 L17 97 L0 112 Z', '#ffffff', INK, 3) + P('M-28 138 H28 L32 190 C48 194 56 220 56 262 H-56 C-56 220 -48 194 -32 190 Z', c2, INK, 4) + L('M-28 138 L-34 108 M28 138 L34 108', INK, 9) + L('M-28 138 L-34 108 M28 138 L34 108', c2, 5) + P('M-22 214 H22 V236 Q0 246 -22 236 Z', dk(c2, .08), INK, 2.6)
	if kind == 'chef':
		return b + P('M-22 97 Q0 118 22 97 L26 108 Q0 130 -26 108 Z', c3, INK, 3.4) + L('M16 128 L20 262', dk(c, .35), 2.6) + ''.join(C(x, y, 4.4, c3, INK, 2) for x in (-12, 8) for y in (150, 180, 210))
	if kind == 'lab':
		return b + P('M-15 97 L-8 262 H8 L15 97 L0 124 Z', c2, INK, 3) + P('M-17 97 L-36 114 L-10 182 L-6 262 M17 97 L36 114 L10 182 L6 262', None, INK, 3.4) + P('M24 158 h20 v18 h-20 z', dk(c, .1), INK, 2.6) + L('M30 156 v-10', c3, 5)
	if kind == 'kimono':
		return b + P('M-16 97 L6 150 L18 97 L0 122 Z', c2, INK, 3) + P('M-18 97 L-30 105 L10 196 L22 186 Z M18 97 L30 105 L-20 190 L-28 178 Z', dk(c, .1), INK, 3.4) + P('M-47 188 H47 L50 226 H-50 Z', c3, INK, 4) + L('M-48 206 H48', lt(c3, .5), 4)
	if kind == 'suit':
		return b + P('M-15 97 L0 180 L15 97 Z', '#ffffff', INK, 3) + P('M-14 112 L0 120 L14 112 L14 128 L0 122 L-14 128 Z', c3, INK, 3) + P('M-17 97 L-38 114 L-26 126 L0 186 L26 126 L38 114 L17 97 L0 172 Z', dk(c, .2), INK, 3.4) + L('M0 186 V262', INK, 3)
	if kind == 'overalls':
		return P(TORSO, c2, INK, 3.8) + P('M61 121 C66 150 47 178 46 202 L22 202 C22 170 36 146 40 110 C50 110 57 114 61 121 Z', dk(c2, .24), o=.7) + skin + P('M-28 150 H28 L34 196 L48 204 L54 262 H-54 L-48 204 L-34 196 Z', fill, INK, 4) + L('M-26 152 L-34 106 M26 152 L34 106', INK, 13) + L('M-26 152 L-34 106 M26 152 L34 106', c, 7) + C(-26, 156, 5, '#f2c161', INK, 2) + C(26, 156, 5, '#f2c161', INK, 2) + P('M-16 176 H16 V198 Q0 206 -16 198 Z', dk(c, .12), INK, 2.6)
	if kind == 'robe':
		return P('M-17 98 C-28 106 -52 104 -63 121 C-76 170 -84 220 -92 300 H92 C84 220 76 170 63 121 C52 104 28 106 17 98 Z', fill, INK, 3.8) + P('M63 121 C76 170 84 220 92 300 H46 C44 220 44 160 40 110 C52 108 58 112 63 121 Z', dk(c, .26), o=.7) + skin + P('M-22 98 L-40 112 L0 150 L40 112 L22 98 L0 132 Z', c2, INK, 3.4) + C(0, 152, 8, c3, INK, 3) + L('M-40 170 Q-50 230 -52 296 M0 164 V296', dk(c, .4), 2.4, .7)
	if kind == 'space':
		return b + R(-30, 146, 60, 40, c2, INK, 3.4, r=8) + C(-16, 160, 5, '#e0484f') + C(0, 160, 5, '#f2c161') + R(-20, 171, 40, 7, '#5b8fe0', r=3) + R(-30, 92, 60, 16, dk(c, .12), INK, 4, r=8)
	return b + P('M-24 97 Q0 122 24 97 L28 106 Q0 136 -28 106 Z', dk(c, .14), INK, 3.4) + (L('M-44 150 H44 M-45 166 H45', c2, 6, .9) if kind == 'sweater' else '')


def skirt(c, swing=0, long=0):
	d = f'M-47 196 L-78 {n(296 + long)} Q-52 {n(308 + long)} -40 {n(298 + long)} Q-16 {n(312 + long)} 0 {n(300 + long)} Q18 {n(312 + long)} 40 {n(298 + long)} Q54 {n(308 + long)} 78 {n(296 + long)} L47 196 Z'
	body = P(d, lin((0, c), (1, dk(c, .12))), INK, 3.8) + L(f'M-26 204 L-40 {n(296 + long)} M0 204 V{n(298 + long)} M26 204 L40 {n(296 + long)}', dk(c, .4), 2.6)
	return M('r', [-swing, swing, -swing], body, piv=(0, 196)) if swing else body


def head(hair='brown', bangs='swept', back='bob', eye='blue', face='open', brow='soft', mou='smile', look=0, blush=True,
		blink=True, spiky=False, ahoge=False, extra='', under='', talk=None, nod=2, tilt=0, ph=0):
	"""Head and front hair; `extra` is drawn over it (glasses, a hat), `under` below the hair."""
	c, e = HAIR.get(hair, hair), EYES.get(eye, eye)
	lash = dk(c, .78)
	skull = P('M-74 -20 C-76 22 -66 48 -42 66 C-26 78 -10 87 0 88 C10 87 26 78 42 66 C66 48 76 22 74 -20 C74 -78 -74 -78 -74 -20 Z', SKIN, INK, 3.6)
	ears = E(-75, 16, 11, 16, SKIN, INK, 3.6) + E(75, 16, 11, 16, SKIN, INK, 3.6)
	out = ears + skull + P('M74 -20 C76 22 66 48 42 66 C26 78 10 87 0 88 C30 72 56 44 58 -20 Z', SKIN_SHADE, o=.55) + shadow_of_bangs(bangs)
	if blush:
		for side in (-1, 1):
			out += E(side * 49 + look * 7, 45, 13, 7.5, '#ff8f8f', o=.5) + L(f'M{n(side * 49 + look * 7 - 6)} 48 l4 -7 M{n(side * 49 + look * 7 + 2)} 48 l4 -7', '#e8657a', 2, .75)
	out += L(f'M{n(look * 10 - 1)} 36 l{3 if look >= 0 else -3} 4', '#c97a6c', 3)
	if talk:
		out += alt(flip(*[mouth(k, look) for k in talk[0]], cyc=talk[1]), idle=mouth('smile', look))
	else:
		out += alt(mouth(mou, look), idle=mouth('smile', look))
	open_ = eyes(face, e, lash, look, brow)
	if blink and face not in ('happy', 'closed', 'tight', 'spiral', 'blank'):
		shut = eyes('closed', e, lash, look, brow)
		a = .62 + ph
		eye_part = show(open_, (0, a), (a + .045, 1)) + show(shut, (a, a + .045))
	else:
		eye_part = open_
	# brows and lashes show through the hair, as anime draws them
	out += under + hair_front(bangs, c, spiky, ahoge) + alt(eye_part, idle=eyes('closed', e, lash, look, 'soft')) + extra
	if tilt:
		out = G(out, 0, 80, r=tilt).replace('>', '><g transform="translate(0 -80)">', 1) + '</g>'
	return M('r', [-nod, nod, -nod], out, piv=(0, 90)) if nod else out


def chara(x, y, s=1, sx=1, r=0, hair='brown', back='bob', top='hoodie', c='#5b8fe0', c2='#ffffff', c3='#d9553f', left=None, right=None,
		behind='', legs='', low='', bob=4, bobs=1, over='', mid='', short=False, sleeve=None, first='', split=False, **face):
	"""A character with its head at x, y. left and right are its arms, A(…): over the face, or behind the body with back=True;
	`behind` goes behind the body, `first` over it but under the head, `mid` over the head under the arms, `over` over all.
	split=True gives the pair (body, front arms), to put a table between them."""
	neck = P('M-13 70 V104 Q0 118 13 104 V70 Z', SKIN, INK, 3.4) + P('M-12 70 H12 V98 Q0 106 -12 94 Z', SKIN_SHADE)
	hc, sc = HAIR.get(hair, hair), sleeve or c
	if not legs and not low and y + 262 * s < 600:  # else its body ends in mid-air
		legs = stand()
	hidden, front = _arms(left, right, sc, short)
	front += over
	if _acting:
		acts = _acts(x, y, s, sx, sc, short)
		hidden = alt(hidden, **{k: a for k, (a, _) in acts.items()})
		front = alt(front, **{k: b for k, (_, b) in acts.items()})
	body = hair_back(back, hc) + behind + hidden + legs + neck + torso(top, c, c2, c3) + low + first
	def place(part):
		part = M('t', [0, bob, 0], part, cyc=bobs) if bob else part
		return G(part, x, y, s, r, sx=sx if sx != 1 else None)
	body += head(hair=hair, **face) + mid
	return (place(body), place(front)) if split else place(body + front)


def _arms(left, right, c, short=False):
	"""The arms A(…) or hanging: those behind the body, then those over it."""
	out = ['', '']
	for side, a in ((-1, left), (1, right)):
		target, kw = a or A((side * 62, 258), back=True)
		out[not kw.get('back')] += arm(side, target, c, bare=short, **kw)
	return out


def _acts(x, y, s, sx, c, short=False):
	"""The arms of a character at x, y doing each of `ACTS`, as `_arms`."""
	ahead, behind = ((600 - x) / s, x / s)[::sx]
	# 190 from its face, the widest prop fits
	d = 1 if ahead >= min(190, behind) else -1
	h = max(56, min(128, (600 - y) / s - 56))
	out = {}
	for name, f in ACTS.items():
		# a scene that moves a character drawn at 0,0 says nothing of the room above it
		main, other, over = f(d, h, y / s if y > 40 else 200, sx)
		under = main[1].pop('under', '') if main else ''
		back, front = _arms(*(other, main)[::d], c, short)
		out[name] = back, under + front + over
	return out


def stand(c='#3f4c86', shoe='#5a4a6a', w=26, **kw):
	"""Two legs standing."""
	return leg(-1, (-w, 422), c, shoe, **kw) + leg(1, (w, 422), c, shoe, **kw)


def run(c='#3f4c86', shoe='#5a4a6a', stride=70, lift=60, cyc=2, floor=412, **kw):
	"""Two legs running to the right."""
	path = [(stride, floor - 14), (stride * .1, floor), (-stride, floor - 12), (-stride * .55, floor - lift), (stride * .5, floor - lift * .9), (stride, floor - 14)]
	leg_ = lambda side, ph: leg(side, path, c, shoe, bend=-1, toe=1, cyc=cyc, ph=ph, ease=False, times=[0, .25, .5, .65, .85, 1], **kw)
	return leg_(-1, .5 / cyc) + leg_(1, 0)


def swing(side, cyc=2, reach=60, ph=0, **kw):
	"""An arm swinging as its owner runs."""
	return A([(side * 30 + reach, 170), (side * 40 - reach, 200), (side * 30 + reach, 170)], cyc=cyc, ph=ph, bend=-1 if side > 0 else -1, **kw)


# --- the scene: skies, rooms, light. All cover the canvas

SKIES = {'day': ('#3f8fe8', '#8fd0ff', '#e6f7ff'), 'dawn': ('#6f7fe0', '#ffb3c1', '#ffe9b8'), 'sunset': ('#5a3f94', '#f2708a', '#ffc56e'),
	'night': ('#111a45', '#27377a', '#5a5fb0'), 'storm': ('#2c3350', '#4f5a7c', '#8791ab'), 'space': ('#0b0a24', '#231b57', '#4a2a7a'),
	'mint': ('#6fd6c8', '#bdf2e0', '#f4fff2')}


def sky(kind='day', sun=None, clouds=(), stars=0):
	"""A graded sky, the sun or moon at `sun` (x, y, r), drifting clouds (x, y, scale) and twinkling stars."""
	out = R(0, 0, 600, 600, lin(*SKIES[kind]))
	for i in range(stars):
		x, y = (i * i * 37 + i * 113 + 41) % 600, (i * i * 23 + i * 71 + 23) % 400
		dot = C(x, y, 1.6 + i % 3, '#ffffff', o=.9)
		out += M('s', [1, .2, 1], dot, piv=(x, y), ph=i % 7 / 7, cyc=1 + i % 2) if i % 3 == 0 else dot
	if sun:
		x, y, r = sun
		night = kind in ('night', 'space')
		glow = '#fff6c9' if not night else '#cfd8ff'
		out += C(x, y, r * 3.2, rad((0, glow, .8), (1, glow, 0))) + C(x, y, r, '#fffbe6' if not night else '#fdf6d8')
		out += (C(x - r * .3, y - r * .2, r * .2, '#e8dcb4', o=.7) + C(x + r * .35, y + r * .3, r * .14, '#e8dcb4', o=.7)) if night else ''
	tint = {'sunset': '#ffd0c4', 'dawn': '#fff0ee', 'night': '#5866b0', 'storm': '#6b7594', 'space': '#4a3a8a'}.get(kind, '#ffffff')
	for i, (x, y, s) in enumerate(clouds):
		out += M('t', [(-9, 0), (9, 0), (-9, 0)], cloud(x, y, s, tint), ph=i * .23)
	return out


def cloud(x, y, s=1, c='#ffffff'):
	"""A summer cumulus, lit from above."""
	d = 'M-110 30 C-140 28 -140 -10 -106 -12 C-104 -46 -62 -58 -42 -38 C-30 -76 32 -80 42 -40 C62 -58 100 -44 98 -12 C134 -12 138 28 108 30 Z'
	sh = 'M-110 30 C-124 29 -132 22 -132 12 C-100 22 -84 0 -60 8 C-40 20 -20 -2 4 6 C30 16 44 -4 70 6 C96 16 110 2 130 10 C130 22 122 29 108 30 Z'
	return G(P(d, c) + P(sh, mix(c, '#7f9fdc', .35), o=.75) + P('M-40 -34 C-28 -66 26 -70 38 -38 C20 -56 -20 -56 -40 -34 Z', '#ffffff', o=.6), x, y, s)


def hills(y, c, amp=26, ph=0):
	return P(f'M0 {n(y)} C{100 + ph} {n(y - amp)} {200 + ph} {n(y - amp)} 300 {n(y)} S{500 - ph} {n(y + amp * .8)} 600 {n(y - amp * .4)} V600 H0 Z', lin((0, lt(c, .18)), (1, dk(c, .18))))


def tufts(y, c, k=9, seed=0):
	"""Blades of grass swaying."""
	out = ''
	for i in range(k):
		x, yy = (i * 151 + seed * 67 + 30) % 600, y + (i * 47 + seed * 31) % max(20, 590 - y)
		out += M('r', [-7, 7, -7], P(f'M{x - 9} {yy} Q{x - 12} {yy - 14} {x - 16} {yy - 20} Q{x - 5} {yy - 14} {x - 3} {yy} Q{x} {yy - 20} {x + 3} {yy - 28} Q{x + 6} {yy - 14} {x + 5} {yy} Q{x + 10} {yy - 12} {x + 17} {yy - 16} Q{x + 12} {yy - 6} {x + 10} {yy} Z', c), piv=(x, yy), ph=i * .13 % 1)
	return out


def tree(x, y, s=1, c='#4fae6b', trunk='#8a5a44', sway=1.5):
	leaf = P('M-70 -90 C-100 -100 -96 -150 -60 -152 C-56 -196 10 -204 26 -170 C66 -180 92 -140 70 -112 C84 -80 40 -62 20 -76 C0 -56 -50 -60 -70 -90 Z', lin((0, lt(c, .28)), (1, dk(c, .12))), dk(c, .5), 3.4)
	leaf += P('M-70 -90 C-60 -96 -40 -84 -24 -92 C0 -80 20 -96 40 -88 C56 -88 68 -98 74 -104 C80 -78 40 -62 20 -76 C0 -56 -50 -60 -70 -90 Z', dk(c, .3), o=.6) + E(-24, -150, 22, 10, lt(c, .6), o=.45)
	return G(P('M-9 4 L-6 -84 H8 L11 4 Z', trunk, dk(trunk, .5), 3.4) + M('r', [-sway, sway, -sway], leaf, piv=(0, -80)), x, y, s)


def room(wall='#ffe3c9', floor='#d99a6c', y=430, window=None, light='#fff3c4', out='day'):
	"""Indoors: a wall, a floor from `y`, a window (x, y, w, h) and the light falling from it."""
	b = R(0, 0, 600, y, lin(dk(wall, .12), wall)) + R(0, y, 600, 600 - y, lin(floor, dk(floor, .22))) + R(0, y - 9, 600, 11, lt(wall, .5)) + L(f'M0 {y + 2} H600', dk(floor, .4), 3)
	if window:
		x, wy, w, h = window
		b += R(x - 10, wy - 10, w + 20, h + 20, '#fffaf0', dk(wall, .45), 3.4, r=6) + R(x, wy, w, h, lin(*SKIES[out]))
		b += M('t', [(-5, 0), (5, 0), (-5, 0)], cloud(x + w * .55, wy + h * .62, w / 330, '#ffffff' if out == 'day' else '#8a93d0')) if out in ('day', 'dawn') else C(x + w * .68, wy + h * .3, w * .11, '#fdf6d8') + C(x + w * .2, wy + h * .2, 2.4, '#fff') + C(x + w * .36, wy + h * .5, 2, '#fff')
		b += L(f'M{n(x + w / 2)} {wy} V{wy + h} M{x} {n(wy + h / 2)} H{x + w}', '#fffaf0', 8) + R(x - 16, wy + h + 8, w + 32, 12, '#fffaf0', dk(wall, .45), 3.4, r=4)
		b += P(f'M{x} {wy} L{x + w} {wy} L{x + w + 250} 600 L{x + 40} 600 Z', lin((0, light, .5), (1, light, 0)))
	return b


def rays(c1, c2, x=300, y=300, k=14, turn=1):
	"""Two tones radiating, turning by one ray a loop."""
	step = 360 / k
	d = ''.join(f'M{x} {y} L{n(x + 640 * math.cos(math.radians(i * step)))} {n(y + 640 * math.sin(math.radians(i * step)))} L{n(x + 640 * math.cos(math.radians((i + .5) * step)))} {n(y + 640 * math.sin(math.radians((i + .5) * step)))} Z ' for i in range(k))
	return R(0, 0, 600, 600, c1) + tag('rotate', [(0, (0, x, y)), (1, (step * turn, x, y))], P(d, c2)) + C(x, y, 330, rad((0, '#ffffff', .75), (1, '#ffffff', 0)))


def focus(c='#ffffff', x=300, y=300, r=210, k=40, o=.8):
	"""Manga's converging lines, flickering between two sets."""
	def lines(seed):
		d = ''
		for i in range(k):
			a = 2 * math.pi * (i + ((i * 7 + seed * 3) % 5) / 9) / k
			q, w = r + (i * 53 + seed * 37) % 80, .007 + (i * 13 + seed) % 5 * .004
			d += f'M{n(x + q * math.cos(a))} {n(y + q * math.sin(a))} L{n(x + 640 * math.cos(a - w))} {n(y + 640 * math.sin(a - w))} L{n(x + 640 * math.cos(a + w))} {n(y + 640 * math.sin(a + w))} Z '
		return P(d, c, o=o)
	return flip(lines(0), lines(1), cyc=max(2, round(DUR * 4)))


def speed(c='#ffffff', o=.7, k=16, cyc=2, y0=0, y1=600, left=True):
	"""Streaks rushing past, seamlessly."""
	d = ''
	for i in range(k):
		y, x, l = y0 + (i * 97 + 13) % (y1 - y0), (i * 173) % 700, 90 + (i * 61) % 170
		for q in (0, 700):
			d += f'M{x + q} {y} h{l} l-12 {2 + i % 3} h{-l + 24} Z '
	keys = [(0, 0), (-700, 0)] if left else [(-700, 0), (0, 0)]
	return M('t', keys, P(d, c, o=o), cyc=1, ease=False) if cyc == 1 else tag('translate', [(t, v) for j in range(cyc) for t, v in ((j / cyc, keys[0]), ((j + 1) / cyc, keys[1]))], P(d, c, o=o))


def dots(c='#ffffff', o=.35, r=11, gap=60, star=False):
	"""A pattern sliding diagonally by one step a loop."""
	d = ''.join((starpath(x, y, r * 1.3) if star else f'M{x - r} {y} a{r} {r} 0 1 0 {2 * r} 0 a{r} {r} 0 1 0 {-2 * r} 0 Z ')
		for i, y in enumerate(range(-gap, 661, gap // 2)) for x in range(-gap + (i % 2) * gap // 2, 661, gap))
	return M('t', [(0, 0), (gap, gap)], P(d, c, o=o), ease=False)


def starpath(x, y, r):
	return 'M' + ' L'.join(f'{n(x + (r if i % 2 == 0 else r * .45) * math.sin(math.pi * i / 5))} {n(y - (r if i % 2 == 0 else r * .45) * math.cos(math.pi * i / 5))}' for i in range(10)) + ' Z '


def pastel(a='#ffd1e3', b='#fff1cf', pattern='dots', **kw):
	return R(0, 0, 600, 600, lin(a, b)) + (dots(**kw) if pattern == 'dots' else dots(star=True, **kw) if pattern == 'stars' else '')


def table(y=470, c='#c98455'):
	"""A table top along the bottom."""
	return R(-10, y, 620, max(140, 620 - y), lin(lt(c, .14), dk(c, .2)), INK, 3.8) + R(-10, y, 620, 16, lt(c, .35), o=.8) + L(f'M40 {y + 50} h120 M380 {y + 76} h150 M210 {y + 96} h90', dk(c, .3), 3, .6)


def veil(c='#1b1440', o=.3, x=.5, y=.45):
	"""Darkness closing on the corners, over everything."""
	return R(0, 0, 600, 600, rad((.45, c, 0), (1, c, o), cx=x, cy=y, r=.75))


def glow(x, y, r, c='#fff3b0', o=.8, pulse=.12, cyc=1):
	return M('s', [1, 1 + pulse, 1], C(x, y, r, rad((0, c, o), (1, c, 0))), piv=(x, y), cyc=cyc)


def shade(x, y, rx, ry=None, o=.25):
	"""The shadow on the ground."""
	return E(x, y, rx, ry or rx * .16, '#2a1247', o=o)


# --- effects

def twinkle(x, y, s=1, c='#ffffff', ph=0, cyc=1):
	return M('s', [0.1, 1, 0.1], P(f'M{n(x)} {n(y - 24 * s)} Q{n(x + 3 * s)} {n(y - 3 * s)} {n(x + 24 * s)} {n(y)} Q{n(x + 3 * s)} {n(y + 3 * s)} {n(x)} {n(y + 24 * s)} Q{n(x - 3 * s)} {n(y + 3 * s)} {n(x - 24 * s)} {n(y)} Q{n(x - 3 * s)} {n(y - 3 * s)} {n(x)} {n(y - 24 * s)} Z', c), piv=(x, y), ph=ph, cyc=cyc)


def sparkles(*at, c='#ffffff', cyc=1):
	return ''.join(twinkle(x, y, s, c, ph=i * .29 % 1, cyc=cyc) for i, (x, y, s) in enumerate(at))


def rise(shape, x, y, dy=-160, k=3, dx=0, wob=14, big=1.3):
	"""`shape` (drawn at 0,0) rising `k` times over, one after the other, growing from nothing and vanishing."""
	out = ''
	for i in range(k):
		body = M('s', [0, 1, big, 0], shape, times=[0, .3, .85, 1], ph=i / k)
		out += G(M('t', [(0, 0), (wob + dx * .33, dy * .33), (-wob + dx * .66, dy * .66), (dx, dy)], body, ph=i / k, ease=False), x + (i * 29) % 40 - 18, y)
	return out


def steam(x, y, s=1, k=3, c='#ffffff', o=.6):
	return rise(P('M0 26 C-26 26 -30 -4 -10 -10 C-8 -30 22 -30 24 -8 C40 0 32 26 12 26 Z', c, o=o), x, y, -150 * s, k)


def bubbles(x, y, k=4, dy=-170, c='#ffffff'):
	return rise(C(0, 0, 11, c, c, 2.4, .35) + C(-4, -4, 3, '#ffffff'), x, y, dy, k)


def fall(shape, k=9, cyc=1, spinning=True, drift=60, seed=0):
	"""`shape` raining over the whole canvas, looping."""
	out = ''
	for i in range(k):
		x, ph, s = (i * 173 + seed * 59 + 20) % 640 - 20, (i * .381 + seed * .17) % 1, .7 + (i * 37 % 10) / 14
		body = spin(shape, 0, 0, 1 if i % 2 else -1) if spinning else shape
		out += G(tag('translate', _wrap((0, -40), (drift, 680), ph, cyc), G(body, s=s)), x - drift / 2, 0)
	return out


def _wrap(a, b, ph, cyc=1):
	"""Keys of a straight run from a to b restarted `cyc` times a loop, begun `ph` of a run before the loop."""
	at = lambda k: (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)
	keys, t = [(0, at(ph))], (1 - ph) / cyc
	while t < 1 - 1e-6:
		keys += [(t, b), (t, a)]
		t += 1 / cyc
	return keys + [(1, at(ph if ph else 1))]


def fly(shape, a, b, ph=0, cyc=1):
	"""`shape` running straight from a to b, again and again."""
	return tag('translate', _wrap(a, b, ph, cyc), shape)


PETAL = P('M0 -11 C9 -8 9 6 0 11 C-9 6 -9 -8 0 -11 Z', '#ffc2d6') + L('M0 -7 V6', '#ff9dbd', 1.6)
LEAF = P('M0 -14 C12 -8 12 8 0 15 C-12 8 -12 -8 0 -14 Z', '#f0a04b') + L('M0 -12 V20', '#a85f28', 2)


def confetti(k=14, cyc=1):
	return ''.join(fall(R(-7, -4, 14, 8, c, r=2), max(2, k // 4), cyc, seed=i * 3 + 1) for i, c in enumerate(('#ff6f91', '#ffd166', '#5bc8f0', '#8ee07a')))


GLYPHS = {
	'?': 'M-14 -16 C-14 -38 18 -38 18 -16 C18 0 2 -2 2 14 M2 28 V29', '!': 'M0 -34 V8 M0 26 V27',
	'z': 'M-14 -16 H14 L-14 16 H14', '#': 'M-7 -22 L-12 22 M12 -22 L7 22 M-20 -8 H20 M-21 9 H18', '+': 'M0 -16 V16 M-16 0 H16', '-': 'M-15 0 H15',
	'=': 'M-15 -7 H15 M-15 8 H15', 'x': 'M-12 -12 L12 12 M12 -12 L-12 12', '%': 'M12 -16 L-12 16 M-10 -11 V-10 M10 10 V11', '0': 'M0 -18 C16 -18 16 18 0 18 C-16 18 -16 -18 0 -18 Z',
	'1': 'M-8 -10 L2 -18 V18', 'pi': 'M-16 -10 H16 M-7 -10 V16 M8 -10 V10 Q8 16 14 15', 'sum': 'M13 -16 H-12 L4 0 L-12 16 H13', 'root': 'M-18 2 L-11 0 L-4 16 L4 -18 H20',
}


def glyph(ch, x, y, s=1, c='#ffffff', line=INK, w=9):
	"""A bold outlined sign."""
	return G(L(GLYPHS[ch], line, w + 8) + L(GLYPHS[ch], c, w), x, y, s)


def pop(body, x, y, cyc=1, ph=0, lo=.75):
	return M('s', [lo, 1.12, lo], body, piv=(x, y), cyc=cyc, ph=ph)


def note(x, y, s=1, c='#5b8fe0', two=False, ph=0):
	d = E(-8, 16, 9, 7, c, INK, 3) + L('M0 14 V-22 Q14 -18 14 -4', INK, 8) + L('M0 14 V-22 Q14 -18 14 -4', c, 3.4)
	if two:
		d = L('M-14 14 V-20 L18 -26 V8', INK, 9) + L('M-14 14 V-20 L18 -26 V8', c, 4.4) + E(-21, 16, 9, 7, c, INK, 3) + E(11, 10, 9, 7, c, INK, 3)
	return G(M('t', [(0, 6), (5, -10), (0, 6)], M('r', [-10, 10, -10], d, ph=ph), ph=ph), x, y, s)


def heart(x, y, s=1, c='#ff6f91', cyc=2, ph=0):
	return G(M('s', [1, 1.2, 1], P('M0 18 C-32 -4 -20 -26 0 -10 C20 -26 32 -4 0 18 Z', c, INK, 3) + E(-9, -8, 4, 3, '#ffffff', o=.8), cyc=cyc, ph=ph), x, y, s)


def sweat(x, y, s=1, cyc=1, ph=0):
	return G(M('t', [(0, -8), (0, 8), (0, -8)], P('M0 -18 C10 -2 12 4 10 10 C6 18 -6 18 -10 10 C-12 4 -10 -2 0 -18 Z', '#9ddcff', INK, 3) + L('M-4 8 q2 5 6 4', '#ffffff', 3), cyc=cyc, ph=ph), x, y, s)


def anger(x, y, s=1):
	return pop(G(L('M-6 -18 Q-6 -6 -18 -6 M6 -18 Q6 -6 18 -6 M-6 18 Q-6 6 -18 6 M6 18 Q6 6 18 6', INK, 10) + L('M-6 -18 Q-6 -6 -18 -6 M6 -18 Q6 -6 18 -6 M-6 18 Q-6 6 -18 6 M6 18 Q6 6 18 6', '#ff4f5e', 5), x, y, s), x, y, cyc=3)


def burst(x, y, r=60, c='#fff3a6', c2='#ff9d3f', k=11, cyc=2, ph=0):
	"""A jagged flash."""
	star = lambda q: 'M' + ' L'.join(f'{n((q if i % 2 == 0 else q * .6) * math.sin(math.pi * i / k))} {n(-(q if i % 2 == 0 else q * .6) * math.cos(math.pi * i / k))}' for i in range(2 * k)) + ' Z'
	return G(M('s', [.7, 1.1, .7], P(star(r), c2, INK, 3.4) + P(star(r * .7), c), cyc=cyc, ph=ph), x, y)


def flame(x, y, s=1, cyc=4, blue=False):
	a, b, c = ('#4f8df0', '#8fd0ff', '#eafaff') if blue else ('#f2563f', '#ff9d3f', '#ffe98a')
	f = lambda k: P(f'M0 0 C-34 -4 -40 -40 -20 -64 C-18 -48 -10 -46 -8 -54 C-10 -84 {6 + k} -100 {14 + k} -120 C16 -92 40 -72 36 -34 C34 -12 20 -2 0 0 Z', a)
	g = lambda k: P(f'M0 0 C-22 -4 -26 -28 -12 -44 C-8 -34 -2 -36 0 -46 C{2 + k} -60 8 -68 10 -76 C14 -56 28 -44 24 -22 C22 -8 12 0 0 0 Z', b) + P('M0 0 C-12 -4 -12 -18 -2 -30 C2 -20 14 -18 12 -8 C10 -2 6 0 0 0 Z', c)
	return G(M('s', [(1, 1), (.92, 1.14), (1.06, .94), (1, 1)], M('r', [-3, 3, -3], f(0) + g(0), cyc=cyc), cyc=cyc), x, y, s)


def bubble(x, y, s=1, inner='', thought=False, tail=-1, c='#ffffff'):
	"""A speech or thought bubble."""
	if thought:
		d = P('M-70 34 C-100 32 -104 -6 -76 -12 C-80 -46 -34 -58 -18 -40 C0 -64 48 -58 52 -32 C86 -38 100 6 72 18 C70 44 28 48 14 38 C-4 54 -50 54 -70 34 Z', c, INK, 3.6)
		d += C(tail * 62, 62, 10, c, INK, 3.4) + C(tail * 82, 84, 6, c, INK, 3)
	else:
		d = P(f'M-76 0 C-76 -60 76 -60 76 0 C76 40 {n(20 + 20 * tail)} 48 {n(18 * tail)} 44 L{n(56 * tail)} 74 L{n(48 * tail)} 38 C-60 40 -76 24 -76 0 Z' if tail < 0 else 'M76 0 C76 -60 -76 -60 -76 0 C-76 40 0 48 18 44 L56 74 L48 38 C60 36 76 24 76 0 Z', c, INK, 3.6)
	return G(M('t', [0, -6, 0], d + inner), x, y, s)


# --- what characters wear on the head: passed as chara(extra=…)

def glasses(c='#5a4a6a', look=0, shine=True, r=27):
	x = look * 7
	return (R(x - 35 - r, 16 - r * .85, 2 * r, r * 1.7, '#dff3ff', c, 4, .28, r=12) + R(x + 35 - r, 16 - r * .85, 2 * r, r * 1.7, '#dff3ff', c, 4, .28, r=12)
		+ R(x - 35 - r, 16 - r * .85, 2 * r, r * 1.7, None, c, 4.4, r=12) + R(x + 35 - r, 16 - r * .85, 2 * r, r * 1.7, None, c, 4.4, r=12) + L(f'M{n(x - 8)} 12 Q{n(x)} 6 {n(x + 8)} 12', c, 4.4)
		+ (L(f'M{n(x - 52)} 28 l14 -24 M{n(x + 18)} 28 l14 -24', '#ffffff', 4, .75) if shine else ''))


def headphones(c='#ff6f91'):
	return L('M-90 6 C-104 -128 104 -128 90 6', INK, 17) + L('M-90 6 C-104 -128 104 -128 90 6', c, 10) + ''.join(R(x - 15, -18, 30, 56, c, INK, 3.6, r=13) + R(x - 7, -8, 9, 34, lt(c, .5), r=5) for x in (-90, 90))


def chefhat():
	return P('M-62 -74 C-104 -86 -100 -146 -56 -144 C-46 -178 34 -184 46 -148 C98 -154 104 -88 62 -74 Z', lin('#ffffff', '#e4e2f2'), INK, 3.8) + P('M-64 -92 C-24 -80 24 -80 64 -92 L62 -58 C24 -46 -24 -46 -62 -58 Z', '#ffffff', INK, 3.8) + L('M-24 -100 Q-30 -118 -24 -134 M22 -100 Q28 -118 24 -136', '#b9b4d0', 3)


def witchhat(c='#4b3a86', band='#f2b134'):
	return P('M-58 -72 C-46 -120 -30 -160 24 -206 C44 -214 58 -190 40 -184 C30 -176 46 -120 58 -72 Z', lin((0, lt(c, .15)), (1, c)), INK, 3.8) + P('M-128 -58 C-90 -92 90 -92 128 -58 C90 -38 -90 -38 -128 -58 Z', c, INK, 3.8) + P('M-59 -74 Q0 -56 59 -74 L55 -96 Q0 -80 -54 -96 Z', band, INK, 3.4)


def cap_(c='#e0484f', brim='#b8323a'):
	return P('M-80 -52 C-84 -128 84 -128 80 -52 Q0 -76 -80 -52 Z', lin((0, lt(c, .15)), (1, c)), INK, 3.8) + P('M-78 -54 Q0 -84 78 -54 C92 -40 60 -34 0 -46 C-60 -34 -92 -40 -78 -54 Z', brim, INK, 3.8) + C(0, -112, 6, brim, INK, 3)


def strawhat(c='#f0cf82', band='#e0484f'):
	return P('M-62 -66 C-62 -138 62 -138 62 -66 Z', lin((0, lt(c, .3)), (1, c)), INK, 3.8) + P('M-62 -70 Q0 -52 62 -70 V-88 Q0 -70 -62 -88 Z', band, INK, 3) + P('M-126 -58 C-80 -88 80 -88 126 -58 C80 -34 -80 -34 -126 -58 Z', c, INK, 3.8) + L('M-100 -58 Q0 -40 100 -58', dk(c, .25), 2.4)


def helmet(c='#f2b134', lamp=False):
	h = P('M-88 -36 C-94 -130 94 -130 88 -36 Q0 -58 -88 -36 Z', lin((0, lt(c, .35)), (1, c)), INK, 3.8) + P('M-14 -112 Q0 -118 14 -112 L18 -50 H-18 Z', dk(c, .1), INK, 3) + P('M-98 -34 Q0 -64 98 -34 Q100 -24 88 -26 Q0 -46 -88 -26 Q-100 -24 -98 -34 Z', c, INK, 3.8)
	return h + (R(-20, -82, 40, 28, '#5a4a6a', INK, 3.4, r=8) + C(0, -68, 10, '#fff6c9', INK, 3) if lamp else '')


def tophat(c='#3b3350', band='#e0484f'):
	return P('M-56 -66 L-62 -172 Q0 -188 62 -172 L56 -66 Z', lin(lt(c, .16), c, x2=1, y2=0), INK, 3.8) + P('M-57 -72 Q0 -54 57 -72 L58 -98 Q0 -80 -58 -98 Z', band, INK, 3) + P('M-100 -64 C-70 -88 70 -88 100 -64 C70 -42 -70 -42 -100 -64 Z', c, INK, 3.8)


def headband(c='#e0484f'):
	return P('M-86 -36 Q0 -72 86 -36 L85 -18 Q0 -54 -85 -18 Z', c, INK, 3.2) + M('r', [-8, 8, -8], P('M84 -30 L128 -44 L122 -26 L132 -10 L86 -20 Z', c, INK, 3.2), piv=(84, -26), cyc=2)


def ears(c='#8a5540', inner='#ffb3c1'):
	return ''.join(G(P('M-78 -62 L-80 -132 L-30 -100 Z', c, INK, 3.6) + P('M-70 -76 L-70 -114 L-44 -96 Z', inner), sx=k) for k in (-1, 1))


# --- things: 0,0 is the middle of their foot unless said

def pot(x, y, s=1, c='#e0484f', inside='#ffd48a', lid=False):
	b = P('M-92 -92 V-18 Q-92 0 -72 0 H72 Q92 0 92 -18 V-92 Z', lin(lt(c, .2), c, dk(c, .3), x2=1, y2=0), INK, 3.8) + P('M-92 -76 h-24 q-10 0 -10 10 q0 10 10 10 h24 Z M92 -76 h24 q10 0 10 10 q0 10 -10 10 h-24 Z', dk(c, .2), INK, 3.6)
	b += E(0, -92, 92, 20, dk(c, .35), INK, 3.8) + E(0, -90, 80, 14, inside) + P('M-74 -78 Q-78 -40 -70 -16', None, '#ffffff', 7, .45)
	return G(b, x, y, s)


def lid(x, y, s=1, c='#e0484f'):
	return G(P('M-94 0 C-90 -44 90 -44 94 0 Q0 18 -94 0 Z', lin((0, lt(c, .25)), (1, c)), INK, 3.8) + C(0, -40, 11, dk(c, .3), INK, 3.4) + L('M-60 -14 Q-40 -26 -16 -28', '#ffffff', 5, .6), x, y, s)


def bowl(x, y, s=1, c='#5b8fe0', inside='#fff1dc'):
	b = P('M-96 -74 C-90 -20 -50 0 -34 0 H34 C50 0 90 -20 96 -74 Z', lin(lt(c, .25), c, dk(c, .25), x2=1, y2=0), INK, 3.8) + E(0, -74, 96, 20, lt(c, .4), INK, 3.8) + E(0, -72, 82, 14, inside)
	return G(b + L('M-78 -48 Q-66 -22 -48 -12', '#ffffff', 6, .55), x, y, s)


def cup(x, y, s=1, c='#ff8f6b', inside='#7a4a35', handle=1):
	return G(L(f'M{26 * handle} -44 q{30 * handle} 2 {20 * handle} 24 q{-6 * handle} 8 {-24 * handle} 6', INK, 13) + L(f'M{26 * handle} -44 q{30 * handle} 2 {20 * handle} 24 q{-6 * handle} 8 {-24 * handle} 6', c, 6) + P('M-32 -62 L-26 -8 Q-24 0 -14 0 H14 Q24 0 26 -8 L32 -62 Z', lin(lt(c, .3), c, dk(c, .2), x2=1, y2=0), INK, 3.6) + E(0, -62, 32, 9, lt(c, .5), INK, 3.4) + E(0, -61, 25, 6, inside), x, y, s)


def hourglass(x, y, s=1):
	"""An hourglass, 100 high, whose sand runs down, then which turns over, once a loop."""
	glass, c, runs = 'M-24 -40 H24 C24 -14 5 -10 5 0 C5 10 24 14 24 40 H-24 C-24 14 -5 10 -5 0 C-5 -10 -24 -14 -24 -40 Z', '#ffb03f', [0, .8, 1]
	left = M('s', [(1, 1), (0, 0), (0, 0)], P('M0 0 C-5 -10 -19 -12 -21 -26 H21 C19 -12 5 -10 0 0 Z', c), times=runs, ease=False)
	fallen = M('s', [(1, 0), (1, 1), (1, 1)], P('M-22 40 C-20 28 -8 20 0 18 C8 20 20 28 22 40 Z', c), piv=(0, 40), times=runs, ease=False)
	caps = ''.join(R(-32, y_, 64, 11, '#a8643f', INK, 3.4, r=4) for y_ in (-50, 39))
	return G(M('r', [0, 0, 180], P(glass, '#dff3ff') + left + show(L('M0 0 V36', c, 3), (0, .8)) + fallen + P(glass, None, INK, 3.8) + caps, times=runs), x, y, s)


def flask(x, y, s=1, c='#58d0a8', level=.6):
	top = -20 - 60 * level
	w = 58 - 40 * level
	return G(P('M-14 -130 V-92 L-60 -14 Q-64 0 -48 0 H48 Q64 0 60 -14 L14 -92 V-130 Z', '#eafaff', None, 0, .55) + P(f'M{n(-w)} {n(top)} L-56 -14 Q-58 -4 -46 -4 H46 Q58 -4 56 -14 L{n(w)} {n(top)} Q0 {n(top + 10)} {n(-w)} {n(top)} Z', lin((0, lt(c, .4)), (1, c))) + P('M-14 -130 V-92 L-60 -14 Q-64 0 -48 0 H48 Q64 0 60 -14 L14 -92 V-130 Z', None, INK, 3.8) + R(-20, -138, 40, 12, '#ffffff', INK, 3.4, r=5) + L('M-34 -30 L-14 -66', '#ffffff', 5, .8), x, y, s)


def book(x, y, s=1, c='#e0484f', flap=True):
	"""An open book lying flat, a page turning."""
	b = P('M-104 -30 L-92 6 H92 L104 -30 Z', c, INK, 3.6) + P('M0 -26 C-30 -46 -76 -42 -98 -34 L-88 0 C-64 -8 -26 -10 0 4 Z', '#fffaf0', INK, 3.2) + P('M0 -26 C30 -46 76 -42 98 -34 L88 0 C64 -8 26 -10 0 4 Z', '#f3e8d8', INK, 3.2)
	b += L('M-80 -28 Q-46 -36 -16 -24 M-76 -18 Q-44 -26 -14 -13 M18 -24 Q46 -36 78 -28 M16 -13 Q44 -26 74 -18', '#b3a6c4', 2.6)
	page = P('M0 -26 C20 -62 60 -74 84 -66 L74 -32 C54 -38 20 -30 0 4 Z', '#ffffff', INK, 3)
	return G(b + (M('s', [(1, 1), (0, 1.5), (-1, 1), (-1, 1)], page, piv=(0, 0), times=[0, .25, .5, 1]) if flap else ''), x, y, s)


def laptop(x, y, s=1, c='#d9dcec', back=True, screen='#22264a', inner=''):
	"""Seen from behind (its lid) or from the front (its screen, 0,0 at the middle of the screen's foot)."""
	if back:
		return G(P('M-92 0 L-82 -108 Q-80 -116 -72 -116 H72 Q80 -116 82 -108 L92 0 Z', lin(lt(c, .3), dk(c, .12)), INK, 3.8) + C(0, -58, 13, '#ff8f6b') + R(-104, -4, 208, 12, dk(c, .12), INK, 3.4, r=5), x, y, s)
	return G(R(-104, -140, 208, 136, '#4a4668', INK, 3.8, r=9) + R(-94, -130, 188, 114, screen) + inner + P('M-110 -4 H110 L130 22 H-130 Z', c, INK, 3.6) + L('M-92 6 H92 M-98 14 H98', dk(c, .3), 3), x, y, s)


def gear(x, y, r, c='#b9bfd6', turns=1, k=9):
	d = ''
	for i in range(k):
		a = 2 * math.pi * i / k
		for q, w in ((r * .8, -.62), (r, -.36), (r, .36), (r * .8, .62)):
			b = a + w * math.pi / k * 1.2
			d += ('M' if not d else 'L') + f'{n(x + q * math.cos(b))} {n(y + q * math.sin(b))} '
	return spin(P(d + 'Z', lin(lt(c, .3), dk(c, .2)), INK, 3.6) + C(x, y, r * .48, dk(c, .22), INK, 3) + C(x, y, r * .2, lt(c, .5), INK, 3) + C(x, y - r * .34, r * .06, INK), x, y, turns)


def bulb(x, y, s=1, on=True):
	b = P('M0 -78 C44 -78 50 -30 26 -8 C20 0 20 8 20 12 H-20 C-20 8 -20 0 -26 -8 C-50 -30 -44 -78 0 -78 Z', lin('#fffbe0', '#ffd34f') if on else '#e6e4f0', INK, 3.8) + R(-18, 12, 36, 20, '#b9bfd6', INK, 3.4, r=5) + L('M-16 22 H16', INK, 2.4) + L('M-10 8 L-12 -24 L0 -12 L12 -24 L10 8', '#e58a2b', 3.4) + L('M-26 -52 Q-20 -64 -8 -66', '#ffffff', 5)
	return G(b, x, y, s)


def flower(x, y, s=1, c='#ff8fb0', mid='#ffd34f', stem=80, ph=0):
	pet = ''.join(G(E(0, -19, 11, 16, c, dk(c, .45), 2.6), r=i * 60) for i in range(6))
	return G(M('r', [-5, 5, -5], L(f'M0 0 Q6 {n(-stem / 2)} 0 {n(-stem)}', '#3f9a5c', 6) + P(f'M2 {n(-stem * .4)} q24 -22 34 -4 q-16 14 -34 4 Z', '#58b86e', '#2f6e48', 2.6) + G(pet + C(0, 0, 10, mid, dk(mid, .4), 2.6), 0, -stem), ph=ph), x, y, s)


def sprout(x, y, s=1, c='#5cc46c', sway=6, ph=0):
	return G(M('r', [-sway, sway, -sway], L('M0 0 Q-4 -30 0 -56', INK, 11) + L('M0 0 Q-4 -30 0 -56', c, 6) + P('M0 -54 C-14 -86 -56 -82 -62 -60 C-46 -40 -14 -40 0 -54 Z', c, INK, 3.4) + P('M0 -54 C10 -92 54 -92 64 -70 C50 -46 16 -40 0 -54 Z', lt(c, .25), INK, 3.4) + L('M-8 -58 Q-30 -68 -48 -62 M8 -60 Q30 -74 50 -70', dk(c, .3), 2.4), ph=ph), x, y, s)


def plate(x, y, rx=110, c='#ffffff'):
	return E(x, y + 5, rx, rx * .2, dk(c, .3), INK, 3.6) + E(x, y, rx, rx * .2, c, INK, 3.6) + E(x, y, rx * .72, rx * .13, dk(c, .1))


def wand(tip='#ffd34f'):
	return L('M0 6 L0 -64', INK, 11) + L('M0 6 L0 -64', '#8a5540', 5) + P(starpath(0, -74, 20), tip, INK, 3)


def star(x, y, r, c='#ffd34f', s=INK, w=3):
	return P(starpath(x, y, r), c, s, w)


# --- creatures: 0,0 between the feet, looking right unless seen from the front

def mug(x=0, y=0, s=1, kind='dot', gap=15, m='cat', blush=True):
	"""A creature's little face."""
	if kind == 'dot':
		e = lambda k: E(k * gap, 0, 6, 8, '#2d1b33') + C(k * gap - 2, -3.4, 2.6, '#ffffff') + C(k * gap + 2.4, 3, 1.4, '#ffffff')
		eye = show(e(-1) + e(1), (0, .7), (.75, 1)) + show(L(f'M{-gap - 6} 1 h12 M{gap - 6} 1 h12', INK, 3), (.7, .75))
	elif kind == 'happy':
		eye = L(f'M{-gap - 7} 3 q7 -10 14 0 M{gap - 7} 3 q7 -10 14 0', INK, 3.4)
	elif kind == 'closed':
		eye = L(f'M{-gap - 7} -1 q7 8 14 0 M{gap - 7} -1 q7 8 14 0', INK, 3.4)
	elif kind == 'tight':
		eye = L(f'M{-gap - 6} -6 l10 6 l-10 6 M{gap + 6} -6 l-10 6 l10 6', INK, 3.4)
	else:
		eye = C(-gap, 0, 8, '#ffffff', INK, 3) + C(gap, 0, 8, '#ffffff', INK, 3) + C(-gap + 2, 0, 3, INK) + C(gap + 2, 0, 3, INK)
	mo = {'cat': L('M-8 10 q4 6 8 0 q4 6 8 0', INK, 2.8), 'open': P('M-7 9 Q0 12 7 9 Q6 20 0 20 Q-6 20 -7 9 Z', '#c23b55', INK, 2.6), 'o': E(0, 14, 4, 5, '#c23b55', INK, 2.6), 'smile': L('M-6 10 q6 6 12 0', INK, 2.8), 'none': ''}[m]
	return G(eye + mo + (E(-gap - 11, 10, 6, 4, '#ff8f8f', o=.6) + E(gap + 11, 10, 6, 4, '#ff8f8f', o=.6) if blush else ''), x, y, s)


def cat(x, y, s=1, c='#f0a04b', sx=1, kind='dot', m='cat', belly='#fff1dc'):
	"""A sitting cat, tail waving."""
	tail = M('r', [-10, 14, -10], L('M34 -14 C74 -10 78 -50 62 -70', INK, 19) + L('M34 -14 C74 -10 78 -50 62 -70', c, 12), piv=(36, -14))
	b = tail + P('M-36 0 C-46 -40 -30 -70 0 -70 C30 -70 46 -40 36 0 Z', lin(lt(c, .1), dk(c, .12)), INK, 3.6) + P('M-16 0 C-22 -26 -12 -46 0 -46 C12 -46 22 -26 16 0 Z', belly) + E(-16, -2, 12, 8, belly, INK, 3) + E(16, -2, 12, 8, belly, INK, 3)
	h = P('M-46 -96 L-44 -138 L-18 -120 Q0 -126 18 -120 L44 -138 L46 -96 C46 -62 26 -54 0 -54 C-26 -54 -46 -62 -46 -96 Z', c, INK, 3.6) + P('M-38 -112 L-37 -126 L-26 -118 Z M38 -112 L37 -126 L26 -118 Z', '#ffb3c1') + L('M-8 -118 v10 M0 -120 v13 M8 -118 v10', dk(c, .35), 3.4) + mug(0, -88, 1, kind, 18, m)
	return G(b + M('r', [-3, 3, -3], h, piv=(0, -60)), x, y, s, sx=sx if sx != 1 else None)


def chick(x, y, s=1, c='#ffd95a', sx=1, kind='dot', hop=8, cyc=2, ph=0):
	b = L('M-9 -4 V4 M9 -4 V4', '#e88a2f', 5) + P('M-34 -34 C-36 -76 34 -78 34 -34 C34 -8 18 -2 0 -2 C-18 -2 -34 -8 -34 -34 Z', lin(lt(c, .4), c), INK, 3.6) + P('M-32 -34 q-16 8 -12 20 q14 0 20 -12 Z M32 -34 q16 8 12 20 q-14 0 -20 -12 Z', dk(c, .12), INK, 3) + mug(0, -44, .8, kind, 16, 'none') + P('M-8 -38 L0 -30 L8 -38 Q0 -44 -8 -38 Z', '#f08a3c', INK, 2.6) + L('M-2 -66 q-4 -10 4 -14 M2 -66 q6 -8 12 -6', INK, 3)
	return G(M('t', [0, -hop, 0], b, cyc=cyc, ph=ph) if hop else b, x, y, s, sx=sx if sx != 1 else None)


def bird(x, y, s=1, c='#5b8fe0', flap=4, belly='#fff1dc'):
	"""Flying to the right."""
	wing = lambda k: M('s', [(1, 1), (1, -.7), (1, 1)], P('M0 0 C-14 -40 -50 -66 -84 -66 C-74 -40 -50 -8 -22 6 Z', lin(lt(k, .2), k), INK, 3.6) + L('M-18 -8 Q-40 -30 -62 -50 M-26 -2 Q-44 -16 -64 -30', dk(k, .35), 2.6), piv=(-6, -8), cyc=flap)
	b = P('M-44 4 L-92 -10 L-84 8 L-96 24 L-46 16 Z', dk(c, .15), INK, 3.6) + P('M-52 10 C-40 -22 0 -30 26 -26 C56 -26 62 6 40 18 C14 34 -34 32 -52 10 Z', c, INK, 3.6) + P('M-30 18 C0 24 30 14 44 -4 C52 10 30 26 4 27 C-14 28 -26 24 -30 18 Z', belly) + P('M54 -10 L78 -2 L54 6 Z', '#f2a13c', INK, 3)
	return G(G(wing(dk(c, .2)), 8, -4) + b + E(36, -8, 5, 7, '#2d1b33') + C(34, -11, 2.2, '#ffffff') + E(26, 4, 6, 4, '#ff8f8f', o=.6) + wing(c), x, y, s)


def butterfly(x, y, s=1, c='#ff9d4f', cyc=5, ph=0):
	w = P('M0 0 C-10 -44 -60 -56 -64 -24 C-66 -6 -40 2 0 0 Z M0 2 C-30 2 -52 14 -44 34 C-34 50 -8 30 0 6 Z', lin(lt(c, .4), c), INK, 3.2) + C(-42, -24, 6, lt(c, .7)) + C(-30, 22, 4, lt(c, .7))
	return G(M('s', [(1, 1), (.25, 1), (1, 1)], w, cyc=cyc, ph=ph) + M('s', [(-1, 1), (-.25, 1), (-1, 1)], w, cyc=cyc, ph=ph) + L('M0 -14 V16', INK, 6) + L('M0 -14 q-4 -14 -12 -18 M0 -14 q4 -14 12 -18', INK, 2.4), x, y, s)


# --- sets used by several scenes

def kitchen(wall='#ffe9c7', y=430, out='day', window=(370, 60, 180, 160)):
	b = room(wall, '#c98a5c', y, window, out=out)
	t = ''.join(f'M0 {q} H600 ' for q in range(y - 130, y - 10, 40)) + ''.join(f'M{x} {y - 130 + 40 * (j % 2 == 0) * 0} V{y - 10} ' for j, x in enumerate(range(30, 600, 60)))
	b += R(0, y - 130, 600, 122, '#ffffff', o=.4) + L(t, dk(wall, .22), 2.4, .5) + R(0, y - 138, 600, 9, dk(wall, .16))
	b += R(24, 150, 210, 12, '#b9764c', INK, 3) + ''.join(R(x, 150 - h, 34, h, c, INK, 3, r=6) + R(x - 2, 144 - h, 38, 10, '#b9764c', INK, 2.6, r=3) for x, h, c in ((38, 46, '#ff9d7a'), (84, 60, '#8fd6b0'), (130, 40, '#ffd76e'), (176, 54, '#9cc4f5')))
	return b + L('M40 192 H220', '#8a5a44', 5) + ''.join(L(f'M{x} 192 V{226}', '#8a5a44', 4) + E(x, 238, 13, 15, c, INK, 3) for x, c in ((70, '#c9cbe0'), (120, '#b9764c'), (170, '#c9cbe0')))


def stage(c='#3a1f63', spots=((150, '#ff8fc4'), (450, '#7fd0ff')), floor=480):
	b = R(0, 0, 600, 600, lin(dk(c, .45), c, lt(c, .18))) + R(0, floor, 600, 600 - floor, lin(lt(c, .3), dk(c, .2)))
	for i, (x, k) in enumerate(spots):
		b += M('r', [-9, 9, -9], P(f'M{x - 14} -20 L{x + 14} -20 L{x + 130} 640 L{x - 130} 640 Z', lin((0, k, .75), (1, k, .08))), piv=(x, -20), ph=i * .37)
	return b


def lab(c='#24506b', y=440):
	b = R(0, 0, 600, y, lin(dk(c, .3), c)) + R(0, y, 600, 600 - y, dk(c, .4))
	for q in (130, 250):
		b += R(30, q, 540, 10, lt(c, .35), INK, 2.6)
		b += ''.join(G(flask(0, 0, .5, k, .5), x, q) for x, k in ((80 + q % 50, '#ff8fb0'), (170, '#ffd34f'), (430 + q % 60, '#8ee07a'), (530, '#8fb6ff')))
	return b + glow(300, 220, 260, '#8ff0ff', .35)


def library(c='#8a5540', y=460):
	b = R(0, 0, 600, 600, dk(c, .35))
	cols = ('#d9553f', '#5b8fe0', '#f2b134', '#58b58c', '#8f6bd1', '#f58fb0', '#fff1dc')
	for j, q in enumerate((20, 150, 280, 410)):
		x = 14
		i = j * 5
		while x < 580:
			w, h = 16 + (i * 7) % 14, 78 + (i * 13) % 30
			b += R(x, q + 116 - h, w, h, dk(cols[(i * 3 + j) % 7], .12), dk(c, .7), 2)
			x += w + (40 if i % 9 == 8 else 1)
			i += 1
		b += R(0, q + 116, 600, 13, lin(lt(c, .1), dk(c, .2)))
	return b + R(0, 0, 600, 600, '#2a1247', o=.28) + glow(300, 200, 300, '#ffd98a', .45) + (R(0, y, 600, 200, lin(c, dk(c, .3))) if y else '')


def city(kind='night', y=470):
	"""Rooftops under a sky, windows lit."""
	b = sky(kind, (470, 110, 40), stars=24 if kind == 'night' else 0)
	c = {'night': '#1c2458', 'sunset': '#6a3f7c', 'day': '#9cc0ea', 'dawn': '#a889c9'}[kind]
	for i in range(9):
		h, x = 120 + (i * 71) % 150, i * 70 - 10
		b += R(x, y - h, 72, h + 200, mix(c, '#7f86d8', (i % 3) * .1))
		if kind != 'day':
			b += P(' '.join(f'M{x + 12 + 18 * a} {y - h + 16 + 24 * d} h9 v12 h-9 Z' for a in range(3) for d in range(int(h / 26)) if (a * 5 + d * 3 + i) % 4 < 2), '#ffe08a', o=.85)
	return b


def field(kind='day', c='#7ccf74', y=430, clouds=((130, 150, 1), (440, 230, .8)), sun=(490, 90, 32)):
	return sky(kind, sun, clouds) + hills(y - 40, mix(c, '#8fc0e8', .45), 34, 40) + hills(y, c) + tufts(y + 20, dk(c, .25))


def ground(kind='day', c='#e8c58c', y=480, **kw):
	return sky(kind, **kw) + R(0, y, 600, 600 - y, lin(lt(c, .2), dk(c, .15))) + R(0, y, 600, 5, dk(c, .3), o=.5)

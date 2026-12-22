"""Writes the dark theme version of every illustration to ../ing_illu_v3_dark, with its gallery.html:
python -I dark.py
The background turns #0a0a0a; what the white one made visible is recolored, by what lies under each
part, hit-tested in Microsoft Edge: ink lines, dark shapes, floors, and white parts hiding others."""
import concurrent.futures, json, pathlib, re, subprocess, sys, tempfile

folder = pathlib.Path(__file__).parent
out = folder.parent / 'ing_illu_v3_dark'
EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
BG, LINE, FLOOR = '#0a0a0a', '#d8d4cc', '#2a2723'
# dark fills that would sink into the background, lifted wherever they are: hair, shoes, screens
LIFT = {'#4a3b32': '#80614c', '#33281f': '#5e4737', '#6b574a': '#a88870', '#2b2b2b': '#4b4f58', '#444444': '#5c616b',
	'#3d4246': '#5c616b', '#1f2a44': '#3d5080', '#2f3b5c': '#465a8c', '#2f5d3a': '#3f7d4e', '#4a3690': '#5f49b0', '#4a2e1a': '#80614c'}
TAG = re.compile(r'<([a-zA-Z]+)\b([^>]*?)(/?)>')

JS = r'''
const SHAPES = 'path,ellipse,circle,rect', result = {};
const rgb = c => { const m = c.match(/\d+/g); return m && c !== 'none' ? m.slice(0, 3).map(Number) : null; };
const dark = c => c && Math.max(...c) < 110, white = c => c && Math.min(...c) === 255, pale = c => c && Math.min(...c) > 195;
for (const [name, text] of Object.entries(DATA)) {
	document.body.innerHTML = text;
	const svg = document.querySelector('svg'), all = [...svg.querySelectorAll('*')], shapes = [...svg.querySelectorAll(SHAPES)];
	svg.pauseAnimations(); svg.setCurrentTime(0);
	const back = new Set([shapes[0]]), edits = [];
	// what is painted at a point, topmost first
	const stack = (x, y) => document.elementsFromPoint(x, y).filter(e => e !== svg && svg.contains(e));
	// `el`, an unfilled line, does not count: a tight squiggle is its own neighbor
	const onBack = (x, y, el) => { const s = stack(x, y).filter(e => e !== el); return s.length > 0 && back.has(s[0]); };
	const outline = (el, from, to, side) => {
		const m = el.getScreenCTM(), n = Math.max(6, Math.min(40, Math.round((to - from) / 6))), pts = [];
		const at = l => el.getPointAtLength(l).matrixTransform(m);
		for (let i = 0; i < n; i++) {
			const l = from + (to - from) * (i + .5) / n, p = at(l), q = at(Math.min(l + .5, to)), r = at(Math.max(l - .5, from));
			const d = Math.hypot(q.x - r.x, q.y - r.y) || 1;
			pts.push({x: p.x, y: p.y, nx: -(q.y - r.y) / d * side, ny: (q.x - r.x) / d * side});
		}
		return pts;
	};
	const inside = el => {
		const m = el.getScreenCTM(), b = el.getBBox(), pts = [];
		for (let i = 0; i < 12; i++) for (let j = 0; j < 12; j++) {
			const p = new DOMPoint(b.x + b.width * (i + .5) / 12, b.y + b.height * (j + .5) / 12);
			if (el.isPointInFill(p)) pts.push(p.matrixTransform(m));
		}
		return pts;
	};
	const info = shapes.slice(1).map(el => {
		const c = getComputedStyle(el), m = el.getScreenCTM(), r = el.getBoundingClientRect();
		return {el, i: all.indexOf(el), fill: rgb(c.fill), stroke: rgb(c.stroke), w: parseFloat(c.strokeWidth) * Math.hypot(m.a, m.b), r, len: el.getTotalLength()};
	});
	// share of the points where `el` lies straight on the background
	const bare = (el, pts) => pts.filter(p => { const s = stack(p.x, p.y), k = s.indexOf(el); return k >= 0 && back.has(s[k + 1]); }).length / (pts.length || 1);
	for (const s of info) {
		if (s.fill && !s.stroke && (white(s.fill) || pale(s.fill))) {
			const pts = inside(s.el);
			if (!pts.length || bare(s.el, pts) < .6) continue;
			// an object whose contour is drawn apart keeps its color
			const edge = outline(s.el, 0, s.len, 1);
			const inked = edge.filter(p => stack(p.x, p.y).some(e => { const c = getComputedStyle(e); return dark(rgb(c.stroke)) && !rgb(c.fill); })).length / edge.length;
			if (inked > .4) continue;
			if (white(s.fill)) { edits.push([s.i, 'fill', 'BG']); back.add(s.el); }
			else if (s.r.width > 90 && s.r.width > s.r.height * 2) { edits.push([s.i, 'fill', 'FLOOR']); back.add(s.el); }
		} else if (white(s.stroke) && !s.fill && bare(s.el, outline(s.el, 0, s.len, 1)) > .6) {
			edits.push([s.i, 'stroke', 'BG']); back.add(s.el);
		}
	}
	const lineOnBack = (s, from, to) => {
		const pts = outline(s.el, from, to, 1), gap = s.w / 2 + 2.5;
		const seen = pts.filter(p => stack(p.x, p.y)[0] === s.el);
		if (seen.length < pts.length * .3) return false;
		return seen.filter(p => onBack(p.x + p.nx * gap, p.y + p.ny * gap, !s.fill && s.el) && onBack(p.x - p.nx * gap, p.y - p.ny * gap, !s.fill && s.el)).length / seen.length > .5;
	};
	for (const s of info) {
		if (dark(s.fill) && s.len) {
			const pts = inside(s.el), top = pts.filter(p => stack(p.x, p.y)[0] === s.el);
			if (top.length && top.length > pts.length * .3 && bare(s.el, top) > .6 && Math.max(...s.fill) < 60)
				edits.push([s.i, 'fill', Math.min(s.r.width, s.r.height) < 16 ? 'LINE' : 'SHAPE']);
		}
		if (!dark(s.stroke) || (s.fill && s.r.width > 1 && s.r.height > 1 && inside(s.el).length && !(dark(s.fill) && s.el.tagName === 'path'))) continue;
		const d = s.el.tagName === 'path' && s.el.getAttribute('d');
		const parts = d ? d.split(/(?=M)/).filter(x => x.trim()) : [];
		if (parts.length < 2) { if (lineOnBack(s, 0, s.len)) edits.push([s.i, 'stroke', 'LINE']); continue; }
		const probe = s.el.cloneNode(), light = [], ink = [];
		let from = 0;
		for (const part of parts) {
			probe.setAttribute('d', part);
			const len = probe.getTotalLength();
			(lineOnBack(s, from, from + len) ? light : ink).push(part);
			from += len;
		}
		if (!light.length) continue;
		if (!ink.length) edits.push([s.i, 'stroke', 'LINE']);
		else edits.push([s.i, 'split', [ink.join(''), light.join('')]]);
	}
	result[name] = edits;
}
document.body.innerHTML = '';
const pre = document.createElement('pre'); pre.id = 'out'; pre.textContent = JSON.stringify(result); document.body.append(pre);
'''


def hit_test(texts):
	"""The edits each illustration needs: [element's index, attribute, color name]."""
	with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
		page = pathlib.Path(tmp) / 'page.html'
		page.write_text('<!doctype html><meta charset="utf-8"><style>body{margin:0}svg{display:block}</style><body><script>const DATA = '
			+ json.dumps(texts).replace('</', '<\\/') + ';' + JS + '</script></body>', encoding='utf-8')
		dom = subprocess.run([EDGE, '--headless=new', '--disable-gpu', f'--user-data-dir={tmp}/profile', '--window-size=900,900', '--dump-dom', page.as_uri()],
			capture_output=True, encoding='utf-8', timeout=300).stdout
	found = re.search(r'<pre id="out">(.*?)</pre>', dom, re.S)
	if not found:
		sys.exit('Edge returned no result: ' + dom[-300:])
	return json.loads(found[1])


def paint(tag, attr, value):
	"""`tag` with its attribute set."""
	if re.search(rf'\s{attr}="', tag):
		return re.sub(rf'(\s{attr}=")[^"]*"', rf'\g<1>{value}"', tag, count=1)
	return re.sub(r'^<[a-zA-Z]+', rf'\g<0> {attr}="{value}"', tag)


def darken(text, edits):
	"""The dark version of the SVG `text`."""
	colors = {'BG': BG, 'LINE': LINE, 'FLOOR': FLOOR, 'SHAPE': '#5a5e68'}
	todo = {}
	for i, attr, value in edits:
		todo.setdefault(i, []).append((attr, value))
	index = -2  # the <svg> itself, then its elements from 0

	def one(m):
		nonlocal index
		index += 1
		tag = m[0]
		if index == 0:
			return paint(tag, 'fill', BG)
		tag = re.sub(r'(\s(?:fill|stroke)=")(#[0-9a-f]{6})"', lambda c: f'{c[1]}{LIFT.get(c[2], c[2])}"', tag)
		for attr, value in sorted(todo.get(index, []), key=lambda e: e[0] == 'split'):
			if attr == 'split':
				tag = paint(tag, 'd', value[0]) + paint(paint(tag, 'd', value[1]), 'stroke', LINE)
			else:
				tag = paint(tag, attr, colors[value])
		return tag
	return TAG.sub(one, text)


if __name__ == '__main__':
	texts = {p.stem: p.read_text(encoding='utf-8') for p in sorted(folder.glob('*.svg'))}
	names = list(texts)
	with concurrent.futures.ThreadPoolExecutor(6) as pool:
		edits = {k: v for part in pool.map(hit_test, [{n: texts[n] for n in names[i::6]} for i in range(6)]) for k, v in part.items()}
	out.mkdir(exist_ok=True)
	for name in names:
		(out / f'{name}.svg').write_text(darken(texts[name], edits[name]), encoding='utf-8', newline='\n')
	for p in out.glob('*.svg'):
		if p.stem not in texts:
			print(f'not in ing_illu_v3: {p.name}')
	cards = ''.join(f'<figure style="margin:6px;text-align:center"><img src="{n}.svg" width="200" height="200"><figcaption style="font:12px sans-serif">{n}</figcaption></figure>' for n in names)
	(out / 'gallery.html').write_text(f'<!doctype html><meta charset="utf-8"><body style="background:{BG};color:#aaa"><div style="display:flex;flex-wrap:wrap">{cards}</div></body>', encoding='utf-8')
	print(f'{len(names)} written, {sum(map(len, edits.values()))} parts recolored')

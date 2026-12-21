"""Renders verbs' animations as cagentmon plays them (src/art.rs), to check them by eye:
python -I frames.py <out.png> <verb>... [--n 6] [--px 150]
One row per verb, n frames spread over one cycle, through Microsoft Edge."""
import pathlib, re, subprocess, sys, tempfile

folder = pathlib.Path(__file__).parent
EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
ANIM = re.compile(r'<g><animateTransform attributeName="transform" type="(\w+)" values="([^"]+)"(?: keyTimes="([^"]+)")? dur="([\d.]+)s" repeatCount="indefinite"/>')


def at(text, t):
	"""The SVG at `t` seconds: each animated part's <g> takes its transform then."""
	def part(m):
		values = [[float(x) for x in v.split()] for v in m[2].split(';')]
		times = [float(x) for x in m[3].split(';')] if m[3] else [i / (len(values) - 1) for i in range(len(values))]
		f = t % float(m[4]) / float(m[4])
		i = max(j for j in range(len(times) - 1) if times[j] <= f)
		span = times[i + 1] - times[i]
		k = (f - times[i]) / span if span else 0
		v = [a + (b - a) * k for a, b in zip(values[i], values[i + 1])]
		return f'<g transform="{m[1]}({" ".join(f"{x:g}" for x in v)})">'
	return ANIM.sub(part, text)


args = sys.argv[1:]
n, px = 6, 150
for flag in ('--n', '--px'):
	if flag in args:
		i = args.index(flag)
		if flag == '--n':
			n = int(args[i + 1])
		else:
			px = int(args[i + 1])
		del args[i:i + 2]
out, verbs = pathlib.Path(args[0]).resolve(), args[1:]
tmp = pathlib.Path(tempfile.mkdtemp())
rows = []
for verb in verbs:
	text = (folder / f'{verb}.svg').read_text(encoding='utf-8')
	m = ANIM.search(text)
	dur = float(m[4]) if m else 1
	cells = []
	for k in range(n):
		t = dur * k / n
		(tmp / f'{verb}-{k}.svg').write_text(at(text, t), encoding='utf-8')
		cells.append(f'<figure style="margin:2px;text-align:center"><img src="{verb}-{k}.svg" width="{px}" height="{px}" style="border:1px solid #ccc"><figcaption style="font:11px sans-serif">{verb} {t:.2f}s</figcaption></figure>')
	rows.append('<div style="display:flex">' + ''.join(cells) + '</div>')
(tmp / 'frames.html').write_text('<!doctype html><body style="margin:0;background:#fff">' + ''.join(rows) + '</body>', encoding='utf-8')
size = f'--window-size={n * (px + 6) + 4},{len(verbs) * (px + 26) + 4}'
subprocess.run([EDGE, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files',
	f'--screenshot={out}', size, (tmp / 'frames.html').as_uri()], capture_output=True)
print(out)

"""Three small charts for the PDF report, written as plain SVG (no plotting library).

Each function takes values already computed by the pipeline and returns SVG text.
build_pdfs.py calls them; nothing here calculates a result.
"""

INK, GREY, GRID = "#191919", "#666666", "#e3e3e3"
BLUE, RED = "#257de0", "#ec4647"
W = 760


def frame(height, title, parts):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{height}" viewBox="0 0 {W} {height}" '
            f'font-family="Segoe UI, Arial, sans-serif" font-size="13" fill="{INK}">'
            f'<text x="0" y="16" font-size="14" font-weight="600">{title}</text>' + "".join(parts) + "</svg>")


def text(x, y, s, anchor="start", fill=INK, size=13):
    return f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" fill="{fill}" font-size="{size}">{s}</text>'


def line(x1, y1, x2, y2, colour=GRID, width=1, dash=""):
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{colour}" '
            f'stroke-width="{width}"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")


def bars(title, rows):
    """Horizontal bars from a zero line: blue above zero, red below. rows = [(label, value)]."""
    left, right, top, step = 130, 70, 34, 32
    lo, hi = min(0, *(v for _, v in rows)), max(0, *(v for _, v in rows))
    x = lambda v: left + 60 + (v - lo) / (hi - lo) * (W - left - right - 60)  # noqa: E731
    out = [line(x(0), top - 4, x(0), top + step * len(rows), GREY)]
    for i, (label, v) in enumerate(rows):
        y = top + i * step
        out.append(f'<rect x="{min(x(0), x(v)):.1f}" y="{y + 4}" width="{abs(x(v) - x(0)):.1f}" height="20" '
                   f'fill="{BLUE if v >= 0 else RED}"/>')
        out.append(text(0, y + 19, label))
        out.append(text(x(v) + (6 if v >= 0 else -6), y + 19, f"{v:+.2f}", "start" if v >= 0 else "end"))
    return frame(top + step * len(rows) + 8, title, out)


def lines(title, xs, ys, lo, hi, ticks, y_min, y_max, x_labels, refs=(), split=None, y_fmt="{:.0f}", labels=()):
    """One line with a shaded interval. refs = [(value, name)] dashed reference lines.
    lo and hi may start with None where there is no interval.
    split = index where the forecast starts. labels = indexes that get their value written."""
    left, right, top, bottom, height = 48, 34, 34, 34, 270
    x = lambda i: left + i / (len(xs) - 1) * (W - left - right)  # noqa: E731
    y = lambda v: top + (y_max - v) / (y_max - y_min) * (height - top - bottom)  # noqa: E731
    out = []
    for t in ticks:
        out += [line(left, y(t), W - right, y(t)), text(left - 8, y(t) + 4, y_fmt.format(t), "end", GREY, 12)]
    band = [i for i in range(len(xs)) if lo[i] is not None]
    pts = [f"{x(i):.1f},{y(hi[i]):.1f}" for i in band] + [f"{x(i):.1f},{y(lo[i]):.1f}" for i in reversed(band)]
    out.append(f'<polygon points="{" ".join(pts)}" fill="{BLUE}" fill-opacity="0.15"/>')
    for v, name in refs:
        out += [line(left, y(v), W - right, y(v), GREY, 1.5, "6 4"), text(left + 6, y(v) + 15, name, fill=GREY, size=12)]
    out.append(f'<polyline points="{" ".join(f"{x(i):.1f},{y(v):.1f}" for i, v in enumerate(ys))}" fill="none" '
               f'stroke="{BLUE}" stroke-width="2" stroke-linejoin="round"/>')
    if split is not None:
        out += [line(x(split - 0.5), top, x(split - 0.5), height - bottom, GREY),
                text(x(split - 0.5) + 6, top + 10, "forecast", fill=GREY, size=12)]
    for i in labels:
        out.append(f'<circle cx="{x(i):.1f}" cy="{y(ys[i]):.1f}" r="4" fill="{BLUE}" stroke="white" stroke-width="2"/>')
        out.append(text(x(i) + (6 if i == 0 else 0), y(ys[i]) - 10, y_fmt.format(round(ys[i], 1) + 0.0), "start" if i == 0 else "middle"))
    for i, s in x_labels:
        out.append(text(x(i), height - 12, s, "middle", GREY, 12))
    return frame(height, title, out)

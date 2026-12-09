"""Generate docs/architecture.svg: index time, the indexes, and query time, in three lanes.

Laid out by hand; edit the coordinates below and rerun `python3 scripts/architecture_svg.py`.
Colours follow the reader's light or dark theme through a media query inside the SVG.
"""

from pathlib import Path
from xml.sax.saxutils import escape

W, H = 920, 412
BW, BH = 176, 58

STYLE = """
.box{fill:#ffffff;stroke:#d0d7de}.acc{stroke:#6d28d9;stroke-width:1.5}.dash{stroke-dasharray:4 3}
.t{fill:#1f2328;font:600 13px -apple-system,"Segoe UI",Helvetica,Arial,sans-serif}
.s{fill:#59636e;font:11px ui-monospace,"SF Mono",Menlo,Consolas,monospace}
.l{fill:#59636e;font:11.5px -apple-system,"Segoe UI",Helvetica,Arial,sans-serif}
.lane{fill:#8c959f;font:600 10.5px -apple-system,"Segoe UI",Helvetica,Arial,sans-serif;letter-spacing:.06em}
.lane,.l{paint-order:stroke;stroke:#ffffff;stroke-width:5px;stroke-linejoin:round}.rule{stroke:#e5e7eb}.w{fill:none;stroke:#8c959f;stroke-width:1.25}.ah{fill:#8c959f}
.wa{stroke:#6d28d9}.aha{fill:#6d28d9}
@media (prefers-color-scheme:dark){.box{fill:#161b22;stroke:#3d444d}.acc{stroke:#a78bfa}
.t{fill:#e6edf3}.s,.l{fill:#9198a1}.lane{fill:#6e7681}.lane,.l{stroke:#0d1117}.rule{stroke:#262c36}.w{stroke:#6e7681}
.ah{fill:#6e7681}.wa{stroke:#a78bfa}.aha{fill:#a78bfa}}
"""

LANES = [  # (label, y of the rule above the lane)
    ("INDEX TIME · DASHED = LOCAL LLM VIA OLLAMA", 0),
    ("INDEXES AND THE STREAM BACK TO THE UI", 150),
    ("QUERY TIME · ONE WEBSOCKET PER SECTION, UP TO 3 AT ONCE", 300),
]

# id: (x, y, title, subtitle, style)
BOXES = {
    "upload": (40, 52, "Upload", "files · raw emails", ""),
    "chunk": (260, 52, "Parse + chunk", "512 words · 64 overlap", ""),
    "extract": (480, 52, "Entity extraction", "LightRAG · qwen2.5:32b", "dash"),
    "bm25": (260, 202, "BM25 index", "Redis · RediSearch", ""),
    "graph": (480, 202, "Knowledge graph", "LightRAG + BGE-M3", "acc"),
    "ui": (700, 202, "Frontend", "Next.js · live tokens", ""),
    "request": (40, 352, "Section request", "1 of 8 BRD sections", ""),
    "fetch": (260, 352, "Hybrid fetch", "graph + BM25 · RRF 60", "acc"),
    "rerank": (480, 352, "Rerank", "bge-reranker · top 5", ""),
    "generate": (700, 352, "Generate", "7B prose · 32B tables", "dash"),
}

# (points, label, label x, label y, anchor, accent)
WIRES = [
    ([(216, 81), (260, 81)], "", 0, 0, "middle", False),
    ([(436, 81), (480, 81)], "", 0, 0, "middle", False),
    ([(348, 110), (348, 202)], "chunks", 356, 160, "start", False),
    ([(568, 110), (568, 202)], "entities + relations", 576, 160, "start", False),
    ([(216, 381), (260, 381)], "", 0, 0, "middle", False),
    ([(320, 260), (320, 352)], "", 0, 0, "middle", False),
    ([(568, 260), (568, 316), (400, 316), (400, 352)], "", 0, 0, "middle", False),
    ([(436, 381), (480, 381)], "", 0, 0, "middle", False),
    ([(656, 381), (700, 381)], "", 0, 0, "middle", False),
    ([(788, 352), (788, 260)], "token stream", 796, 310, "start", True),
]

def svg() -> str:
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
           'role="img" aria-label="BRD Agent architecture">',
           f"<style>{STYLE}</style>",
           '<defs><marker id="a" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="8" markerHeight="8" '
           'orient="auto"><path class="ah" d="M0 0L8 4L0 8z"/></marker>'
           '<marker id="aa" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="8" markerHeight="8" '
           'orient="auto"><path class="aha" d="M0 0L8 4L0 8z"/></marker></defs>']
    for _, y in LANES:
        if y:
            out.append(f'<line class="rule" x1="24" y1="{y}" x2="{W - 24}" y2="{y}"/>')
    for pts, label, lx, ly, anchor, acc in WIRES:
        d = " ".join(f"{x},{y}" for x, y in pts)
        out.append(f'<polyline class="w{" wa" if acc else ""}" points="{d}" '
                   f'marker-end="url(#{"aa" if acc else "a"})"/>')
        out.append(f'<text class="l" x="{lx}" y="{ly}" text-anchor="{anchor}">{escape(label)}</text>')
    for label, y in LANES:  # after the wires, so the label halo masks any wire crossing it
        out.append(f'<text class="lane" x="40" y="{y + 30}">{escape(label)}</text>')
    for x, y, title, sub, style in BOXES.values():
        assert len(title) <= 20 and len(sub) <= 23, (title, sub)  # fits a 176 px box
        assert len(title) <= 26 and len(sub) <= 26, (title, sub)  # fits a 196 px box
        out.append(f'<rect class="box {style}" x="{x}" y="{y}" width="{BW}" height="{BH}" rx="6"/>')
        out.append(f'<text class="t" x="{x + 14}" y="{y + 24}">{escape(title)}</text>')
        out.append(f'<text class="s" x="{x + 14}" y="{y + 43}">{escape(sub)}</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    Path(__file__).resolve().parent.parent.joinpath("docs/architecture.svg").write_text(svg())

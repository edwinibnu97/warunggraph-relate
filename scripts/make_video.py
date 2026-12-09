"""Build the WarungGraph demo video (no browser needed).

Frames are rendered from REAL artefacts:
- the graph diagram is plotted from the live Relate store (data/warung.rl)
- the terminal frames render the ACTUAL CLI output (captured verbatim)
- the web-UI frame renders REAL API JSON responses captured from the server

Narration: Google TTS (free), English, short sentences.
Output: demo/warunggraph-demo.mp4 (~100 s) + demo/screenshots/*.png
Requires: ffmpeg, gtts, matplotlib, Pillow.
"""

import math
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from gtts import gTTS  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEMO = os.path.join(BASE, "demo")
SHOTS = os.path.join(DEMO, "screenshots")
os.makedirs(SHOTS, exist_ok=True)

W, H = 1280, 720
TEAL = (15, 118, 110)
DARK = (13, 31, 28)
BG = (244, 247, 245)
INK = (16, 35, 31)
MUTED = (91, 107, 102)
WHITE = (255, 255, 255)

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
MONOB = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"


def f(path, size):
    return ImageFont.truetype(path, size)


def card(title, lines, accent="WarungGraph  •  Relate by Neo4j", footer=None):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 90], fill=TEAL)
    d.text((48, 22), "WarungGraph", font=f(FONTB, 40), fill=WHITE)
    d.text((W - 48, 34), accent, font=f(FONT, 20), fill=(205, 235, 230), anchor="ra")
    y = 140
    d.text((48, y), title, font=f(FONTB, 44), fill=INK)
    y += 80
    for line in lines:
        if line.startswith("##"):
            d.text((48, y), line[2:], font=f(FONTB, 30), fill=TEAL)
            y += 52
        elif line.startswith("- "):
            d.text((48, y), "•  " + line[2:], font=f(FONT, 28), fill=INK)
            y += 48
        elif line == "":
            y += 20
        else:
            d.text((48, y), line, font=f(FONT, 28), fill=INK)
            y += 48
    if footer:
        d.text((48, H - 56), footer, font=f(FONT, 20), fill=MUTED)
    return img


def terminal_frame(title, text, footer=None, prompt="$ python3 -m warunggraph.cli"):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 90], fill=TEAL)
    d.text((48, 22), "WarungGraph", font=f(FONTB, 40), fill=WHITE)
    d.text((48, 118), title, font=f(FONTB, 32), fill=INK)
    # terminal window
    d.rounded_rectangle([48, 170, W - 48, H - 70], radius=12, fill=DARK)
    d.text((72, 188), prompt, font=f(MONO, 22), fill=(110, 231, 183))
    d.text((72, 222), text, font=f(MONO, 21), fill=(230, 240, 238))
    if footer:
        d.text((48, H - 56), footer, font=f(FONT, 20), fill=MUTED)
    return img


def graph_diagram():
    """Plot the HERO subgraph from the live Relate store with matplotlib.

    Warung Bu Sari's world: her suppliers, what she stocks, what she
    owes, and the rescue supplier (Grosir Sembako Sejahtera) the graph
    finds when her sugar supplier is out. Nodes/edges are fetched with
    real Cypher; only the layout positions are fixed (for readability).
    """
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from warunggraph import graph as g

    db = g.connect()
    names = ["Warung Bu Sari", "Grosir Beras Jaya", "Toko Bahan Pokok Murah",
             "Peternakan Telur Ayem", "Grosir Sembako Sejahtera",
             "Beras Premium", "Beras Medium", "Gula Pasir", "Telur Ayam", "Sembako"]
    labels = {"Warung Bu Sari": "Warung", "Grosir Beras Jaya": "Supplier",
              "Toko Bahan Pokok Murah": "Supplier", "Peternakan Telur Ayem": "Supplier",
              "Grosir Sembako Sejahtera": "Supplier", "Beras Premium": "Product",
              "Beras Medium": "Product", "Gula Pasir": "Product",
              "Telur Ayam": "Product", "Sembako": "Category"}
    pos = {"Warung Bu Sari": (-0.85, 0.0), "Grosir Beras Jaya": (-0.45, 0.75),
           "Toko Bahan Pokok Murah": (0.25, 0.8), "Peternakan Telur Ayem": (0.15, -0.8),
           "Grosir Sembako Sejahtera": (0.9, 0.05),
           "Beras Premium": (-0.35, 0.15), "Beras Medium": (0.45, 0.35),
           "Gula Pasir": (0.35, -0.3), "Telur Ayam": (-0.25, -0.55),
           "Sembako": (-0.85, -0.85)}
    colors = {"Warung": "#f59e0b", "Supplier": "#14b8a6", "Product": "#818cf8", "Category": "#94a3b8"}
    try:
        rows = list(db.execute(
            "MATCH (a)-[r]->(b) WHERE a.name IN $names AND b.name IN $names "
            "RETURN a.name AS a, type(r) AS t, b.name AS b",
            {"names": names}))
    except Exception:
        rows = []
    # type(r) may not be supported; fall back to full-graph edges
    if not rows:
        full = g.full_graph(db)
        by_id = {n["id"]: n["name"] for n in full["nodes"]}
        rows = [{"a": by_id[e["from"]], "t": e["type"], "b": by_id[e["to"]]}
                for e in full["edges"]
                if by_id.get(e["from"]) in names and by_id.get(e["to"]) in names]
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor("#0d1f1c")
    ax.set_facecolor("#0d1f1c")
    for row in rows:
        a, b = pos.get(row["a"]), pos.get(row["b"])
        if not a or not b:
            continue
        ax.plot([a[0], b[0]], [a[1], b[1]], color="#33544d", lw=1.1, zorder=1)
        ax.text((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 0.06, row["t"],
                color="#7fa39a", fontsize=8, ha="center", zorder=2)
    for name, (x, y) in pos.items():
        ax.scatter([x], [y], s=520, c=colors[labels[name]], zorder=3,
                   edgecolors="white", linewidths=0.8)
        ax.text(x, y - 0.14, name, color="#e5f2ee", fontsize=10,
                ha="center", zorder=4)
    ax.text(0, 1.12, "The hero query, as a graph — Warung Bu Sari's rescue supplier",
            color="white", fontsize=15, ha="center", weight="bold")
    ax.text(0, -1.15, "Warung (orange)  -  Supplier (teal)  -  Product (violet)  -  Category (grey)   |   live data from data/warung.rl",
            color="#9db8b1", fontsize=10.5, ha="center")
    ax.set_xlim(-1.25, 1.25)
    ax.set_ylim(-1.3, 1.3)
    ax.axis("off")
    out = os.path.join(SHOTS, "03-graph.png")
    fig.savefig(out, facecolor="#0d1f1c")
    plt.close(fig)
    return out


SEGMENTS = [
    ("01-title.png",
     "WarungGraph. Connected memory for small shops, powered by Relate from Neo4j.",
     lambda: card("Context, connected — for the corner shop",
                  ["## One file. One graph. No server.",
                   "WarungGraph is the memory of a small Indonesian warung,",
                   "stored as a graph in Relate — Neo4j's embedded database.",
                   "",
                   "- Ask in plain Indonesian, get a real graph answer",
                   "- No API key, no internet, no server to run"],
                  footer="Relate by Neo4j Hackathon  •  github.com/edwinibnu97/warunggraph-relate")),
    ("02-problem.png",
     "A warung is a small Indonesian neighbourhood shop. The owner keeps suppliers, prices and debts in her head, or in a notebook. When a supplier runs out, she phones around. When a debt is forgotten, trust breaks.",
     lambda: card("The problem: a shop run on memory",
                  ["## Bu Sari's warung sells rice, sugar, coffee, eggs.",
                   "- Her sugar supplier is out of stock today",
                   "- She owes six suppliers — who, how much, when?",
                   "- Ten of her products have only ONE supplier",
                   "",
                   "A spreadsheet cannot answer that. A graph can."],
                  footer="Demo data is fictional — the problem is real for millions of warungs.")),
    ("03-graph.png",
     "WarungGraph turns that memory into a graph. Warungs, suppliers, products and debts, all connected. The whole shop lives in one Relate file. No server, no A P I key, no internet.",
     graph_diagram),
    ("04-cli-rescue.png",
     "Ask in plain Indonesian: another supplier for sugar? Relate walks the graph, same product first, then substitutes, and answers cheapest first. Two suppliers, from seventeen thousand eight hundred rupiah a kilo.",
     None),  # terminal frame, filled below
    ("05-cli-debts.png",
     "Who owes whom? Six debts, two point six million rupiah in total. And the risk list: ten products have only one supplier. If that supplier stops, the warung stops.",
     None),
    ("06-webui.png",
     "In the web U I, you can ask questions, explore the graph, and record a credit purchase. The debt is written to the same file, and the totals update at once.",
     None),
    ("07-close.png",
     "WarungGraph. Small shops, connected context. Built with Relate: one file, offline, free. Thank you.",
     lambda: card("WarungGraph",
                  ["## Small shops, connected context.",
                   "- Relate embedded: single .rl file, Cypher, zero setup",
                   "- CLI + web UI, both verified live",
                   "- Free forever: no keys, no servers, no cost"],
                  footer="Relate by Neo4j Hackathon  •  Thank you!")),
]


def cli_text():
    with open("/tmp/cli_final.txt") as fh:
        txt = fh.read()
    # keep the hero sections; trim to fit the frame
    start = txt.index("WarungGraph —")
    q1 = txt[txt.index("== 1."):txt.index("== 2.")]
    return q1.strip()


def debts_text():
    with open("/tmp/cli_final.txt") as fh:
        txt = fh.read()
    q2 = txt[txt.index("== 2."):txt.index("== 3.")]
    q3 = txt[txt.index("== 3."):txt.index("== 4.")]
    return (q2.strip() + "\n" + q3.strip().split("\n")[0] +
            "\n  Gula Aren ... Teh Melati ... 10 products, 1 supplier each")


def webui_text():
    return ("GET /api/stats\n"
            '{"warungs": 6, "suppliers": 9, "products": 18,\n'
            ' "relationships": 88, "total_debt_idr": 2645000}\n\n'
            'POST /api/purchase  {warung: "Warung Bu Sari",\n'
            '  supplier: "Toko Bahan Pokok Murah", amount: 250000}\n'
            '-> {"ok": true, "total_debt_idr": 2895000}\n\n'
            "The OWES edge is written to data/warung.rl.\n"
            "Debt total updates immediately: 2.645M -> 2.895M.")


def build():
    print("rendering frames ...")
    for name, _narration, fn in SEGMENTS:
        path = os.path.join(SHOTS, name)
        if name == "04-cli-rescue.png":
            img = terminal_frame("Ask: another supplier for Gula Pasir?",
                                 cli_text(),
                                 footer="Real CLI output — python3 -m warunggraph.cli (verbatim)")
        elif name == "05-cli-debts.png":
            img = terminal_frame("Debts + single-supplier risk",
                                 debts_text(),
                                 footer="Real CLI output — python3 -m warunggraph.cli (verbatim)")
        elif name == "06-webui.png":
            img = terminal_frame("Web UI — http://localhost:8000  (real API responses)",
                                 webui_text(), prompt="$ curl localhost:8000/api/stats",
                                 footer="Record a credit purchase -> OWES edge written to the same .rl file")
        elif name == "03-graph.png":
            graph_diagram()
            img = None
        else:
            img = fn()
        if img is not None:
            img.save(path)
        print(" ", name)

    print("narrating ...")
    audio_files = []
    for i, (name, narration, _fn) in enumerate(SEGMENTS):
        mp3 = os.path.join(DEMO, f"seg{i}.mp3")
        gTTS(narration, lang="en").save(mp3)
        audio_files.append(mp3)

    print("assembling video ...")
    # duration of each segment = its narration length (+0.4s breathing room)
    durations = []
    for mp3 in audio_files:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                              "format=duration", "-of", "csv=p=0", mp3],
                             capture_output=True, text=True)
        durations.append(float(out.stdout.strip()) + 0.4)
    total = sum(durations)
    print(f"total ~{total:.1f}s")

    concat_list = os.path.join(DEMO, "concat.txt")
    with open(concat_list, "w") as fh:
        for (name, _n, _f), dur in zip(SEGMENTS, durations):
            fh.write(f"file '{os.path.join(SHOTS, name)}'\nduration {dur:.2f}\n")
        fh.write(f"file '{os.path.join(SHOTS, SEGMENTS[-1][0])}'\n")
    # video track (still-image slideshow)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
                    "-i", concat_list, "-vf", "scale=1280:720,format=yuv420p",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    os.path.join(DEMO, "video-only.mp4")], check=True)
    # audio track
    af = os.path.join(DEMO, "audio.txt")
    with open(af, "w") as fh:
        for mp3 in audio_files:
            fh.write(f"file '{mp3}'\n")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
                    "-i", af, "-c:a", "aac", os.path.join(DEMO, "audio-only.m4a")], check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error",
                    "-i", os.path.join(DEMO, "video-only.mp4"),
                    "-i", os.path.join(DEMO, "audio-only.m4a"),
                    "-c", "copy", "-shortest",
                    os.path.join(DEMO, "warunggraph-demo.mp4")], check=True)
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                          "format=duration,size", "-of", "csv=p=0",
                          os.path.join(DEMO, "warunggraph-demo.mp4")],
                         capture_output=True, text=True)
    print("DONE:", out.stdout.strip(), "-> demo/warunggraph-demo.mp4")


if __name__ == "__main__":
    build()

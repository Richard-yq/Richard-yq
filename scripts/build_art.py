"""Generates assets/hero.svg and assets/stack.svg. Run: python scripts/build_art.py"""
import random
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"
BG, PANEL, LINE = "#070b14", "#0d1424", "#22304a"
INK, MUTED = "#eef4ff", "#8fa3c4"
CYAN, PINK, ORANGE, VIOLET = "#00f0ff", "#ff2e93", "#ff9a1f", "#8b5cff"
MONO = "ui-monospace,'SF Mono','Cascadia Code',Consolas,'DejaVu Sans Mono',monospace"
SANS = "'Segoe UI',-apple-system,'Helvetica Neue',Arial,sans-serif"
CALM = "@media (prefers-reduced-motion:reduce){*{animation:none!important}.anim{display:none}}"


def hero():
    """A downlink resource grid: 4 slots x 14 symbols, lit by a sweeping slot cursor."""
    random.seed(5)
    x0, y0, cols, rows, cw, rh, T = 40, 262, 56, 10, 20, 13, 7
    # Per slot: contiguous PRB allocations, each given to one UE.
    alloc = []
    for _ in range(4):
        cuts = sorted(random.sample(range(2, rows - 1), 2))
        ues = random.sample([CYAN, VIOLET, "#2f7bff"], 3)
        alloc.append([ues[sum(r >= c for c in cuts)] for r in range(rows)])
    css = [f"@keyframes lit{{0%{{opacity:1}}30%{{opacity:.38}}100%{{opacity:.24}}}}"
           f".c{{opacity:.6;animation:lit {T}s linear infinite both}}"]
    cells = []
    for c in range(cols):
        slot, sym = divmod(c, 14)
        css.append(f".c{c}{{animation-delay:{c / cols * T - T:.2f}s}}")
        col = []
        for r in range(rows):
            if slot == 0 and 2 <= sym <= 5 and 3 <= r <= 6:
                fill = INK                                   # SSB
            elif sym < 2:
                fill = PINK if random.random() < .7 else None  # PDCCH
            elif sym in (2, 11):
                fill = ORANGE if r % 2 == 0 else None        # DMRS
            else:
                fill = alloc[slot][r]                        # PDSCH
            if fill:
                col.append(f'<rect x="{x0 + c * cw + 1}" y="{y0 + r * rh + 1}" width="{cw - 2}" height="{rh - 2}" rx="2" fill="{fill}"/>')
        cells.append(f'<g class="c c{c}">{"".join(col)}</g>')
    w, h = cols * cw, rows * rh
    rings = "".join(
        f'<circle class="anim" cx="1000" cy="78" r="8" fill="none" stroke="{CYAN}" stroke-width="2">'
        f'<animate attributeName="r" values="8;150" dur="4s" begin="{-i}s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values=".9;0" dur="4s" begin="{-i}s" repeatCount="indefinite"/></circle>'
        for i in range(4))
    slots = "".join(f'<text x="{x0 + s * 280}" y="{y0 + h + 24}" class="m">slot {s}</text>' for s in range(4))
    key, kx = "", 560
    for name, color in (("SSB", INK), ("PDCCH", PINK), ("DMRS", ORANGE), ("PDSCH", CYAN)):
        key += f'<rect x="{kx}" y="236" width="11" height="11" rx="2" fill="{color}"/><text x="{kx + 18}" y="247" class="m">{name}</text>'
        kx += 92
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 440" role="img" aria-label="Richard: 5G open source, MAC layer and PHY layer. Animated 5G NR downlink resource grid.">
<style>.m{{font:14px {MONO};fill:{MUTED}}}{"".join(css)}{CALM}</style>
<defs><clipPath id="f"><rect width="1200" height="440" rx="18"/></clipPath>
<linearGradient id="s"><stop offset="0" stop-color="{CYAN}" stop-opacity="0"/><stop offset="1" stop-color="{CYAN}" stop-opacity=".45"/></linearGradient></defs>
<g clip-path="url(#f)"><rect width="1200" height="440" fill="{BG}"/>
{rings}
<g fill="none" stroke="{INK}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M1000 86 966 214M1000 86l34 128M990 122h20M982 154h36M973 188h54M990 122l28 32M1010 122l-28 32M982 154l45 34M1018 154l-45 34"/></g>
<circle cx="1000" cy="78" r="8" fill="{CYAN}"/>
<text x="40" y="66" style="font:20px {MONO};fill:{CYAN}">Salut, ça va? Je m'appelle</text>
<text x="35" y="148" style="font:800 88px {SANS};fill:{INK};letter-spacing:-2px">Richard</text>
<text x="40" y="194" style="font:600 25px {SANS};fill:{INK}">5G open source, from MAC to PHY</text>
<text x="40" y="247" class="m">NR downlink resource grid</text>{key}
{"".join(cells)}
<g class="anim"><animateTransform attributeName="transform" type="translate" values="0 0;{w} 0" dur="{T}s" repeatCount="indefinite"/>
<rect x="{x0 - 60}" y="{y0}" width="60" height="{h}" fill="url(#s)"/><rect x="{x0 - 1}" y="{y0 - 5}" width="3" height="{h + 10}" fill="{INK}"/></g>
{slots}<text x="1160" y="{y0 + h + 24}" text-anchor="end" class="m">time (OFDM symbols)</text>
</g></svg>'''


def stack():
    """A packet goes down the UE stack, over the air, and up the gNB stack."""
    layers = [("RRC", None), ("PDCP", None), ("RLC", None), ("MAC", VIOLET), ("PHY", PINK)]
    y0, step, bh, bw, lx, rx = 76, 60, 46, 300, 60, 840
    T, out = 6, []
    for side, x in (("UE", lx), ("gNB", rx)):
        out.append(f'<text x="{x}" y="50" style="font:700 24px {SANS};fill:{INK}">{side}</text>')
        for i, (name, color) in enumerate(layers):
            y = y0 + i * step
            at = (.04 + i * .08) if side == "UE" else (.90 - i * .08)
            out.append(f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="8" fill="{color or PANEL}" stroke="{color or LINE}" stroke-width="2"/>'
                       f'<rect class="anim" x="{x}" y="{y}" width="{bw}" height="{bh}" rx="8" fill="none" stroke="{CYAN}" stroke-width="4" opacity="0">'
                       f'<animate attributeName="opacity" values="0;0;1;0;0" keyTimes="0;{at - .03:.2f};{at:.2f};{at + .08:.2f};1" dur="{T}s" repeatCount="indefinite"/></rect>'
                       f'<text x="{x + 20}" y="{y + 31}" style="font:700 20px {MONO};fill:{INK}">{name}</text>')
    # Interfaces sit beside the gNB boundary they cut.
    for i, name in ((1, "F1"), (3, "FAPI / nFAPI")):
        y = y0 + i * step + bh + 7
        out.append(f'<path d="M{rx - 24} {y}H{rx + bw + 24}" stroke="{ORANGE}" stroke-width="2" stroke-dasharray="6 5"/>'
                   f'<text x="{rx - 34}" y="{y + 5}" text-anchor="end" style="font:15px {MONO};fill:{ORANGE}">{name}</text>')
    by = y0 + 4 * step + bh / 2
    wave = f"M{lx + bw + 14} {by}" + "".join(f"q15 {-26 if k % 2 else 26} 30 0" for k in range(15))
    out.append(f'<path d="{wave}" fill="none" stroke="{LINE}" stroke-width="3"/>'
               f'<path class="anim" d="{wave}" fill="none" stroke="{CYAN}" stroke-width="3" stroke-dasharray="70 800" stroke-linecap="round">'
               f'<animate attributeName="stroke-dashoffset" values="70;70;-560;-560" keyTimes="0;.38;.56;1" dur="{T}s" repeatCount="indefinite"/></path>'
               f'<text x="600" y="{by + 44}" text-anchor="middle" style="font:15px {MONO};fill:{MUTED}">NR-Uu air interface</text>')
    out.append(f'<text x="600" y="132" text-anchor="middle" style="font:700 30px {SANS};fill:{INK}">I work down here</text>'
               f'<text x="600" y="164" text-anchor="middle" style="font:18px {SANS};fill:{MUTED}">MAC layer and PHY layer</text>'
               f'<path d="M600 184v48m-10-11 10 11 10-11" fill="none" stroke="{CYAN}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 410" role="img" aria-label="Animated 5G NR protocol stack. A packet travels down the UE stack, over the air, and up the gNB stack. MAC and PHY are highlighted.">
<style>{CALM}</style><rect width="1200" height="410" rx="18" fill="{BG}"/>{"".join(out)}</svg>'''


for name, art in (("hero", hero), ("stack", stack)):
    (OUT / f"{name}.svg").write_text(art(), encoding="utf-8", newline="\n")

"""Gera as artes SVG do perfil (estilo streetwear noturno).

Uso: python tools/gerar_artes.py <pasta-das-fontes> assets [banner-do-bot.svg]
Precisa de: pip install fonttools
Fontes (Google Fonts, licenças livres), baixe para <pasta-das-fontes>:
  https://raw.githubusercontent.com/google/fonts/main/ofl/anton/Anton-Regular.ttf
  https://raw.githubusercontent.com/google/fonts/main/apache/permanentmarker/PermanentMarker-Regular.ttf
  https://raw.githubusercontent.com/google/fonts/main/ofl/spacemono/SpaceMono-Bold.ttf
Todo texto vira <path>, então o SVG fica igual em qualquer aparelho.
"""
import os
import random
import sys

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

FONTS, OUT = sys.argv[1], sys.argv[2]

YEL = "#FFD60A"   # amarelo fita de obra
INK = "#0A0A0A"   # preto
PAPER = "#EDEAE0"  # off-white


def num(x):
    s = f"{x:.1f}"
    return s[:-2] if s.endswith(".0") else s


class Font:
    def __init__(self, name):
        self.f = TTFont(os.path.join(FONTS, name))
        self.gs = self.f.getGlyphSet()
        self.cmap = self.f.getBestCmap()
        self.upm = self.f["head"].unitsPerEm
        self.hmtx = self.f["hmtx"]

    def _glyph(self, ch):
        g = self.cmap.get(ord(ch))
        if g is None:
            raise ValueError(f"fonte sem o caractere {ch!r}")
        return g

    def width(self, text, size, tracking=0.0):
        s = size / self.upm
        return sum(self.hmtx[self._glyph(c)][0] * s + tracking for c in text) - (tracking if text else 0)

    def path(self, text, size, x, y, anchor="start", tracking=0.0):
        w = self.width(text, size, tracking)
        if anchor == "middle":
            x -= w / 2
        elif anchor == "end":
            x -= w
        s = size / self.upm
        pen = SVGPathPen(self.gs, ntos=num)
        cx = x
        for c in text:
            g = self._glyph(c)
            self.gs[g].draw(TransformPen(pen, (s, 0, 0, -s, cx, y)))
            cx += self.hmtx[g][0] * s + tracking
        return pen.getCommands(), w


ANTON = Font("Anton-Regular.ttf")
MARKER = Font("PermanentMarker-Regular.ttf")
MONO = Font("SpaceMono-Bold.ttf")

# Morcego genérico (desenho próprio), centrado em 0,0, ~44px de envergadura
BAT = ("M0,-3 C1.5,-6 3,-6.5 3.5,-4.5 L5.5,-7 C11,-3.5 17,-6 22,-11 C19.5,-4 21,1 20,5.5 "
       "C17,2.5 14,3 12,6.5 C10,3.5 7,3.5 5,5.5 C3,4 1.2,5 0,8.5 C-1.2,5 -3,4 -5,5.5 "
       "C-7,3.5 -10,3.5 -12,6.5 C-14,3 -17,2.5 -20,5.5 C-21,1 -19.5,-4 -22,-11 "
       "C-17,-6 -11,-3.5 -5.5,-7 L-3.5,-4.5 C-3,-6.5 -1.5,-6 0,-3 Z")


def defs_common():
    return f"""
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#06070B"/>
    <stop offset="0.65" stop-color="#121521"/>
    <stop offset="1" stop-color="#2A2416"/>
  </linearGradient>
  <linearGradient id="beam" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="-460">
    <stop offset="0" stop-color="#FFF3B0" stop-opacity="0.34"/>
    <stop offset="1" stop-color="#FFF3B0" stop-opacity="0"/>
  </linearGradient>
  <radialGradient id="moonglow">
    <stop offset="0.55" stop-color="#F3EBC8" stop-opacity="0.35"/>
    <stop offset="1" stop-color="#F3EBC8" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="wallshade" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#000" stop-opacity=".5"/>
    <stop offset=".5" stop-color="#000" stop-opacity="0"/>
    <stop offset="1" stop-color="#000" stop-opacity=".5"/>
  </linearGradient>
  <filter id="blur6" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="6"/></filter>
  <filter id="blur14" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="14"/></filter>
  <filter id="spray" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="3"/></filter>
  <pattern id="hazard" width="28" height="28" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
    <rect width="28" height="28" fill="{YEL}"/><rect width="14" height="28" fill="{INK}"/>
  </pattern>"""


STYLE = """
  <style>
    .f1 { animation: f1 3.7s infinite steps(1); }
    .f2 { animation: f2 5.3s infinite steps(1); }
    .f3 { animation: f3 7.1s infinite steps(1); }
    @keyframes f1 { 0%,100% {opacity:.9} 42% {opacity:.15} 47% {opacity:.9} 49% {opacity:.2} 53% {opacity:.9} }
    @keyframes f2 { 0%,100% {opacity:.85} 70% {opacity:.05} 86% {opacity:.85} }
    @keyframes f3 { 0%,100% {opacity:0} 20% {opacity:.9} 61% {opacity:0} }
  </style>"""


def skyline(rng, width, ground, far_h, near_h, windows=True):
    """Duas camadas de prédios góticos + janelas acesas."""
    far, near, wins = [], [], []
    x = -10
    while x < width + 10:
        w = rng.randint(34, 86)
        h = rng.randint(*far_h)
        top = ground - h
        far.append(f"M{x},{ground}V{top}H{x + w}V{ground}Z")
        if rng.random() < 0.45:
            far.append(f"M{x + 4},{top}L{x + w / 2},{top - rng.randint(18, 46)}L{x + w - 4},{top}Z")
        x += w + rng.randint(-6, 4)
    x = -10
    while x < width + 10:
        w = rng.randint(42, 120)
        h = rng.randint(*near_h)
        top = ground - h
        kind = rng.random()
        d = f"M{x},{ground}V{top}"
        if kind < 0.28:  # torre escalonada com agulha
            s = w * 0.18
            d += (f"H{x + s}V{top - 14}H{x + 2 * s}V{top - 28}H{x + w / 2 - 2}V{top - 70}"
                  f"H{x + w / 2 + 2}V{top - 28}H{x + w - 2 * s}V{top - 14}H{x + w - s}V{top}H{x + w}")
        elif kind < 0.5:  # telhado gótico pontudo
            d += f"L{x + w / 2},{top - rng.randint(24, 56)}L{x + w},{top}"
        elif kind < 0.62:  # antena
            d += f"H{x + w * 0.7}V{top - 40}H{x + w * 0.7 + 2}V{top}H{x + w}"
        else:
            d += f"H{x + w}"
        d += f"V{ground}Z"
        near.append(d)
        if windows:
            for wy in range(int(top) + 10, ground - 12, 13):
                for wx in range(int(x) + 7, int(x + w) - 8, 11):
                    if rng.random() < 0.13:
                        cls = rng.choice(["", "", "", "", "f1", "f2", "f3"])
                        op = rng.choice(["0.9", "0.75", "0.55"])
                        c = rng.choice([YEL, YEL, "#F5C84C", "#FFE9A3"])
                        wins.append(f'<rect x="{wx}" y="{wy}" width="4" height="6" fill="{c}" opacity="{op}"'
                                    + (f' class="{cls}"' if cls else "") + "/>")
        x += w + rng.randint(-8, 2)
    return ("<path d=\"" + "".join(far) + "\" fill=\"#161A26\"/>",
            "<path d=\"" + "".join(near) + "\" fill=\"#07080B\"/>",
            "\n    ".join(wins))


def rain(rng, width, height, n, opacity):
    dx, dy = -height / 3, height
    lines = []
    for _ in range(n):
        x = rng.uniform(-200, width + 300)
        y = rng.uniform(0, height)
        ln = rng.uniform(10, 22)
        seg = f"M{num(x)},{num(y)}l{num(-ln / 3)},{num(ln)}"
        lines.append(seg + f"M{num(x - dx)},{num(y - dy)}l{num(-ln / 3)},{num(ln)}")
    return (f'<g opacity="{opacity}"><path d="{"".join(lines)}" stroke="#A9B4C8" stroke-width="1.1" stroke-linecap="round"/>'
            f'<animateTransform attributeName="transform" type="translate" from="0 0" to="{num(dx)} {num(dy)}" '
            f'dur="1.3s" repeatCount="indefinite"/></g>')


def beams(points):
    out = []
    for (bx, by, a, b, dur) in points:
        out.append(f'<g transform="translate({bx} {by})"><g>'
                   f'<path d="M-3,0 L-34,-460 L34,-460 L3,0 Z" fill="url(#beam)"/>'
                   f'<animateTransform attributeName="transform" type="rotate" values="{a};{b};{a}" '
                   f'dur="{dur}s" repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"/>'
                   f'</g></g>')
    return "\n  ".join(out)


def bats(specs):
    out = []
    for (path, dur, begin, scale) in specs:
        out.append(f'<g><g transform="scale({scale})"><path d="{BAT}" fill="#050507">'
                   f'<animateTransform attributeName="transform" type="scale" values="1 1;1 .45;1 1" dur=".28s" repeatCount="indefinite"/>'
                   f'</path></g><animateMotion path="{path}" dur="{dur}s" begin="{begin}s" repeatCount="indefinite"/></g>')
    return "\n  ".join(out)


def barcode(rng, x, y, w, h):
    bars, cx = [], x
    while cx < x + w:
        bw = rng.choice([1, 1, 2, 3])
        if rng.random() < 0.6:
            bars.append(f"M{cx},{y}h{bw}v{h}h-{bw}Z")
        cx += bw + rng.choice([1, 2])
    return f'<path d="{"".join(bars)}" fill="{PAPER}" opacity="0.8"/>'


def tape_scroller(y, height, phrase, size, width, angle, speed=55):
    pd, pw = ANTON.path(phrase, size, 0, y + height / 2 + size * 0.36, tracking=1.5)
    reps = int((width + 200) // pw) + 2
    uses = "".join(f'<use href="#tp" x="{num(i * pw)}"/>' for i in range(reps))
    return f"""<g transform="rotate({angle} {width / 2} {y + height / 2})">
    <rect x="-60" y="{y}" width="{width + 120}" height="{height}" fill="{YEL}"/>
    <rect x="-60" y="{y + 3}" width="{width + 120}" height="2" fill="{INK}"/>
    <rect x="-60" y="{y + height - 5}" width="{width + 120}" height="2" fill="{INK}"/>
    <defs><path id="tp" d="{pd}" fill="{INK}"/></defs>
    <g>{uses}<animateTransform attributeName="transform" type="translate" from="0 0" to="{num(-pw)} 0" dur="{num(pw / speed)}s" repeatCount="indefinite"/></g>
  </g>"""


def header():
    W, H = 1200, 470
    rng = random.Random(2016)
    far, near, wins = skyline(rng, W, 438, (70, 150), (40, 168))
    title, tw = ANTON.path("JOÃO GABRIEL", 132, 58, 222, tracking=2)
    stick, sw = ANTON.path("DEV FULL STACK // CRIA DO RIO", 25, 84, 279, tracking=1.2)
    tag, tgw = MARKER.path("jgsantosx", 66, 0, 0)
    est, _ = MONO.path("EST. 2016 // RIO DE JANEIRO - RJ", 14, 60, 54, tracking=1)
    drop, _ = MONO.path("DROP 2026 · VOL. 01", 14, 1140, 54, anchor="end", tracking=1)
    tagx, tagy = 700, 392
    drips = []
    for i, (dxp, ln, d) in enumerate([(0.08, 26, 0.2), (0.31, 40, 0.9), (0.55, 18, 0.5), (0.78, 34, 1.4), (0.93, 22, 0.7)]):
        x0 = num(dxp * tgw)
        drips.append(f'<path d="M{x0},6 v{ln}" stroke="{YEL}" stroke-width="3.2" stroke-linecap="round" '
                     f'stroke-dasharray="{ln}" stroke-dashoffset="{ln}">'
                     f'<animate attributeName="stroke-dashoffset" from="{ln}" to="0" begin="{d}s" dur="2.6s" fill="freeze"/></path>')
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img">
  <title>JOÃO GABRIEL // dev full stack, cria do Rio</title>
  <defs>{defs_common()}
  </defs>{STYLE}
  <rect width="{W}" height="{H}" fill="url(#sky)"/>
  <circle cx="930" cy="150" r="120" fill="url(#moonglow)"/>
  <circle cx="930" cy="150" r="64" fill="#EFE7C6"/>
  <circle cx="905" cy="132" r="11" fill="#D9CFA8" opacity=".6"/><circle cx="950" cy="172" r="16" fill="#D9CFA8" opacity=".45"/><circle cx="952" cy="122" r="6" fill="#D9CFA8" opacity=".5"/>
  <g filter="url(#blur14)" fill="#2B3142" opacity=".75">
    <ellipse cx="860" cy="196" rx="150" ry="16"/><ellipse cx="300" cy="110" rx="220" ry="18"/><ellipse cx="1120" cy="92" rx="160" ry="14"/>
    <animateTransform attributeName="transform" type="translate" values="0 0;-60 0;0 0" dur="40s" repeatCount="indefinite"/>
  </g>
  {bats([("M1260,90 C1100,150 980,60 860,130 S600,40 -60,110", 14, 0, 0.9),
         ("M1280,170 C1120,100 1000,190 880,120 S520,200 -80,80", 18, 3, 0.6),
         ("M1250,40 C1050,90 900,20 700,70 S300,10 -60,60", 23, 8, 0.45)])}
  {far}
  {beams([(270, 330, -20, 16, 9), (1060, 340, 18, -14, 11)])}
  {near}
  <g>
    {wins}
  </g>
  <g>
    <rect x="652" y="318" width="372" height="122" fill="#0C0E13"/>
    <rect x="644" y="312" width="388" height="8" fill="#07080B"/>
    <rect x="690" y="290" width="34" height="22" fill="#07080B"/><rect x="694" y="282" width="26" height="8" fill="#07080B"/>
    <path d="{''.join(f'M652,{y}H1024' for y in range(330, 438, 12))}" stroke="#14171E" stroke-width="1"/>
    <rect x="652" y="318" width="372" height="122" fill="url(#wallshade)"/>
  </g>
  <g transform="translate({tagx} {tagy}) rotate(-7)">
    <path d="{tag}" fill="{YEL}" filter="url(#spray)" opacity=".45"/>
    <path d="{tag}" fill="{YEL}"/>
    {''.join(drips)}
  </g>
  {rain(rng, W, H, 170, 0.16)}
  <path d="{title}" fill="{YEL}" transform="translate(6 6)"/>
  <path d="{title}" fill="{PAPER}"/>
  <g transform="rotate(-3 70 262)">
    <rect x="68" y="248" width="{num(sw + 32)}" height="42" fill="{YEL}"/>
    <path d="{stick}" fill="{INK}"/>
    <rect x="{num(sw + 76)}" y="240" width="38" height="14" fill="{PAPER}" opacity=".55" transform="rotate(28 {num(sw + 95)} 247)"/>
  </g>
  <path d="{est}" fill="{YEL}"/>
  <path d="{drop}" fill="{PAPER}" opacity=".85"/>
  {barcode(rng, 1040, 64, 100, 18)}
  {tape_scroller(428, 38, "SE REPETE, EU AUTOMATIZO  ///  A CIDADE DORME, O CÓDIGO NÃO  ///  TRAINEE FULL STACK  ///  RIO DE JANEIRO  ///  ", 21, W, -1.3)}
</svg>
"""
    return svg


def section_tape(num_label, text, angle):
    W, H = 1200, 84
    t, tw = ANTON.path(text, 32, W / 2, 55, anchor="middle", tracking=2.5)
    lab, _ = MONO.path(num_label, 13, 188, 48, tracking=1)
    lab2, _ = MONO.path("///", 13, 1012, 48, anchor="end", tracking=1)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img">
  <title>{text}</title>
  <defs>{defs_common()}
  </defs>
  <g transform="rotate({angle} {W / 2} {H / 2})">
    <rect x="-40" y="17" width="{W + 80}" height="50" fill="{YEL}"/>
    <rect x="-40" y="17" width="200" height="50" fill="url(#hazard)"/>
    <rect x="{W - 160}" y="17" width="200" height="50" fill="url(#hazard)"/>
    <rect x="-40" y="20" width="{W + 80}" height="2" fill="{INK}"/>
    <rect x="-40" y="62" width="{W + 80}" height="2" fill="{INK}"/>
    <path d="{lab}" fill="{INK}"/>
    <path d="{lab2}" fill="{INK}" transform="translate(0 0)"/>
    <path d="{t}" fill="{INK}"/>
  </g>
</svg>
"""


def footer():
    W, H = 1200, 300
    rng = random.Random(1939)
    far, near, wins = skyline(rng, W, 262, (60, 120), (40, 140))
    l1, _ = ANTON.path("A CIDADE DORME.", 58, W / 2, 92, anchor="middle", tracking=3)
    l2, _ = ANTON.path("O CÓDIGO NÃO.", 58, W / 2, 158, anchor="middle", tracking=3)
    sig, _ = MONO.path("FEITO NO RIO DE JANEIRO // JGSANTOSX // 2026", 13, W / 2, 288, anchor="middle", tracking=2)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img">
  <title>A cidade dorme. O código não.</title>
  <defs>{defs_common()}
  </defs>{STYLE}
  <rect width="{W}" height="{H}" fill="url(#sky)"/>
  {bats([("M1260,60 C1000,120 800,30 600,80 S200,20 -60,70", 16, 1, 0.7)])}
  {far}
  {beams([(180, 200, -14, 18, 10), (1010, 210, 16, -18, 12)])}
  {near}
  <g>
    {wins}
  </g>
  {rain(rng, W, H, 110, 0.14)}
  <path d="{l1}" fill="{YEL}" transform="translate(4 4)"/>
  <path d="{l1}" fill="{PAPER}"/>
  <path d="{l2}" fill="{INK}" transform="translate(4 4)"/>
  <path d="{l2}" fill="{YEL}"/>
  <rect y="262" width="{W}" height="{H - 262}" fill="{INK}"/>
  <rect y="262" width="{W}" height="6" fill="url(#hazard)"/>
  <path d="{sig}" fill="{PAPER}" opacity=".7"/>
</svg>
"""


def phone(x, y, w, h, angle):
    """Celular com um alerta de exemplo do bot no Telegram."""
    pad = 16
    bx, bw = x + pad, w - 2 * pad
    parts = [f'<g transform="rotate({angle} {x + w / 2} {y + h / 2})">',
             f'<rect x="{x - 10}" y="{y - 10}" width="{w + 20}" height="{h + 20}" rx="36" fill="#1B1D24" stroke="#33363F" stroke-width="2"/>',
             f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="26" fill="#0E1621"/>',
             f'<rect x="{x}" y="{y}" width="{w}" height="54" rx="26" fill="#17212B"/><rect x="{x}" y="{y + 30}" width="{w}" height="24" fill="#17212B"/>',
             f'<circle cx="{x + 34}" cy="{y + 28}" r="14" fill="{YEL}"/>']
    d, _ = ANTON.path("B", 16, x + 34, y + 34, anchor="middle")
    parts.append(f'<path d="{d}" fill="{INK}"/>')
    d, _ = MONO.path("Bot de Concursos", 13, x + 56, y + 26)
    parts.append(f'<path d="{d}" fill="{PAPER}"/>')
    d, _ = MONO.path("bot", 10, x + 56, y + 41)
    parts.append(f'<path d="{d}" fill="#7D8B99"/>')
    top = y + 72
    lines = [
        ("NOVA OPORTUNIDADE!", YEL, 13),
        ("", None, 0),
        ("Concurso Exemplo - Analista TI", PAPER, 11),
        ("Banca: Fundação Exemplo", "#AEB9C4", 11),
        ("Salário Base: R$ 6.500,00", PAPER, 11),
        ("", None, 0),
        ("Início: 05/01   Fim: 30/01", "#AEB9C4", 11),
        ("Prova: 15/03", "#AEB9C4", 11),
        ("", None, 0),
        ("Benefícios: VA + plano de saúde", "#AEB9C4", 11),
        ("", None, 0),
        ("Resumo: vaga de TI no RJ, nível", PAPER, 11),
        ("superior, inscrições abertas.", PAPER, 11),
    ]
    bubble_h = 26 + sum(17 if t else 8 for t, _, _ in lines)
    parts.append(f'<rect x="{bx}" y="{top}" width="{bw}" height="{bubble_h}" rx="12" fill="#182533"/>')
    cy = top + 24
    for text, color, size in lines:
        if not text:
            cy += 8
            continue
        d, _ = MONO.path(text, size, bx + 12, cy)
        parts.append(f'<path d="{d}" fill="{color}"/>')
        cy += 17
    by = top + bubble_h + 8
    for label in ("Inscrever-se na Banca", "Abrir Painel de Controle"):
        parts.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="32" rx="9" fill="#22303F"/>')
        d, _ = MONO.path(label, 11.5, bx + bw / 2, by + 20, anchor="middle")
        parts.append(f'<path d="{d}" fill="#6AB3F3"/>')
        by += 38
    parts.append("</g>")
    return "\n  ".join(parts)


def chips(items, x, y, size=15):
    """Etapas do fluxo como etiquetas amarelas ligadas por setas."""
    out, cx = [], x
    for i, text in enumerate(items):
        d, w = ANTON.path(text, size, cx + 12, y + size + 6, tracking=1)
        out.append(f'<rect x="{num(cx)}" y="{y}" width="{num(w + 24)}" height="{size + 16}" fill="{YEL}"/>')
        out.append(f'<path d="{d}" fill="{INK}"/>')
        cx += w + 24
        if i < len(items) - 1:
            mid = y + (size + 16) / 2
            out.append(f'<path d="M{num(cx + 5)},{num(mid)}h14m-6,-6l6,6l-6,6" stroke="{PAPER}" stroke-width="2.5" fill="none"/>')
            cx += 26
    return "\n  ".join(out), cx - x


def destaque():
    W, H = 1200, 600
    rng = random.Random(4004)
    far, near, wins = skyline(rng, W, 600, (50, 110), (30, 110))
    t1, _ = ANTON.path("BOT DE", 96, 60, 205, tracking=2)
    t2, _ = ANTON.path("CONCURSOS", 96, 60, 305, tracking=2)
    sub1, _ = MONO.path("Caça concurso e vaga no RJ, lê o edital", 17, 62, 352)
    sub2, _ = MONO.path("com IA e me avisa no Telegram.", 17, 62, 378)
    flow1, _ = chips(["COLETA", "FILTRA", "IA LÊ O EDITAL", "AVISA NO TELEGRAM"], 60, 412)
    stack, _ = MONO.path("PYTHON · GEMINI · TELEGRAM BOT API · POSTGRESQL · RENDER", 12.5, 62, 482, tracking=1)
    tag, tw = ANTON.path("DESTAQUE // DROP #001", 22, 78, 98, tracking=2)
    ex, _ = MONO.path("EXEMPLO DE ALERTA", 11, 985, 76, anchor="middle", tracking=2)
    cta, cw = ANTON.path("VER O CÓDIGO  >>", 20, 0, 0, tracking=2)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img">
  <title>Destaque: Bot de Concursos. Caça concurso e vaga no RJ, lê o edital com IA e avisa no Telegram.</title>
  <defs>{defs_common()}
  </defs>{STYLE}
  <rect width="{W}" height="{H}" fill="url(#sky)"/>
  <circle cx="700" cy="120" r="90" fill="url(#moonglow)"/>
  <circle cx="700" cy="120" r="46" fill="#EFE7C6" opacity=".9"/>
  {bats([("M1260,120 C1000,60 860,160 700,90 S300,140 -60,60", 15, 0, 0.7)])}
  {far}
  {beams([(560, 560, -18, 12, 10), (1150, 560, 14, -10, 12)])}
  {near}
  <g>
    {wins}
  </g>
  {rain(rng, W, H, 150, 0.14)}
  <rect width="{W}" height="{H}" fill="#000" opacity=".25"/>
  <g transform="rotate(-2 70 90)">
    <rect x="62" y="68" width="{num(tw + 32)}" height="42" fill="{YEL}"/>
    <path d="{tag}" fill="{INK}"/>
  </g>
  <path d="{t1}" fill="{YEL}" transform="translate(5 5)"/>
  <path d="{t1}" fill="{PAPER}"/>
  <path d="{t2}" fill="{YEL}" transform="translate(5 5)"/>
  <path d="{t2}" fill="{PAPER}"/>
  <path d="{sub1}" fill="{PAPER}"/>
  <path d="{sub2}" fill="{PAPER}"/>
  {flow1}
  <path d="{stack}" fill="{YEL}" opacity=".9"/>
  <g transform="translate(62 506)">
    <rect width="{num(cw + 30)}" height="36" fill="none" stroke="{YEL}" stroke-width="2"/>
    <path d="{cta}" fill="{PAPER}" transform="translate(15 27)"/>
  </g>
  <path d="{ex}" fill="{PAPER}" opacity=".7"/>
  {phone(840, 104, 290, 392, 4)}
</svg>
"""


def bot_banner():
    W, H = 1200, 380
    rng = random.Random(1311)
    far, near, wins = skyline(rng, W, 340, (60, 130), (30, 140))
    t, _ = ANTON.path("BOT DE CONCURSOS RJ", 92, 60, 170, tracking=2)
    s1, _ = MONO.path("Monitora concursos e vagas, lê o edital com IA", 18, 62, 214)
    s2, _ = MONO.path("e avisa no Telegram só o que vale a pena.", 18, 62, 240)
    lab, _ = MONO.path("PYTHON 3.13 // GEMINI // TELEGRAM // POSTGRESQL", 13, 62, 66, tracking=1.5)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img">
  <title>Bot de Concursos RJ: monitora concursos e vagas, lê o edital com IA e avisa no Telegram.</title>
  <defs>{defs_common()}
  </defs>{STYLE}
  <rect width="{W}" height="{H}" fill="url(#sky)"/>
  <circle cx="1010" cy="110" r="100" fill="url(#moonglow)"/>
  <circle cx="1010" cy="110" r="52" fill="#EFE7C6"/>
  {bats([("M1260,80 C1100,140 980,40 860,110 S600,30 -60,100", 13, 0, 0.8)])}
  {far}
  {beams([(320, 300, -16, 14, 9), (1090, 310, 14, -16, 11)])}
  {near}
  <g>
    {wins}
  </g>
  {rain(rng, W, H, 140, 0.15)}
  <path d="{lab}" fill="{YEL}"/>
  <path d="{t}" fill="{YEL}" transform="translate(5 5)"/>
  <path d="{t}" fill="{PAPER}"/>
  <path d="{s1}" fill="{PAPER}"/>
  <path d="{s2}" fill="{PAPER}"/>
  {tape_scroller(338, 36, "PCI CONCURSOS  ///  CONCURSOS NO BRASIL  ///  LÊ O EDITAL EM PDF  ///  GEMINI  ///  TELEGRAM  ///  FILTRO DE ÁREA E SALÁRIO  ///  ", 20, W, -1.2)}
</svg>
"""


SECTIONS = [
    ("tape-destaque.svg", "N° 01", "DESTAQUE", 1),
    ("tape-quem-sou-eu.svg", "N° 02", "QUEM SOU EU", -1),
    ("tape-drops.svg", "N° 03", "DROPS // PROJETOS", 1),
    ("tape-arsenal.svg", "N° 04", "ARSENAL // STACK", -1),
    ("tape-ronda.svg", "N° 05", "RONDA NOTURNA // COMMITS", 1),
    ("tape-arquivos.svg", "N° 06", "ARQUIVOS SECRETOS", -1),
]

os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, "destaque-bot.svg"), "w") as fh:
    fh.write(destaque())
if len(sys.argv) > 3:  # banner do repositório bot_concursos_rj
    with open(sys.argv[3], "w") as fh:
        fh.write(bot_banner())
with open(os.path.join(OUT, "header.svg"), "w") as fh:
    fh.write(header())
with open(os.path.join(OUT, "footer.svg"), "w") as fh:
    fh.write(footer())
for fname, lab, text, ang in SECTIONS:
    with open(os.path.join(OUT, fname), "w") as fh:
        fh.write(section_tape(lab, text, ang))
print("ok:", sorted(os.listdir(OUT)))

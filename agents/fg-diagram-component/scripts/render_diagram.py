#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
render_diagram.py - motor de diagramas de arquitetura (visao de componentes).

Le uma especificacao JSON e gera um SVG vetorial e um PNG de alta resolucao.
O layout e calculado (medicao real de texto, quebra de linha, alturas
equalizadas, alinhamento de camadas entre modulos), entao o resultado fica
consistente sem ajuste manual de coordenadas.

Uso:
    python render_diagram.py spec.json --out ./docs/arquitetura
    python render_diagram.py spec.json --out ./docs/arquitetura --scale 2 --strict
    python render_diagram.py spec.json --out /tmp/x --no-png          # so SVG
    python render_diagram.py spec.json --check                        # so valida/mede

Dependencias: Python 3.8+ e Pillow (para medir texto). PNG: Chrome, Edge ou
Chromium (headless); alternativas: cairosvg, rsvg-convert, inkscape.
"""
import argparse
import html
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    from PIL import Image, ImageFont
except ImportError:  # pragma: no cover
    Image = ImageFont = None

# --------------------------------------------------------------------------- tema
DEFAULT_TONES = {
    # base: cor forte; tint: fundo suave; dark: texto legivel sobre o tint; on: texto sobre a base
    "ink":    {"base": "#002233", "tint": "#e6ecef", "dark": "#002233", "on": "#ffffff"},
    "blue":   {"base": "#0131ff", "tint": "#eef2ff", "dark": "#0131ff", "on": "#ffffff"},
    "orange": {"base": "#ff6200", "tint": "#fff3ea", "dark": "#b34400", "on": "#002233"},
    "lime":   {"base": "#d9ff65", "tint": "#f7ffdc", "dark": "#5d7000", "on": "#002233", "stroke": "#9db81d"},
    "teal":   {"base": "#00a88c", "tint": "#e6faf6", "dark": "#00785f", "on": "#ffffff"},
    "violet": {"base": "#6d28d9", "tint": "#f3eeff", "dark": "#5b21b6", "on": "#ffffff"},
    "gray":   {"base": "#47606c", "tint": "#f5f6f7", "dark": "#47606c", "on": "#ffffff"},
}
DEFAULT_THEME = {
    "bg": "#fbfcfd",
    "ink": "#002233",
    "muted": "#47606c",
    "border": "#ccd3d6",
    "border_strong": "#809099",
    "alt": "#f5f6f7",
    "header_bg": "#002233",
    "header_text": "#ffffff",
    "header_muted": "#a9bcc5",
    "accent_on_dark": "#00ffd4",
    "stripe": ["#0131ff", "#00ffd4", "#d9ff65", "#ff6200", "#ffffff"],
    "route_tone": "blue",
}

# --------------------------------------------------------------------------- fontes
SANS_CANDIDATES = [
    ("Segoe UI", ["C:/Windows/Fonts/segoeui.ttf"], ["C:/Windows/Fonts/seguisb.ttf"], ["C:/Windows/Fonts/segoeuib.ttf"]),
    ("Helvetica Neue", ["/System/Library/Fonts/HelveticaNeue.ttc"], [], ["/System/Library/Fonts/HelveticaNeue.ttc"]),
    ("Arial", ["C:/Windows/Fonts/arial.ttf", "/System/Library/Fonts/Supplemental/Arial.ttf"], [],
     ["C:/Windows/Fonts/arialbd.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf"]),
    ("Liberation Sans", ["/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf", "/usr/share/fonts/liberation/LiberationSans-Regular.ttf"],
     [], ["/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", "/usr/share/fonts/liberation/LiberationSans-Bold.ttf"]),
    ("DejaVu Sans", ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/dejavu/DejaVuSans.ttf"],
     [], ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf"]),
]
MONO_CANDIDATES = [
    ("Consolas", ["C:/Windows/Fonts/consola.ttf"]),
    ("Menlo", ["/System/Library/Fonts/Menlo.ttc"]),
    ("Liberation Mono", ["/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf", "/usr/share/fonts/liberation/LiberationMono-Regular.ttf"]),
    ("DejaVu Sans Mono", ["/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", "/usr/share/fonts/dejavu/DejaVuSansMono.ttf"]),
    ("Courier New", ["C:/Windows/Fonts/cour.ttf", "/System/Library/Fonts/Supplemental/Courier New.ttf"]),
]


def _first(paths):
    for p in paths:
        if os.path.exists(p):
            return p
    return None


class Meter:
    """Mede largura de texto com a mesma fonte que sera usada no SVG."""

    def __init__(self, warnings):
        self.fonts = {}
        self.sans_family = "Segoe UI"
        self.mono_family = "Consolas"
        self.approx = False
        self._pick(warnings)

    def _pick(self, warnings):
        if ImageFont is None:
            self.approx = True
            warnings.append("Pillow ausente: larguras de texto aproximadas (pip install pillow).")
            return
        for fam, reg, semi, bold in SANS_CANDIDATES:
            r = _first(reg)
            if r:
                self.sans_family = fam
                self.fonts["r"] = ImageFont.truetype(r, 100)
                b = _first(bold) or r
                s = _first(semi) or b
                self.fonts["b"] = ImageFont.truetype(b, 100)
                self.fonts["sb"] = ImageFont.truetype(s, 100)
                break
        for fam, paths in MONO_CANDIDATES:
            p = _first(paths)
            if p:
                self.mono_family = fam
                self.fonts["m"] = ImageFont.truetype(p, 100)
                break
        if "r" not in self.fonts or "m" not in self.fonts:
            self.approx = True
            warnings.append("Nenhuma fonte TrueType conhecida encontrada: larguras aproximadas.")

    def w(self, s, size, kind="r"):
        if not s:
            return 0.0
        if self.approx or kind not in self.fonts:
            return len(s) * size * (0.6 if kind == "m" else 0.56)
        return self.fonts[kind].getlength(s) * size / 100.0 * 1.03

    @property
    def sans_stack(self):
        return f"'{self.sans_family}', 'Segoe UI', 'Helvetica Neue', Arial, 'Liberation Sans', 'DejaVu Sans', sans-serif"

    @property
    def mono_stack(self):
        return f"'{self.mono_family}', Consolas, Menlo, 'Cascadia Mono', 'DejaVu Sans Mono', 'Liberation Mono', monospace"


# --------------------------------------------------------------------------- utilitarios
def esc(s):
    return html.escape(str(s), quote=True)


def mix(c1, c2, t):
    def p(c):
        c = c.lstrip("#")
        return [int(c[i:i + 2], 16) for i in (0, 2, 4)]
    a, b = p(c1), p(c2)
    return "#" + "".join(f"{round(a[i] * (1 - t) + b[i] * t):02x}" for i in range(3))


class Ctx:
    def __init__(self, spec):
        self.spec = spec
        self.warnings = []
        self.meter = Meter(self.warnings)
        theme = dict(DEFAULT_THEME)
        theme.update({k: v for k, v in spec.get("theme", {}).items() if k != "tones"})
        self.theme = theme
        self.tones = {k: dict(v) for k, v in DEFAULT_TONES.items()}
        for k, v in spec.get("theme", {}).get("tones", {}).items():
            base = dict(self.tones.get(k, {}))
            base.update(v)
            self.tones[k] = base
        for k, t in self.tones.items():
            t.setdefault("stroke", t["base"])
            t.setdefault("dark", t["base"])
            t.setdefault("on", "#ffffff")
            t.setdefault("tint", mix(t["base"], "#ffffff", 0.9))
        self.out = []
        self.rects = {}
        self.edge_pills = []
        self.markers = set()
        self.ids = set()

    def tone(self, name):
        if name in self.tones:
            return self.tones[name]
        if name:
            self.warnings.append(f"tom desconhecido '{name}', usando 'gray'.")
        return self.tones["gray"]

    # ---- primitivas SVG
    def add(self, s):
        self.out.append(s)

    def rect(self, x, y, w, h, r=8, fill="#fff", stroke=None, sw=1, dash=None, shadow=False, opacity=None):
        st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
        da = f' stroke-dasharray="{dash}"' if dash else ""
        sh = ' filter="url(#sh)"' if shadow else ""
        op = f' opacity="{opacity}"' if opacity else ""
        self.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{fill}"{st}{da}{sh}{op}/>')

    def text(self, x, y, s, size=14, kind="r", fill=None, anchor="start", extra=""):
        fam = self.meter.mono_stack if kind == "m" else self.meter.sans_stack
        weight = {"r": 400, "sb": 600, "b": 700, "m": 400}[kind]
        fill = fill or self.theme["ink"]
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{fam}" font-size="{size}" font-weight="{weight}" '
                 f'fill="{fill}" text-anchor="{anchor}" {extra}>{esc(s)}</text>')

    def tw(self, s, size, kind="r"):
        return self.meter.w(s, size, kind)

    def wrap(self, s, size, maxw, kind="r"):
        lines = []
        for para in str(s).split("\n"):
            cur = ""
            for word in para.split(" "):
                t = (cur + " " + word).strip()
                if self.tw(t, size, kind) <= maxw or not cur:
                    cur = t
                else:
                    lines.append(cur)
                    cur = word
            lines.append(cur)
        return lines

    def para(self, x, y, s, size, maxw, fill=None, kind="r", lh=None):
        lh = lh or size * 1.4
        ls = self.wrap(s, size, maxw, kind)
        for i, l in enumerate(ls):
            self.text(x, y + size + i * lh - 2, l, size, kind, fill or self.theme["muted"])
        return len(ls) * lh

    def para_h(self, s, size, maxw, kind="r", lh=None):
        return len(self.wrap(s, size, maxw, kind)) * (lh or size * 1.4)

    # ---- chips
    CH, CG = 22, 6

    def parse_chip(self, c):
        if isinstance(c, str):
            kind, txt = "type", c
            for pref in ("route", "mock", "provide", "consume"):
                if c.startswith(pref + ":"):
                    kind, txt = pref, c[len(pref) + 1:]
                    break
            d = {"t": txt, "k": kind}
            if "@" in txt:
                head, _, tail = txt.rpartition("@")
                if tail in self.tones:
                    d["t"], d["dot"] = head, tail
            return d
        d = dict(c)
        d.setdefault("t", d.pop("label", ""))
        d.setdefault("k", "type")
        return d

    def chip_font(self, c):
        if c.get("font"):
            return (c["font"], 12)
        if c["k"] in ("provide", "consume") or c.get("tone"):
            return ("sb", 12)
        return ("m", 12)

    def chip_w(self, c):
        k, s = self.chip_font(c)
        return self.tw(c["t"], s, k) + 16 + (13 if c.get("dot") else 0)

    def chips_layout(self, items, maxw):
        items = [self.parse_chip(c) for c in items]
        x = y = 0
        out = []
        for c in items:
            w = self.chip_w(c)
            if w > maxw:
                k, s = self.chip_font(c)
                t = c["t"]
                while len(t) > 3 and self.tw(t + "...", s, k) + 16 + (13 if c.get("dot") else 0) > maxw:
                    t = t[:-1]
                self.warnings.append(f"chip truncado (largura {maxw:.0f}px): '{c['t']}'")
                c = dict(c, t=t + "...")
                w = self.chip_w(c)
            if x > 0 and x + w > maxw:
                x, y = 0, y + self.CH + self.CG
            out.append((c, x, y, w))
            x += w + self.CG
        return out, (y + self.CH if items else 0)

    def draw_chips(self, items, x0, y0, maxw):
        lay, h = self.chips_layout(items, maxw)
        T = self.theme
        for c, dx, dy, w in lay:
            x, y = x0 + dx, y0 + dy
            kind = c["k"]
            fill, stroke, col, dash, sw = "#fff", T["border_strong"], T["ink"], None, 1
            if c.get("tone"):
                t = self.tone(c["tone"])
                fill, stroke, col = t["tint"], t["stroke"], t["dark"]
            elif kind == "route":
                t = self.tone(T["route_tone"])
                fill, stroke, col = t["tint"], mix(t["base"], "#ffffff", 0.7), t["dark"]
            elif kind == "mock":
                col, dash = T["muted"], "3 2.5"
            elif kind == "provide":
                t = self.tone("lime")
                fill, stroke, col = t["base"], t["stroke"], T["ink"]
            elif kind == "consume":
                stroke, sw = self.tone("lime")["stroke"], 1.6
            self.rect(x, y, w, self.CH, 6, fill, stroke, sw, dash)
            k, s = self.chip_font(c)
            tx = x + 8
            if c.get("dot"):
                d = self.tone(c["dot"])
                self.add(f'<circle cx="{x + 12:.1f}" cy="{y + self.CH / 2:.1f}" r="3.6" fill="{d["stroke"]}"/>')
                tx += 13
            self.text(tx, y + 15.5, c["t"], s, k, col)
        return h

    # ---- setas
    def marker(self, color):
        self.markers.add(color)
        return color[1:]

    @staticmethod
    def path(pts, r=12):
        d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
        for i in range(1, len(pts) - 1):
            (x0, y0), (x1, y1), (x2, y2) = pts[i - 1], pts[i], pts[i + 1]
            l1, l2 = math.hypot(x1 - x0, y1 - y0), math.hypot(x2 - x1, y2 - y1)
            if l1 == 0 or l2 == 0:
                continue
            rr = min(r, l1 / 2, l2 / 2)
            ax, ay = x1 - (x1 - x0) / l1 * rr, y1 - (y1 - y0) / l1 * rr
            bx, by = x1 + (x2 - x1) / l2 * rr, y1 + (y2 - y1) / l2 * rr
            d += f" L{ax:.1f},{ay:.1f} Q{x1:.1f},{y1:.1f} {bx:.1f},{by:.1f}"
        d += f" L{pts[-1][0]:.1f},{pts[-1][1]:.1f}"
        return d

    def arrow(self, pts, color, dash=None, both=False, sw=2.2):
        mid = self.marker(color)
        da = f' stroke-dasharray="{dash}"' if dash else ""
        ms = f' marker-start="url(#a-{mid}-s)"' if both else ""
        self.add(f'<path d="{self.path(pts)}" fill="none" stroke="{color}" stroke-width="{sw}"{da} '
                 f'stroke-linecap="round" marker-end="url(#a-{mid})"{ms}/>')

    def pill(self, cx, cy, s, color, size=12.5, track=True):
        w = self.tw(s, size, "sb") + 22
        self.rect(cx - w / 2, cy - 12, w, 24, 12, "#fff", color, 1.3)
        self.text(cx, cy + 4.5, s, size, "sb", color, "middle")
        if track:
            self.edge_pills.append((cx - w / 2, cy - 12, w, 24, s))

    # ---- blocos de conteudo (reutilizados por card, panel, datastore, strip, legend)
    def blocks_h(self, blocks, w):
        h = 0
        for b in blocks:
            if "label" in b:
                h += 18
            elif "chips" in b:
                h += self.chips_layout(b["chips"], w)[1] + 10
            elif "note" in b:
                h += self.para_h(b["note"], 12.5, w) + 8
            elif "pre" in b:
                h += sum(len(self.wrap(l, 12, w, "m")) for l in b["pre"].split("\n")) * 17 + 8
            elif "steps" in b:
                h += sum(self.para_h(s, 12.5, w) + 4 for s in b["steps"]) + 4
            elif "kv" in b:
                kw = b.get("kw", 110)
                h += sum(max(1, len(self.wrap(v, 12.5, w - kw - 8))) * 17 + 7 for _, v in b["kv"])
            elif "dots" in b:
                h += self.dots_layout(b["dots"], w)[1] + 8
            elif "edges" in b:
                h += self.edges_layout(b["edges"], w)[1] + 8
            else:
                self.warnings.append(f"bloco desconhecido: {list(b)}")
        return h

    def dots_layout(self, dots, w):
        x = y = 0
        pos = []
        for d in dots:
            iw = self.tw(d["label"], 12.5, "sb") + 34
            if x and x + iw > w:
                x, y = 0, y + 20
            pos.append((d, x, y))
            x += iw
        return pos, y + 18

    def edges_layout(self, edges, w):
        x = y = 0
        pos = []
        for e in edges:
            iw = 72 + self.tw(e["label"], 12.5) + 24
            if x and x + iw > w:
                x, y = 0, y + 26
            pos.append((e, x, y))
            x += iw
        return pos, y + 20

    def draw_blocks(self, blocks, x, y, w, tone):
        T = self.theme
        for b in blocks:
            if "label" in b:
                self.text(x, y + 11, str(b["label"]).upper(), 10.5, "b", self.tone(b.get("tone", tone))["dark"],
                          extra='letter-spacing="1.1"')
                y += 18
            elif "chips" in b:
                y += self.draw_chips(b["chips"], x, y, w) + 10
            elif "note" in b:
                y += self.para(x, y, b["note"], 12.5, w) + 8
            elif "pre" in b:
                for line in b["pre"].split("\n"):
                    for l in self.wrap(line, 12, w, "m"):
                        self.text(x, y + 12, l, 12, "m", T["ink"])
                        y += 17
                y += 8
            elif "steps" in b:
                for s in b["steps"]:
                    y += self.para(x, y, s, 12.5, w, T["ink"]) + 4
                y += 4
            elif "kv" in b:
                kw = b.get("kw", 110)
                mono = b.get("mono", False)
                for k, v in b["kv"]:
                    self.text(x, y + 11, k, 12.5, "m" if mono else "b", self.tone(tone)["dark"])
                    ls = self.wrap(v, 12.5, w - kw - 8)
                    for i, l in enumerate(ls):
                        self.text(x + kw, y + 11 + i * 17, l, 12.5, "r", T["ink"])
                    y += max(1, len(ls)) * 17 + 7
            elif "dots" in b:
                pos, h = self.dots_layout(b["dots"], w)
                for d, dx, dy in pos:
                    col = self.tone(d["tone"])["stroke"]
                    self.add(f'<circle cx="{x + dx + 5:.1f}" cy="{y + dy + 8:.1f}" r="4.5" fill="{col}"/>')
                    self.text(x + dx + 15, y + dy + 12, d["label"], 12.5, "sb", T["ink"])
                y += h + 8
            elif "edges" in b:
                pos, h = self.edges_layout(b["edges"], w)
                for e, dx, dy in pos:
                    col = self.tone(e.get("tone", "ink"))["base"]
                    self.arrow([(x + dx, y + dy + 8), (x + dx + 60, y + dy + 8)], col,
                               "7 5" if e.get("style") == "dashed" else None)
                    self.text(x + dx + 72, y + dy + 12, e["label"], 12.5, "r", T["ink"])
                y += h + 8
        return y


# --------------------------------------------------------------------------- nos de layout
class Node:
    def __init__(self, spec, ctx):
        self.s = spec
        self.c = ctx
        self.id = spec.get("id")
        if self.id:
            if self.id in ctx.ids:
                ctx.warnings.append(f"id duplicado: {self.id}")
            ctx.ids.add(self.id)
        self.grow = bool(spec.get("grow"))

    def register(self, x, y, w, h):
        if self.id:
            self.c.rects[self.id] = (x, y, w, h)

    def measure(self, w):
        raise NotImplementedError

    def draw(self, x, y, w, h):
        raise NotImplementedError


def make(spec, ctx):
    t = spec.get("type")
    cls = NODE_TYPES.get(t)
    if not cls:
        raise SystemExit(f"tipo de no desconhecido: {t!r} (validos: {', '.join(sorted(NODE_TYPES))})")
    return cls(spec, ctx)


class Stack(Node):
    def __init__(self, spec, ctx):
        super().__init__(spec, ctx)
        self.gap = spec.get("gap", 64)
        self.kids = [make(k, ctx) for k in spec.get("children", [])]

    def gap_for(self, k):
        return k.s.get("gap_before", self.gap)

    def measure(self, w):
        if not self.kids:
            return 0
        return sum(k.measure(w) for k in self.kids) + sum(self.gap_for(k) for k in self.kids[1:])

    def draw(self, x, y, w, h):
        extra = max(0, h - self.measure(w))
        growers = [k for k in self.kids if k.grow]
        for i, k in enumerate(self.kids):
            if i:
                y += self.gap_for(k)
            kh = k.measure(w) + (extra / len(growers) if k in growers else 0)
            k.register(x, y, w, kh)
            k.draw(x, y, w, kh)
            y += kh


class Row(Node):
    def __init__(self, spec, ctx):
        super().__init__(spec, ctx)
        self.gap = spec.get("gap", 20)
        self.kids = [make(k, ctx) for k in spec.get("children", [])]
        self.align_parts = spec.get("align_layers", True)

    def widths(self, w):
        n = len(self.kids)
        avail = w - self.gap * (n - 1)
        fixed = sum(k.s["w"] for k in self.kids if "w" in k.s)
        flex_total = sum(k.s.get("flex", 1) for k in self.kids if "w" not in k.s) or 1
        rest = max(0, avail - fixed)
        ws = [k.s["w"] if "w" in k.s else rest * k.s.get("flex", 1) / flex_total for k in self.kids]
        return ws

    def gap_eff(self, w, ws):
        if self.s.get("justify") == "between" and len(ws) > 1 and all("w" in k.s for k in self.kids):
            return max(self.gap, (w - sum(ws)) / (len(ws) - 1))
        return self.gap

    def prepare(self, w):
        ws = self.widths(w)
        if self.align_parts:
            mods = [(k, cw) for k, cw in zip(self.kids, ws) if hasattr(k, "parts")]
            if len(mods) > 1:
                parts = [k.parts(cw) for k, cw in mods]
                n = max(len(p) for p in parts)
                agg = [max((p[i] for p in parts if i < len(p)), default=0) for i in range(n)]
                for k, _ in mods:
                    k.aligned = agg
        return ws

    def measure(self, w):
        if not self.kids:
            return 0
        ws = self.prepare(w)
        return max(k.measure(cw) for k, cw in zip(self.kids, ws))

    def draw(self, x, y, w, h):
        ws = self.prepare(w)
        g = self.gap_eff(w, ws)
        for k, cw in zip(self.kids, ws):
            k.register(x, y, cw, h)
            k.draw(x, y, cw, h)
            x += cw + g


class Frame(Node):
    def __init__(self, spec, ctx):
        super().__init__(spec, ctx)
        self.pad = spec.get("pad", 30)
        self.inner = make({"type": spec.get("layout", "row"), "gap": spec.get("gap", 20),
                           "justify": spec.get("justify"), "align_layers": spec.get("align_layers", True),
                           "children": spec.get("children", [])}, ctx)
        self.tone = spec.get("tone", "ink")

    def head(self, w):
        s = self.s
        if not s.get("title"):
            return 20
        if s.get("style") == "eyebrow":
            return 46
        t = self.c.tw(s["title"], 19, "b")
        sub = s.get("subtitle")
        bw = self.badge_w()
        if sub and t + self.c.tw(sub, 13) + 14 + 2 * self.pad + bw > w:
            return 76
        return 62

    def badge_w(self):
        b = self.s.get("badge")
        if not b:
            return 0
        txt = b if isinstance(b, str) else b["text"]
        return self.c.tw(txt, 12.5, "sb") + 28 + 24

    def measure(self, w):
        return self.head(w) + self.inner.measure(w - 2 * self.pad) + self.pad - 6

    def draw(self, x, y, w, h):
        c, s, T = self.c, self.s, self.c.theme
        t = c.tone(self.tone)
        fill = {"white": "#ffffff", "alt": T["alt"]}.get(s.get("bg", "tint"), None)
        if fill is None:
            fill = mix(t["base"], "#ffffff", 0.94) if self.tone != "ink" else T["alt"]
        if self.tone == "lime":
            fill = t["tint"]
        c.rect(x, y, w, h, s.get("radius", 16), fill, t["stroke"], s.get("sw", 1.8), opacity=s.get("opacity"))
        head = self.head(w)
        if s.get("title") and s.get("style") == "eyebrow":
            c.text(x + self.pad, y + 30, str(s["title"]).upper(), 12, "b", t["dark"], extra='letter-spacing="1.1"')
        elif s.get("title"):
            c.text(x + self.pad, y + 38, s["title"], 19, "b", t["dark"])
            sub = s.get("subtitle")
            if sub:
                if head == 62:
                    c.text(x + self.pad + c.tw(s["title"], 19, "b") + 14, y + 38, sub, 13, "r", T["muted"])
                else:
                    c.text(x + self.pad, y + 60, sub, 13, "r", T["muted"])
        b = s.get("badge")
        if b:
            txt = b if isinstance(b, str) else b["text"]
            bt = c.tone(b.get("tone", "ink")) if isinstance(b, dict) else c.tone("ink")
            bw = c.tw(txt, 12.5, "sb") + 28
            solid = (b.get("style", "solid") if isinstance(b, dict) else "solid") == "solid"
            if solid:
                c.rect(x + w - bw - 24, y + 14, bw, 30, 15, bt["base"])
                c.text(x + w - bw / 2 - 24, y + 34, txt, 12.5, "sb", T["accent_on_dark"] if bt["base"] == T["ink"] else bt["on"], "middle")
            else:
                c.rect(x + w - bw - 24, y + 14, bw, 30, 15, "#fff", bt["stroke"], 1.3)
                c.text(x + w - bw / 2 - 24, y + 34, txt, 12.5, "sb", bt["dark"], "middle")
        ix, iy = x + self.pad, y + head
        iw, ih = w - 2 * self.pad, h - head - self.pad + 6
        self.inner.register(ix, iy, iw, ih)
        self.inner.draw(ix, iy, iw, ih)


class Actor(Node):
    def measure(self, w):
        s = self.s
        n = sum(len(self.c.wrap(l, 12.5, w - 36)) for l in s.get("lines", []))
        return 64 + n * 17 + 14

    def draw(self, x, y, w, h):
        c, s, T = self.c, self.s, self.c.theme
        t = c.tone(s.get("tone", "blue"))
        c.rect(x, y, w, h, 12, t["tint"] if s.get("tinted", True) else "#fff", t["stroke"], 1.6, shadow=True)
        c.text(x + 18, y + 28, s["title"], 16, "b", T["ink"])
        if s.get("tag"):
            c.text(x + 18, y + 46, s["tag"], 11.5, "r", T["muted"])
        yy = y + 64
        for line in s.get("lines", []):
            for l in c.wrap(line, 12.5, w - 36):
                c.text(x + 18, yy, l, 12.5, "r", T["ink"])
                yy += 17
        b = s.get("badge")
        if b:
            txt = b if isinstance(b, str) else b["text"]
            bt = c.tone((b.get("tone") if isinstance(b, dict) else None) or "orange")
            bw = c.tw(txt, 11, "sb") + 18
            c.rect(x + w - bw - 12, y + 10, bw, 20, 10, "#fff", bt["stroke"], 1.2)
            c.text(x + w - bw / 2 - 12, y + 24, txt, 11, "sb", bt["dark"], "middle")


class Card(Node):
    """Cartao com barra de destaque; tambem serve de 'panel' (accent=false)."""

    def head_h(self):
        return 54 if self.s.get("subtitle") else 42

    def measure(self, w):
        return self.head_h() + self.c.blocks_h(self.s.get("blocks", []), w - 36) + 8

    def draw(self, x, y, w, h):
        c, s, T = self.c, self.s, self.c.theme
        t = c.tone(s.get("tone", "blue"))
        if s.get("type") == "panel":
            c.rect(x, y, w, h, 12, "#fff", T["border_strong"], 1)
        else:
            c.rect(x, y, w, h, 10, "#fff", T["border"], 1.2, shadow=True)
            c.rect(x, y, 5, h, 2.5, t["stroke"] if t["stroke"] != t["base"] else t["base"])
        c.text(x + 18, y + 25, s["title"], 15.5, "b", T["ink"])
        if s.get("note_inline"):
            c.text(x + 18 + c.tw(s["title"], 15.5, "b") + 10, y + 25, s["note_inline"], 12, "r", T["muted"])
        if s.get("subtitle"):
            c.text(x + 18, y + 42, s["subtitle"], 11.5, "r", T["muted"])
        c.draw_blocks(s.get("blocks", []), x + 18, y + self.head_h(), w - 36, s.get("tone", "blue"))


class Legend(Card):
    def __init__(self, spec, ctx):
        spec = dict(spec)
        blocks = list(spec.get("blocks", []))
        if spec.get("chips"):
            blocks.append({"chips": spec["chips"]})
        if spec.get("dots"):
            blocks.append({"dots": spec["dots"]})
        if spec.get("edges"):
            blocks.append({"edges": spec["edges"]})
        for n in spec.get("notes", []):
            blocks.append({"note": n})
        spec["blocks"] = blocks
        spec["type"] = "panel"
        spec.setdefault("title", "Legenda")
        super().__init__(spec, ctx)


class Strip(Node):
    def measure(self, w):
        return 34 + self.c.blocks_h(self.s.get("blocks", []), w - 32) + 4

    def draw(self, x, y, w, h):
        c, s = self.c, self.s
        t = c.tone(s.get("tone", "lime"))
        if s.get("neutral"):
            c.rect(x, y, w, h, 10, "#fff", c.theme["border_strong"], 1)
        else:
            c.rect(x, y, w, h, 10, t["tint"] if s.get("tinted", True) else "#fff", t["stroke"], 1.2)
        c.text(x + 16, y + 22, str(s["title"]).upper(), 10.5, "b", t["dark"], extra='letter-spacing="1.1"')
        c.draw_blocks(s.get("blocks", []), x + 16, y + 34, w - 32, s.get("tone", "lime"))


class Band(Node):
    def measure(self, w):
        return 86

    def draw(self, x, y, w, h):
        c, s, T = self.c, self.s, self.c.theme
        t = c.tone(s.get("tone", "ink"))
        c.rect(x, y, w, h, 12, t["tint"], t["stroke"], 1.2)
        c.text(x + 18, y + 22, str(s["title"]).upper(), 10.5, "b", t["dark"], extra='letter-spacing="1.1"')
        items = s.get("items", [])
        gap = s.get("gap", 20)
        fixed = sum(i["w"] for i in items if "w" in i)
        if len(items) > 1 and all("w" in i for i in items):
            gap = max(gap, (w - 16 - fixed) / (len(items) - 1))
        avail = w - 16 - gap * (len(items) - 1)
        ft = sum(i.get("flex", 1) for i in items if "w" not in i) or 1
        cx = x + 8
        for it in items:
            iw = it["w"] if "w" in it else (avail - fixed) * it.get("flex", 1) / ft
            it_t = c.tone(it.get("tone", "gray"))
            c.rect(cx, y + 32, iw, 40, 8, "#fff", it_t["stroke"], 1.6)
            c.add(f'<circle cx="{cx + 16:.1f}" cy="{y + 52}" r="5" fill="{it_t["stroke"]}"/>')
            c.text(cx + 30, y + 49, it["title"], 13, "b", T["ink"])
            if it.get("subtitle"):
                c.text(cx + 30, y + 65, it["subtitle"], 11.5, "r", T["muted"])
            if it.get("id"):
                c.rects[it["id"]] = (cx, y + 32, iw, h - 32)
            cx += iw + gap


class Datastore(Node):
    def measure(self, w):
        b = 40 if self.s.get("badge") else 8
        return 66 + self.c.blocks_h(self.s.get("blocks", []), w - 36) + b

    def draw(self, x, y, w, h):
        c, s, T = self.c, self.s, self.c.theme
        t = c.tone(s.get("tone", "blue"))
        c.rect(x, y, w, h, 12, "#fff", t["stroke"], 2, shadow=True)
        c.add(f'<path d="M{x:.1f},{y + 12:.1f} Q{x:.1f},{y:.1f} {x + 12:.1f},{y:.1f} L{x + w - 12:.1f},{y:.1f} '
              f'Q{x + w:.1f},{y:.1f} {x + w:.1f},{y + 12:.1f} L{x + w:.1f},{y + 50:.1f} L{x:.1f},{y + 50:.1f} Z" '
              f'fill="{t["stroke"]}" opacity="0.13"/>')
        c.text(x + 18, y + 24, s["title"], 15.5, "b", T["ink"])
        if s.get("subtitle"):
            c.text(x + 18, y + 41, s["subtitle"], 11.5, "r", T["muted"])
        c.draw_blocks(s.get("blocks", []), x + 18, y + 66, w - 36, s.get("tone", "blue"))
        b = s.get("badge")
        if b:
            txt = b if isinstance(b, str) else b["text"]
            bt = c.tone((b.get("tone") if isinstance(b, dict) else None) or "orange")
            bw = c.tw(txt, 11, "sb") + 20
            c.rect(x + 18, y + h - 34, bw, 22, 11, bt["tint"], bt["stroke"], 1.2)
            c.text(x + 28, y + h - 19, txt, 11, "sb", bt["dark"])


class Module(Node):
    """Componente em camadas (ex.: Clean Architecture), cabecalho escuro e rodape de portas."""

    HEAD = 62

    def __init__(self, spec, ctx):
        super().__init__(spec, ctx)
        self.layers = spec.get("layers", [])
        self.aligned = None
        names = [str(l["name"]).upper() for l in self.layers]
        self.lbl = max([74] + [ctx.tw(n, 10.5, "b") + len(n) * 0.9 + 16 for n in names])
        meta = ctx.spec.get("meta", {})
        self.prov_lbl = spec.get("provides_label", meta.get("provides_label", "PROVIDES"))
        self.cons_lbl = spec.get("consumes_label", meta.get("consumes_label", "CONSUMES"))

    def ports_w(self, w):
        lw = max(self.c.tw(self.prov_lbl, 10.5, "b"), self.c.tw(self.cons_lbl, 10.5, "b")) + 24
        return lw

    def parts(self, w):
        c = self.c
        inner = w - self.lbl - 22
        hs = []
        for l in self.layers:
            ch = c.chips_layout(l.get("chips", []), inner)[1]
            hint_h = 34 + len(c.wrap(l.get("hint", ""), 10, self.lbl - 14)) * 12 + 8
            hs.append(max(ch + 18, hint_h))
        ph = 0
        if self.s.get("provides") or self.s.get("consumes"):
            lw = self.ports_w(w)
            pw = w - 28 - lw
            for key in ("provides", "consumes"):
                if self.s.get(key):
                    ph += c.chips_layout([{"t": n, "k": key[:-1] if key == "consumes" else "provide"} if isinstance(n, str) else n
                                          for n in self.s[key]], pw)[1] + 8
            ph += 14
        hs.append(ph)
        return hs

    def measure(self, w):
        p = self.aligned if self.aligned else self.parts(w)
        own = self.parts(w)
        p = [max(a, b) for a, b in zip(p, own)] if self.aligned else own
        return self.HEAD + sum(p)

    def draw(self, x, y, w, h):
        c, s, T = self.c, self.s, self.c.theme
        own = self.parts(w)
        p = [max(a, b) for a, b in zip(self.aligned, own)] if self.aligned else own
        extra = max(0, h - self.HEAD - sum(p))
        if self.layers:
            p[len(self.layers) - 1] += extra
        else:
            p[-1] += extra
        ink = c.tone("ink")["base"]
        c.rect(x, y, w, h, 12, "#fff", ink, 1.5, shadow=True)
        c.add(f'<path d="M{x},{y + 12} Q{x},{y} {x + 12},{y} L{x + w - 12},{y} Q{x + w},{y} {x + w},{y + 12} '
              f'L{x + w},{y + self.HEAD} L{x},{y + self.HEAD} Z" fill="{ink}"/>')
        c.text(x + 16, y + 27, s["title"], 18, "b", "#fff")
        if s.get("subtitle"):
            c.text(x + 16, y + 48, s["subtitle"], 12, "r", T["header_muted"])
        if s.get("pill"):
            rw = c.tw(s["pill"], 12, "m") + 18
            ac = T["accent_on_dark"]
            c.rect(x + w - rw - 12, y + 12, rw, 24, 6, mix(ac, ink, 0.86), ac, 1)
            c.text(x + w - rw / 2 - 12, y + 28, s["pill"], 12, "m", ac, "middle")
        cy = y + self.HEAD
        for i, l in enumerate(self.layers):
            t = c.tone(l.get("tone", "gray"))
            hh = p[i]
            c.rect(x + 1, cy, self.lbl, hh, 0, t["tint"])
            c.add(f'<line x1="{x + 1}" x2="{x + w - 1}" y1="{cy:.1f}" y2="{cy:.1f}" stroke="{T["border"]}" stroke-width="1"/>')
            c.text(x + 10, cy + 20, str(l["name"]).upper(), 10.5, "b", t["dark"], extra='letter-spacing="0.9"')
            for j, ln in enumerate(c.wrap(l.get("hint", ""), 10, self.lbl - 14)):
                c.text(x + 10, cy + 34 + j * 12, ln, 10, "r", T["muted"])
            c.draw_chips(l.get("chips", []), x + self.lbl + 12, cy + 9, w - self.lbl - 22)
            cy += hh
        ph = p[-1]
        if ph > 0:
            lime = c.tone("lime")
            c.add(f'<line x1="{x + 1}" x2="{x + w - 1}" y1="{cy:.1f}" y2="{cy:.1f}" stroke="{ink}" stroke-width="1.2"/>')
            c.rect(x + 1, cy, w - 2, ph - 1, 11, lime["tint"])
            c.add(f'<rect x="{x + 1}" y="{cy:.1f}" width="{w - 2}" height="12" fill="{lime["tint"]}"/>')
            py = cy + 8
            lw = self.ports_w(w)
            for key, label, kind in (("provides", self.prov_lbl, "provide"), ("consumes", self.cons_lbl, "consume")):
                if s.get(key):
                    c.text(x + 14, py + 15, label, 10.5, "b", lime["dark"], extra='letter-spacing="0.9"')
                    chips = [{"t": n, "k": kind} if isinstance(n, str) else n for n in s[key]]
                    py += c.draw_chips(chips, x + 14 + lw, py, w - 28 - lw) + 8


class Spacer(Node):
    def measure(self, w):
        return self.s.get("h", 20)

    def draw(self, x, y, w, h):
        pass


NODE_TYPES = {
    "stack": Stack, "row": Row, "frame": Frame, "actor": Actor, "card": Card, "panel": Card,
    "legend": Legend, "strip": Strip, "band": Band, "datastore": Datastore, "module": Module, "spacer": Spacer,
}


# --------------------------------------------------------------------------- conexoes
def draw_edges(ctx, W):
    T = ctx.theme
    pills = []
    for e in ctx.spec.get("edges", []):
        a, b = ctx.rects.get(e.get("from")), ctx.rects.get(e.get("to"))
        if not a or not b:
            ctx.warnings.append(f"conexao ignorada, id inexistente: {e.get('from')} -> {e.get('to')}")
            continue
        tone = ctx.tone(e.get("tone", "ink"))
        color = tone["base"] if tone["base"] != "#d9ff65" else tone["stroke"]
        dash = "7 5" if e.get("style") == "dashed" else None
        both = bool(e.get("both"))
        ax, ay, aw, ah = a
        bx, by, bw, bh = b
        via = e.get("via", "auto")
        label = e.get("label")
        rot = None
        if via in ("margin-right", "margin-left"):
            right = via.endswith("right")
            ya = ay + e.get("from_at", 0.3) * ah
            yb = by + e.get("to_at", 0.5) * bh
            xa = ax + aw if right else ax
            xb = bx + bw if right else bx
            mx = e.get("margin_x", W - 22 if right else 22)
            pts = [(xa, ya), (mx, ya), (mx, yb), (xb + (3 if right else -3), yb)]
            rot = (mx + (-9 if right else 12), (ya + yb) / 2)
            lab_pt = None
        else:
            if by >= ay + ah - 2:
                down = True
            elif ay >= by + bh - 2:
                down = False
            else:
                down = None
            if down is None:
                if bx >= ax + aw:
                    sx, ex, dy = ax + aw, bx - 3, 1
                else:
                    sx, ex, dy = ax - 0, bx + bw + 3, -1
                yy = max(ay, by) + min(ah, bh) * e.get("from_at", 0.5) if False else max(ay, by) + 24
                pts = [(sx, yy), (ex, yy)]
                lab_pt = ((sx + ex) / 2, yy)
            else:
                lo, hi = max(ax, bx), min(ax + aw, bx + bw)
                if "x" in e:
                    x1 = x2 = e["x"]
                elif "from_at" in e and "to_at" in e:
                    x1 = ax + e["from_at"] * aw
                    x2 = bx + e["to_at"] * bw
                elif "from_at" in e:
                    x1 = x2 = ax + e["from_at"] * aw
                elif "to_at" in e:
                    x1 = x2 = bx + e["to_at"] * bw
                elif lo < hi:
                    x1 = x2 = (lo + hi) / 2
                else:
                    x1, x2 = ax + aw / 2, bx + bw / 2
                if down:
                    y1, y2 = ay + ah + 1, by - 2
                else:
                    y1, y2 = ay - 1, by + bh + 2
                if abs(x1 - x2) < 1:
                    pts = [(x1, y1), (x2, y2)]
                else:
                    ym = (y1 + y2) / 2
                    pts = [(x1, y1), (x1, ym), (x2, ym), (x2, y2)]
                if label and abs(y2 - y1) < 30:
                    ctx.warnings.append(f"espaco vertical curto ({abs(y2 - y1):.0f}px) para a conexao rotulada '{label}': aumente o gap do stack.")
                pos = e.get("label_at", 0.5)
                lab_pt = (x1 + (x2 - x1) * 0.5 if len(pts) == 2 else x1, y1 + (y2 - y1) * pos if len(pts) == 2 else ym)
                if len(pts) == 4:
                    lab_pt = ((x1 + x2) / 2, ym)
        ctx.arrow(pts, color, dash, both, e.get("width", 2.2))
        if label:
            if rot:
                fam = ctx.meter.sans_stack
                ctx.add(f'<text x="{rot[0]:.1f}" y="{rot[1]:.1f}" transform="rotate(-90 {rot[0]:.1f} {rot[1]:.1f})" '
                        f'font-family="{fam}" font-size="12.5" font-weight="600" fill="{tone["dark"]}" '
                        f'text-anchor="middle">{esc(label)}</text>')
            else:
                pills.append((lab_pt, label, color if tone["base"] != "#d9ff65" else tone["dark"]))
    for (pt, label, col) in pills:
        ctx.pill(pt[0], pt[1], label, col, 12.5)
    # colisao entre pills
    ps = ctx.edge_pills
    for i in range(len(ps)):
        for j in range(i + 1, len(ps)):
            a, b = ps[i], ps[j]
            if a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]:
                ctx.warnings.append(f"rotulos de conexao sobrepostos: '{a[4]}' e '{b[4]}' (use label_at, from_at/to_at ou aumente o gap).")


# --------------------------------------------------------------------------- pagina
def build_svg(spec, ctx_out=None):
    ctx = Ctx(spec)
    meta = spec.get("meta", {})
    W = int(meta.get("width", 2600))
    margin = meta.get("margin", 60)
    T = ctx.theme

    root = make(spec["layout"], ctx)
    top = 150
    rw = W - 2 * margin
    rh = root.measure(rw)
    root.register(margin, top, rw, rh)
    body_start = len(ctx.out)
    root.draw(margin, top, rw, rh)
    draw_edges(ctx, W)
    body = ctx.out
    H = int(top + rh + 44)

    head = []
    head.append(f'<rect width="{W}" height="118" fill="{T["header_bg"]}"/>')
    for i, col in enumerate(T["stripe"]):
        head.append(f'<rect x="{margin + i * 46}" y="22" width="40" height="6" rx="3" fill="{col}"/>')
    ctx.out = head
    ctx.text(margin, 70, meta.get("title", "Arquitetura"), 32, "b", T["header_text"])
    if meta.get("subtitle"):
        ctx.text(margin, 100, meta["subtitle"], 15, "r", T["header_muted"])
    ys = [70, 92]
    for i, r in enumerate(meta.get("header_right", [])[:2]):
        txt = r if isinstance(r, str) else r["text"]
        accent = isinstance(r, dict) and r.get("accent")
        ctx.text(W - margin, ys[i], txt, 13, "sb" if accent else "r", T["accent_on_dark"] if accent else T["header_muted"], "end")
    head = ctx.out

    defs = ['<defs>',
            '<filter id="sh" x="-5%" y="-5%" width="110%" height="115%"><feDropShadow dx="0" dy="1.5" stdDeviation="2" '
            'flood-color="#002233" flood-opacity="0.13"/></filter>']
    for col in sorted(ctx.markers):
        n = col[1:]
        defs.append(f'<marker id="a-{n}" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="8" markerHeight="8" orient="auto">'
                    f'<path d="M0,0.5 L9,5 L0,9.5 Z" fill="{col}"/></marker>')
        defs.append(f'<marker id="a-{n}-s" viewBox="0 0 10 10" refX="1.5" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">'
                    f'<path d="M0,0.5 L9,5 L0,9.5 Z" fill="{col}"/></marker>')
    defs.append('</defs>')

    title = meta.get("title", "Arquitetura")
    desc = meta.get("description") or meta.get("subtitle") or title
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
           f'aria-labelledby="t d">',
           f'<title id="t">{esc(title)}</title>', f'<desc id="d">{esc(desc)}</desc>'] + defs + \
          [f'<rect width="{W}" height="{H}" fill="{T["bg"]}"/>'] + head + body + ["</svg>"]
    return "\n".join(svg), W, H, ctx


# --------------------------------------------------------------------------- PNG
def find_browser():
    env = os.environ.get("CHROME_PATH") or os.environ.get("BROWSER_PATH")
    if env and os.path.exists(env):
        return env
    cands = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
    ]
    for c in cands:
        if os.path.exists(c):
            return c
    for n in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge", "msedge", "chrome"):
        p = shutil.which(n)
        if p:
            return p
    return None


def png_via_browser(svg_text, png_path, W, H, scale):
    br = find_browser()
    if not br:
        return False, "nenhum Chrome/Edge/Chromium encontrado"
    tmp = tempfile.mkdtemp(prefix="archdiag-")
    try:
        page = Path(tmp) / "page.html"
        page.write_text(f'<!doctype html><meta charset="utf-8"><style>html,body{{margin:0;padding:0;background:#fff}}</style>{svg_text}',
                        encoding="utf-8")
        raw = Path(tmp) / "raw.png"
        base = [br, "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=%s" % scale,
                "--window-size=%d,%d" % (W, H + 160), "--screenshot=%s" % raw,
                "--user-data-dir=%s" % (Path(tmp) / "profile"), "--no-first-run", "--disable-extensions",
                "--default-background-color=FFFFFFFF"]
        if hasattr(os, "geteuid") and os.geteuid() == 0:
            base.append("--no-sandbox")
        url = page.resolve().as_uri()
        last = ""
        for flag in ("--headless=new", "--headless"):
            try:
                if raw.exists():
                    raw.unlink()
                r = subprocess.run(base[:1] + [flag] + base[1:] + [url], capture_output=True, text=True, timeout=120)
                last = (r.stderr or "")[-300:]
            except subprocess.TimeoutExpired:
                last = "timeout"
                continue
            if raw.exists() and raw.stat().st_size > 0:
                break
        if not raw.exists():
            return False, "o navegador nao gerou a imagem: " + last
        if Image is None:
            shutil.copyfile(raw, png_path)
            return True, "PIL ausente: sem recorte"
        im = Image.open(raw).convert("RGB")
        tw_, th_ = int(W * scale), int(H * scale)
        if im.size[0] < tw_ or im.size[1] < th_:
            return False, f"imagem menor que o esperado: {im.size} < {(tw_, th_)}"
        im.crop((0, 0, tw_, th_)).save(png_path, optimize=True)
        return True, br
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def png_fallbacks(svg_path, png_path, W, H, scale):
    try:
        import cairosvg  # type: ignore
        cairosvg.svg2png(url=str(svg_path), write_to=str(png_path), scale=scale)
        return True, "cairosvg"
    except Exception:
        pass
    for exe, args in (("rsvg-convert", ["-z", str(scale), "-o", str(png_path), str(svg_path)]),
                      ("inkscape", [str(svg_path), "--export-type=png", f"--export-filename={png_path}", f"--export-width={int(W * scale)}"]),
                      ("magick", ["-density", str(96 * scale), "-background", "white", str(svg_path), str(png_path)])):
        p = shutil.which(exe)
        if p:
            r = subprocess.run([p] + args, capture_output=True, text=True)
            if r.returncode == 0 and Path(png_path).exists():
                return True, exe
    return False, "nenhum rasterizador disponivel (instale Chrome/Edge ou cairosvg)"


def verify_png(png_path, W, H, scale):
    if Image is None:
        return True, "sem verificacao (Pillow ausente)"
    im = Image.open(png_path).convert("RGB")
    exp = (int(W * scale), int(H * scale))
    ok = abs(im.size[0] - exp[0]) <= 2 and abs(im.size[1] - exp[1]) <= 2
    small = im.resize((64, 64))
    colors = len(set(small.get_flattened_data() if hasattr(small, 'get_flattened_data') else small.getdata()))
    return ok and colors > 8, f"{im.size[0]}x{im.size[1]} (esperado {exp[0]}x{exp[1]}), {colors} cores na amostra"


# --------------------------------------------------------------------------- validacao
def validate(spec):
    errs = []
    if "layout" not in spec:
        errs.append("faltando a chave 'layout' (no raiz, normalmente type=stack).")

    def walk(n, path):
        if not isinstance(n, dict):
            errs.append(f"{path}: no deve ser objeto")
            return
        t = n.get("type")
        if t not in NODE_TYPES:
            errs.append(f"{path}: type invalido {t!r}")
        if t in ("actor", "card", "panel", "datastore", "module", "strip", "band") and not n.get("title"):
            errs.append(f"{path}: 'title' obrigatorio em {t}")
        for i, k in enumerate(n.get("children", [])):
            walk(k, f"{path}.children[{i}]")
    if "layout" in spec:
        walk(spec["layout"], "layout")
    return errs


def main():
    ap = argparse.ArgumentParser(description="Gera diagrama de arquitetura (SVG + PNG) a partir de uma spec JSON.")
    ap.add_argument("spec")
    ap.add_argument("--out", help="prefixo de saida sem extensao (ex.: docs/arquitetura-componentes)")
    ap.add_argument("--scale", type=float, default=2.0, help="escala do PNG (padrao 2 = nitidez retina)")
    ap.add_argument("--no-png", action="store_true")
    ap.add_argument("--check", action="store_true", help="valida e mede, sem gravar arquivos")
    ap.add_argument("--strict", action="store_true", help="avisos de layout viram erro (exit 2)")
    a = ap.parse_args()

    try:
        spec = json.loads(Path(a.spec).read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        print(f"arquivo de spec nao encontrado: {a.spec}", file=sys.stderr)
        return 1
    except json.JSONDecodeError as ex:
        print(f"JSON invalido em {a.spec}: linha {ex.lineno}, coluna {ex.colno}: {ex.msg}", file=sys.stderr)
        return 1
    errs = validate(spec)
    if errs:
        print("Spec invalida:\n  - " + "\n  - ".join(errs), file=sys.stderr)
        return 1
    svg, W, H, ctx = build_svg(spec)
    print(f"layout: {W}x{H}px  fonte: {ctx.meter.sans_family}/{ctx.meter.mono_family}")
    for w in dict.fromkeys(ctx.warnings):
        print("AVISO:", w)
    if a.check:
        return 2 if (a.strict and ctx.warnings) else 0
    if not a.out:
        print("informe --out", file=sys.stderr)
        return 1
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    svg_path = out.with_suffix(".svg")
    svg_path.write_text(svg, encoding="utf-8")
    print("SVG:", svg_path)
    if not a.no_png:
        png_path = out.with_suffix(".png")
        ok, how = png_via_browser(svg, png_path, W, H, a.scale)
        if not ok:
            print("navegador:", how)
            ok, how = png_fallbacks(svg_path, png_path, W, H, a.scale)
        if not ok:
            print("ERRO PNG:", how, file=sys.stderr)
            return 1
        good, info = verify_png(png_path, W, H, a.scale)
        print(("PNG:" if good else "PNG (VERIFICAR):"), png_path, "|", info, "| via", how)
        if not good:
            return 1
    return 2 if (a.strict and ctx.warnings) else 0


if __name__ == "__main__":
    sys.exit(main())


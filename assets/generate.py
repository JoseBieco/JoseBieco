"""
Gera os SVGs do README do perfil (banner, linhas de pesquisa e cards).

Uso:   python assets/generate.py
Saída: assets/*.svg  (um arquivo por idioma: -pt e -en)

Para mudar um texto, edite os dicionários em DADOS e rode de novo.
Os SVGs usam só CSS (o GitHub não executa JavaScript em imagens) e param
de animar quando o sistema pede menos movimento (prefers-reduced-motion).
Todos os cards têm fundo próprio, então funcionam nos temas claro e escuro.
"""

from __future__ import annotations

import base64
import math
import random
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent
SRC = OUT / "source"

# --------------------------------------------------------------------------
# Identidade visual (a mesma do portfólio)
# --------------------------------------------------------------------------
BG = "#0F172A"
PANEL = "#111C33"
BORDER = "#1E293B"
TEXT = "#F8FAFC"
MUTED = "#94A3B8"
TEAL = "#2DD4BF"
SKY = "#38BDF8"
AMBER = "#F59E0B"
VIOLET = "#C084FC"
SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
MONO = "ui-monospace, 'SF Mono', 'Cascadia Code', Consolas, 'Liberation Mono', monospace"

BASE_CSS = f"""
  .sans {{ font-family: {SANS}; }}
  .mono {{ font-family: {MONO}; }}
  @keyframes pulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: .3; }} }}
  @keyframes flow {{ to {{ stroke-dashoffset: -28; }} }}
  @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
"""

# --------------------------------------------------------------------------
# DADOS
# --------------------------------------------------------------------------
DADOS = {
    "pt": {
        "subtitle": "Doutorando em Ciências da Computação e Matemática Computacional · ICMC-USP",
        "areas": "otimização combinatória  /  bilevel  /  aprendizado não supervisionado  /  problemas inversos",
        "pill": "Doutorado em andamento",
        "research": [
            ("Otimização Bilevel", "O líder decide antecipando a resposta do seguidor"),
            ("Aprendizado Não Supervisionado", "K-means agrupando dados sem rótulos"),
            ("Busca Tabu", "Movimentos proibidos para escapar de mínimos locais"),
            ("Branch and Bound", "Ramificar, limitar e podar até o ótimo"),
            ("Redes Complexas", "Epidemia SIR se espalhando por uma rede"),
            ("Problemas Inversos", "Recuperar o sinal a partir de dados ruidosos"),
        ],
        "featured": {
            "status": "Em uso pela comissão de carga docente do SME/ICMC-USP",
            "title": "Distribuidor de Carga",
            "period": "Jul 2024 – presente",
            "desc": "Plataforma web full-stack para atribuir turmas a professores, combinando Busca Tabu e um modelo MILP numa interface colaborativa em tempo real. Resultado da minha dissertação de mestrado.",
            "tags": "Otimização / MILP / Busca Tabu / Colaboração síncrona / RAG",
        },
        "projects": {
            "opti-solver": ("Opti-Solver", "Dez 2025 – presente", "Resolve problemas de otimização linear e discreta com Dual Simplex e Branch and Bound, direto no navegador.", "Simplex / Branch and Bound"),
            "painterpallet": ("PainterPallet Dynamics", "Fev 2026 – Jun 2026", "Redes complexas e simulação de processos dinâmicos (SIR e SEIS) sobre um dataset de obras de arte.", "Redes Complexas / SIR / SEIS"),
            "mdvrp": ("MDVRP com Benders", "Jul 2024 – Dez 2024", "Roteamento de veículos com múltiplos depósitos usando Decomposição de Benders Baseada em Lógica.", "VRP / Benders"),
            "formularios": ("Formulários de Preferência", "Set 2024 – presente", "Coleta as preferências dos docentes que alimentam o Distribuidor de Carga.", "Coleta de dados / Web"),
        },
        "mods": {
            "stride-and-sire": ("Stride & Sire", "Expande o papel dos equídeos sem alterar o espírito do jogo."),
            "dirt-cheap-golems": ("Dirt Cheap Golems", "Golens descartáveis de terra, areia e netherrack que cultivam, defendem e iluminam a base."),
            "talents-vocations": ("Talents & Vocations", "Árvore de talentos e classes movida pelos níveis de experiência."),
        },
    },
    "en": {
        "subtitle": "PhD student in Computer Science and Computational Mathematics · ICMC-USP",
        "areas": "combinatorial optimization  /  bilevel  /  unsupervised learning  /  inverse problems",
        "pill": "PhD in progress",
        "research": [
            ("Bilevel Optimization", "The leader decides anticipating the follower"),
            ("Unsupervised Learning", "K-means clustering unlabeled data"),
            ("Tabu Search", "Forbidden moves to escape local minima"),
            ("Branch and Bound", "Branch, bound and prune until optimal"),
            ("Complex Networks", "An SIR epidemic spreading through a network"),
            ("Inverse Problems", "Recovering a signal from noisy data"),
        ],
        "featured": {
            "status": "In use by the teaching-load committee at SME/ICMC-USP",
            "title": "Load Distributor",
            "period": "Jul 2024 – present",
            "desc": "Full-stack web platform for assigning classes to faculty, combining Tabu Search and a MILP model in a real-time collaborative interface. The outcome of my master's dissertation.",
            "tags": "Optimization / MILP / Tabu Search / Synchronous collaboration / RAG",
        },
        "projects": {
            "opti-solver": ("Opti-Solver", "Dec 2025 – present", "Solves linear and discrete optimization problems with Dual Simplex and Branch and Bound, right in the browser.", "Simplex / Branch and Bound"),
            "painterpallet": ("PainterPallet Dynamics", "Feb 2026 – Jun 2026", "Complex networks and simulation of dynamic processes (SIR and SEIS) on an artwork dataset.", "Complex Networks / SIR / SEIS"),
            "mdvrp": ("MDVRP with Benders", "Jul 2024 – Dec 2024", "Multi-depot vehicle routing using Logic-Based Benders Decomposition.", "VRP / Benders"),
            "formularios": ("Preference Forms", "Sep 2024 – present", "Collects the faculty preferences that feed the Load Distributor.", "Data collection / Web"),
        },
        "mods": {
            "stride-and-sire": ("Stride & Sire", "Expands the role of equines without changing the spirit of the game."),
            "dirt-cheap-golems": ("Dirt Cheap Golems", "Disposable dirt, sand and netherrack golems that farm, defend and light your base."),
            "talents-vocations": ("Talents & Vocations", "A talent tree and class system powered by experience levels."),
        },
    },
}
NAME = "José Eduardo Saroba Bieco"

# --------------------------------------------------------------------------
# Utilitários
# --------------------------------------------------------------------------

def e(s: str) -> str:
    return escape(s, {'"': "&quot;"})


def f(n: float) -> str:
    return f"{n:.1f}".rstrip("0").rstrip(".")


def wrap(text: str, size: float, width: float) -> list[str]:
    """Quebra de linha aproximada (largura média de caractere ≈ 0,52 × tamanho)."""
    per_line = max(10, int(width / (size * 0.52)))
    lines, cur = [], ""
    for word in text.split():
        if len(cur) + len(word) + (1 if cur else 0) > per_line:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}" if cur else word
    if cur:
        lines.append(cur)
    return lines


def text_block(x, y, lines, size, fill, cls="sans", lh=1.45, weight=400):
    tspans = "".join(
        f'<tspan x="{f(x)}" dy="{0 if i == 0 else f(size * lh)}">{e(l)}</tspan>' for i, l in enumerate(lines)
    )
    return f'<text class="{cls}" x="{f(x)}" y="{f(y)}" font-size="{f(size)}" font-weight="{weight}" fill="{fill}">{tspans}</text>'


def svg(w, h, body, css="", title=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{e(title)}">'
        f"<title>{e(title)}</title><style>{BASE_CSS}{css}</style>{body}</svg>"
    )


def card_bg(w, h, r=16):
    return f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="{r}" fill="{BG}" stroke="{BORDER}"/>'


def pill(x, y, label, color=TEAL):
    w = 30 + len(label) * 13 * 0.55
    return (
        f'<rect x="{f(x)}" y="{f(y-16)}" width="{f(w)}" height="26" rx="13" fill="{color}" fill-opacity=".12"/>'
        f'<circle cx="{f(x+14)}" cy="{f(y-3)}" r="4" fill="{color}" style="animation:pulse 2s ease-in-out infinite"/>'
        f'<text class="sans" x="{f(x+26)}" y="{f(y+1)}" font-size="13" fill="{color}">{e(label)}</text>'
    )


def write(name, content):
    (OUT / name).write_text(content, encoding="utf-8")
    print(f"  {name}  ({len(content.encode()) // 1024 or 1} KB)")


# --------------------------------------------------------------------------
# 1. Banner com rede complexa animada
# --------------------------------------------------------------------------

def header(lang):
    d = DADOS[lang]
    W, H = 1200, 300
    rnd = random.Random(7)
    nodes = [(rnd.uniform(600, 1175), rnd.uniform(24, H - 24)) for _ in range(30)]
    edges = set()
    for i, (x, y) in enumerate(nodes):
        near = sorted(range(len(nodes)), key=lambda j: (nodes[j][0] - x) ** 2 + (nodes[j][1] - y) ** 2)[1:3]
        for j in near:
            edges.add(tuple(sorted((i, j))))
    edges = sorted(edges)
    body = [card_bg(W, H, 20)]
    body.append(
        '<defs><linearGradient id="fade" x1="0" x2="1"><stop offset="0.42" stop-color="#fff" stop-opacity="0"/>'
        '<stop offset="0.7" stop-color="#fff" stop-opacity="1"/></linearGradient>'
        '<mask id="m"><rect width="1200" height="300" fill="url(#fade)"/></mask></defs>'
    )
    net = []
    for k, (a, b) in enumerate(edges):
        (x1, y1), (x2, y2) = nodes[a], nodes[b]
        if k % 5 == 0:  # algumas arestas "transportam" algo
            net.append(
                f'<line x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}" stroke="{SKY}" stroke-opacity=".7" '
                f'stroke-dasharray="3 11" style="animation:flow {1.6 + (k % 3) * .5:.1f}s linear infinite"/>'
            )
        else:
            net.append(f'<line x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}" stroke="{TEAL}" stroke-opacity=".28"/>')
    for i, (x, y) in enumerate(nodes):
        hub = i % 6 == 0
        style = f' style="animation:pulse {2.4 + (i % 4) * .4:.1f}s ease-in-out {i * .23:.2f}s infinite"' if hub else ""
        net.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{5 if hub else 3}" fill="{SKY if hub else TEAL}"{style}/>')
    body.append(f'<g mask="url(#m)">{"".join(net)}</g>')
    body.append(f'<text class="sans" x="56" y="122" font-size="46" font-weight="700" fill="{TEXT}" letter-spacing="-0.5">{e(NAME)}</text>')
    body.append(text_block(56, 162, wrap(d["subtitle"], 19, 760), 19, MUTED))
    body.append(f'<text class="mono" x="56" y="212" font-size="14" fill="{TEAL}">{e(d["areas"])}</text>')
    body.append(pill(56, 254, d["pill"]))
    write(f"header-{lang}.svg", svg(W, H, "".join(body), title=f"{NAME}: {d['subtitle']}"))


# --------------------------------------------------------------------------
# 2. Linhas de pesquisa: 6 mini-simulações animadas
# --------------------------------------------------------------------------
TW, TH, GAP = 376, 214, 36


def viz_bilevel():
    # Líder (esq.): curva induzida F(x, y*(x)); seguidor (dir.): parábola com o ponto no mínimo
    pts = []
    for i in range(41):
        x = i / 40
        r = 0.5 + 0.32 * math.sin(2 * math.pi * 1.25 * x + 0.5)
        v = 0.9 * (x - 0.62) ** 2 + (r - 0.22) ** 2
        pts.append((26 + x * 160, 120 - v / 0.62 * 92))
    curve = "M" + " L".join(f"{f(x)},{f(y)}" for x, y in pts)
    evals = [pts[i] for i in (3, 9, 15, 21, 27, 33, 39, 25, 23)]
    dots = "".join(
        f'<circle cx="{f(x)}" cy="{f(y)}" r="3.5" fill="{TEAL}" style="animation:appear 7s {i*.55:.2f}s infinite both"/>'
        for i, (x, y) in enumerate(evals)
    )
    bx, by = min(pts, key=lambda p: -p[1])
    par = "M 214 34 Q 284 190 354 34"
    return (
        f'<path d="{curve}" fill="none" stroke="{TEAL}" stroke-opacity=".45" stroke-dasharray="4 4"/>{dots}'
        f'<text x="{f(bx)}" y="{f(by+16)}" font-size="12" fill="{AMBER}" text-anchor="middle" style="animation:appear 7s 4.4s infinite both">★</text>'
        f'<line x1="200" y1="24" x2="200" y2="124" stroke="{MUTED}" stroke-opacity=".25" stroke-dasharray="2 3"/>'
        f'<path d="{par}" fill="none" stroke="{SKY}" stroke-width="1.75"/>'
        f'<circle r="5.5" fill="{SKY}" stroke="{BG}" stroke-width="2" style="offset-path:path(\'{par}\');animation:follower 3.5s ease-in-out infinite"/>'
    )


def viz_kmeans():
    rnd = random.Random(21)
    centers = [(90, 52, TEAL), (250, 46, SKY), (172, 104, VIOLET)]
    out = []
    for ci, (cx, cy, col) in enumerate(centers):
        for k in range(11):
            x = cx + rnd.gauss(0, 18)
            y = cy + rnd.gauss(0, 11)
            out.append(
                f'<circle cx="{f(x)}" cy="{f(y)}" r="3" fill="{MUTED}" '
                f'style="animation:km{ci} 6s {rnd.uniform(0, .5):.2f}s infinite both"/>'
            )
    for ci, (cx, cy, col) in enumerate(centers):
        out.append(
            # transform de base = posição final (vale quando a animação está desligada)
            f'<g transform="translate({cx} {cy})" style="animation:cent{ci} 6s ease-in-out infinite"><rect x="-6" y="-6" width="12" height="12" rx="2" '
            f'fill="{col}" stroke="{BG}" stroke-width="2" transform="rotate(45)"/></g>'
        )
    return "".join(out)


def kmeans_css():
    centers = [(90, 52, TEAL), (250, 46, SKY), (172, 104, VIOLET)]
    start = [(160, 70), (182, 78), (172, 64)]
    css = ""
    for ci, (cx, cy, col) in enumerate(centers):
        sx, sy = start[ci]
        css += (
            f"@keyframes km{ci} {{ 0%, 25% {{ fill: {MUTED}; }} 40%, 90% {{ fill: {col}; }} 100% {{ fill: {MUTED}; }} }}"
            f"@keyframes cent{ci} {{ 0%, 20% {{ transform: translate({sx}px, {sy}px); }} "
            f"55%, 90% {{ transform: translate({cx}px, {cy}px); }} 100% {{ transform: translate({sx}px, {sy}px); }} }}"
        )
    return css


def tabu_landscape():
    vals = []
    for i in range(40):
        vals.append(0.5 + 0.3 * math.sin(i * 0.55) + 0.2 * math.sin(i * 0.23 + 2) - 0.35 * math.exp(-(((i - 31) / 2.5) ** 2)))
    mn, mx = min(vals), max(vals)
    vals = [(v - mn) / (mx - mn) for v in vals]
    return [(22 + i * 332 / 39, 122 - v * 96) for i, v in enumerate(vals)], vals


def viz_tabu():
    pts, vals = tabu_landscape()
    land = "M" + " L".join(f"{f(x)},{f(y)}" for x, y in pts)
    visit = [3, 7, 9, 8, 10, 11, 12, 13, 17, 19, 20, 18, 21, 22, 23, 24, 28, 31]
    hop = "M" + " L".join(f"{f(pts[i][0])},{f(pts[i][1]-7)}" for i in visit)
    marks = "".join(
        f'<text x="{f(pts[i][0])}" y="{f(pts[i][1]+4)}" font-size="11" fill="{SKY}" text-anchor="middle" class="mono" '
        f'style="animation:appear 8s {k*.4:.2f}s infinite both">×</text>'
        for k, i in enumerate(visit[:-1])
    )
    bx, by = pts[31]
    return (
        f'<path d="{land} L354,130 L22,130 Z" fill="{TEAL}" fill-opacity=".08"/>'
        f'<path d="{land}" fill="none" stroke="{TEAL}" stroke-opacity=".65" stroke-width="1.6"/>{marks}'
        f'<text x="{f(bx)}" y="{f(by+16)}" font-size="12" fill="{AMBER}" text-anchor="middle" style="animation:appear 8s 6.8s infinite both">★</text>'
        f'<circle r="5.5" fill="{TEAL}" stroke="{BG}" stroke-width="2" style="offset-path:path(\'{hop}\');animation:hop 8s ease-in-out infinite"/>'
    )


def viz_bb():
    # (caminho, status) na ordem de exploração; b = ramifica, x = inviável, p = podado, s = incumbente
    order = [("", "b"), ("1", "b"), ("11", "b"), ("111", "x"), ("110", "b"), ("1101", "x"), ("1100", "s"),
             ("10", "b"), ("101", "p"), ("100", "p"), ("0", "b"), ("01", "b"), ("011", "p"), ("010", "s"), ("00", "p")]

    def pos(p):
        lo, hi = 0.0, 1.0
        for b in p:
            mid = (lo + hi) / 2
            lo, hi = (lo, mid) if b == "1" else (mid, hi)
        return 28 + (lo + hi) / 2 * 320, 22 + len(p) * 32

    out = []
    for k, (p, st) in enumerate(order):
        delay = f"{k * .38:.2f}s"
        x, y = pos(p)
        if p:
            px, py = pos(p[:-1])
            dash = "" if p[-1] == "1" else ' stroke-dasharray="3 3"'
            out.append(f'<line x1="{f(px)}" y1="{f(py)}" x2="{f(x)}" y2="{f(y)}" stroke="{MUTED}" stroke-opacity=".45"{dash} style="animation:appear 8s {delay} infinite both"/>')
        if st == "s":
            out.append(f'<text x="{f(x)}" y="{f(y+5)}" font-size="15" fill="{AMBER}" text-anchor="middle" style="animation:appear 8s {delay} infinite both">★</text>')
        else:
            col = {"b": TEAL, "x": MUTED, "p": SKY}[st]
            fill = col if st == "b" else BG
            mark = f'<text x="{f(x)}" y="{f(y+3.5)}" font-size="9" fill="{col}" text-anchor="middle" class="mono">×</text>' if st != "b" else ""
            out.append(f'<g style="animation:appear 8s {delay} infinite both"><circle cx="{f(x)}" cy="{f(y)}" r="5.5" fill="{fill}" stroke="{col}" stroke-width="1.6"/>{mark}</g>')
    return "".join(out)


def viz_sir():
    rnd = random.Random(3)
    nodes = []
    for r in range(3):
        for c in range(7):
            nodes.append((34 + c * 50 + rnd.uniform(-10, 10), 30 + r * 40 + rnd.uniform(-7, 7)))
    edges = set()
    for i, (x, y) in enumerate(nodes):
        for j in sorted(range(len(nodes)), key=lambda j: (nodes[j][0] - x) ** 2 + (nodes[j][1] - y) ** 2)[1:3]:
            edges.add(tuple(sorted((i, j))))
    # Distância (BFS) a partir do nó inicial define quando cada um é infectado
    adj = {i: set() for i in range(len(nodes))}
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    seed, dist, frontier = 10, {10: 0}, [10]
    while frontier:
        nxt = []
        for u in frontier:
            for v in adj[u]:
                if v not in dist:
                    dist[v] = dist[u] + 1
                    nxt.append(v)
        frontier = nxt
    out = [
        f'<line x1="{f(nodes[a][0])}" y1="{f(nodes[a][1])}" x2="{f(nodes[b][0])}" y2="{f(nodes[b][1])}" stroke="{MUTED}" stroke-opacity=".25"/>'
        for a, b in sorted(edges)
    ]
    for i, (x, y) in enumerate(nodes):
        dl = dist.get(i, 6) * 0.7
        out.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="5" fill="{MUTED}" style="animation:sir 9s {dl:.2f}s infinite both"/>')
    return "".join(out)


def viz_inverse():
    n = 64
    truth = []
    for i in range(n):
        v = 0.15 + (0.55 if 12 <= i < 26 else 0) + 0.6 * math.exp(-(((i - 44) / 3.2) ** 2))
        truth.append(v)
    ker = [math.exp(-(d * d) / 18) for d in range(-9, 10)]
    ks = sum(ker)

    def blur(x):
        return [sum(x[min(max(i + d, 0), n - 1)] * ker[d + 9] for d in range(-9, 10)) / ks for i in range(n)]

    rnd = random.Random(5)
    obs = [v + rnd.uniform(-0.02, 0.02) for v in blur(truth)]
    est = obs[:]
    for _ in range(150):  # Landweber
        r = [o - b for o, b in zip(obs, blur(est))]
        g = blur(r)
        est = [v + 1.8 * gi for v, gi in zip(est, g)]
    X = lambda i: 22 + i * 332 / (n - 1)
    Y = lambda v: 124 - v * 98
    path = lambda arr: "M" + " L".join(f"{f(X(i))},{f(Y(v))}" for i, v in enumerate(arr))
    dots = "".join(f'<circle cx="{f(X(i))}" cy="{f(Y(v))}" r="1.6" fill="{MUTED}" fill-opacity=".6"/>' for i, v in enumerate(obs) if i % 2 == 0)
    return (
        f'<path d="{path(truth)}" fill="none" stroke="{MUTED}" stroke-opacity=".55" stroke-dasharray="3 3"/>{dots}'
        f'<path d="{path(est)}" fill="none" stroke="{TEAL}" stroke-width="2.2" pathLength="1" stroke-dasharray="1" '
        f'style="animation:draw 6s ease-in-out infinite"/>'
    )


def research(lang):
    d = DADOS[lang]
    W, H = 3 * TW + 2 * GAP, 2 * TH + GAP
    vizs = [viz_bilevel(), viz_kmeans(), viz_tabu(), viz_bb(), viz_sir(), viz_inverse()]
    css = (
        "@keyframes appear { 0% { opacity: 0; } 6%, 88% { opacity: 1; } 100% { opacity: 0; } }"
        "@keyframes follower { 0%, 100% { offset-distance: 18%; } 50% { offset-distance: 50%; } }"
        "@keyframes hop { 0% { offset-distance: 0%; } 85%, 100% { offset-distance: 100%; } }"
        "@keyframes draw { 0% { stroke-dashoffset: 1; opacity: 1; } 60%, 85% { stroke-dashoffset: 0; opacity: 1; } 100% { stroke-dashoffset: 0; opacity: 0; } }"
        f"@keyframes sir {{ 0%, 4% {{ fill: {MUTED}; }} 8%, 24% {{ fill: {AMBER}; }} 30%, 88% {{ fill: {TEAL}; }} 100% {{ fill: {MUTED}; }} }}"
        + kmeans_css()
    )
    body = []
    for k, ((title, cap), viz) in enumerate(zip(d["research"], vizs)):
        x0 = (k % 3) * (TW + GAP)
        y0 = (k // 3) * (TH + GAP)
        body.append(
            f'<g transform="translate({x0} {y0})">{card_bg(TW, TH, 14)}'
            f'<rect x="12" y="12" width="{TW-24}" height="124" rx="8" fill="{PANEL}"/>'
            f'<g transform="translate(4 8)">{viz}</g>'
            f'<text class="sans" x="20" y="168" font-size="17" font-weight="600" fill="{TEXT}">{e(title)}</text>'
            f'<text class="sans" x="20" y="192" font-size="13" fill="{MUTED}">{e(cap)}</text></g>'
        )
    names = ", ".join(t for t, _ in d["research"])
    write(f"research-{lang}.svg", svg(W, H, "".join(body), css, title=names))


# --------------------------------------------------------------------------
# 3. Projeto em destaque: grade de atribuição se preenchendo
# --------------------------------------------------------------------------

def featured(lang):
    d = DADOS[lang]["featured"]
    W, H = 1200, 270
    body = [card_bg(W, H, 20), pill(40, 52, d["status"])]
    body.append(f'<text class="sans" x="40" y="108" font-size="32" font-weight="700" fill="{TEXT}" letter-spacing="-0.4">{e(d["title"])}</text>')
    body.append(f'<text class="mono" x="40" y="136" font-size="13" fill="{TEAL}">{e(d["period"])}</text>')
    body.append(text_block(40, 170, wrap(d["desc"], 15, 640), 15, MUTED))
    body.append(f'<text class="mono" x="40" y="244" font-size="12" fill="{MUTED}">{e(d["tags"])}</text>')
    # Grade docentes × horários
    gx, gy, cw, ch, g = 760, 38, 58, 26, 7
    rnd = random.Random(17)
    cells = []
    k = 0
    for r in range(7):
        for c in range(6):
            x, y = gx + c * (cw + g), gy + r * (ch + g)
            cells.append(f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="4" fill="none" stroke="{TEAL}" stroke-opacity=".25"/>')
            if rnd.random() < 0.32:
                col = SKY if rnd.random() < 0.2 else TEAL
                cells.append(
                    f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="4" fill="{col}" fill-opacity=".55" '
                    f'style="animation:assign 9s {k * .35:.2f}s infinite both"/>'
                )
                k += 1
    body.append("".join(cells))
    # Dois "usuários" editando ao mesmo tempo
    for i, (col, path) in enumerate([(AMBER, "M 790 60 L 900 125 L 1010 92 L 1110 190 L 860 210 Z"), (VIOLET, "M 1120 50 L 980 160 L 830 140 L 940 220 L 1100 120 Z")]):
        body.append(
            f'<g style="offset-path:path(\'{path}\');animation:cursor {11 + i * 3}s linear infinite">'
            f'<path d="M0 0 L0 14 L4 10 L8 17 L10 16 L6 9 L11 9 Z" fill="{col}" stroke="{BG}" stroke-width="1"/></g>'
        )
    css = (
        "@keyframes assign { 0% { opacity: 0; } 5%, 85% { opacity: 1; } 100% { opacity: 0; } }"
        "@keyframes cursor { from { offset-distance: 0%; } to { offset-distance: 100%; } }"
    )
    write(f"featured-{lang}.svg", svg(W, H, "".join(body), css, title=f'{d["title"]}: {d["desc"]}'))


# --------------------------------------------------------------------------
# 4. Cards de projetos (com um glifo por projeto)
# --------------------------------------------------------------------------

def glyph(key):
    if key == "opti-solver":  # região viável e um vértice "andando" (simplex)
        poly = "M 8 44 L 14 14 L 40 6 L 52 30 L 34 50 Z"
        return (
            f'<path d="{poly}" fill="{TEAL}" fill-opacity=".14" stroke="{TEAL}" stroke-width="1.5"/>'
            f'<circle r="4" fill="{AMBER}" style="offset-path:path(\'{poly}\');animation:walk 6s steps(5) infinite"/>'
        )
    if key == "painterpallet":  # pequena rede
        pts = [(10, 12), (30, 8), (50, 20), (18, 34), (42, 44), (26, 52), (8, 50)]
        es = [(0, 1), (1, 2), (0, 3), (1, 3), (2, 4), (3, 4), (3, 5), (5, 4), (5, 6), (6, 3)]
        out = "".join(f'<line x1="{pts[a][0]}" y1="{pts[a][1]}" x2="{pts[b][0]}" y2="{pts[b][1]}" stroke="{MUTED}" stroke-opacity=".5"/>' for a, b in es)
        out += "".join(
            f'<circle cx="{x}" cy="{y}" r="4" fill="{AMBER if i == 3 else TEAL}"'
            + (' style="animation:pulse 1.8s ease-in-out infinite"' if i == 3 else "")
            + "/>"
            for i, (x, y) in enumerate(pts)
        )
        return out
    if key == "mdvrp":  # depósitos e rotas
        return (
            f'<path d="M 14 16 L 30 6 L 46 14 L 30 26 Z" fill="none" stroke="{TEAL}" stroke-width="1.5" stroke-dasharray="3 3" style="animation:flow 2s linear infinite"/>'
            f'<path d="M 16 42 L 8 54 L 30 56 L 28 40 Z" fill="none" stroke="{SKY}" stroke-width="1.5" stroke-dasharray="3 3" style="animation:flow 2.4s linear infinite"/>'
            f'<rect x="25" y="21" width="10" height="10" fill="{AMBER}"/><rect x="11" y="37" width="10" height="10" fill="{AMBER}"/>'
        )
    # formulários: linhas e caixas marcadas
    out = ""
    for i in range(3):
        y = 10 + i * 17
        out += f'<rect x="6" y="{y}" width="11" height="11" rx="2" fill="none" stroke="{TEAL}" stroke-width="1.5"/>'
        out += f'<path d="M 8.5 {y+5.5} l 2.5 2.5 l 4.5 -5" fill="none" stroke="{TEAL}" stroke-width="1.8" style="animation:appear 4.5s {i*.6:.1f}s infinite both"/>'
        out += f'<rect x="24" y="{y+3}" width="{30 - i*6}" height="5" rx="2.5" fill="{MUTED}" fill-opacity=".45"/>'
    return out


def project_card(lang, key):
    title, period, desc, tags = DADOS[lang]["projects"][key]
    W, H = 590, 190
    body = [
        card_bg(W, H, 16),
        f'<g transform="translate({W-84} 22)">{glyph(key)}</g>',
        f'<text class="sans" x="28" y="50" font-size="21" font-weight="700" fill="{TEXT}">{e(title)}</text>',
        f'<text class="mono" x="28" y="74" font-size="12" fill="{TEAL}">{e(period)}</text>',
        text_block(28, 106, wrap(desc, 14, 470)[:3], 14, MUTED),
        f'<text class="mono" x="28" y="170" font-size="11.5" fill="{MUTED}" fill-opacity=".85">{e(tags)}</text>',
    ]
    css = (
        "@keyframes walk { from { offset-distance: 0%; } to { offset-distance: 100%; } }"
        "@keyframes appear { 0% { opacity: 0; } 10%, 85% { opacity: 1; } 100% { opacity: 0; } }"
    )
    write(f"project-{key}-{lang}.svg", svg(W, H, "".join(body), css, title=f"{title}: {desc}"))


# --------------------------------------------------------------------------
# 5. Cards dos mods (ícone embutido)
# --------------------------------------------------------------------------

def mod_card(lang, key):
    name, desc = DADOS[lang]["mods"][key]
    icon = base64.b64encode((SRC / "mods" / f"{key}.webp").read_bytes()).decode()
    W, H = 388, 150
    body = [
        card_bg(W, H, 14),
        '<defs><clipPath id="ic"><rect x="22" y="24" width="64" height="64" rx="10"/></clipPath></defs>',
        f'<image x="22" y="24" width="64" height="64" clip-path="url(#ic)" href="data:image/webp;base64,{icon}" xlink:href="data:image/webp;base64,{icon}"/>',
        f'<rect x="22" y="24" width="64" height="64" rx="10" fill="none" stroke="{BORDER}"/>',
        f'<text class="sans" x="104" y="46" font-size="17" font-weight="700" fill="{TEXT}">{e(name)}</text>',
        text_block(104, 70, wrap(desc, 13, 262)[:4], 13, MUTED),
    ]
    write(f"mod-{key}-{lang}.svg", svg(W, H, "".join(body), title=f"{name}: {desc}"))


if __name__ == "__main__":
    for lang in ("pt", "en"):
        print(f"[{lang}]")
        header(lang)
        research(lang)
        featured(lang)
        for key in DADOS[lang]["projects"]:
            project_card(lang, key)
        for key in DADOS[lang]["mods"]:
            mod_card(lang, key)

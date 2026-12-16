#!/usr/bin/env python3
"""graficos.py: desenha os gráficos de "IA aberta na mira" a partir de dados.json. Python padrão, sem internet.

  python3 graficos.py                         gera saida/<idioma>/ (SVG claro e escuro + index.html) em PT, EN e ES
  python3 graficos.py --so codigo --lang pt   só um gráfico, só um idioma
  python3 graficos.py --png                   também gera saida/png/ (PT, 1920 px de largura) com rsvg-convert ou chromium
  python3 graficos.py --guia                  também atualiza o bloco entre as marcas GRAFICOS do guia, se ele existir

Todo número vem de dados.json e todo texto de textos/<idioma>.json. Semana que a fonte não traz fica de fora.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from html import escape
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
LINGUAS = ("pt", "en", "es")
LARGO, ESTREITO = 760, 350
# a = abertos (amarelo INEMA) · b = Anthropic/Claude (coral) · n = os outros (cinza)
CORES = {
    "claro": {"--g-a": "#a16207", "--g-b": "#e11d48", "--g-n": "#b4b7c4", "--g-t": "#1a1a22", "--g-m": "#5b5b68", "--g-l": "#e1e3ea", "--g-s": "#ffffff"},
    "escuro": {"--g-a": "#FACC15", "--g-b": "#FB7185", "--g-n": "#5d5d6e", "--g-t": "#e9e9ee", "--g-m": "#9a9aa6", "--g-l": "#272730", "--g-s": "#0c0c10"},
}
ESTILO = """
.cg text{font-family:Inter,system-ui,-apple-system,"Segoe UI",Arial,sans-serif;font-size:13px;fill:var(--g-m)}
.cg .t{fill:var(--g-t);font-weight:600}.cg .v{fill:var(--g-t);font-weight:700;font-size:15px}.cg .n{fill:var(--g-t);font-weight:800;font-size:40px}
.cg .a{fill:var(--g-a)}.cg .b{fill:var(--g-b)}.cg .z{fill:var(--g-n)}.cg .ta{fill:var(--g-a);font-weight:700}.cg .tb{fill:var(--g-b);font-weight:700}
.cg .la,.cg .lb,.cg .lz{fill:none;stroke-width:2.5;stroke-linejoin:round;stroke-linecap:round}
.cg .la{stroke:var(--g-a)}.cg .lb{stroke:var(--g-b)}.cg .lz{stroke:var(--g-n)}
.cg .g{stroke:var(--g-l);stroke-width:1}.cg .ref{stroke:var(--g-m);stroke-width:1;stroke-dasharray:4 4}
.cg .pt{stroke:var(--g-s);stroke-width:2}.cg .cx{fill:none;stroke:var(--g-l);stroke-width:1.5}
"""
PAGINA = """body{margin:0 auto;max-width:860px;padding:24px 16px;background:#0c0c10;color:#e9e9ee;font:16px/1.6 system-ui,sans-serif}
a{color:#FACC15}h1{font-family:Sora,system-ui,sans-serif}h2{font-size:1.25rem;line-height:1.35;margin:.4rem 0}
.cg-art{border-top:1px solid #272730;padding:28px 0}.cg-tipo{display:inline-block;border:1px solid #9a9aa6;border-radius:99px;padding:0 10px;font-size:.8rem;color:#9a9aa6;margin-right:6px}
.cg-sub,.cg-fonte,.cg-un{color:#9a9aa6;font-size:.92rem}.cg-leg span{margin-right:16px;font-size:.92rem}.cg-leg i{display:inline-block;width:12px;height:12px;border-radius:3px;margin-right:6px;vertical-align:-1px}
.cg-leg i.a{background:var(--g-a)}.cg-leg i.b{background:var(--g-b)}.cg-leg i.z{background:var(--g-n)}
.cg-e{display:none}@media(max-width:620px){.cg-l{display:none}.cg-e{display:block}}
table{border-collapse:collapse;margin:8px 0;font-size:.9rem}td,th{border:1px solid #272730;padding:3px 8px;text-align:left}"""


def ler(nome):
    return json.loads((RAIZ / nome).read_text(encoding="utf-8"))


def num(v, dec, lang):
    s = f"{v:,.{dec}f}"
    if lang != "en":
        s = s.replace(",", "_").replace(".", ",").replace("_", ".")
    return s.replace("-", "−")


class Ctx:
    """Dados, textos e idioma de uma rodada, mais os atalhos de formato."""

    def __init__(self, lang):
        self.lang = lang
        self.d = ler("dados.json")
        self.t = ler(f"textos/{lang}.json")
        self.r = self.t["rotulos"]
        self.ui = self.t["ui"]
        self.g = {g["id"]: g for g in self.d["graficos"]}
        self.f = {f["id"]: f for f in self.d["fontes"]}

    def n(self, v, dec=1):
        return num(v, dec, self.lang)

    def pct(self, v, dec=0):
        return self.n(v, dec) + "%"

    def usd(self, v):
        return "US$ " + self.n(v, 2) if self.lang != "en" else "$" + self.n(v, 2)

    def data(self, iso):
        """AAAA-MM-DD → 09/11/2026 (en: Nov 9, 2026); AAAA-MM → nov. 2026; s/d fica como está."""
        p = iso.split("-")
        if len(p) == 3:
            a, m, d = p
            return f"{self.t['meses'][int(m) - 1]} {int(d)}, {a}" if self.lang == "en" else f"{d}/{m}/{a}"
        if len(p) == 2:
            return f"{self.t['meses'][int(p[1]) - 1]} {p[0]}"
        return self.ui["sem_data"] if iso == "s/d" else iso

    def curta(self, iso):
        """Semana: 09/11 (en: Nov 9)."""
        a, m, d = iso.split("-")
        return f"{self.t['meses'][int(m) - 1]} {int(d)}" if self.lang == "en" else f"{d}/{m}"

    def mes(self, iso):
        a, m, _ = iso.split("-")
        return f"{self.t['meses'][int(m) - 1]} {a[2:]}"


# ---------- peças de desenho ----------

def tx(x, y, s, cls="", anc="start"):
    return f'<text x="{x:.1f}" y="{y:.1f}" class="{cls}" text-anchor="{anc}">{escape(str(s))}</text>'


def quebra(s, larg, px=6.9):
    """Quebra um texto em linhas que cabem em `larg` (estimativa de largura por letra)."""
    out, cur = [], ""
    for p in s.split():
        if cur and len(cur + " " + p) * px > larg:
            out.append(cur)
            cur = p
        else:
            cur = (cur + " " + p).strip()
    return out + [cur] if cur else out


def barra(x, y, w, h, cls):
    """Barra deitada: base reta, ponta arredondada."""
    w = max(w, 1)
    r = min(4, w / 2)
    return f'<path d="M{x:.1f} {y:.1f}h{w - r:.1f}q{r} 0 {r} {r}v{h - 2 * r:.1f}q0 {r} -{r} {r}h-{w - r:.1f}z" class="{cls}"/>'


def svg(w, h, corpo, rotulo):
    return f'<svg class="cg" viewBox="0 0 {w} {h:.0f}" role="img" aria-label="{escape(rotulo)}">{corpo}</svg>'


def linhas(c, w, h, semanas, series, ymax, passo, marcas, rotulo, md=16):
    """Linha semanal. series = [(classe, valores)]; marcas = [(índice, valor, texto, classe, posição)].
    posição: "acima" | "abaixo" | "dir" (à direita do ponto) | "dir_acima" | "dir_abaixo"."""
    me, mt, mb = 40, 26, 28
    X = lambda i: me + (w - me - md) * i / (len(semanas) - 1)
    Y = lambda v: mt + (h - mt - mb) * (1 - v / ymax)
    corpo, v = "", 0
    while v <= ymax + 1e-9:
        corpo += f'<path class="g" d="M{me} {Y(v):.1f}H{w - md}"/>' + tx(me - 7, Y(v) + 4.5, f"{v:.0f}%", anc="end")
        v += passo
    if ymax >= 60:
        corpo += f'<path class="ref" d="M{me} {Y(50):.1f}H{w - md}"/>'
    salto = 2 if w > 500 else 4
    meses = [i for i, s in enumerate(semanas) if int(s[8:]) <= 7]
    for k, i in enumerate(meses):
        if k % salto == 0:
            corpo += tx(X(i), h - 7, c.mes(semanas[i]), anc="middle")
    for cls, vals in series:
        corpo += f'<path class="l{cls}" d="M' + "L".join(f"{X(i):.1f} {Y(v):.1f}" for i, v in enumerate(vals)) + '"/>'
    for i, v, s, cls, pos in marcas:
        x, y = X(i), Y(v)
        corpo += f'<circle class="{cls} pt" cx="{x:.1f}" cy="{y:.1f}" r="5"/>'
        if pos.startswith("dir"):
            dy = {"dir": 5, "dir_acima": -4, "dir_abaixo": 14}[pos]
            corpo += tx(x + 10, y + dy, s, "t" + cls)
            continue
        anc = "end" if i > len(semanas) * 0.8 else ("start" if i < len(semanas) * 0.1 else "middle")
        dx = -4 if anc == "end" else (-4 if anc == "start" else 0)
        corpo += tx(x + dx, y - 12 if pos == "acima" else y + 24, s, "t" + cls, anc)
    return svg(w, h, corpo, rotulo)


# onde fica o rótulo de cada marca (só desenho; os números estão em dados.json)
POS = {"m_fim2025": "abaixo", "m_passou50": "acima", "m_marco": "abaixo", "m_nov09": "abaixo", "m_nov23": "acima",
       "m_ate_marco": "acima", "m_jul_antes": "abaixo", "m_jul_depois": "acima"}
POS_CODIGO = {"m_inicio": {"tres": "acima"}, "m_jan": {"anthropic": "acima"},
              "m_nov09": {"anthropic": "acima", "tres": "abaixo"}, "m_nov23": {"tres": "dir_acima", "anthropic": "dir_abaixo"}}


def barras(c, w, itens, maximo, rotulo, alt=20, dir_=110):
    """Barras deitadas com rótulo em cima. itens = [(titulo, [(valor, classe, texto)])]."""
    y, corpo = 4, ""
    esc = (w - dir_) / maximo
    for titulo, bs in itens:
        for ln in quebra(titulo, w):
            corpo += tx(0, y + 13, ln, "t")
            y += 18
        y += 3
        for v, cls, texto in bs:
            corpo += barra(0, y, v * esc, alt, cls) + tx(v * esc + 8, y + 15, texto, "v")
            y += alt + 4
        y += 8
    return svg(w, y, corpo, rotulo)


def leg(itens):
    return '<p class="cg-leg">' + "".join(f'<span><i class="{k}"></i>{escape(s)}</span>' for k, s in itens) + "</p>"


def tabela(cab, linhas_):
    h = "".join(f"<th>{escape(str(x))}</th>" for x in cab)
    b = "".join("<tr>" + "".join(f"<td>{escape(str(x))}</td>" for x in li) + "</tr>" for li in linhas_)
    return f"<table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>"


# ---------- os gráficos: cada função devolve (painéis, tabela); painel = (cabeçalho html, função largura→svg) ----------

def _marca_txt(c, m):
    v = m.get("rotulo", m["valor"])
    return f'{c.r[m["k"]]}: {"~" if m.get("aprox") else ""}{c.pct(v)}'


def g_parte(c, gid):
    g = c.g[gid]
    s = g["serie"]
    sem = [x["semana"] for x in s]
    idx = {x: i for i, x in enumerate(sem)}

    def f(w):
        ms = g["marcas"] if w > 500 else [m for m in g["marcas"] if m["k"] not in ("m_passou50", "m_jul_antes")]
        mk = [(idx[m["semana"]], m["valor"], _marca_txt(c, m), "a", POS[m["k"]]) for m in ms]
        return linhas(c, w, 320 if w > 500 else 260, sem, [("a", [x["pct"] for x in s])], 100, 25, mk, c.t["graficos"][gid]["conclusao"])
    tab = tabela([c.ui["semana"], c.r["abertos"]], [(c.data(x["semana"]), c.pct(x["pct"], 1)) for x in s])
    return [(leg([("a", c.r["abertos"])]) + f'<p class="cg-un">{escape(c.r["un_" + gid])}</p>', f)], tab


def g_codigo(c):
    g = c.g["codigo"]
    s = g["serie"]
    sem = [x["semana"] for x in s]
    idx = {x: i for i, x in enumerate(sem)}

    def f(w):
        mk = []
        for m in g["marcas"]:
            if w < 500 and m["k"] == "m_nov23":
                continue
            i, v = idx[m["semana"]], m["valor"]
            for serie, pos in POS_CODIGO[m["k"]].items():
                mk.append((i, v[serie], c.pct(v[serie], 1 if m["k"] == "m_nov23" else 0), "b" if serie == "anthropic" else "a", pos))
        return linhas(c, w, 320 if w > 500 else 260, sem, [("b", [x["anthropic"] for x in s]), ("a", [x["tres"] for x in s])], 100, 25, mk,
                      c.t["graficos"]["codigo"]["conclusao"], md=64 if w > 500 else 16)
    tab = tabela([c.ui["semana"], "Anthropic", c.r["tres"], "Moonshot AI", "Z.ai", "DeepSeek"],
                 [(c.data(x["semana"]), c.pct(x["anthropic"], 1), c.pct(x["tres"], 1), c.pct(x["moonshot"], 1), c.pct(x["zai"], 1), c.pct(x["deepseek"], 1)) for x in s])
    return [(leg([("b", "Anthropic"), ("a", c.r["tres"])]) + f'<p class="cg-un">{escape(c.r["un_codigo"])}</p>', f)], tab


def g_china(c):
    per = c.g["china"]["periodos"]
    ps, tab = [], ""
    for k in ("completo", "ultimas8"):
        p = per[k]
        it = [(f'{x["lab"]} · {c.r["pais_" + x["pais"]]}', [(x["tokens"], "a" if x["pais"] == "China" else "z", c.pct(x["tokens"], 1))]) for x in p["linhas"]]
        cab = f'<p class="cg-un"><b>{escape(c.r["per_" + k])}</b>: {escape(c.r["china_soma"].format(n=p["n_china"], total=p["n_total"], pct=c.pct(p["soma_china"])))}</p>'
        ps.append((cab, lambda w, it=it, k=k: barras(c, w, it, 60, c.r["per_" + k], alt=14)))
        tab += tabela([c.r["per_" + k], c.r["pais"], c.r["un_china"]], [(x["lab"], c.r["pais_" + x["pais"]], c.pct(x["tokens"], 2)) for x in p["linhas"]])
    ps[0] = (leg([("a", c.r["pais_China"]), ("z", c.r["pais_EUA"])]) + ps[0][0], ps[0][1])
    return ps, tab


def g_preco(c):
    g = c.g["preco"]
    a, b = g["semanas"]

    def f(w):
        it = [(f'{x["lab"]} ({c.r["aberto" if x["aberto"] else "fechado"]})',
               [(x["antes"], "z", f'{c.curta(a)}: {c.usd(x["antes"])}'), (x["depois"], "a" if x["aberto"] else "b", f'{c.curta(b)}: {c.usd(x["depois"])} (−{c.n(x["queda_pct"], 0)}%)')]) for x in g["precos"]]
        return barras(c, w, it, 3.2 if w > 500 else 3.6, c.t["graficos"]["preco"]["conclusao"], dir_=190)

    def k(w):
        it = [(f'{x["modelo"]} ({c.r["aberto" if x["aberto"] else "fechado"]})', [(x["usd"], "a" if x["aberto"] else "z", c.usd(x["usd"]))]) for x in g["modelos_outubro"]]
        return barras(c, w, it, 1.0, c.r["outubro"], dir_=90)
    tab = tabela([c.r["un_preco"], c.data(a), c.data(b), c.r["queda"]], [(x["lab"], c.usd(x["antes"]), c.usd(x["depois"]), "−" + c.pct(x["queda_pct"], 1)) for x in g["precos"]])
    tab += tabela([c.r["outubro"], c.r["un_preco"]], [(x["modelo"], c.usd(x["usd"])) for x in g["modelos_outubro"]])
    return [(leg([("z", c.data(a)), ("a", c.r["aberto"]), ("b", c.r["fechado"])]) + f'<p class="cg-un">{escape(c.r["un_preco"])}</p>', f),
            (f'<p class="cg-un"><b>{escape(c.r["outubro"])}</b></p>', k)], tab


def g_distancia(c):
    fs = c.g["distancia"]["faixas"]

    def txt(x):
        return c.n(x["min"], 1 if x["min"] % 1 else 0) if x["min"] == x["max"] else c.r["de_a"].format(a=c.n(x["min"], 0), b=c.n(x["max"], 0))

    def f(w):
        esc, y, corpo = (w - 130) / 12, 4, ""
        corpo += "".join(f'<path class="g" d="M{m * esc:.1f} 0V{len(fs) * 62 + 4}"/>' for m in range(0, 13, 2))
        for x in fs:
            corpo += tx(0, y + 13, c.r[x["k"]], "t")
            y += 21
            if x["min"] == x["max"]:
                corpo += f'<circle class="a pt" cx="{x["min"] * esc:.1f}" cy="{y + 10}" r="9"/>'
            else:
                corpo += f'<rect x="{x["min"] * esc:.1f}" y="{y}" width="{(x["max"] - x["min"]) * esc:.1f}" height="20" rx="4" class="z"/>'
            corpo += tx(x["max"] * esc + 14, y + 15, txt(x) + " " + c.r["meses_u"], "v")
            y += 41
        corpo += "".join(tx(m * esc, y + 12, str(m), anc="middle") for m in range(0, 13, 2))
        return svg(w, y + 18, corpo, c.t["graficos"]["distancia"]["conclusao"])
    tab = tabela(["", c.r["un_distancia"]], [(c.r[x["k"]], txt(x)) for x in fs])
    return [(f'<p class="cg-un">{escape(c.r["un_distancia"])}</p>', f)], tab


def g_historia(c):
    lados = c.g["1473-2026"]["lados"]

    def quando(e):
        return c.data(e["quando"]) if re.fullmatch(r"\d{4}-\d\d-\d\d", e["quando"]) else c.r.get("q_" + e["quando"], e["quando"])

    def coluna(x0, lw, lado):
        y, corpo = 4, tx(x0, 18, c.r[lado["k"]], "v")
        y = 34
        for e in lado["eventos"]:
            corpo += f'<circle class="{"a" if lado["k"] == "lado_2026" else "z"}" cx="{x0 + 6}" cy="{y + 10}" r="6"/>'
            corpo += tx(x0 + 20, y + 15, quando(e), "t") + tx(x0 + lw - 4, y + 15, c.ui[e["tipo"]], anc="end")
            y += 20
            for ln in quebra(c.r[e["k"]], lw - 24):
                corpo += tx(x0 + 20, y + 15, ln)
                y += 18
            y += 14
        return corpo, y

    def f(w):
        if w > 500:
            lw = (w - 24) / 2
            a, ya = coluna(0, lw, lados[0])
            b, yb = coluna(lw + 24, lw, lados[1])
            return svg(w, max(ya, yb), a + f'<path class="g" d="M{lw + 12:.1f} 0V{max(ya, yb):.0f}"/>' + b, c.t["graficos"]["1473-2026"]["conclusao"])
        a, ya = coluna(0, w, lados[0])
        b, yb = coluna(0, w, lados[1])
        return svg(w, ya + yb + 10, a + f'<g transform="translate(0 {ya + 10:.0f})">{b}</g>', c.t["graficos"]["1473-2026"]["conclusao"])
    tab = tabela([c.r["quando"], c.r["o_que"], c.ui["tipo"]], [(quando(e), c.r[e["k"]], c.ui[e["tipo"]]) for la in lados for e in la["eventos"]])
    return [(leg([("z", c.r["lado_1473"]), ("a", c.r["lado_2026"])]), f)], tab


DESENHO = {"aberta-tokens": lambda c: g_parte(c, "aberta-tokens"), "aberta-gasto": lambda c: g_parte(c, "aberta-gasto"),
           "codigo": g_codigo, "china": g_china, "preco": g_preco, "distancia": g_distancia, "1473-2026": g_historia}


# ---------- montagem ----------

def fontes_html(c, ids):
    out = []
    for i in ids:
        f = c.f[i]
        out.append(f'<a href="{escape(f["url"])}" target="_blank" rel="noopener">{escape(f.get(f"nome_{c.lang}", f["nome"]))}</a> ({c.data(f["publicado"])})')
    return "; ".join(out)


def artigo(c, gid, n):
    g, t, ui = c.g[gid], c.t["graficos"][gid], c.ui
    paineis, tab = DESENHO[gid](c)
    fig = "".join(f'<div class="cg-painel">{cab}<div class="cg-l">{f(LARGO)}</div><div class="cg-e">{f(ESTREITO)}</div></div>' for cab, f in paineis)
    tipos = "".join(f'<span class="cg-tipo">{escape(ui[x])}</span>' for x in g["tipo"])
    return f"""<article class="cg-art" id="g-{gid}">
  <p>{n}. {escape(t["nome"])} {tipos}</p>
  <h2>{escape(t["conclusao"])}</h2>
  <p class="cg-sub">{escape(t["sub"])}</p>
  <div class="cg-fig">{fig}</div>
  <p><b>{escape(ui["mostra"])}</b> {escape(t["mostra"])}</p>
  <p><b>{escape(ui["cuidado"])}</b> {escape(t["cuidado"])}</p>
  <details><summary>{escape(ui["tabela"])}</summary>{tab}</details>
  <p class="cg-fonte"><b>{escape(ui["fonte"])}:</b> {fontes_html(c, g["fontes"])}. {escape(ui["lido"])} {c.data(c.d["lido_em"])}.</p>
</article>"""


def bloco(c, ids):
    return "\n".join(artigo(c, i, n + 1) for n, i in enumerate(ids))


def css():
    v = lambda m: ";".join(f"{k}:{x}" for k, x in CORES[m].items())
    return f":root{{{v('escuro')}}}body.light{{{v('claro')}}}{ESTILO}{PAGINA}"


def rodape(c, gid):
    g = c.g[gid]
    # nome_<lang> quando o nome da fonte tem palavra em português (ex.: "governo britânico"; conferência EN, 16/12/2026)
    nomes = "; ".join(dict.fromkeys(c.f[i].get(f"nome_{c.lang}", c.f[i]["nome"]).split(",")[0] + f' ({c.data(c.f[i]["publicado"])})' for i in g["fontes"]))
    extra = f' {c.ui["dados_ate"]} {c.data("2026-11-30")}.' if any(i.startswith("or-") for i in g["fontes"]) else ""
    tipos = " · ".join(c.ui[x] for x in g["tipo"])
    return f'{c.ui["fonte"]}: {nomes}.{extra} {c.ui["lido"]} {c.data(c.d["lido_em"])}. {tipos}.'


def svg_solto(c, gid, f, modo, larg, sub_quadro=None):
    """SVG que abre sozinho: título, fonte e data dentro da imagem, cores fixas do tema.
    sub_quadro: no 2º quadro em diante, o rótulo do próprio quadro (ex.: "Preço médio em outubro de 2026")
    entra no lugar do subtítulo geral, que descreve só o 1º quadro (revisor do guia, 16/12/2026)."""
    cor = CORES[modo]
    m = re.match(r'<svg class="cg" viewBox="0 0 (\d+) ([\d.]+)"[^>]*>(.*)</svg>$', f(larg), re.S)
    w, h, corpo = int(m[1]), float(m[2]), m[3]
    est = ESTILO
    for k, x in cor.items():
        est = est.replace(f"var({k})", x)
    t = c.t["graficos"][gid]
    tit = quebra(t["conclusao"], larg, 11.6)
    sub = quebra(sub_quadro or t["sub"], larg)
    pe = quebra(rodape(c, gid), larg)
    topo = 24 * len(tit) + 18 * len(sub) + 30
    alt = int(topo + h + 18 * len(pe) + 34)
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" class="cg" viewBox="0 0 {w + 40} {alt}" width="{w + 40}" height="{alt}" role="img">'
         f'<title>{escape(t["conclusao"])}</title><style>{est}</style><rect width="100%" height="100%" fill="{cor["--g-s"]}"/><g transform="translate(20 0)">')
    for k, ln in enumerate(tit):
        s += f'<text x="0" y="{34 + 24 * k}" style="font-size:19px;font-weight:800;fill:{cor["--g-t"]}">{escape(ln)}</text>'
    for k, ln in enumerate(sub):
        s += tx(0, 30 + 24 * len(tit) + 18 * k, ln)
    s += f'<g transform="translate(0 {topo})">{corpo}</g>'
    for k, ln in enumerate(pe):
        s += tx(0, topo + h + 26 + 18 * k, ln)
    return s + "</g></svg>\n"


def gera(lang, so=None):
    c = Ctx(lang)
    ids = [g["id"] for g in c.d["graficos"] if so in (None, g["id"])]
    dest = RAIZ / "saida" / lang
    dest.mkdir(parents=True, exist_ok=True)
    k = 0
    for gid in ids:
        for i, (cab, f) in enumerate(DESENHO[gid](c)[0]):
            rot = re.sub(r"\s+([:;,.])", r"\1", re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", cab))).strip() if i else None
            for modo in CORES:
                (dest / f"{gid}-{i + 1}-{modo}.svg").write_text(svg_solto(c, gid, f, modo, LARGO, rot), encoding="utf-8")
                k += 1
    if so is None:
        ui = c.ui
        (dest / "index.html").write_text(
            f'<!DOCTYPE html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>{escape(ui["titulo"])}</title><style>{css()}</style></head><body>'
            f'<h1>{escape(ui["titulo"])}</h1><p>{escape(ui["aviso"])}</p>{bloco(c, ids)}</body></html>\n', encoding="utf-8")
    return k


def png(largura=1920):
    """saida/pt/*.svg → saida/png/*.png com 1920 px de largura (rsvg-convert, ou chromium sem janela)."""
    dest = RAIZ / "saida" / "png"
    dest.mkdir(parents=True, exist_ok=True)
    svgs = sorted((RAIZ / "saida" / "pt").glob("*.svg"))
    rsvg = shutil.which("rsvg-convert")
    cr = next((x for x in ("chromium", "chromium-browser", "google-chrome") if shutil.which(x)), None)
    if not rsvg and not cr:
        sys.exit("não achei rsvg-convert nem chromium: instale um deles para gerar PNG")
    for s in svgs:
        out = dest / (s.stem + ".png")
        if rsvg:
            subprocess.run([rsvg, "-w", str(largura), "-o", str(out), str(s)], check=True)
            continue
        w, h = map(float, re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', s.read_text(encoding="utf-8")).groups())
        alt = round(h * largura / w)
        # pasta temporária dentro do repo: o chromium do snap só lê e grava dentro da home
        with tempfile.TemporaryDirectory(dir=RAIZ / "saida") as tmp:
            pg = Path(tmp) / "p.html"
            pg.write_text(f'<html><body style="margin:0"><img src="{s.as_uri()}" style="width:{largura}px;height:{alt}px;display:block"></body></html>', encoding="utf-8")
            subprocess.run([cr, "--headless", "--disable-gpu", "--hide-scrollbars", f"--window-size={largura},{alt}",
                            f"--screenshot={Path(tmp) / 'p.png'}", pg.as_uri()], check=True, capture_output=True, timeout=120)
            shutil.move(str(Path(tmp) / "p.png"), out)
    return len(svgs)


def no_guia(lang):
    """Troca o miolo entre as marcas <!-- GRAFICOS:INI --> e <!-- GRAFICOS:FIM --> do guia, se ele existir."""
    arq = RAIZ / "guia" / ("" if lang == "pt" else lang) / "index.html"
    if not arq.exists():
        return False
    c = Ctx(lang)
    s = arq.read_text(encoding="utf-8")
    ini, fim = "<!-- GRAFICOS:INI -->", "<!-- GRAFICOS:FIM -->"
    if s.count(ini) != 1 or s.count(fim) != 1:
        sys.exit(f"{arq}: falta a marca {ini} ou {fim}")
    a, resto = s.split(ini)
    arq.write_text(a + ini + "\n" + bloco(c, [g["id"] for g in c.d["graficos"]]) + "\n" + fim + resto.split(fim)[1], encoding="utf-8")
    return True


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--so", choices=list(DESENHO))
    a.add_argument("--lang", choices=LINGUAS)
    a.add_argument("--png", action="store_true")
    a.add_argument("--guia", action="store_true")
    a = a.parse_args()
    for lang in [a.lang] if a.lang else LINGUAS:
        print(f"{lang}: {gera(lang, a.so)} SVG em saida/{lang}/" + ("; guia atualizado" if a.guia and no_guia(lang) else ""))
    if a.png:
        print(f"png: {png()} imagens em saida/png/ (1920 px)")


if __name__ == "__main__":
    main()

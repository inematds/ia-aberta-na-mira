#!/usr/bin/env python3
"""extrair_openrouter.py: copia para dados.json só as séries do OpenRouter que os gráficos usam.

  python3 ferramentas/extrair_openrouter.py <caminho>/state-of-ai-2026.json

O JSON público do relatório fica em https://openrouter.ai/state-of-ai-2026.json (chart_data por figura).
Figuras usadas: IV.1 (chart II.1), IV.2 (II.2), IV.7 (II.5b), V.7 (III.7). Nada é estimado: semana que
a fonte não traz fica de fora. Roda sem internet, com o arquivo já baixado.
"""
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
INICIO, FIM = "2025-12-01", "2026-11-23"
PAIS = {"\U0001F1E8\U0001F1F3": "China", "\U0001F1FA\U0001F1F8": "EUA"}


def pct(v):
    return round(100 * v, 2)


def semanas(pts):
    return {s: v for s, v in pts if INICIO <= s <= FIM}


def main(arq):
    o = json.loads(Path(arq).read_text(encoding="utf-8"))
    cd = {c["id"]: c for c in o["chart_data"] if "id" in c}
    d = json.loads((RAIZ / "dados.json").read_text(encoding="utf-8"))
    g = {x["id"]: x for x in d["graficos"]}

    # IV.1: parte dos abertos em tokens e em gasto
    vis = {v["label"]: v for v in cd["II.1"]["views"]}
    for gid, aba in (("aberta-tokens", "Tokens"), ("aberta-gasto", "Spend")):
        s = semanas(next(x for x in vis[aba]["series"] if x["key"] == "open")["pts"])
        g[gid]["serie"] = [{"semana": k, "pct": pct(v)} for k, v in sorted(s.items())]

    # IV.7: gasto em programação por laboratório (média móvel de 4 semanas)
    aba = next(v for v in cd["II.5b"]["views"] if v["label"] == "Spend")
    lab = {x["key"]: semanas(x["pts"]) for x in aba["series"]}
    serie = []
    for k in sorted(lab["anthropic"]):
        m, z, ds = lab["moonshotai"][k], lab["z-ai"][k], lab["deepseek"][k]
        serie.append({"semana": k, "anthropic": pct(lab["anthropic"][k]), "moonshot": pct(m), "zai": pct(z),
                      "deepseek": pct(ds), "tres": pct(m + z + ds)})
    g["codigo"]["serie"] = serie

    # IV.2: dez maiores laboratórios abertos, com o país
    per = {}
    for v, chave, sem in zip(cd["II.2"]["views"], ("completo", "ultimas8"), (None, 8)):
        linhas = [{"lab": r[0], "pais": PAIS[f], "tokens": r[1]} for r, f in zip(v["rows"], v["flags"])]
        china = [x for x in linhas if x["pais"] == "China"]
        per[chave] = {"legenda_fonte": v["caption"], "semanas": sem, "linhas": linhas,
                      "n_china": len(china), "n_total": len(linhas), "soma_china": round(sum(x["tokens"] for x in china), 2)}
    g["china"]["periodos"] = per

    # V.7: preço efetivo médio por laboratório, 05/01 × 09/11
    pain = {p["title"]: p for p in cd["III.7"]["panels"]}
    precos = []
    for nome in g["preco"]["laboratorios"]:
        p = pain[nome]
        a, b = p["start"][1], p["end"][1]
        precos.append({"lab": nome, "aberto": nome in g["preco"]["abertos"], "antes": round(a, 2), "depois": round(b, 2),
                       "queda_pct": round(100 * (a - b) / a, 1)})
    g["preco"]["precos"] = precos

    # valores das marcas saem da própria série
    for gid in ("aberta-tokens", "aberta-gasto", "codigo"):
        idx = {x["semana"]: x for x in g[gid]["serie"]}
        for m in g[gid]["marcas"]:
            x = idx[m["semana"]]
            m["valor"] = x["pct"] if "pct" in x else {"anthropic": x["anthropic"], "tres": x["tres"]}

    (RAIZ / "dados.json").write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"dados.json: {len(g['aberta-tokens']['serie'])} semanas de tokens, {len(serie)} de código, "
          f"{len(precos)} laboratórios com preço, China {per['completo']['soma_china']}% / {per['ultimas8']['soma_china']}%")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])

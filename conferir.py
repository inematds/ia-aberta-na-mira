#!/usr/bin/env python3
"""conferir.py: o placar dos sinais. Python padrão, sem internet.

  python3 conferir.py                      lista os sinais e mostra quais já passaram da data
  python3 conferir.py --vencidos           só os que já dá para conferir
  python3 conferir.py --hoje 2027-04-01    finge que hoje é outra data
  python3 conferir.py --lang en            textos em inglês (ou es)
  python3 conferir.py --registra trace-act-comissao nao_aconteceu --valor "sem ação" --fonte https://... --nota "página lida em 01/04/2027"

Resultado: aconteceu | nao_aconteceu | mudou. Com "mudou", dê uma data nova: --confere-em AAAA-MM-DD.
Sem fonte com http(s), não registra.
"""
import argparse
import datetime as dt
import json
import sys
from pathlib import Path

ARQ = Path(__file__).resolve().parent / "tendencias.json"
MARCA = {"aberto": "[ ]", "aconteceu": "[x]", "nao_aconteceu": "[-]", "mudou": "[~]"}


def vencidos(d, hoje):
    """Sinais ainda sem resposta final cuja data já chegou."""
    return [t for t in d["tendencias"] if t["estado"] in ("aberto", "mudou") and dt.date.fromisoformat(t["confere_em"]) <= hoje]


def registra(d, ident, estado, valor, fonte, nota, hoje, nova=None):
    t = next((x for x in d["tendencias"] if x["id"] == ident), None)
    if t is None:
        raise ValueError(f"sinal não existe: {ident}")
    if not (fonte or "").startswith(("http://", "https://")):
        raise ValueError("falta a fonte: passe --fonte com o endereço da página onde está o dado")
    if not valor:
        raise ValueError("falta o que você achou: passe --valor")
    if estado == "mudou" and not nova:
        raise ValueError("com 'mudou', diga a nova data: --confere-em AAAA-MM-DD")
    if nova:
        dt.date.fromisoformat(nova)
    t["historico"].append({"em": hoje.isoformat(), "estado": estado, "valor": valor, "fonte": fonte, "nota": nota or "", "conferia_em": t["confere_em"]})
    t["estado"] = estado
    if nova:
        t["confere_em"] = nova
    return t


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--vencidos", action="store_true")
    a.add_argument("--hoje", type=dt.date.fromisoformat, default=dt.date.today())
    a.add_argument("--lang", choices=("pt", "en", "es"), default="pt")
    a.add_argument("--registra", nargs=2, metavar=("ID", "RESULTADO"))
    a.add_argument("--valor")
    a.add_argument("--fonte")
    a.add_argument("--nota")
    a.add_argument("--confere-em")
    a.add_argument("--arquivo", type=Path, default=ARQ)
    a = a.parse_args(argv)
    d = json.loads(a.arquivo.read_text(encoding="utf-8"))
    if a.registra:
        ident, estado = a.registra
        if estado not in ("aconteceu", "nao_aconteceu", "mudou"):
            sys.exit("resultado deve ser: aconteceu, nao_aconteceu ou mudou")
        try:
            t = registra(d, ident, estado, a.valor, a.fonte, a.nota, a.hoje, a.confere_em)
        except ValueError as e:
            sys.exit(str(e))
        a.arquivo.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"registrado: {t['id']} = {estado} ({a.valor})")
        return
    venc = vencidos(d, a.hoje)
    lista = venc if a.vencidos else sorted(d["tendencias"], key=lambda t: t["confere_em"])
    ui = json.loads((ARQ.parent / f"textos/{a.lang}.json").read_text(encoding="utf-8"))["ui"]
    for t in lista:
        x = t[a.lang]
        print(f"{MARCA[t['estado']]} {t['confere_em']}{'  << ' + ui['para_conferir'] if t in venc else ''}  {t['id']}\n"
              f"    {x['tendencia']}\n    {x['sinal']}\n    {ui['confirma']} {x['confirma']} · {ui['derruba']} {x['derruba']}\n    {t['onde_conferir']}")
    print(f"\n{len(venc)} / {len(d['tendencias'])} · {a.hoje.isoformat()}")


if __name__ == "__main__":
    main()

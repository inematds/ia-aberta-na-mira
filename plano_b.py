#!/usr/bin/env python3
"""plano_b.py: quanto do seu trabalho depende de UMA IA paga? Nota de 0 a 10 + as 3 ações mais urgentes.

  python3 plano_b.py                                  pergunta uma a uma (sim/não)
  python3 plano_b.py --arquivo exemplos/meu-uso.json  lê as respostas de um arquivo
  python3 plano_b.py --respostas sim,sim,nao,nao,nao,nao,sim,nao   as 8 respostas na ordem das perguntas
  python3 plano_b.py --lang en --arquivo exemplos/uso-com-plano-b.json
  python3 plano_b.py --json --arquivo exemplos/meu-uso.json          saída em JSON

Aceita sim/não, yes/no, sí/no, s/n, y/n, true/false, 1/0. Não baixa nem roda modelo nenhum: só orienta.
Python padrão, sem internet.
"""
import argparse
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
# (id, a resposta que aumenta a dependência, peso). Os pesos somam 10.
PERGUNTAS = [
    ("so_um_provedor", True, 2.0),
    ("dados_sensiveis", True, 1.5),
    ("para_se_recusar", True, 1.5),
    ("segunda_conta", False, 1.5),
    ("testou_aberto", False, 1.0),
    ("sabe_custo", False, 1.0),
    ("guarda_pedidos", False, 1.0),
    ("sabe_o_que_para", False, 0.5),
]
SIM = {"sim", "s", "yes", "y", "si", "sí", "true", "1", "verdadeiro", "verdadero"}
NAO = {"nao", "não", "n", "no", "false", "0", "falso"}


def resposta(v):
    """Converte a resposta em True (sim) ou False (não). Erro se não entender."""
    if isinstance(v, bool):
        return v
    s = str(v).strip().lower()
    if s in SIM:
        return True
    if s in NAO:
        return False
    raise ValueError(v)


def avalia(resp):
    """resp = {id: bool}. Devolve (nota, ids das ações em ordem de urgência)."""
    faltam = [p for p, _, _ in PERGUNTAS if p not in resp]
    if faltam:
        raise ValueError("faltam respostas: " + ", ".join(faltam))
    riscos = [(p, peso) for k, (p, ruim, peso) in enumerate(PERGUNTAS) if resp[p] == ruim]
    nota = round(sum(peso for _, peso in riscos), 1)
    # mais peso primeiro; empate fica na ordem da lista
    urgentes = [p for p, _ in sorted(riscos, key=lambda x: -x[1])][:3]
    return nota, urgentes


def nivel(nota):
    return "nivel_baixo" if nota <= 3 else ("nivel_medio" if nota <= 6.5 else "nivel_alto")


def textos(lang):
    return json.loads((RAIZ / f"textos/{lang}.json").read_text(encoding="utf-8"))["plano_b"]


def relatorio(resp, lang):
    t = textos(lang)
    nota, urg = avalia(resp)
    dec = lambda v: (f"{v:.1f}" if lang == "en" else f"{v:.1f}".replace(".", ","))
    linhas = [t["titulo"], "", f"{t['nota']}: {dec(nota)} / 10", t[nivel(nota)], "", t["acoes"] + ":"]
    linhas += [f"  {i + 1}. {t['acoes_por_pergunta'][p]}" for i, p in enumerate(urg)] or ["  " + t["nada"]]
    linhas += ["", t["aviso"]]
    return "\n".join(linhas)


def le_arquivo(arq):
    d = json.loads(Path(arq).read_text(encoding="utf-8"))
    return {p: resposta(d["respostas"][p]) for p, _, _ in PERGUNTAS if p in d["respostas"]}


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--arquivo")
    a.add_argument("--respostas")
    a.add_argument("--lang", choices=("pt", "en", "es"), default="pt")
    a.add_argument("--json", action="store_true")
    a = a.parse_args(argv)
    t = textos(a.lang)
    try:
        if a.arquivo:
            resp = le_arquivo(a.arquivo)
        elif a.respostas:
            vs = [x for x in a.respostas.split(",")]
            if len(vs) != len(PERGUNTAS):
                sys.exit(f"--respostas precisa de {len(PERGUNTAS)} valores, na ordem: " + ", ".join(p for p, _, _ in PERGUNTAS))
            resp = {p: resposta(v) for (p, _, _), v in zip(PERGUNTAS, vs)}
        else:
            print(t["intro"])
            resp = {}
            for p, _, _ in PERGUNTAS:
                while p not in resp:
                    try:
                        resp[p] = resposta(input(f"{t['perguntas'][p]} ({t['pergunta']}) "))
                    except ValueError:
                        print(t["invalida"])
        nota, urg = avalia(resp)
    except (ValueError, KeyError) as e:
        sys.exit(f"{t['invalida']} ({e})")
    if a.json:
        print(json.dumps({"nota": nota, "nivel": nivel(nota), "acoes": urg}, ensure_ascii=False))
    else:
        print(relatorio(resp, a.lang))


if __name__ == "__main__":
    main()

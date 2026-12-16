#!/usr/bin/env python3
"""Testes do kit. Rodar: python3 testes/test_kit.py (sem internet, sem biblioteca de fora).

Lista de palavras proibidas (opcional): FONTE_PROIBIDA=<arquivo com uma palavra por linha> python3 testes/test_kit.py
"""
import contextlib
import datetime as dt
import io
import json
import os
import re
import shutil
import sys
import tempfile
import unittest
import xml.dom.minidom
from pathlib import Path

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
import conferir  # noqa: E402
import graficos  # noqa: E402
import plano_b  # noqa: E402

D = json.loads((R / "dados.json").read_text(encoding="utf-8"))
T = json.loads((R / "tendencias.json").read_text(encoding="utf-8"))
G = {g["id"]: g for g in D["graficos"]}
# idioma que ainda não existe (antes da tradução) fica de fora: os testes de EN/ES falham, o de PT roda
TX = {l: json.loads((R / f"textos/{l}.json").read_text(encoding="utf-8")) for l in graficos.LINGUAS if (R / f"textos/{l}.json").exists()}
# números que não são dado: ordinal, contagens de ações e de meses da revisão
LIVRES = {"0", "1", "2", "3"}


def numeros_dos_dados():
    """Todo número de dados.json (gráficos), arredondado a 0, 1 e 2 casas."""
    vals = []

    def anda(o):
        if isinstance(o, dict):
            [anda(v) for v in o.values()]
        elif isinstance(o, list):
            [anda(v) for v in o]
        elif isinstance(o, (int, float)) and not isinstance(o, bool):
            vals.append(abs(o))
    anda(D["graficos"])
    return {f"{v:.{n}f}" for v in vals for n in (0, 1, 2)}


def limpa(frase):
    """Tira nomes com número (Kimi K3.1 Pro), datas (09/11/2026, 09/11) e anos (1473, 2026)."""
    for nome in sorted(D["nomes_com_numero"], key=len, reverse=True):
        frase = frase.replace(nome, " ")
    frase = re.sub(r"\b\d{1,2}/\d{1,2}(/\d{4})?\b", " ", frase)
    frase = re.sub(r"\b(1[4-9]|20)\d\d\b", " ", frase)
    return frase


def numeros(frase):
    return [n.replace(",", ".") for n in re.findall(r"\d+(?:[.,]\d+)?", limpa(frase))]


def frases(lang):
    t = TX[lang]
    out = [v for g in t["graficos"].values() for v in g.values()] + list(t["rotulos"].values())
    out += [v for x in T["tendencias"] for v in x[lang].values()]
    return out


class Kit(unittest.TestCase):
    def test_01_todo_grafico_tem_fonte_com_url_e_data(self):
        ids = {f["id"] for f in D["fontes"]}
        for f in D["fontes"]:
            self.assertRegex(f["url"], r"^https://", f["id"])
            self.assertTrue(f["publicado"] and f["onde"], f["id"])
            dt.date.fromisoformat(f["lido_em"])
        for g in D["graficos"]:
            self.assertTrue(g["fontes"] and set(g["fontes"]) <= ids, g["id"])
            self.assertTrue(g["tipo"] and set(g["tipo"]) <= set(D["tipos"]), g["id"])
            self.assertTrue(g["conclusao"].endswith((".", "?")), g["id"])
            self.assertEqual(g["conclusao"], TX["pt"]["graficos"][g["id"]]["conclusao"], g["id"])
        self.assertEqual(len(D["graficos"]), 7)

    def test_02_numeros_dos_textos_pt_existem_nos_dados(self):
        ok = numeros_dos_dados() | LIVRES
        for f in frases("pt"):
            for n in numeros(f):
                self.assertTrue(n in ok or f"{float(n):.1f}" in ok, f"{n} não está em dados.json: {f}")

    def test_03_en_es_com_os_mesmos_numeros(self):
        """Decimais iguais ao PT em cada chave; inteiros têm de estar nos dados (ou ser dia do mês)."""
        ok = numeros_dos_dados() | LIVRES | {str(d) for d in range(1, 32)}
        dec = lambda f: sorted(n for n in numeros(f) if "." in n)
        for lang in ("en", "es"):
            for gid, g in TX["pt"]["graficos"].items():
                for k, v in g.items():
                    self.assertEqual(dec(v), dec(TX[lang]["graficos"][gid][k]), f"{lang} {gid}.{k}")
            for f in frases(lang):
                for n in numeros(f):
                    self.assertTrue(n in ok or f"{float(n):.1f}" in ok, f"{lang}: {n} não está nos dados: {f}")

    def test_04_tres_idiomas_com_as_mesmas_chaves(self):
        forma = lambda o: {k: forma(v) for k, v in o.items()} if isinstance(o, dict) else (len(o) if isinstance(o, list) else None)
        for lang in ("en", "es"):
            self.assertEqual(forma(TX["pt"]), forma(TX[lang]), lang)
            for x in T["tendencias"]:
                self.assertEqual(set(x["pt"]), set(x[lang]), x["id"])
            for chave in ("china_soma", "de_a"):
                self.assertEqual(sorted(re.findall(r"\{\w+\}", TX["pt"]["rotulos"][chave])), sorted(re.findall(r"\{\w+\}", TX[lang]["rotulos"][chave])))

    def test_05_os_numeros_conferem_com_o_relatorio(self):
        m = lambda gid: {x["k"]: x["valor"] for x in G[gid]["marcas"]}
        t, g, c = m("aberta-tokens"), m("aberta-gasto"), m("codigo")
        self.assertEqual([round(t[k]) for k in ("m_marco", "m_nov09", "m_nov23")], [31, 73, 78])
        self.assertGreater(t["m_passou50"], 50)
        self.assertEqual([round(g[k]) for k in ("m_jul_antes", "m_jul_depois", "m_nov23")], [15, 29, 29])
        self.assertEqual((round(c["m_inicio"]["tres"]), round(c["m_jan"]["anthropic"])), (4, 76))
        self.assertEqual((round(c["m_nov09"]["tres"]), round(c["m_nov09"]["anthropic"])), (34, 39))
        for x in G["codigo"]["serie"]:
            self.assertAlmostEqual(x["tres"], x["moonshot"] + x["zai"] + x["deepseek"], delta=0.02)
        p = G["china"]["periodos"]
        self.assertEqual((p["completo"]["n_china"], round(p["completo"]["soma_china"]), round(p["ultimas8"]["soma_china"])), (7, 83, 87))
        self.assertAlmostEqual(p["completo"]["soma_china"], sum(x["tokens"] for x in p["completo"]["linhas"] if x["pais"] == "China"), delta=0.01)
        pr = {x["lab"]: (x["antes"], x["depois"]) for x in G["preco"]["precos"]}
        self.assertEqual(pr, {"DeepSeek": (0.34, 0.03), "Anthropic": (2.72, 0.82), "Moonshot": (0.63, 0.44), "Google": (0.72, 0.52)})

    def test_06_graficos_gera_svg_sem_erro(self):
        for lang in graficos.LINGUAS:
            c = graficos.Ctx(lang)
            for gid, f in graficos.DESENHO.items():
                paineis, tab = f(c)
                self.assertTrue(tab)
                for _, des in paineis:
                    for larg in (graficos.LARGO, graficos.ESTREITO):
                        xml.dom.minidom.parseString(des(larg))
                    for modo in graficos.CORES:
                        s = graficos.svg_solto(c, gid, des, modo, graficos.LARGO)
                        xml.dom.minidom.parseString(s)
                        self.assertNotIn("var(--", s)
                        self.assertIn(c.ui["lido"], s)
            html = graficos.bloco(c, list(G))
            self.assertEqual(html.count("<article"), 7)

    def test_07_plano_b_da_a_nota_certa(self):
        self.assertAlmostEqual(sum(p for _, _, p in plano_b.PERGUNTAS), 10)
        r1 = plano_b.le_arquivo(R / "exemplos/meu-uso.json")
        self.assertEqual(plano_b.avalia(r1), (9.0, ["so_um_provedor", "dados_sensiveis", "para_se_recusar"]))
        r2 = plano_b.le_arquivo(R / "exemplos/uso-com-plano-b.json")
        self.assertEqual(plano_b.avalia(r2), (2.5, ["para_se_recusar", "sabe_custo"]))
        self.assertEqual(plano_b.avalia({p: r for (p, r, _) in plano_b.PERGUNTAS})[0], 10)
        self.assertEqual(plano_b.avalia({p: not r for (p, r, _) in plano_b.PERGUNTAS}), (0, []))
        self.assertTrue(plano_b.resposta("yes") and plano_b.resposta("sí") and not plano_b.resposta("não"))
        for lang in graficos.LINGUAS:
            txt = plano_b.relatorio(r1, lang)
            self.assertIn("GPU", txt)
            self.assertIn("9,0" if lang != "en" else "9.0", txt)

    def test_08_conferir_acha_vencidos(self):
        self.assertEqual(conferir.vencidos(T, dt.date(2026, 12, 16)), [])
        self.assertEqual([t["id"] for t in conferir.vencidos(T, dt.date(2027, 4, 1))], ["trace-act-comissao"])
        self.assertEqual(len(conferir.vencidos(T, dt.date(2028, 1, 1))), len(T["tendencias"]))
        for t in T["tendencias"]:
            self.assertRegex(t["onde_conferir"], r"^https://")
            self.assertIn(t["grafico"], G)

    def test_09_conferir_registra_so_com_fonte(self):
        with tempfile.TemporaryDirectory() as d:
            a = Path(d) / "t.json"
            shutil.copy(R / "tendencias.json", a)
            com = ["--arquivo", str(a), "--registra", "trace-act-comissao", "nao_aconteceu", "--valor", "sem ação"]
            with self.assertRaises(SystemExit):
                conferir.main(com)
            self.assertEqual(json.loads(a.read_text(encoding="utf-8"))["tendencias"][0]["historico"], [])
            with contextlib.redirect_stdout(io.StringIO()):
                conferir.main(com + ["--fonte", "https://exemplo.org/projeto"])
            t = json.loads(a.read_text(encoding="utf-8"))["tendencias"][0]
            self.assertEqual((t["estado"], t["historico"][0]["valor"]), ("nao_aconteceu", "sem ação"))

    def test_10_nenhuma_palavra_proibida(self):
        arq = os.environ.get("FONTE_PROIBIDA")
        if not arq or not Path(arq).exists():
            self.skipTest("FONTE_PROIBIDA não definida")
        termos = [x.strip().lower() for x in Path(arq).read_text(encoding="utf-8").splitlines() if x.strip()]
        for p in R.rglob("*"):
            if ".git" in p.parts or not p.is_file() or p.suffix in (".png", ".pyc"):
                continue
            s = p.read_text(encoding="utf-8", errors="ignore").lower()
            for t in termos:
                self.assertNotIn(t, s, f"{p.relative_to(R)}")


if __name__ == "__main__":
    unittest.main(verbosity=1)

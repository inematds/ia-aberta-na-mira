# FALHAS

| data | o que quebrou | menor correção | prompt \| infra |
|---|---|---|---|
| 2026-12-16 | Gráficos EN/ES diziam "AI Security Institute (governo britânico)" na linha de fonte (nome da fonte só em PT) | `nome_en`/`nome_es` na fonte do `dados.json`; `rodape()` usa o nome do idioma | prompt |
| 2026-12-16 | 2º quadro dos gráficos (preco-2, china-2) repetia o subtítulo do 1º quadro ("semana de 05/01 e 09/11") sobre a média de outubro | `svg_solto()` usa o rótulo do próprio quadro como subtítulo do 2º quadro em diante | prompt |
| 2026-12-16 | Página dos gráficos (saida/en, saida/es) ainda citava "governo britânico" na lista de fontes | `fontes_html()` também usa `nome_<lang>` | prompt |

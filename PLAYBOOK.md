# Playbook: da pasta vazia ao kit "IA aberta na mira"

## 1. O que você vai construir

Um kit que pega um relatório público de dados (aqui, o *State of AI 2026* do OpenRouter), transforma em gráficos com fonte e data, guarda sinais para conferir no futuro e faz um questionário de "plano B" para quem depende de uma IA paga. Roda no seu computador, sem internet, sem IA e sem serviço pago.

```
JSON público do relatório ─→ ferramentas/extrair_openrouter.py ─→ dados.json ─┐
fontes lidas por você (AISI, Hugging Face, Congresso) ───────────→ dados.json ─┤
                                                     textos/pt|en|es.json ─────┼─→ graficos.py ─→ saida/ (SVG, HTML, PNG)
                                                         tendencias.json ──────┴─→ conferir.py ─→ o que venceu → fonte de novo
                                                                  plano_b.py ─→ nota 0–10 + 3 ações
```

## 2. Antes de começar

- Python 3.9 ou mais novo e Git. Testado em Linux com Python 3.12, em 16/12/2026.
- Para PNG (opcional): `rsvg-convert` ou o navegador Chromium.
- Claude Code ou Codex só se quiser que a IA escreva os textos (passo 5) e traduza (passo 6). O resto é de graça.
- Uma hora para o primeiro gráfico. O que mais demora é abrir cada fonte e copiar o trecho.
- Este kit NÃO baixa nem roda modelo de IA. Rodar um modelo aberto grande pede máquina com placa de vídeo (GPU) ou um provedor pago pelo uso.

## 3. A árvore final

```
ia-aberta-na-mira/
├── dados.json                      todo número, com fonte, trecho e data
├── tendencias.json                 6 sinais: o que olhar, confirma, derruba, data
├── textos/pt.json · en.json · es.json   títulos, explicações, rótulos e o plano B
├── graficos.py                     desenha SVG claro/escuro + página HTML (+ PNG com --png)
├── plano_b.py                      questionário: nota de dependência e 3 ações
├── conferir.py                     cobra as datas e registra resultado só com fonte
├── ferramentas/extrair_openrouter.py   copia do JSON público só as séries usadas
├── exemplos/meu-uso.json · uso-com-plano-b.json   dois perfis de resposta
├── testes/test_kit.py              10 testes, sem internet
└── saida/pt · en · es · png        o resultado
```

## 4. Passo a passo

### Passo 1. Criar a pasta
Objetivo: um repositório vazio. 🧠 você

```bash
mkdir ia-aberta-na-mira && cd ia-aberta-na-mira && git init
mkdir textos testes exemplos ferramentas saida
```

Confira: `ls` → `exemplos  ferramentas  saida  testes  textos`

### Passo 2. Baixar o relatório e escrever a parte fixa de `dados.json`
Objetivo: a lista de fontes e os 7 gráficos, ainda sem as séries. 🧠 você

Baixe https://openrouter.ai/state-of-ai-2026.json numa pasta sua (abrir no navegador e "salvar como" serve). Depois crie `dados.json` com `lido_em`, `tipos`, `fontes` e `graficos`. Cada fonte tem `url`, `publicado`, `onde` (o trecho copiado da página) e `lido_em`. Exemplo de uma fonte e de um gráfico:

```json
{"id": "aisi", "nome": "AI Security Institute (governo britânico), Kimi K3.1 Pro ...", "publicado": "2026-12-08",
 "url": "https://aisi.gov.uk/blog/kimi-k3-1-pro-performs-comparably-to-claude-mythos-5-on-our-new-cyber-ranges",
 "onde": "'In July, we estimated that this gap was 4–7 months, down from 6–10 months through most of 2025'", "lido_em": "2026-12-16"}

{"id": "distancia", "tipo": ["MEDIDO"], "fontes": ["aisi"],
 "conclusao": "O melhor modelo aberto fica poucos meses atrás do fechado em ataque cibernético, e essa distância encolheu.",
 "faixas": [{"k": "f_2025", "min": 6, "max": 10}, {"k": "f_jul2026", "min": 4, "max": 7}, {"k": "f_kimi", "min": 4.5, "max": 4.5}]}
```

O arquivo completo está no repo: `dados.json`. Os gráficos que vêm do OpenRouter começam com `"serie": []`, `"periodos": {}` ou `"precos": []`.

Confira: `python3 -c "import json; print(len(json.load(open('dados.json'))['graficos']))"` → `7`

### Passo 3. Copiar as séries do OpenRouter
Objetivo: só os números usados, com 2 casas, sem estimar. ⚙️ script

Copie `ferramentas/extrair_openrouter.py` do kit. Ele lê as figuras IV.1, IV.2, IV.7 e V.7 do JSON e preenche `dados.json`. O trecho que importa:

```python
vis = {v["label"]: v for v in cd["II.1"]["views"]}          # Fig. IV.1: abas Tokens e Spend
s = semanas(next(x for x in vis[aba]["series"] if x["key"] == "open")["pts"])
g[gid]["serie"] = [{"semana": k, "pct": pct(v)} for k, v in sorted(s.items())]
```

```bash
python3 ferramentas/extrair_openrouter.py <pasta>/state-of-ai-2026.json
```

Confira: a saída → `dados.json: 52 semanas de tokens, 52 de código, 4 laboratórios com preço, China 83.42% / 87.41%`

### Passo 3b. Trazer as ferramentas do kit
Objetivo: os scripts que desenham, cobram as datas, fazem o plano B e testam. 🧠 você

```bash
git clone https://github.com/inematds/ia-aberta-na-mira.git ../kit
cp ../kit/graficos.py ../kit/plano_b.py ../kit/conferir.py .
cp ../kit/testes/test_kit.py testes/
cp ../kit/exemplos/*.json exemplos/
```

Confira: `ls *.py testes exemplos` → `conferir.py  graficos.py  plano_b.py`, `test_kit.py`, `meu-uso.json  uso-com-plano-b.json`

### Passo 4. Os sinais
Objetivo: cada tendência com sinal, data nossa e página para conferir. 🧠 você

Crie `tendencias.json` (ou copie o do kit: `cp ../kit/tendencias.json .`). Cada sinal tem também os textos `en` e `es`, com as mesmas chaves; você pode copiar o `pt` neles até o Passo 6. Um sinal:

```json
{"id": "trace-act-comissao", "grafico": "1473-2026", "confere_em": "2027-03-31", "fontes": ["quiver"],
 "onde_conferir": "https://www.quiverquant.com/bills/119/hr-11301", "estado": "aberto", "historico": [],
 "pt": {"tendencia": "O TRACE Act (H.R. 11301) anda no Congresso dos EUA",
        "sinal": "A página do projeto mostra audiência ou votação na comissão",
        "confirma": "teve audiência ou votação na comissão", "derruba": "continua parado, sem nenhuma ação na comissão"}}
```

Confira: `python3 conferir.py --hoje 2027-04-01 --vencidos` → mostra `trace-act-comissao` e `1 / 6` com os 6 sinais do kit (com um sinal só, `1 / 1`). O `conferir.py` lê os rótulos de `textos/pt.json`: rode esta conferência depois do Passo 5, ou copie antes `cp ../kit/textos/pt.json textos/`.

### Passo 5. Os textos em português
Objetivo: título de cada gráfico = a conclusão em uma frase; "o que mostra" e "cuidado ao ler". 🤖 Claude Code ou Codex

Prompt (copie):

```
Leia dados.json e escreva textos/pt.json no mesmo formato do kit inematds/ia-aberta-na-mira
(chaves ui, meses, rotulos, graficos, plano_b). Regras: frases curtas, termo explicado no primeiro uso
(token, pesos abertos, preço efetivo); só números que existem em dados.json; datas absolutas (09/11/2026);
"conclusao" igual à de dados.json; projeto de lei não é lei; conflito de interesse só como fatos lado a lado.
Não invente número. Se faltar, escreva "não achei" e pare.
```

Confira: `python3 -m unittest testes.test_kit.Kit.test_02_numeros_dos_textos_pt_existem_nos_dados` → `OK` (todo número do texto existe nos dados). A suíte inteira só passa depois do Passo 6: até lá, `test_03`, `test_04`, `test_06` e `test_07` falham porque todos precisam de EN e ES. Para seguir antes, copie o PT: `cp textos/pt.json textos/en.json && cp textos/pt.json textos/es.json`.

### Passo 6. EN e ES
Objetivo: os mesmos textos em inglês e espanhol, com as mesmas chaves e os mesmos decimais. 🤖 tradutor

Traduza o JSON inteiro de uma vez (chaves iguais, números iguais; EN com ponto decimal e datas "Nov 9, 2026"; ES com vírgula). No INEMA usamos o tradutor central `inema-traduz`; fora dele, use a sua IA com o mesmo pedido.

Confira: `python3 testes/test_kit.py` → `test_03` e `test_04` passam

### Passo 7. Gráficos, plano B e testes
Objetivo: tudo gerado e testado. ⚙️ script

```bash
python3 graficos.py          # pt: 18 SVG em saida/pt/ (e o mesmo em en, es)
python3 graficos.py --png    # png: 18 imagens em saida/png/ (1920 px)
python3 plano_b.py --arquivo exemplos/meu-uso.json
python3 testes/test_kit.py
```

Confira:
- `python3 plano_b.py --json --arquivo exemplos/meu-uso.json` → `{"nota": 9.0, "nivel": "nivel_alto", "acoes": ["so_um_provedor", "dados_sensiveis", "para_se_recusar"]}`
- `python3 testes/test_kit.py` → `Ran 10 tests` e `OK (skipped=1)`. O teste pulado é o `test_10`, que só roda com uma lista de palavras proibidas: `FONTE_PROIBIDA=<arquivo, uma palavra por linha> python3 testes/test_kit.py` → `OK`. Use para garantir que um nome que não pode aparecer (uma marca, uma pessoa) não entrou em nenhum arquivo.

## 5. Agendamento e monitoramento

Não há nada rodando sozinho. As datas ficam em `tendencias.json`. Para lembrar, ponha no seu calendário as datas de `confere_em` (31/03/2027, 30/06/2027 e 31/12/2027) ou rode `python3 conferir.py --vencidos` no começo de cada mês. Cada registro fica no `historico` do sinal, com a fonte.

## 6. Quando der errado

- **Rótulo diz 72% e o relatório diz 73%:** a série foi gravada com 1 casa. Grave com 2 (`round(100 * v, 2)`).
- **"No gasto em código, a Anthropic ainda lidera":** depende da semana. Em 09/11/2026, 39% × 34%; em 23/11/2026, na média de 4 semanas, 34,2% × 34,6%. Diga a data.
- **"~30% um ano atrás → 31%":** o 31% é de março de 2026, uma queda. O certo é "cerca de 30% no fim de 2025 → 78% em novembro de 2026".
- **PNG em branco com o Chromium instalado pelo snap:** ele só lê arquivos dentro da sua pasta pessoal. O `graficos.py` cria a página temporária dentro de `saida/` por isso.
- **Teste de número falha com "K3.1" ou "11301":** nome de modelo e de lei não é dado. Ponha o nome em `nomes_com_numero` no `dados.json`.

## 7. Próximos passos

- Troque o relatório: o mesmo `graficos.py` desenha qualquer série semanal em %; mude o extrator e os textos.
- Ajuste o plano B: as perguntas e os pesos ficam em `PERGUNTAS`, no topo de `plano_b.py` (os pesos somam 10), e os textos em `textos/<idioma>.json`.
- No próximo relatório do OpenRouter, rode o extrator de novo e registre os sinais com `conferir.py --registra`.

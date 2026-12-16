# IA aberta na mira

[![IA aberta na mira](guia/assets/banner.jpg)](https://inematds.github.io/ia-aberta-na-mira/guia/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## O que é

Em novembro de 2026, os modelos de IA abertos (aqueles que qualquer um pode baixar) passaram a ser 78% do uso no OpenRouter, e a maior parte deles vem da China. Na mesma semana de dezembro, o governo britânico mediu o risco, um projeto de lei nos EUA quis identificar quem baixa esses modelos e a TIME escolheu o CEO da Anthropic como Pessoa do Ano. Este kit mostra tudo isso em 7 gráficos com fonte e data, dá 6 sinais para você conferir em 2027 e monta o seu plano B: quanto do seu trabalho para se uma porta fechar.

Conteúdo educativo. Projeto de lei não é lei. Ninguém aqui é acusado de nada.

## 📖 Guia

Os gráficos explicados e o plano B, no navegador: **https://inematds.github.io/ia-aberta-na-mira/guia/**

<!-- VIDEO: entra o explicavideo do projeto quando publicado -->

## Para começar: cole este pedido na sua IA

Abra o Claude Code ou o Codex numa pasta sua e cole o pedido do [PROMPT.md](PROMPT.md). A IA baixa o kit, roda os testes, faz o seu plano B com as suas respostas e mostra quais sinais já dá para conferir.

**Quer só ler?** O [guia](https://inematds.github.io/ia-aberta-na-mira/guia/) funciona no navegador, sem instalar nada.

**Quer construir o seu?** O [PLAYBOOK.md](PLAYBOOK.md) vai da pasta vazia ao kit pronto.

## Na prática: onde baixar

Não há instalador: o kit é uma pasta de arquivos. O repositório é **https://github.com/inematds/ia-aberta-na-mira**. Quem não quer instalar nada lê tudo no [guia](https://inematds.github.io/ia-aberta-na-mira/guia/), inclusive as perguntas do plano B e o peso de cada resposta.

## Os 7 gráficos

| Gráfico | Tipo | Conclusão |
|---|---|---|
| `aberta-tokens` | medido | Os modelos abertos saíram de cerca de 30% para 78% dos tokens do OpenRouter em um ano |
| `aberta-gasto` | medido | No dinheiro, a virada não veio: perto de 10% do gasto até março, 29% em novembro |
| `codigo` | medido | No gasto com programação, três laboratórios abertos foram de 4% para 34%; a Anthropic tinha 39% |
| `china` | medido | Sete dos dez maiores laboratórios de modelos abertos são chineses: 83% dos tokens abertos |
| `preco` | medido | O preço caiu em todo laboratório, mas aberto não é sinônimo de barato |
| `distancia` | medido | O melhor modelo aberto fica poucos meses atrás do fechado em ataque cibernético |
| `1473-2026` | fala, fato, medido, projeto de lei | 1473: o copista pediu para fechar as gráficas. 2026: quem escreve as regras da IA aberta? |

Fontes: OpenRouter, *State of AI 2026* (dados até 30/11/2026, https://openrouter.ai/state-of-ai/2026), AI Security Institute (08/12/2026), Hugging Face (16/07/2026), TRACE Act H.R. 11301 (09/12/2026), ABC7/TIME (10/12/2026). Cada uma, com o trecho e a data de leitura, está em `dados.json`.

## Os dois lados

**O risco é real.** O AI Security Institute, do governo britânico, mediu em 08/12/2026 que o Kimi K3.1 Pro, modelo aberto da chinesa Moonshot, iguala o Claude Mythos 5 nos testes de ataque cibernético, cerca de 4,5 meses depois dele. Numa rede simulada, ele ataca sozinho redes pequenas e não recusou nenhuma tarefa. E, depois de publicado, um modelo aberto não pode ser recolhido.

**A IA aberta também salva.** O Hugging Face, site de onde se baixa IA aberta, sofreu uma invasão feita por agentes de IA (relatório de 16/07/2026). As travas dos modelos pagos bloquearam a investigação, porque não distinguem quem responde ao ataque de quem ataca. Eles fizeram a análise com o GLM-5.2, aberto, no próprio servidor, e os dados do atacante não saíram de casa. A lição deles: tenha um modelo capaz que você roda na sua estrutura, testado ANTES do problema. E eles mesmos dizem que isso não é um argumento contra as travas dos modelos pagos.

**Fatos lado a lado, sem acusação.** A TIME, que escolheu Dario Amodei, CEO da Anthropic, como Pessoa do Ano em 10/12/2026, é de Marc Benioff. A Salesforce, empresa dele, investe na Anthropic. No documento para investidores da abertura de capital (outubro de 2026), a Anthropic lista a concorrência dos modelos abertos entre os riscos. O TRACE Act é projeto, não lei, e só vale para modelos ligados a uma "entidade estrangeira de interesse".

**Aberto não quer dizer barato nem sem risco.** Em outubro de 2026, o Kimi K3 (aberto) custava em média US$ 0,66 por milhão de tokens, mais que o GPT-6.1 Sol (fechado), a US$ 0,53. Rodar um modelo aberto grande pede máquina com placa de vídeo (GPU) ou um provedor que cobra pelo uso. Este kit não instala nem baixa modelo nenhum.

---

## Instalação técnica

Pré-requisito: Python 3.9 ou mais novo, só com a biblioteca padrão. Roda sem internet e sem IA.

```bash
git clone https://github.com/inematds/ia-aberta-na-mira.git
cd ia-aberta-na-mira

python3 graficos.py                          # SVG claro e escuro + página em saida/pt, saida/en e saida/es
python3 graficos.py --so codigo --lang pt    # um gráfico, um idioma
python3 graficos.py --png                    # também saida/png/ (1920 px), com rsvg-convert ou chromium

python3 plano_b.py                           # pergunta uma a uma (sim/não)
python3 plano_b.py --arquivo exemplos/meu-uso.json
python3 plano_b.py --respostas sim,sim,sim,nao,nao,nao,sim,nao --lang en

python3 conferir.py                          # os 6 sinais, por data
python3 conferir.py --vencidos               # só os que já dá para conferir
python3 conferir.py --registra trace-act-comissao nao_aconteceu --valor "sem ação" --fonte https://...   # exige a fonte
```

### Testes

```bash
python3 testes/test_kit.py                   # 10 testes, sem internet
```

Eles conferem que todo gráfico tem fonte com endereço e data, que todo número dos textos existe em `dados.json`, que os números batem com o relatório, que os três idiomas têm as mesmas chaves e os mesmos decimais, que os SVG saem válidos, que o plano B dá a nota certa nos dois exemplos e que `conferir.py --registra` recusa sem fonte.

### Arquivos

| Arquivo | O que é |
|---|---|
| `dados.json` | todo número, com fonte, trecho, data de publicação e data de leitura |
| `textos/` | os textos dos gráficos e do plano B em PT, EN e ES |
| `tendencias.json` | 6 sinais: o que olhar, o que confirma, o que derruba e a data |
| `graficos.py` | desenha os gráficos em SVG e HTML (e PNG, se pedir) |
| `plano_b.py` | o questionário de dependência: nota de 0 a 10 e as 3 ações mais urgentes |
| `conferir.py` | lista os sinais vencidos e registra o resultado, só com fonte |
| `ferramentas/extrair_openrouter.py` | copia do JSON público do OpenRouter só as séries usadas |
| `exemplos/` | dois perfis de resposta do plano B |
| `saida/` | as imagens prontas, por idioma, e `png/` para vídeo |
| `PROMPT.md` | o pedido para a sua IA |
| `PLAYBOOK.md` | da pasta vazia ao kit |

## O processo, do início ao fim

Quem faz: 🧠 pessoa · ⚙️ script · 🤖 IA (Claude Code ou Codex)

1. 🧠 Baixar o JSON público do relatório do OpenRouter (https://openrouter.ai/state-of-ai-2026.json) para uma pasta sua.
2. ⚙️ Copiar só as séries usadas: `python3 ferramentas/extrair_openrouter.py <pasta>/state-of-ai-2026.json`.
3. 🤖 Escrever ou ajustar os textos em `textos/pt.json`, só com números que estão em `dados.json`.
4. 🤖 Traduzir os textos para `textos/en.json` e `textos/es.json` (as chaves ficam iguais).
5. ⚙️ Gerar os gráficos: `python3 graficos.py --png`.
6. ⚙️ Rodar os testes: `python3 testes/test_kit.py` (10 OK).
7. 🧠 Fazer o seu plano B: `python3 plano_b.py`.
8. 🧠 Na data de cada sinal: `python3 conferir.py --vencidos`, abrir a página e registrar com `--registra ... --fonte https://...`.
9. 🧠 Pedir a outra pessoa, ou a outra IA em conversa nova, que reabra a fonte e confira.
10. 🧠 Commit e push.

## Continue

[Conta da IA](https://github.com/inematds/conta-da-ia) · [Estrada 2036](https://github.com/inematds/estrada-2036)

## Licença

Código e textos: [MIT](LICENSE). Os dados são das fontes citadas em `dados.json`; os do OpenRouter vêm do *State of AI 2026* (https://openrouter.ai/state-of-ai/2026) e são citados em cada gráfico.

Grátis no [inema.club](https://inema.club), direto na internet.

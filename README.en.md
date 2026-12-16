# Open models in the crosshairs

[![Open models in the crosshairs](guia/assets/banner-en.jpg)](https://inematds.github.io/ia-aberta-na-mira/guia/en/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## What it is

In November 2026, open-weight AI models (models anyone can download) accounted for 78% of usage on OpenRouter, and most of those models come from China. In the same week in December, the UK government measured the risk, a US bill sought to identify who downloads those models, and TIME named Anthropic's CEO Person of the Year. This kit shows all of this in 7 charts with sources and dates, gives you 6 signs to check in 2027, and builds your Plan B by showing how much of your work would stop if you lost access.

Educational content. A bill is a proposal and has no force of law. No one here is accused of anything.

## 📖 Guide

Read the chart explanations and build your Plan B in your browser at **https://inematds.github.io/ia-aberta-na-mira/guia/en/**

<!-- VIDEO: entra o explicavideo do projeto quando publicado -->

## To get started, paste this prompt into your AI

Open Claude Code or Codex in a folder of your own and paste in the prompt from [PROMPT.md](PROMPT.md). The AI downloads the kit, runs the tests, builds your Plan B from your answers, and shows which signs you can already check.

**Just want to read?** The [guide](https://inematds.github.io/ia-aberta-na-mira/guia/en/) works in your browser without any installation.

**Want to build your own?** [PLAYBOOK.md](PLAYBOOK.md) takes you from an empty folder to a working kit.

## In practice: where to download

There is no installer: the kit is a folder of files. The repository is **https://github.com/inematds/ia-aberta-na-mira**. If you don't want to install anything, read it all in the [guide](https://inematds.github.io/ia-aberta-na-mira/guia/en/), including the Plan B questions and how much each answer counts.

## The 7 charts

| Chart | Type | Finding |
|---|---|---|
| `aberta-tokens` | measured | Open models went from about 30% to 78% of OpenRouter tokens in one year |
| `aberta-gasto` | measured | The share of spending stayed lower, at around 10% through March and 29% in November |
| `codigo` | measured | In coding spending, three labs that make open models went from 4% to 34%. Anthropic had 39% |
| `china` | measured | Seven of the ten largest open-model labs are Chinese and account for 83% of tokens from open models |
| `preco` | measured | Prices fell at every lab, but open models can still be expensive |
| `distancia` | measured | The best open model trails the best closed model by only a few months on cyberattack tests |
| `1473-2026` | statement, fact, measured, bill | In 1473, a copyist asked for print shops to be shut down. In 2026, who writes the rules for open-weight AI? |

Sources include OpenRouter, *State of AI 2026* (data through Nov 30, 2026, https://openrouter.ai/state-of-ai/2026), AI Security Institute (Dec 8, 2026), Hugging Face (Jul 16, 2026), TRACE Act H.R. 11301 (Dec 9, 2026), and ABC7/TIME (Dec 10, 2026). Each source is listed in `dados.json` with an excerpt and the date it was read.

## Both sides

**The risk is real.** On Dec 8, 2026, the UK government's AI Security Institute found that Kimi K3.1 Pro, an open model from the Chinese company Moonshot, matched Claude Mythos 5 on cyberattack tests about 4.5 months later. In a simulated environment, it attacked small networks on its own and refused none of the tasks. Once an open model is released, it cannot be recalled.

**Open-weight AI can also help stop attacks.** Hugging Face, a site where people download open-weight AI models, suffered a breach carried out by AI agents (report dated Jul 16, 2026). The safeguards in paid models blocked the investigation because they couldn't tell who was responding to the attack and who was carrying it out. Hugging Face ran the open model GLM-5.2 on its own server to do the analysis, and the attacker's data stayed on that server. Their lesson is to have a capable model you can run on your own infrastructure and to test it BEFORE a problem occurs. They also say this is no argument against safeguards in paid models.

**Facts side by side, without accusations.** TIME, which named Anthropic CEO Dario Amodei Person of the Year on Dec 10, 2026, is owned by Marc Benioff. His company, Salesforce, invests in Anthropic. In its IPO document for investors (October 2026), Anthropic lists competition from open models as a risk. The TRACE Act is a bill with no force of law and applies only to models linked to a "foreign entity of interest."

**Open models can still be expensive and carry risks.** In October 2026, Kimi K3 (open) cost an average of $0.66 per million tokens, more than GPT-6.1 Sol (closed) at $0.53. Running a large open model requires a computer with a graphics card (GPU) or a provider that charges for usage. This kit runs without installing or downloading any models.

---

## Technical setup

Requires Python 3.9 or later and uses only the standard library. It runs without an internet connection or AI.

```bash
git clone https://github.com/inematds/ia-aberta-na-mira.git
cd ia-aberta-na-mira

python3 graficos.py                          # light and dark SVGs plus a page in saida/pt, saida/en, and saida/es
python3 graficos.py --so codigo --lang pt    # one chart in one language
python3 graficos.py --png                    # also writes to saida/png/ (1920 px) using rsvg-convert or chromium

python3 plano_b.py                           # asks one question at a time (yes/no)
python3 plano_b.py --arquivo exemplos/meu-uso.json
python3 plano_b.py --respostas sim,sim,sim,nao,nao,nao,sim,nao --lang en

python3 conferir.py                          # all 6 signs by date
python3 conferir.py --vencidos               # only the signs you can already check
python3 conferir.py --registra trace-act-comissao nao_aconteceu --valor "no action" --fonte https://...   # requires a source
```

### Tests

```bash
python3 testes/test_kit.py                   # 10 tests, no internet needed
```

The tests check that every chart has a source with a URL and date, every number in the text appears in `dados.json`, the numbers match the report, all three languages have the same keys and decimal values, the SVG output is valid, Plan B gives the correct score for both examples, and `conferir.py --registra` rejects entries without a source.

### Files

| File | What it is |
|---|---|
| `dados.json` | every number, with its source, excerpt, publication date, and date read |
| `textos/` | chart and Plan B text in PT, EN, and ES |
| `tendencias.json` | 6 signs, with what to look for, what would confirm or disprove each one, and the date |
| `graficos.py` | generates charts in SVG and HTML (and PNG on request) |
| `plano_b.py` | dependency questionnaire that gives a score from 0 to 10 and the 3 most urgent actions |
| `conferir.py` | lists signs that are due and records each result only when a source is provided |
| `ferramentas/extrair_openrouter.py` | copies only the data series used from OpenRouter's public JSON |
| `exemplos/` | two sets of sample answers for Plan B |
| `saida/` | finished images by language, plus `png/` for video |
| `PROMPT.md` | the prompt for your AI |
| `PLAYBOOK.md` | instructions from an empty folder to a working kit |

## The process, start to finish

🧠 Person · ⚙️ Script · 🤖 AI (Claude Code or Codex)

1. 🧠 Download the public JSON from the OpenRouter report (https://openrouter.ai/state-of-ai-2026.json) to a folder of your own.
2. ⚙️ Run `python3 ferramentas/extrair_openrouter.py <folder>/state-of-ai-2026.json` to copy only the data series used.
3. 🤖 Write or edit the text in `textos/pt.json` using only numbers from `dados.json`.
4. 🤖 Translate the text into `textos/en.json` and `textos/es.json` (keep the keys the same).
5. ⚙️ Run `python3 graficos.py --png` to generate the charts.
6. ⚙️ Run `python3 testes/test_kit.py` to run the tests (10 pass).
7. 🧠 Run `python3 plano_b.py` to make your Plan B.
8. 🧠 On the date for each sign, run `python3 conferir.py --vencidos`, open the page, and record the result with `--registra ... --fonte https://...`.
9. 🧠 Ask another person or another AI in a new conversation to reopen the source and check it.
10. 🧠 Commit and push.

## Continue

[Conta da IA](https://github.com/inematds/conta-da-ia) · [Estrada 2036](https://github.com/inematds/estrada-2036)

## License

The code and text use the [MIT](LICENSE) license. The data comes from the sources listed in `dados.json`. OpenRouter's data comes from *State of AI 2026* (https://openrouter.ai/state-of-ai/2026) and is cited in each chart.

Free online at [inema.club](https://inema.club).

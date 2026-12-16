# Pedido para a sua IA

Cole no Claude Code ou no Codex, aberto numa pasta sua. Troque só o que está entre `<` e `>`.

```
Leia o repositório https://github.com/inematds/ia-aberta-na-mira (README.md, dados.json, tendencias.json e PLAYBOOK.md).

1. Baixe o kit numa pasta minha e rode `python3 testes/test_kit.py`. Se algum teste falhar, pare e me mostre.
2. Me faça, uma por uma, as 8 perguntas do plano B (estão em textos/pt.json, na parte "plano_b").
   Espere a minha resposta (sim ou não) a cada uma. Não responda por mim.
3. Rode `python3 plano_b.py --respostas <as 8 respostas, na ordem, separadas por vírgula>` e me explique,
   em linguagem simples, a nota e as 3 ações mais urgentes. Para cada ação, diga o primeiro passo de hoje.
4. Rode `python3 conferir.py --vencidos`. Para cada sinal vencido, abra a página de "onde_conferir",
   me mostre o trecho que responde e o link. Espere o meu sim: eu vou abrir o link.
5. Com o meu sim, registre: python3 conferir.py --registra <id> <aconteceu|nao_aconteceu|mudou> --valor "<o que achou>" --fonte <link>
6. Me mostre o antes e o depois.

Regras:
- Não estime número. Não achou na fonte? Diga "não achei" e pare. Não complete, não use média, não ligue os pontos.
- Não acuse ninguém de mentir nem de corrupção. Fatos ficam lado a lado, com fonte.
- Projeto de lei não é lei: diga sempre em que fase está.
- Não baixe, não instale e não rode nenhum modelo de IA sem o meu sim. Antes, me diga o tamanho, a máquina
  (placa de vídeo, memória) e o custo por mês, com a fonte de cada número.
- Se a página bloquear robô, não tente contornar: me passe o link e eu abro.
```

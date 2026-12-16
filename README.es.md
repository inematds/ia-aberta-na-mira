# La IA abierta en la mira

[![La IA abierta en la mira](guia/assets/banner-es.jpg)](https://inematds.github.io/ia-aberta-na-mira/guia/es/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## Qué es

En noviembre de 2026, los modelos de IA abiertos (los que cualquiera puede descargar) llegaron al 78% del uso en OpenRouter, y la mayoría proviene de China. En una misma semana de diciembre, el gobierno británico midió el riesgo, un proyecto de ley en EE. UU. buscó identificar a quienes descargan estos modelos y TIME eligió al CEO de Anthropic como Persona del Año. Este kit muestra todo eso en 7 gráficos con fuente y fecha, te da 6 señales para revisar en 2027 y te ayuda a armar tu plan B para saber cuánto de tu trabajo se detendría si se cerrara una puerta.

Contenido educativo. Un proyecto de ley no es una ley. Aquí no se acusa a nadie de nada.

## 📖 Guía

Consulta los gráficos explicados y el plan B en el navegador en **https://inematds.github.io/ia-aberta-na-mira/guia/es/**

<!-- VIDEO: entra o explicavideo do projeto quando publicado -->

## Para empezar, pega esta instrucción en tu IA

Abre Claude Code o Codex en una carpeta tuya y pega la instrucción de [PROMPT.md](PROMPT.md). La IA descarga el kit, ejecuta las pruebas, arma tu plan B con tus respuestas y te muestra qué señales ya puedes verificar.

**¿Solo quieres leer?** La [guía](https://inematds.github.io/ia-aberta-na-mira/guia/es/) funciona en el navegador, sin instalar nada.

**¿Quieres construir el tuyo?** El [PLAYBOOK.md](PLAYBOOK.md) te lleva de una carpeta vacía al kit listo.

## En la práctica: dónde descargarlo

No hay instalador: el kit es una carpeta de archivos. El repositorio es **https://github.com/inematds/ia-aberta-na-mira**. Si no quieres instalar nada, lee todo en la [guía](https://inematds.github.io/ia-aberta-na-mira/guia/es/), incluidas las preguntas del plan B y cuánto pesa cada respuesta.

## Los 7 gráficos

| Gráfico | Tipo | Conclusión |
|---|---|---|
| `aberta-tokens` | medición | Los modelos abiertos pasaron de alrededor del 30% al 78% de los tokens de OpenRouter en un año |
| `aberta-gasto` | medición | El gasto no dio el mismo giro y se mantuvo cerca del 10% hasta marzo, con un 29% en noviembre |
| `codigo` | medición | En el gasto en programación, tres laboratorios de modelos abiertos pasaron del 4% al 34%, y Anthropic tenía el 39% |
| `china` | medición | Siete de los diez mayores laboratorios de modelos abiertos son chinos y representan el 83% de los tokens de modelos abiertos |
| `preco` | medición | El precio bajó en todos los laboratorios, y que un modelo sea abierto no significa que sea barato |
| `distancia` | medición | El mejor modelo abierto va unos meses por detrás del cerrado en ataques cibernéticos |
| `1473-2026` | declaración, hecho, medición, proyecto de ley | En 1473, el copista pidió cerrar las imprentas. En 2026, ¿quién escribe las reglas de la IA abierta? |

Las fuentes son OpenRouter, *State of AI 2026* (datos hasta el 30/11/2026, https://openrouter.ai/state-of-ai/2026), AI Security Institute (08/12/2026), Hugging Face (16/07/2026), TRACE Act H.R. 11301 (09/12/2026) y ABC7/TIME (10/12/2026). Cada una figura en `dados.json` con el fragmento y la fecha de consulta.

## Los dos lados

**El riesgo es real.** El 08/12/2026, el AI Security Institute del gobierno británico midió que Kimi K3.1 Pro, el modelo abierto de la empresa china Moonshot, igualaba a Claude Mythos 5 en las pruebas de ataques cibernéticos unos 4,5 meses después. En una red simulada, el modelo atacó por su cuenta redes pequeñas y no rechazó ninguna tarea. Una vez publicado, un modelo abierto no se puede retirar.

**La IA abierta también salva.** Hugging Face, el sitio donde se descargan modelos de IA abierta, sufrió una intrusión de agentes de IA (informe del 16/07/2026). Las restricciones de los modelos de pago bloquearon la investigación porque no distinguen entre quien responde al ataque y quien ataca. El equipo hizo el análisis con GLM-5.2, un modelo abierto, en su propio servidor, y los datos del atacante permanecieron allí. Su lección es contar con un modelo capaz que puedas ejecutar en tu propia infraestructura y probarlo ANTES de que surja un problema. El equipo mismo dice que esto no es un argumento contra las restricciones de los modelos de pago.

**Hechos lado a lado, sin acusaciones.** TIME, que eligió a Dario Amodei, CEO de Anthropic, como Persona del Año el 10/12/2026, es propiedad de Marc Benioff. Salesforce, su empresa, invierte en Anthropic. En el documento para inversionistas de su salida a bolsa (octubre de 2026), Anthropic incluye la competencia de los modelos abiertos entre los riesgos. El TRACE Act sigue siendo un proyecto de ley y solo se aplica a modelos vinculados a una «entidad extranjera de interés».

**Un modelo abierto también puede ser caro y tener riesgos.** En octubre de 2026, Kimi K3 (abierto) costaba en promedio US$ 0,66 por millón de tokens, más que GPT-6.1 Sol (cerrado), a US$ 0,53. Para ejecutar un modelo abierto grande necesitas un equipo con tarjeta gráfica (GPU) o un proveedor que cobre por uso. Este kit no instala ni descarga ningún modelo.

---

## Instalación técnica

Se requiere Python 3.9 o posterior y solo se usa la biblioteca estándar. Funciona sin internet y sin IA.

```bash
git clone https://github.com/inematds/ia-aberta-na-mira.git
cd ia-aberta-na-mira

python3 graficos.py                          # SVG claro y oscuro + página en saida/pt, saida/en y saida/es
python3 graficos.py --so codigo --lang pt    # un gráfico, un idioma
python3 graficos.py --png                    # también saida/png/ (1920 px), con rsvg-convert o chromium

python3 plano_b.py                           # preguntas de una en una (sí/no)
python3 plano_b.py --arquivo exemplos/meu-uso.json
python3 plano_b.py --respostas sim,sim,sim,nao,nao,nao,sim,nao --lang en

python3 conferir.py                          # las 6 señales, por fecha
python3 conferir.py --vencidos               # solo las que ya se pueden verificar
python3 conferir.py --registra trace-act-comissao nao_aconteceu --valor "sin acción" --fonte https://...   # exige la fuente
```

### Pruebas

```bash
python3 testes/test_kit.py                   # 10 pruebas, sin internet
```

Las pruebas comprueban que cada gráfico tenga una fuente con dirección y fecha, que todos los números de los textos aparezcan en `dados.json`, que los números coincidan con el informe, que los tres idiomas tengan las mismas claves y los mismos decimales, que los SVG sean válidos, que el plan B dé la puntuación correcta en los dos ejemplos y que `conferir.py --registra` rechace registros sin fuente.

### Archivos

| Archivo | Qué es |
|---|---|
| `dados.json` | todos los números, con su fuente, fragmento, fecha de publicación y fecha de consulta |
| `textos/` | los textos de los gráficos y del plan B en PT, EN y ES |
| `tendencias.json` | 6 señales con lo que hay que observar, qué las confirma, qué las refuta y la fecha |
| `graficos.py` | genera los gráficos en SVG y HTML (y en PNG, si lo solicitas) |
| `plano_b.py` | el cuestionario de dependencia, con una puntuación de 0 a 10 y las 3 acciones más urgentes |
| `conferir.py` | enumera las señales cuya fecha ya llegó y registra el resultado solo si hay una fuente |
| `ferramentas/extrair_openrouter.py` | copia del JSON público de OpenRouter solo las series que se usan |
| `exemplos/` | dos perfiles de respuestas del plan B |
| `saida/` | las imágenes listas, por idioma, y `png/` para video |
| `PROMPT.md` | la instrucción para tu IA |
| `PLAYBOOK.md` | de la carpeta vacía al kit |

## El proceso, de principio a fin

Quién hace cada paso — 🧠 persona · ⚙️ script · 🤖 IA (Claude Code o Codex)

1. 🧠 Descarga el JSON público del informe de OpenRouter (https://openrouter.ai/state-of-ai-2026.json) en una carpeta tuya.
2. ⚙️ Copia solo las series que se usan con `python3 ferramentas/extrair_openrouter.py <carpeta>/state-of-ai-2026.json`.
3. 🤖 Escribe o ajusta los textos en `textos/pt.json` usando solo los números que aparecen en `dados.json`.
4. 🤖 Traduce los textos a `textos/en.json` y `textos/es.json` (las claves se mantienen iguales).
5. ⚙️ Genera los gráficos con `python3 graficos.py --png`.
6. ⚙️ Ejecuta las pruebas con `python3 testes/test_kit.py` (10 OK).
7. 🧠 Arma tu plan B con `python3 plano_b.py`.
8. 🧠 En la fecha de cada señal, ejecuta `python3 conferir.py --vencidos`, abre la página y registra el resultado con `--registra ... --fonte https://...`.
9. 🧠 Pide a otra persona, o a otra IA en una conversación nueva, que vuelva a abrir la fuente y la verifique.
10. 🧠 Haz commit y push.

## Continúa

[Conta da IA](https://github.com/inematds/conta-da-ia) · [Estrada 2036](https://github.com/inematds/estrada-2036)

## Licencia

El código y los textos tienen licencia [MIT](LICENSE). Los datos provienen de las fuentes citadas en `dados.json`. Los de OpenRouter vienen de *State of AI 2026* (https://openrouter.ai/state-of-ai/2026) y se citan en cada gráfico.

Gratis en [inema.club](https://inema.club), directamente en internet.

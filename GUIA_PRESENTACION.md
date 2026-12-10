# Codex CLI — Guía de presentación (curso en tres partes)

> English version: [`SPEAKER_GUIDE.md`](./SPEAKER_GUIDE.md)

> Deck: [`presentation/Codex_Presentation.pptx`](./presentation/) (37 diapositivas, en inglés; se regenera con
> [`presentation/build_pptx_codex.py`](./presentation/build_pptx_codex.py)).

> Guía narrativa para el curso o taller. Está escrita para **quien presenta**: cada sección corresponde a un bloque
> de diapositivas e incluye la historia que contar, los puntos clave y una frase de cierre. Público: **técnico /
> desarrolladores**. Es el **volumen de Codex CLI** de la serie, el quinto tras Claude Code, Cursor, Pi y GitHub
> Copilot, con OpenClaw como sexto. Misma estructura y numeración.
>
> El deck es **una sola presentación** con **tres partes**:
> - **Parte 1 — Codex CLI:** la herramienta: primero el sandbox, después las aprobaciones, después las reglas.
> - **Parte 2 — La metodología:** cómo se trabaja de verdad con un agente en producción. Es **agnóstica**: se
>   demuestra con Codex y nació en Claude Code (la sección 10 es la transferencia).
> - **Parte 3 — El grafo de conocimiento de tickets:** el mismo caso completo, construido con **graphify**, que en
>   los otros volúmenes; la skill `kg` funciona sin cambios en Codex.
>
> El detalle de implementación está en la [`GUIA_TECNICA.md`](./GUIA_TECNICA.md) y en [`examples/`](./examples/).
> [`docs/`](./docs/) es material de referencia de una instalación real (saneado y seudonimizado). **Demos en directo
> por diapositiva:** [`DEMO_RUNBOOK_ES.md`](./DEMO_RUNBOOK_ES.md).
>
> **Nota de verificación:** cada afirmación sobre Codex sale de
> [`docs/research/CODEX_FINDINGS_2026-12-10.md`](./docs/research/CODEX_FINDINGS_2026-12-10.md), verificado el
> **2026-12-10 con Codex CLI 0.175.0**. **[TESTED]** significa ejecutado en local sin llamar al modelo;
> **UNTESTED**, que necesita una sesión con cuenta (se ensaya con el runbook); **NOT DOCUMENTED**, que ninguna fuente
> lo dice. Codex avanza rápido: conviene volver a comprobarlo antes de dar el curso.

---

## Índice

**Parte 1 — Codex CLI**

0. [Qué es Codex CLI (encuadre)](#0-qué-es-codex-cli) — diapositivas 1–2
1. [Instalación, autenticación, modos y modelos](#1-instalación-autenticación-modos-y-modelos) — diapositivas 3–6
2. [Instrucciones y permisos](#2-instrucciones-y-permisos) — diapositivas 7–10
3. [Sesiones, contexto y modo plan](#3-sesiones-contexto-y-modo-plan) — diapositivas 11–13
4. [MCP](#4-mcp) — diapositiva 14
5. [Skills y plugins](#5-skills-y-plugins) — diapositiva 15
6. [Subagentes](#6-subagentes) — diapositivas 16–18
7. [Hooks y automatización](#7-hooks-y-automatización) — diapositivas 19–20

**Parte 2 — La metodología (agnóstica)**

8. [La metodología: principio, flujo y puerta de cinco comprobaciones](#8-la-metodología) — diapositivas 21–24
9. [Las herramientas del método: CodeGraph, Serena, GSD…](#9-las-herramientas-del-método) — diapositivas 25–29
10. [Transferir la metodología: de Claude Code a Codex](#10-transferir-la-metodología) — diapositiva 30
11. [Sincronización de máquinas (tarball + S3)](#11-sincronización-de-máquinas) — diapositiva 31

**Parte 3 — El grafo de conocimiento de tickets (graphify)**

12. [El grafo de conocimiento de tickets](#12-el-grafo-de-conocimiento-de-tickets) — diapositivas 32–36
13. [Cierre](#13-cierre) — diapositiva 37

---

# PARTE 1 — Codex CLI

## 0. Qué es Codex CLI

*Diapositivas 1–2 (portada, agenda).*

**Historia:** Codex CLI es el agente de programación de terminal de OpenAI, de código abierto
(`github.com/openai/codex`, Apache-2.0), escrito en Rust e instalado por npm. Este curso se preparó con la
**0.175.0** (10 de diciembre de 2026).

El encuadre de la Parte 1: Pi, el agente anterior de la serie, no traía casi nada y pedía construir la política a
mano. Codex es el caso contrario. Trae un **sandbox del sistema operativo**, una **política de aprobaciones**, un
**lenguaje de reglas** para comandos, **hooks**, **subagentes** y un **modo plan**. La pregunta ya no es "¿cómo
construyo las barandillas?", sino "¿qué barandilla sostiene cada parte del método y dónde quedan los huecos entre
ellas?".

**Agenda (diapositiva 2):** la Parte 1 son siete secciones (instalación → instrucciones y permisos → sesiones,
contexto y plan → MCP → skills → subagentes → hooks y automatización); la Parte 2 son cuatro (flujo, herramientas,
transferencia, operaciones); la Parte 3 es el grafo de tickets y el cierre.

Frase de cierre: *"Codex te da las barandillas. Nuestro trabajo es saber cuál sostiene cada regla."*

---

## 1. Instalación, autenticación, modos y modelos

*Diapositivas 3 (separador de la Parte 1), 4 (instalación y autenticación), 5 (modos y configuración), 6 (modelos
locales).* Referencia: [`GUIA_TECNICA.md` §1](./GUIA_TECNICA.md#1-instalación-y-cli).

**Historia (diapositiva 4):** instalar es una línea; iniciar sesión, un comando. El tiempo merece dedicarlo a
`codex doctor`, porque es la herramienta de verificación más barata de todo el curso.

```bash
npm i -g @openai/codex          # [TESTED] codex-cli 0.175.0
codex login                     # cuenta de ChatGPT o clave de API
codex doctor                    # config, auth, MCP, sandbox
cd tu-proyecto && codex         # luego /model y /status
```

- `CODEX_API_KEY` sirve en línea para una sola ejecución de `codex exec`.
- Si se viene de Claude Code: `/import` trae la configuración, el proyecto y los chats recientes.
- Cambios de versión que conviene decir en voz alta: `-c clave=valor` está obsoleto en la 0.175.0, `-p` carga ahora
  un fichero de perfil (`$CODEX_HOME/<nombre>.config.toml`) y `--full-auto` ha desaparecido de `codex exec`. Los
  tutoriales antiguos usan los tres.

**Historia (diapositiva 5):** un binario, varias superficies (TUI, `codex exec`, `codex review`, reanudar y
bifurcar, el app server y la GitHub Action) y un único fichero de configuración. La frase clave: **la configuración
del proyecto solo se carga en proyectos de confianza**. Un checkout sin confianza ignora `.codex/` sin avisar, con
reglas, hooks y agentes propios incluidos.

**Historia (diapositiva 6):** modelos locales con `--oss`, a través de Ollama o LM Studio; los valores por defecto
(`gpt-oss:20b`) salen del código. Lo importante para el método es que ninguna puerta depende del modelo: sandbox,
reglas y hooks se comportan igual. Para una GPU de 4 GB, hay que remitir al volumen de Pi.

Frase de cierre: *"Instalar es trivial. Lo que importa es que el sandbox esté activo antes del primer prompt."*

---

## 2. Instrucciones y permisos

*Diapositivas 7 (AGENTS.md), 8 (memories), 9 (sandbox y aprobaciones), 10 (reglas).* Referencia:
[`GUIA_TECNICA.md` §2–3](./GUIA_TECNICA.md#2-memoria).

### Diapositiva 7 — AGENTS.md: de la raíz al cwd, manda el más cercano

Codex lee un `~/.codex/AGENTS.md` global y después cada `AGENTS.md` desde la raíz git hasta el directorio de
trabajo, como mucho uno por directorio, y los concatena empezando por la raíz, así que manda el más cercano. Para
demostrar el orden se renderizó el prompt real con `codex debug prompt-input` [TESTED]. Tope: 32 KiB. Sin
`@imports` y sin globs. El patrón de dos niveles de los otros volúmenes se mantiene tal cual: punteros en AGENTS.md
y el detalle en `data/changes/`.

### Diapositiva 8 — Memories

Codex puede generar memories a partir de chats anteriores, pero vienen desactivadas y la propia documentación dice
que las pautas obligatorias del equipo van en AGENTS.md. Sirven como pistas; el registro sigue en `STATUS.md`,
`FOLLOWUPS.md`, `SHARP_EDGES.md` y los knowledge items. `$day end` pasa lo útil a un knowledge item.

### Diapositiva 9 — Primero el sandbox, después las aprobaciones

Dos preguntas distintas. El **sandbox** responde a *qué puede tocar el proceso* y lo impone el sistema operativo:
`read-only` (por defecto en `codex exec`), `workspace-write`, `danger-full-access`. Las **aprobaciones** responden a
*cuándo debe preguntar a una persona*: `on-request`, `untrusted`, `never`. Nuestra configuración: `on-request` +
`workspace-write` con la red desactivada, y `codex doctor` da 0 avisos [TESTED]. Conviene mencionar que `.git`,
`.agents` y `.codex` siguen en solo lectura en el perfil de workspace: el agente no puede reescribir sus propias
reglas desde dentro.

### Diapositiva 10 — Reglas: lo externo es de la persona

El fichero de reglas es donde la regla central de la metodología se convierte en código: `git push` y
`gh pr create|merge|…` son `forbidden`, los `gh pr view|list|diff|checks` de solo lectura son `allow`, y `npm audit`
y el despliegue a staging son `prompt`. Se enseña en directo la salida de `codex execpolicy check`, que no necesita
cuenta [TESTED]. Y después, con honestidad, el hueco: una regla de prefijo no ve `git -C repo push` ni
`bash -c "git push"`. Por eso hay además un hook (diapositiva 19).

Frase de cierre: *"El sandbox es una garantía del sistema operativo; una aprobación, una pregunta a una persona; una
regla, una decisión por escrito. Usamos las tres."*

---

## 3. Sesiones, contexto y modo plan

*Diapositivas 11 (sesiones), 12 (contexto), 13 (modo plan).* Referencia:
[`GUIA_TECNICA.md` §4–6](./GUIA_TECNICA.md#4-sesiones).

**Diapositiva 11:** `codex resume`, `codex fork`, `/side` para un desvío, `/export` a markdown. Un hilo reanudado
ayuda a continuar; no es el registro.

**Diapositiva 12:** qué llena la ventana (texto de sistema, la cadena de AGENTS.md, la lista de skills, las
herramientas MCP, la conversación); `/status`, `/compact`, `/recap`. El prompt caching es automático en el lado de
OpenAI: hay que mantener estable el prefijo (no editar AGENTS.md ni activar o desactivar servidores MCP a mitad de
sesión).

**Diapositiva 13:** Codex tiene modo plan (`/plan`) y objetivos (`/goal`). Se agradece, y no sustituye a la puerta
del plan: el plan que acepta la persona es un fichero en `data/changes/<id>/`, escrito con `$methodology-plan`. Salir
del modo plan no es aprobar; la persona dice que sí al fichero, con palabras.

Frase de cierre: *"El modo plan protege la sesión; el fichero de plan protege al equipo."*

---

## 4. MCP

*Diapositiva 14.* Referencia: [`GUIA_TECNICA.md` §7](./GUIA_TECNICA.md#7-mcp).

Los mismos servidores que en los otros volúmenes, en otro fichero: una tabla `[mcp_servers.<nombre>]` por servidor
en `config.toml`. stdio o HTTP con streaming; `enabled_tools` para quedarse solo con la herramienta que usa el
método; `enabled = false` para dejar Playwright fuera del prompt hasta que lo necesite la puerta de salida;
`approval_mode` por herramienta. Los subagentes heredan los servidores.

Frase de cierre: *"Cada herramienta activa se paga en cada turno. Activa lo que usa el método, cuando lo usa."*

---

## 5. Skills y plugins

*Diapositiva 15.* Referencia: [`GUIA_TECNICA.md` §8](./GUIA_TECNICA.md#8-skills-y-plugins).

El mismo `SKILL.md` que en Claude Code, Cursor y Pi, en `.agents/skills/` o `~/.agents/skills/`. Codex ignora las
claves que no conoce, y se comprobó que aparecen las nueve skills del kit [TESTED]. La invocación cambia una vez más:
`$day start`. Al prompt solo entran nombre, descripción y ruta; una skill que no debe dispararse sola lleva
`allow_implicit_invocation: false`. Los plugins pueden incluir skills, servidores MCP y hooks; el curso no necesita
ninguno.

Frase de cierre: *"Quinto agente, el mismo fichero de skill. Solo cambia el primer carácter del comando."*

---

## 6. Subagentes

*Diapositivas 16 (de serie), 17 (un explorador de solo lectura), 18 (subagentes o ejecuciones en paralelo).*
Referencia: [`GUIA_TECNICA.md` §9](./GUIA_TECNICA.md#9-subagentes).

**Diapositiva 16:** roles `default`, `worker` y `explorer`, más agentes propios en TOML dentro de `.codex/agents/`.
Codex solo los lanza cuando lo pide la persona, un AGENTS.md o una skill; esa frase se leyó en el prompt
renderizado [TESTED]. Los agentes propios solo se cargan en proyectos de confianza; el nuestro apareció solo después
de dar confianza.

**Diapositiva 17:** el detalle honesto. Un subagente hereda el sandbox del padre, y una línea `sandbox_mode` en el
fichero del rol se ignora (el código tiene un test exactamente para eso). Así que "solo lectura" en un rol es una
instrucción. Cuando la solo lectura hay que imponerla, se usa una ejecución desechable:
`codex exec --ephemeral --sandbox read-only ...`.

**Diapositiva 18:** subagentes para desvíos cuyo ruido debe morir fuera del hilo principal; ejecuciones
`codex exec` en paralelo para trabajo largo o repartido. Sin Agent Teams: primero se reparte y después se integra a
mano.

Frase de cierre: *"Un rol acota el trabajo; solo el sandbox garantiza el límite."*

---

## 7. Hooks y automatización

*Diapositivas 19 (hooks), 20 (automatización).* Referencia: [`GUIA_TECNICA.md` §10–11](./GUIA_TECNICA.md#10-hooks).

**Diapositiva 19:** `hooks.json` con un hook `PreToolUse` sobre `Bash` que ejecuta `block_external_git.py`. Lee el
comando por stdin y sale con código 2 y un motivo ante `git push` en cualquiera de sus formas, escrituras en PRs,
releases y llamadas `gh api` que escriben. Los hooks se revisan y se aprueban por hash del contenido (`/hooks`). Hay
que ser explícito con la evidencia: el script tiene pruebas unitarias con un canario de respuesta conocida [TESTED];
dentro de una sesión real está UNTESTED aquí, así que conviene ensayarlo antes de la charla.

**Diapositiva 20:** `codex exec` es de solo lectura por defecto; un checkout sin confianza ignora `.codex/`; el
progreso va a stderr y el mensaje final a stdout; en GitHub Actions, `openai/codex-action` recibe la clave como
entrada del paso. El patrón: el agente escribe un fichero de revisión y un paso propiedad de una persona decide qué
publicar.

Frase de cierre: *"AGENTS.md pide; las reglas y el hook imponen. En CI, el agente escribe y una persona publica."*

---

# PARTE 2 — La metodología (agnóstica de la herramienta)

## 8. La metodología

*Diapositivas 21 (separador de la Parte 2), 22 (principio), 23 (flujo de 11 etapas), 24 (puerta de cinco
comprobaciones).* Referencia: [`GUIA_TECNICA.md` §12](./GUIA_TECNICA.md#12-metodología). Material:
[`examples/methodology/`](./examples/methodology/) (saneado).

**Historia:** herramientas sin método = caos rápido. Es la parte más valiosa del curso: cómo se trabaja de verdad
con un agente de programación en un proyecto en producción. Es la que usamos, en revisión constante. Codex le pone
dientes al método: sandbox, reglas y un hook imponen lo que pide AGENTS.md, de modo que el método decide *qué* y la
herramienta garantiza *que se cumple*.

### Diapositiva 22 — El principio
> **El agente es un colaborador disciplinado, no un piloto automático. La autonomía se gana decisión a decisión,
> no se concede en bloque.** El agente se encarga de investigar, planificar, implementar, probar y documentar; la
> persona es dueña de las decisiones de seguir o parar, del alcance y de **toda acción externa** (push, PR,
> despliegue).

### Diapositiva 23 — El flujo de 11 etapas

![Flujo — 11 etapas](./examples/methodology/flow.png)

1. **Orientarse** — primero la historia Y primero el estado (`$kg` + `STATUS.md` + `git`/`gh`). En Codex,
   `AGENTS.md` apunta a los registros.
2. **Triaje de entrada** — ¿el síntoma es real en el **contrato de salida**? Si no → se rechaza, sin código.
3. **Regresión o preexistente** — reproducir contra el estado anterior.
4. **Investigar** — primero un **oráculo determinista**; el modelo se reserva para verificar.
5. **Planificar** — `/plan` para explorar sin editar; después, el plan es un **fichero** en `data/changes/<ticket>/`
   que la persona acepta (`$methodology-plan` rellena la plantilla).
6. **Implementar** — TDD: ROJO (por el motivo correcto) → VERDE, cambio mínimo.
7. **Verificar** — unitarios + acotados + regresión + la **puerta de salida de cinco comprobaciones**
   (diapositiva 24).
8. **Documentar** — por qué + qué + traspaso + criterios de aceptación, cada cosa **una vez**.
9. **Sanear** — `$sanitise-diff` revisa las **líneas añadidas**.
10. **Traspaso** — el agente **no** hace push/PR/despliegue; las `.rules` y el hook lo garantizan. Lo hace la persona.
11. **Revisión + persistencia** — los hallazgos de la revisión se triagean como los de una persona;
    `$kg-refresh` si el grafo debe ver el nuevo ticket (ver la Parte 3); las lecciones,
    a `PLAYBOOK.md`.

> **¿Dónde está el coste?** Las herramientas dan hechos sin inferencia; el agente lee, razona y decide, y eso
> cuesta. El método **concentra** el coste: barato en 1–3 y 9, caro en 5–6–7. Tabla:
> [`examples/methodology/WORKFLOW.md`](./examples/methodology/WORKFLOW.md). Caso práctico:
> [`examples/methodology/REAL_EXAMPLE.md`](./examples/methodology/REAL_EXAMPLE.md): bug de QA "un campo sale vacío
> en la UI pero está en el PDF" → el contrato lo confirma → preexistente → un `_diag_pdf.py` determinista da la
> causa sin llamar al modelo → plan acordado → ROJO → arreglo estructural → verificado con el wrapper y dentro de
> la imagen desplegada → saneado → la persona hace el push.

**Revisión 2026-12-06.3.** La etapa 6 es ahora una puerta: una vez el test está en RED, el autor no puede debilitarlo. El script compara el test con el commit RED; solo la persona aprueba un debilitamiento, con su motivo.

### Diapositiva 24 — La puerta de salida son cinco comprobaciones

**(0)** canario del instrumento de medida contra un caso con respuesta conocida; **(1)** reproducir en la etapa
de salida real (el *wrapper*, no un `extract()` interno); **(2)** comprobar la **lista de miembros**, nunca un
total; **(3)** verificar dentro de la **imagen desplegada**; **(4)** **mirar** la salida renderizada.

Cinco maneras en que una puerta en verde no demuestra nada, todas reales: un **instrumento roto** (una sonda cuyo
propio `try/except` convierte errores en un `False` plausible para todos los casos); un **total que cuadra** (+1 y
−1 se anulan); una **puerta que no podía fallar** (un detector que salta en 0 de 190 documentos del corpus se lee
igual esté bien o roto); un **canario que nunca aplicó la perturbación real** (prueba sintética con 100 % de
recuperación, reconstrucción real <1 %); una **puerta estructural leída como semántica** (todo presente y
conectado mientras el 56 % de los nombres estaban mal).

Frase de cierre: *"El modelo no se gana la confianza gratis: se la gana decisión a decisión, con pruebas; y el sandbox no sustituye a la evidencia."*

**Revisión 2026-12-06.3.** El fallo que parece un éxito: una salvaguarda cuya comprobación nunca se ejecuta, un contador cuyo patrón nunca coincide. La revisión y los tests no lo ven; solo lo atrapa un caso que debería fallar.

---

## 9. Las herramientas del método

*Diapositivas 25 (prevalencia), 26 (CodeGraph), 27 (Serena), 28 (GSD), 29 (oráculos, Playwright, Context7, kg).*
Referencia: [`GUIA_TECNICA.md` §13](./GUIA_TECNICA.md#13-las-herramientas-del-método). Detalle:
[`examples/methodology/tools.md`](./examples/methodology/tools.md),
[`examples/codegraph/`](./examples/codegraph/), [`examples/serena/`](./examples/serena/),
[`examples/gsd/`](./examples/gsd/).

### Diapositiva 25 — La precedencia: de barato a caro, de determinista a probabilístico

Codex no tiene reglas con ámbito, así que la regla vive en `AGENTS.md`: *"`codegraph_explore` primero (trata el
código que devuelve como ya leído); `find_referencing_symbols` de Serena antes de renombrar/borrar; grep/read solo
para literales."* Y solo funciona si esas herramientas están **activadas**: `enabled_tools` en la tabla MCP.

| Etapa | Herramienta |
|---|---|
| Orientarse (1) | `$kg` · `STATUS.md` · `git` · `gh` |
| Navegar (4) | CodeGraph `codegraph_explore` (MCP) |
| Comprobar refactor (4–6) | Serena `find_referencing_symbols` (MCP) |
| Diagnosticar (4) | Oráculo determinista (`_diag_*.py`, parser, validador) |
| Entorno (4) | CLI de la nube con un perfil de solo lectura |
| Contrato (2, 7) | Playwright MCP (activado para la puerta) |
| Desplegado (7) | Docker: reproducir dentro de la imagen de ejecución |
| Solo al final (7) | La llamada al agente: para verificar, no para diagnosticar |

### Diapositiva 26 — CodeGraph en Codex: una tabla MCP

Índice tree-sitter → SQLite (`.codegraph/`), local, sin claves de API; una consulta devuelve código + rutas de
llamada + radio de impacto + marcas de cobertura de tests. Se registra con
`codex mcp add codegraph -- codegraph serve --path <repo> --mcp` o con una tabla `[mcp_servers.codegraph]` con
`enabled_tools = ["codegraph_explore"]`, para que al prompt solo entre esa herramienta. No hay documentada ninguna
variable tipo `${workspaceFolder}`: usa un `--path` absoluto. Los subagentes heredan el servidor.

### Diapositiva 27 — Serena

Navegación semántica vía LSP: `find_symbol`, `get_symbols_overview`, `search_for_pattern` y, sobre todo,
`find_referencing_symbols`, que distingue `Invoice.process` de `Refund.process`, cosa que el impacto plano de
CodeGraph no puede. Serena trae un contexto `codex` predefinido; la tabla del servidor **no se ha ejecutado con
Codex en este volumen**: dilo.

### Diapositiva 28 — GSD: la referencia, no una dependencia

GSD (discutir → planificar → ejecutar → verificar, agentes `gsd-*`, `.planning/`) incluye Codex entre sus destinos;
aquí no se ha instalado ni probado. El equivalente solo con Codex: ficheros de fase en `data/changes/`, `/plan` para
la fase de planificación, `$methodology-plan` para la plantilla y un agente propio de solo lectura para revisar el
plan y el diff. **Honestidad:** el proyecto real tampoco usa GSD; el flujo de 11 etapas + `data/changes/` encaja con
correcciones por ticket sobre un servicio en producción.

### Diapositiva 29 — Oráculos, Playwright, Context7, kg

Los oráculos caseros (`_diag_*.py`) son código suelto que el agente ejecuta desde su herramienta de shell: la respuesta barata y
reproducible. Playwright reproduce el síntoma donde lo ve el consumidor; Context7 da documentación viva de
librerías. Playwright sigue con `enabled = false` hasta que la puerta lo necesita. Runbook de
instalación y prueba rápida:
[`docs/ai-agents-code-methodology/AGENT_SETUP_TOOLS.md`](./docs/ai-agents-code-methodology/AGENT_SETUP_TOOLS.md).

| # | Herramienta | Prueba mínima en Codex |
|---|---|---|
| 1 | CodeGraph | `codex mcp list` muestra `codegraph`; luego pide `codegraph_explore` sobre un símbolo conocido |
| 2 | Serena | `find_referencing_symbols` sobre un método conocido |
| 3 | Playwright | abrir `https://example.com` y leer el título |
| 4 | Context7 | documentación actual de una librería |
| 5 | kg | `$kg explain <tema>` |

Frase de cierre: *"La inversión clásica, meter al modelo a diagnosticar, es justo lo que evita este orden: el modelo verifica; los oráculos diagnostican."*

---

## 10. Transferir la metodología

*Diapositiva 30.* Referencia: [`GUIA_TECNICA.md` §14](./GUIA_TECNICA.md#14-transferir-la-metodología). Kit:
[`docs/ai-agents-code-methodology/CODEX_ADAPTATION.md`](./docs/ai-agents-code-methodology/CODEX_ADAPTATION.md) +
superficie lista para copiar [`docs/ai-agents-code-methodology/codex/`](./docs/ai-agents-code-methodology/codex/).

**Historia:** la prueba de que la Parte 2 es agnóstica: el quinto agente de la serie y el que más trae de serie.
Llevarla a Pi enseñó qué era disciplina; llevarla a Codex enseña qué funciones del producto pueden sostenerla.

**Lo que viaja sin cambios:** plan → acuerdo → implementar · verificar en el contrato del consumidor · resolver la
clase general · rastro duradero · lo externo es de la persona.

**Lo que cambia: la superficie.**

| Claude Code | Codex CLI |
|---|---|
| `CLAUDE.md` (+ anidados, `@imports`) | `AGENTS.md` de la raíz git al cwd; uno por directorio; 32 KiB; sin imports |
| `.claude/rules/` | ninguna: un `AGENTS.md` en la carpeta del servicio |
| Skills `~/.claude/skills/` | `~/.agents/skills/` / `.agents/skills/`: mismo `SKILL.md`, se invoca `$nombre` |
| Allowlist de `settings.local.json` | sandbox + aprobaciones + `.rules` |
| Hooks | `hooks.json` (`PreToolUse`, exit 2) |
| Modo plan | `/plan` + un fichero de plan que acepta la persona |
| Subagentes / Agent Teams | roles incluidos + `.codex/agents/*.toml`; sin Teams |
| `claude -p` | `codex exec` (solo lectura por defecto) |
| auto-memoria | memories, desactivadas por defecto; los registros siguen siendo el registro |
| GSD | opcional; no probado aquí |

**El kit:** `CODEX_ADAPTATION.md` más `codex/`: `AGENTS.md.example`, `config.toml.example`, `rules/default.rules`,
`hooks.json.example` con `hooks/block_external_git.py` y sus pruebas, `agents/explorer-readonly.toml` y las skills
`day`, `atlassian`, `evidence`, `preview`, `kg`, `kg-refresh`, `methodology-plan`, `sanitise-diff` y
`knowledge-capture` con la invocación cambiada a `$nombre`. El paquete trae también las adaptaciones a Cursor, Pi y
Copilot.

**`kg-refresh` en Codex:** el paso de extracción pide subagentes `worker`, así que la reconstrucción completa puede
hacerse en Codex. Esa ruta está UNTESTED con graphify; la alternativa es ejecutar ese único paso en Claude Code.

Frase de cierre: *"Claude Code → Cursor → Pi → Copilot → Codex, y las puertas no se movieron. Las herramientas se
sustituyen; la disciplina viaja."*

---

## 11. Sincronización de máquinas

*Diapositiva 31.* Referencia: [`GUIA_TECNICA.md` §15](./GUIA_TECNICA.md#15-sincronización-de-máquinas).
Material: [`examples/methodology/machine-sync.md`](./examples/methodology/machine-sync.md),
[`docs/synchro/`](./docs/synchro/), scripts en [`examples/methodology/s3-sync/`](./examples/methodology/s3-sync/).

**Historia:** los mismos principios aplicados a **operaciones**.

**A — Puesta en marcha: tarball + USB (asimétrica).** De salida = copia completa; de entrada = solo el delta de
`data/` (el código está en GitHub). Para Codex, añade **`~/.codex/`** (config, reglas, hooks, agentes,
`AGENTS.md`) y **`~/.agents/skills/`** a la puesta en marcha, pero trata **`auth.json` como secreto local de la
máquina**, igual que `.aws`. Vuelve a fijar el `--path` de CodeGraph en `config.toml` en el destino y vuelve a dar
confianza a los repos. Las sesiones y las memories viven en `~/.codex/`. WSL no monta solo un USB conectado tarde; verifica la
copia byte a byte.

**B — El registro compartido sobre S3.** El tarball resuelve el *transporte*, no el *compartir*:
- Alcance estrecho, ampliado por fases revisadas (cada ampliación es un evento de seguridad: pon a prueba el
  escáner primero).
- **Escribir con sync, leer con un montaje de solo lectura**: el almacenamiento de objetos no tiene bloqueos.
- Simulación por defecto; `--delete` es una opción aparte; el borrado deliberado se hace con `delete.sh` y una
  lápida.
- **Protege las dos direcciones:** un pull te pisa a ti, un push pisa a tu compañero (11 líneas perdidas, sin
  error).
- **Un solo publicador** para el grafo derivado; "derivado" se decide por fichero, no por carpeta; las parejas se
  mueven juntas.
- La recuperación **caduca** (versiones no actuales a los 30 días).
- **La máquina tiene un rol:** `MACHINE_NAME` / `MACHINE_ROLE` → `IDENTITY.md` local de la máquina, y `AGENTS.md`
  apunta a él. El hábito es una rutina, no un párrafo: **`$day start`** y **`$day end`**.

Frase de cierre: *"Cuando el rastro duradero pasa de una máquina a un equipo, el agente tiene que saber en qué máquina está antes de actuar."*

**Revisión 2026-12-06.3.** La guarda v2 conserva tu edición sin publicar en un pull, se salta un fichero viejo en un push y se detiene si ambos lados lo editaron. Haz reversible una sobrescritura antes de hacerla, y luego innecesaria.

---

# PARTE 3 — El grafo de conocimiento de tickets (graphify)

## 12. El grafo de conocimiento de tickets

*Diapositivas 32 (separador), 33 (12a), 34 (12b), 35 (12c), 36 (12d).* Referencia:
[`GUIA_TECNICA.md` §16](./GUIA_TECNICA.md#16-grafo-de-conocimiento-de-tickets). Material:
[`docs/knowledge-graph/`](./docs/knowledge-graph/), resumen [`docs/KNOWLEDGE_GRAPH.md`](./docs/KNOWLEDGE_GRAPH.md).

**Historia:** el mismo caso completo que en los otros volúmenes. Si CodeGraph indexa el *código*, este grafo
indexa la **memoria del proyecto** (informes, aristas peligrosas, runbooks, notas de memoria) y responde *"¿qué
se rompió antes por aquí cerca?"* en una llamada, **sin LLM**. Construido con **graphify** (CodeGraph es solo la
analogía). La copia de este repo está **seudonimizada**: las claves de ticket y los nombres de cliente se
sustituyeron de forma consistente, así que la estructura está intacta.

### 12a. El problema y el diseño (diapositiva 33 — [`design.md`](./docs/knowledge-graph/design.md))
~540 ficheros de informes; un bug "nuevo" casi siempre tiene contexto previo que condiciona el arreglo. Un
[`manifest.txt`](./docs/knowledge-graph/manifest.txt) **comparable con diff** (~116 ficheros, ~196 k palabras),
exclusiones estrictas (binarios, traspasos repetidos, copias de viaje obsoletas). La fase 1 fue una prueba con una
decisión de mantener/ampliar/sustituir: graphify bastaba.

### 12b. El pipeline y las skills en Codex (diapositiva 34)
```
kg_refresh.sh prepare   # manifiesto -> preparar _corpus/ -> espacio temporal FUERA del repo
(extracción semántica)  # el único paso del agente: lanza SUBAGENTES en paralelo
kg_refresh.sh finalize  # artefactos a output/ + comprobación de fugas
```
- graphify respeta `.gitignore` y todo `data/` está ignorado → en el sitio encuentra 0 ficheros; de ahí el
  espacio temporal.
- **En Codex:** `$kg` funciona sin cambios (scripts deterministas). `$kg-refresh` conserva los extremos probados y
  pide subagentes `worker` para el paso de extracción; ese paso está **UNTESTED** con graphify hasta una primera
  ejecución real. Alternativa: el paso semántico en Claude Code.

### 12c. La salida real (diapositiva 35 — [`GRAPH_REPORT.md`](./docs/knowledge-graph/output/GRAPH_REPORT.md))
**507 nodos · 672 aristas · 35 comunidades**; 92 % `EXTRACTED`, 7 % `INFERRED` (confianza media 0,7). Las
comunidades corresponden a zonas de peligro reales ("Letter-End & Run-in Titles", "Title Detection Failures",
"PDF Extractor Cascade"…); los nodos dios son una lista de incorporación gratis; las "conexiones sorprendentes"
sacan a la luz lecciones gemelas que nadie había enlazado a mano. La captura es
[`presentation/kg_graph.png`](./presentation/kg_graph.png), recapturada del `graph.html` seudonimizado.

### 12d. Uso y enganche (diapositiva 36)
```bash
kg_query.sh explain <ticket|tema>    # vecinos  <- lo más habitual
kg_query.sh path <A> <B>             # camino más corto
kg_query.sh find <subcadena>         # nombre exacto del nodo
# en Codex: $kg explain <tema>
```
Se engancha en la **etapa 1 (Orientarse)**: la regla de "primero la historia" en `AGENTS.md`: `$kg` antes
de hacer grep en `data/changes/`. Señala *qué leer*; no sustituye a leer. Las partes derivadas se reconstruyen
allí donde esté el corpus; los ficheros escritos a mano dentro del árbol (los nombres de comunidad curados) viajan
siempre.

> "Sin LLM en la consulta" no es "gratis": la inferencia cara se paga una vez en `kg-refresh`; cada consulta es
> un algoritmo determinista cuyo único coste es que el agente lea una salida corta. Frase de cierre: *"Razona una vez,
> recupera mil."*

Frase de cierre: *"Un paso semántico al construir, cero LLM al consultar. El grafo es el mapa; el agente, el guía, sea cual sea el agente desde el que preguntes."*

---

## 13. Cierre

*Diapositiva 37.*

**Parte 1 — la herramienta:** Codex se instala en una línea y trae las barandillas de serie: un sandbox del sistema
operativo, una política de aprobaciones, un lenguaje de reglas, hooks, subagentes y modo plan. `AGENTS.md` se carga
de la raíz git al cwd; las memories son pistas y vienen desactivadas; MCP es una tabla TOML por servidor; las skills
son el mismo `SKILL.md` invocado como `$nombre`; los agentes propios acotan un rol pero conservan el sandbox del
padre; la automatización es `codex exec` (solo lectura por defecto) y la GitHub Action.

**Parte 2 — el método:** el flujo de 11 etapas con puertas deterministas y una puerta de salida de cinco
comprobaciones; el orden de herramientas de barato a caro; GSD opcional; la disciplina se transfiere con
`CODEX_ADAPTATION.md` + `codex/`; el rastro duradero pasa de transportarse a compartirse, con identidad por máquina.

**Parte 3 — el grafo:** 507 nodos, 672 aristas, 35 comunidades: primero la historia, sin LLM, consultable desde
Codex con la misma skill.

**La serie:** Claude Code → Cursor → Pi → GitHub Copilot → Codex → **OpenClaw a continuación**
(`openclaw_code_ml_engineer`). Mismo `SKILL.md`, mismas puertas, superficie distinta cada vez.

Frase de cierre: *"De charlar con un asistente a un sistema, en cualquier agente. Codex trae las barandillas; el
método decide dónde van."*

**Referencias:** <https://developers.openai.com/codex> · <https://github.com/openai/codex> ·
<https://github.com/openai/codex-action> · CodeGraph <https://github.com/colbymchenry/codegraph> · Serena
<https://github.com/oraios/serena> · graphify <https://graphify.net>. Verificado el 2026-12-10 con Codex CLI 0.175.0.
Codex avanza rápido: vuelve a comprobar antes de reutilizar.

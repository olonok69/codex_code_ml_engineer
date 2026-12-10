# Codex CLI — Guía técnica de implementación (curso en tres partes)

> English version: [`TECHNICAL_GUIDE.md`](./TECHNICAL_GUIDE.md)

> Referencia para copiar y pegar cada pieza. Complementa la [`GUIA_PRESENTACION.md`](./GUIA_PRESENTACION.md) (el
> hilo narrativo) con el **cómo**. Todos los artefactos ejecutables están en [`examples/`](./examples/);
> [`docs/`](./docs/) es material de referencia de una instalación real. Volúmenes hermanos, misma estructura y
> numeración: [Claude Code](https://github.com/olonok69/claude_code_ml_engineer/blob/master/GUIA_TECNICA.md) ·
> [Cursor](https://github.com/olonok69/cursor_code_ml_engineer/blob/main/GUIA_TECNICA.md) ·
> [Pi](https://github.com/olonok69/pi_code_ml_engineer/blob/main/GUIA_TECNICA.md) ·
> [GitHub Copilot](https://github.com/olonok69/copilot_code_ml_engineer/blob/main/GUIA_TECNICA.md).
>
> **Nota de verificación:** cada afirmación sobre Codex se comprobó el **10 de diciembre de 2026** contra
> **Codex CLI 0.175.0** (`npm i -g @openai/codex`), la documentación oficial y el código de `openai/codex`. Notas
> de investigación: [`docs/research/CODEX_FINDINGS_2026-12-10.md`](./docs/research/CODEX_FINDINGS_2026-12-10.md).
> Marcas: **[TESTED]** = ejecutado en local sin llamar al modelo (`codex debug prompt-input`,
> `codex execpolicy check`, `codex doctor`) · **[docs]** · **[source]** · **UNTESTED** = requiere una sesión con
> cuenta · **NOT DOCUMENTED**. Codex cambia deprisa (cinco versiones entre el 20 de noviembre y el 10 de diciembre
> de 2026): conviene volver a comprobarlo antes de reutilizarlo.

## Índice

**Parte 1 — Codex CLI**

1. [Instalación, autenticación, modos y modelos](#1-instalación-y-cli)
2. [Memoria: AGENTS.md y memories](#2-memoria)
3. [Permisos: sandbox, aprobaciones y reglas](#3-permisos)
4. [Sesiones](#4-sesiones)
5. [Ventana de contexto, compactación y modo plan](#5-ventana-de-contexto)
6. [Prompt caching](#6-prompt-caching)
7. [MCP](#7-mcp)
8. [Skills y plugins](#8-skills-y-plugins)
9. [Subagentes](#9-subagentes)
10. [Hooks](#10-hooks)
11. [Automatización: codex exec y CI](#11-automatización)

**Parte 2 — La metodología**

12. [El flujo y el ejemplo real](#12-metodología)
13. [Las herramientas: CodeGraph, Serena, GSD](#13-las-herramientas-del-método)
14. [Transferir la metodología (de Claude Code a Codex)](#14-transferir-la-metodología)
15. [Sincronización de máquinas (tarball + S3)](#15-sincronización-de-máquinas)

**Parte 3 — El grafo de conocimiento de tickets (graphify)**

16. [Grafo de conocimiento de tickets](#16-grafo-de-conocimiento-de-tickets)

**Apéndice**

- [A. Tabla de equivalencias](#a-tabla-de-equivalencias)
- [B. Lista de trampas](#b-lista-de-trampas)
- [C. Fuentes](#c-fuentes)

---

# PARTE 1 — Codex CLI

Qué es Codex CLI, en un párrafo: el agente de programación de terminal de OpenAI, de código abierto
(`github.com/openai/codex`, Apache-2.0), escrito en Rust y distribuido por npm. Donde Pi dejaba al usuario los
permisos, los subagentes y el modo plan, Codex trae los tres y añade debajo un **sandbox del sistema operativo**.
Eso cambia la forma del traslado: la política de la metodología (el humano es dueño de todo lo externo) la
imponen tres capas independientes (sandbox, reglas y hook) en lugar de la disciplina sola.

## 1. Instalación y CLI

```bash
npm i -g @openai/codex          # instala el binario codex (Rust; npm es el envoltorio)   [TESTED 0.175.0]
codex --version                 # codex-cli 0.175.0
codex update                    # más adelante
codex doctor                    # config, auth, MCP, sandbox: el objetivo es 0 avisos     [TESTED]
```

### Autenticación

`codex login` inicia sesión con una cuenta de ChatGPT o una clave de API; `codex logout` borra las credenciales.
Para una sola ejecución no interactiva, `CODEX_API_KEY=... codex exec "..."` [docs]. Las credenciales viven en
`$CODEX_HOME/auth.json` (por defecto `~/.codex/`): son locales de la máquina, no se sincronizan ni se commitean.

Si se viene de Claude Code, `/import` trae la configuración, el proyecto y los chats recientes [source].

### Modelos locales

```bash
ollama pull gpt-oss:20b
codex --oss --local-provider ollama                      # modelo por defecto gpt-oss:20b
codex --oss --local-provider lmstudio                    # modelo por defecto openai/gpt-oss-20b
codex exec --oss "resume README.md"
```

Los valores por defecto salen del código (`ollama/src/lib.rs`, `lmstudio/src/lib.rs`) [TESTED en la ayuda]. El
sandbox, las reglas y los hooks se comportan igual con un modelo local, porque ninguno depende del modelo.
Conviene mantener el prompt pequeño: desactivar los servidores MCP que no se usen y un AGENTS.md corto. Para una
GPU de 4 GB, la referencia es la ruta de modelos pequeños del volumen de Pi. Detalle:
[`examples/local-models/`](./examples/local-models/).

### Modos

| Modo | Comando | Notas |
|---|---|---|
| TUI interactiva | `codex` | comandos con barra, aprobaciones, `/status`, `/model` |
| No interactivo | `codex exec "..."` (alias `e`) | solo lectura salvo que se indique un sandbox; el mensaje final sale por stdout |
| Revisión | `codex review` | revisa un diff sin editar |
| Reanudar / bifurcar | `codex resume [--last]`, `codex fork [--last]` | |
| App server | `codex app-server` (experimental) | integraciones con IDE y escritorio |
| GitHub Actions | `openai/codex-action@v1` | §11 |

### Configuración

`~/.codex/config.toml` (usuario) y `<repo>/.codex/config.toml` (proyecto, **solo en proyectos de confianza**).
`-p/--profile <nombre>` superpone `$CODEX_HOME/<nombre>.config.toml` a la configuración base [TESTED].
`-c clave=valor` está obsoleto en la 0.175.0 y limitado a claves antiguas: la configuración va en `config.toml`.
`codex features list` muestra las feature flags y su estado.

La configuración de proyecto de este repo: [`.codex/config.toml`](./.codex/config.toml).

## 2. Memoria

### AGENTS.md: cómo lo encuentra Codex

```
$CODEX_HOME/AGENTS.override.md  o  $CODEX_HOME/AGENTS.md   # global, solo el primer fichero no vacío
<raíz git>/AGENTS.md                                       # raíz del proyecto
<raíz git>/services/payments/AGENTS.md                     # ... cada directorio hasta el cwd
# por directorio, solo el primero que exista: AGENTS.override.md > AGENTS.md > project_doc_fallback_filenames
```

- Los ficheros se concatenan **empezando por la raíz**; los más cercanos van después y por tanto mandan [TESTED
  con `codex debug prompt-input`: la raíz y `sub/AGENTS.md` aparecen en ese orden].
- Límite conjunto `project_doc_max_bytes`, por defecto 32 KiB [docs].
- No hay sintaxis de `@imports` (NOT DOCUMENTED). No hay reglas con globs: una carpeta de servicio lleva su propio
  AGENTS.md.
- `CLAUDE.md` solo se lee si se añade a `project_doc_fallback_filenames`.
- `AGENTS.override.md` sirve para un cambio local temporal; se deja fuera de git.

### Patrón de dos niveles (ver [`examples/agents-md/`](./examples/agents-md/))

Nivel 1: un `~/.codex/AGENTS.md` pequeño y un `AGENTS.md` en la raíz del repo **solo con punteros** (orden de
herramientas, la regla de que lo externo es del humano, dónde están los registros). Nivel 2: `data/changes/**`,
que se lee bajo demanda. Es el mismo patrón que en los otros volúmenes; solo cambian los nombres de fichero.

### Memories

Las memories de Codex son **resúmenes generados a partir de chats anteriores**, guardados en
`$CODEX_HOME/memories/` (o `memories_v2/` en instalaciones nuevas). Están **desactivadas por defecto**
(`[features] memories = true` para activarlas; `codex features list` muestra `memories stable false` [TESTED]);
`/memories` las controla por chat. La propia documentación pide mantener en AGENTS.md las pautas obligatorias del
equipo.

La respuesta de la metodología no cambia: `STATUS.md`, `FOLLOWUPS.md`, `SHARP_EDGES.md` y los knowledge items de
`data/changes/` son el registro. `$day end` pasa lo útil de las memories a un knowledge item
(`knowledge_capture.py` incluye `codex-memory` como fuente del inventario).

## 3. Permisos

Tres capas, y cada una responde a una pregunta distinta:

| Capa | Pregunta que responde | Dónde |
|---|---|---|
| Sandbox | ¿Qué puede tocar el proceso? (lo impone el sistema operativo) | `sandbox_mode`, perfiles de permisos |
| Aprobaciones | ¿Cuándo debe preguntar a una persona? | `approval_policy` |
| Reglas | ¿Qué comandos están prohibidos, requieren confirmación o se permiten? | ficheros `.rules` (Starlark) |

### Sandbox y aprobaciones

| `sandbox_mode` | Significado |
|---|---|
| `read-only` | por defecto en `codex exec` |
| `workspace-write` | edita dentro del workspace; red desactivada salvo que se habilite |
| `danger-full-access` | sin sandbox: solo dentro de un contenedor desechable |

| `approval_policy` | Significado |
|---|---|
| `on-request` | el modelo pregunta cuando necesita salir del sandbox |
| `untrusted` | pregunta por todo lo que no se sabe seguro (solo en config) |
| `never` | nunca pregunta; falla en su lugar (CI) |

Los perfiles de permisos (`[permissions.<nombre>]` + `default_permissions`) tienen los predefinidos `:read-only`,
`:workspace` y `:danger-full-access`; en `:workspace`, `.git`, `.agents`, `.codex` y `.aws` siguen en solo
lectura [docs]. Las reglas de red por perfil requieren `[features] network_proxy = true` (experimental). La
revisión automática (`approvals_reviewer`, `/auto-review`) puede contestar a las peticiones de aprobación en lugar
de la persona; en esta metodología, la persona sigue revisando todo lo externo.

```toml
# .codex/config.toml (este repo)                       [TESTED: codex doctor, 0 avisos]
approval_policy = "on-request"
sandbox_mode = "workspace-write"

[sandbox_workspace_write]
network_access = false
```

### Reglas: lo externo es del humano

```python
# .codex/rules/default.rules
prefix_rule(pattern=["git", "push"], decision="forbidden",
            justification="El push lo hace la persona. Preparar la rama y parar.")
prefix_rule(pattern=["gh", "pr", ["create", "merge", "close", "edit", "review", "comment"]],
            decision="forbidden", justification="Las PRs son de la persona.")
prefix_rule(pattern=["gh", "pr", ["view", "list", "diff", "checks"]], decision="allow")
prefix_rule(pattern=["npm", "audit"], decision="prompt")
prefix_rule(pattern=["npm", "run", "deploy:staging"], decision="prompt")
```

```bash
codex execpolicy check --rules .codex/rules/default.rules -- git push origin main   # forbidden  [TESTED]
codex execpolicy check --rules .codex/rules/default.rules -- gh pr view 7           # allow
codex execpolicy check --rules .codex/rules/default.rules -- npm audit fix          # prompt
codex execpolicy check --rules .codex/rules/default.rules -- git status             # sin coincidencia
```

Gana la decisión más estricta entre todos los ficheros de reglas (`forbidden` > `prompt` > `allow`). Las reglas se
cargan de `rules/` junto a cada capa de configuración (`~/.codex/rules/`, `<repo>/.codex/rules/` si es de
confianza). **Límite:** una regla de prefijo no ve `git -C repo push` ni `bash -c "git push"`; eso lo cubre el
hook (§10). Conjunto completo: [`examples/permissions/`](./examples/permissions/).

### Confianza

La configuración del proyecto, las reglas, los hooks y los agentes propios se cargan **solo en proyectos de
confianza**. En este repo el agente propio apareció entre los roles solo después de marcar el proyecto con
`trust_level = "trusted"` [TESTED]. `codex exec --trust` guarda la confianza sin preguntar: hay que usarlo a
propósito.

## 4. Sesiones

| Necesidad | Comando |
|---|---|
| Continuar | `codex resume` (selector), `codex resume --last`, `/resume`, `codex exec resume --last` |
| Bifurcar | `codex fork [--last]`, `/fork` |
| Pregunta lateral | `/side` |
| Mantenimiento | `/new`, `/rename`, `/export` (markdown), `codex archive`, `codex delete` |
| Cambiar de hilo | `codex agents` (centro de mando), `/subagents` |

Un hilo reanudado ayuda a continuar; no es el registro. El plan, la evidencia y el traspaso siguen yendo a
`data/changes/`.

## 5. Ventana de contexto

| Bloque | Tamaño |
|---|---|
| Sistema + texto de sandbox y aprobaciones | fijo |
| Cadena de AGENTS.md | lo decide uno, con tope de 32 KiB |
| Lista de skills | nombre + descripción + ruta, en torno al 2 % de la ventana u 8.000 caracteres |
| Herramientas MCP | la lista de cada servidor activo (se filtra con `enabled_tools`) |
| Conversación y resultados | crece |

Controles: `/status` (tokens usados), `/compact`, `/recap`, compactación automática en
`model_auto_compact_token_limit` [source]. Palancas para mantenerlo ligero: AGENTS.md corto con punteros,
servidores MCP con `enabled = false` hasta que hagan falta, `enabled_tools` por servidor, subagentes para lecturas
amplias (solo vuelve el resumen) y `/side` para los desvíos. Detalle: [`examples/context/`](./examples/context/).

### Modo plan y objetivos

`/plan` cambia al modo plan: explorar y proponer sin editar; `plan_mode_reasoning_effort` fija su profundidad.
`/goal` fija un objetivo para una tarea larga [source]. En la metodología, el modo plan protege la sesión de
ediciones prematuras; la **compuerta** sigue siendo el fichero de plan en `data/changes/<id>/` que la persona
aprueba con palabras (lo escribe `$methodology-plan`). Salir del modo plan no es una aprobación.

## 6. Prompt caching

El prompt caching es automático en el lado de OpenAI: un prefijo estable (texto de sistema, cadena de AGENTS.md,
lista de herramientas) abarata los turnos siguientes [docs]. Consecuencias prácticas: no editar AGENTS.md a mitad
de sesión, no activar ni desactivar servidores MCP a mitad de sesión, y preferir `/side` o un subagente antes que
cargar el hilo principal. No hay en `config.toml` mandos de caché comparables a los de Pi (NOT DOCUMENTED).

## 7. MCP

```toml
# ~/.codex/config.toml o .codex/config.toml de confianza
[mcp_servers.codegraph]
command = "codegraph"
args = ["serve", "--path", "/ruta/absoluta/al/repo", "--mcp"]
enabled_tools = ["codegraph_explore"]

[mcp_servers.context7]
url = "https://mcp.context7.com/mcp"

[mcp_servers.playwright]
command = "npx"
args = ["@playwright/mcp@latest"]
enabled = false            # se activa solo para la compuerta de salida
```

Claves [docs]: `command/args/env/cwd` (stdio) o `url` + `bearer_token_env_var` (HTTP con streaming); `enabled`,
`required`, `enabled_tools`, `disabled_tools`, `startup_timeout_sec` (10), `tool_timeout_sec` (60) y
`approval_mode` por herramienta. CLI: `codex mcp add <nombre> -- <cmd>`, `codex mcp list`,
`codex mcp login <nombre>`. Los subagentes heredan los servidores. `codex doctor` en este repo informa de 2
servidores, 1 desactivado [TESTED]. Ejemplo: [`examples/mcp/`](./examples/mcp/).

## 8. Skills y plugins

### Skills: el estándar Agent Skills

| Raíz | Alcance |
|---|---|
| `.agents/skills/` desde el cwd hasta la raíz del repo | proyecto |
| `~/.agents/skills/` | usuario |
| `/etc/codex/skills/` | sistema |
| incluidas | las de Codex |

`SKILL.md` necesita `name` y `description`; el resto de claves (nuestra línea `version:`) se ignora [source;
TESTED: aparecen las nueve skills del kit]. Al prompt solo entran nombre, descripción y ruta (revelación
progresiva). Se invocan con `$nombre [args]` o se eligen con `/skills`; el modelo también invoca una skill por su
cuenta cuando la descripción encaja. Para impedirlo, se añade `agents/openai.yaml` con
`policy.allow_implicit_invocation: false` [docs].

Activas en este repo: [`.agents/skills/`](./.agents/skills/) (`audit`, `audit-python`, `deploy-staging`, `kg`).
El kit de la metodología: [`docs/ai-agents-code-methodology/codex/skills/`](./docs/ai-agents-code-methodology/codex/skills/).

### Plugins

`codex plugin` gestiona plugins y marketplaces; un plugin (`.codex-plugin/plugin.json`) puede incluir skills,
servidores MCP y, desde la 0.175.0, hooks [docs]. El curso no depende de ningún plugin.

## 9. Subagentes

Roles incluidos `default`, `worker` y `explorer`; los agentes propios son ficheros TOML en `.codex/agents/` o
`~/.codex/agents/` con `name`, `description` y `developer_instructions` [docs].

```toml
# .codex/agents/explorer-readonly.toml
name = "explorer_readonly"
description = "Read-only codebase explorer. Use to map where something lives before a plan is written; never edits."
developer_instructions = """
Explore and report. Do not edit files and do not run commands that change state.
Prefer codegraph_explore and Serena's find_symbol over grep when they are available.
Return: the files involved, the call path, and open questions. Cite every path.
"""
model_reasoning_effort = "low"
```

- Los subagentes heredan sandbox, política de aprobación, proveedor y servidores MCP. Una línea `sandbox_mode` en
  el fichero del rol **se ignora** [source: `core/src/agent/role_tests.rs`,
  `apply_role_preserves_parent_sandbox_permissions`], así que "solo lectura" en un rol es una instrucción, no una
  garantía.
- Codex lanza subagentes **solo cuando lo pide la persona, un AGENTS.md o una skill** [TESTED: texto del prompt].
- `[agents] max_concurrent_threads_per_session` limita el abanico (en este repo, 4).
- No hay Agent Teams. Para trabajo largo o repartido, procesos `codex exec` en paralelo e integración a mano.

Cuando la solo lectura la tiene que imponer el sistema operativo, una ejecución desechable:
`codex exec --ephemeral --sandbox read-only "map the callers of parse_header" -o scout.md`.
Ejemplos: [`examples/subagents/`](./examples/subagents/).

## 10. Hooks

`hooks.json` en `/etc/codex/`, `$CODEX_HOME/` o el `.codex/` de confianza (o `[hooks]` dentro de `config.toml`).
Eventos: `PreToolUse`, `PermissionRequest`, `PostToolUse`, `PreCompact`, `PostCompact`, `UserPromptSubmit`,
`SubagentStart`, `SubagentStop`, `Stop`, `SessionStart`, `SessionEnd` y otros [docs; source]. `matcher` es una
expresión regular sobre el nombre de la herramienta. Un hook bloquea con **código de salida 2** y el motivo en
stderr, o con una respuesta JSON `permissionDecision: "deny"`. Los hooks no gestionados se revisan y se aprueban
(`/hooks`); la confianza va por hash del contenido.

```json
{
  "hooks": {
    "PreToolUse": [{
      "matcher": "Bash",
      "hooks": [{
        "type": "command",
        "command": "python3 \"$(git rev-parse --show-toplevel)/.codex/hooks/block_external_git.py\"",
        "timeout": 10,
        "onFailure": "block"
      }]
    }]
  }
}
```

El hook ([`.codex/hooks/block_external_git.py`](./.codex/hooks/block_external_git.py)) lee el JSON del evento por
stdin, toma `tool_input.command` y bloquea `git push` (también `git -C x push`), `gh pr
create|merge|close|edit|review|comment|ready`, `gh release`, `gh repo create|delete|edit|rename`, las llamadas
`gh api` que escriben y `git merge origin/...`. Si la entrada está mal formada, bloquea. Pruebas unitarias, con un
canario de respuesta conocida: `python3 -m pytest docs/ai-agents-code-methodology/codex/hooks/` [TESTED]. Dentro
de una sesión real el hook queda UNTESTED aquí (no hay cuenta disponible); se ensaya con
[`DEMO_RUNBOOK_ES.md`](./DEMO_RUNBOOK_ES.md). Ejemplos: [`examples/hooks/`](./examples/hooks/).

Por qué reglas y hook a la vez: la regla la evalúa Codex sobre el comando ya analizado; el hook ve la cadena tal
cual y caza las formas que un prefijo no ve. Cualquiera de los dos por separado deja un hueco.

## 11. Automatización

```bash
codex exec "resume los FOLLOWUPS abiertos"                      # solo lectura, mensaje final por stdout
codex exec --sandbox workspace-write "arregla el test unitario que falla"
codex exec --json "..." > events.jsonl                          # thread.started, turn.*, item.*, error
codex exec --ephemeral --output-schema review-schema.json -o review.json "review the diff against main"
codex exec resume --last "continúa"
```

Trampas: `codex exec` es de solo lectura por defecto; `--full-auto` desapareció (se usa
`--sandbox workspace-write`); el progreso va a stderr y el mensaje final a stdout; un checkout sin confianza
ignora `.codex/` (reglas, hooks, agentes) salvo que se pase `--trust`.

### GitHub Actions

`openai/codex-action@v1` ejecuta Codex en un workflow. Entradas usadas aquí: `openai-api-key`, `prompt-file`,
`output-file`, `sandbox`, `model`. La clave va como entrada del paso, no en el env del job. El patrón de
[`examples/automation/codex-review.yml`](./examples/automation/codex-review.yml): el agente escribe un fichero de
revisión y un paso aparte, propiedad de una persona, decide qué publicar. El agente nunca comenta, fusiona ni hace
push por su cuenta.

---

# PARTE 2 — La metodología

## 12. Metodología

Todo el material de fondo (flujo de 11 etapas, ejemplo real de principio a fin, precedencia de herramientas) está en
[`examples/methodology/`](./examples/methodology/). Resumen:

### El flujo real (ver [`methodology/WORKFLOW.md`](./examples/methodology/WORKFLOW.md))
Agente = colaborador disciplinado; la autonomía se gana decisión a decisión. 11 etapas encadenadas por **puertas
deterministas**: orientarse (`$kg` + historial + estado) → triaje de entrada contra el **contrato de salida** →
regresión frente a preexistente → investigar con un **oráculo determinista** (antes de la llamada de pago al LLM) →
**fichero de plan** + acuerdo (`/plan` ayuda a explorar; la puerta es el "sí" del humano al fichero) → TDD RED→GREEN → verificar
(unitarios + acotados + regresión + contrato vía el *wrapper* Y dentro de la imagen desplegada) → documentar →
**sanear** (`$sanitise-diff` sobre las líneas añadidas) → traspaso (el agente **no** hace push/PR/deploy salvo
que se le pida explícitamente — `.rules` + el hook `block_external_git.py` + AGENTS.md; lo hace el humano) → revisión +
persistir (`$kg-refresh` si aplica — ver §16).
Diagrama: [`methodology/flow.png`](./examples/methodology/flow.png) (fuente `flow.mmd`, render
`render_flow.py`). Caso concreto de principio a fin:
[`methodology/REAL_EXAMPLE.md`](./examples/methodology/REAL_EXAMPLE.md).

> **La puerta de salida son CINCO comprobaciones** (no solo "pasan los tests"):
> **(0) valida el instrumento de medida antes de fiarte de él** — cualquier `_diag_*`/`_sweep_*` que informe una
> decisión de envío se ejecuta primero contra un **caso de respuesta conocida**, y ese resultado se registra junto al
> hallazgo; nunca envuelvas la medición en tu propio `try/except → return False`;
> (1) reproduce en la **etapa de salida real** — el *wrapper* que reconstruye el contrato, no una función interna
> `extract()`; (2) el JSON local cumple el contrato, y **se verifica sobre la LISTA de miembros, nunca sobre un
> total**; (3) verifícalo **dentro de la imagen desplegada** (descarga/construye la imagen de runtime, monta el `src`,
> vuelve a ejecutar); (4) **mira la salida** renderizada, a ojo, antes del PR — para cambios de geometría/resaltado,
> los artefactos antes/después son **obligatorios**.
> Los tests en verde no son prueba de lo que se despliega. Idéntica en función a la puerta de Claude Code y Cursor —
> solo cambia qué agente la ejecuta.
>
> **Cinco formas en que una puerta en verde no prueba nada** — las cinco nos han mordido:
> **Instrumento roto.** Saltarse el constructor para sondear un predicado barato deja sin asignar todos los atributos
> que no se te ocurrió asignar; si el método lee uno y tiene su propio `try/except`, el error se traga y vuelve como un
> `False` plausible. La sonda informa entonces un "no" seguro y uniforme para **todos** los casos. Canario contra una
> respuesta conocida, siempre.
> **Un total que cuadra.** Un recuento que cae en lo esperado **no** es un test superado: un elemento añadido por error
> y otro quitado por error se cancelan exactamente. Afirma sobre **títulos/ids**, no sobre `len(...)`; y cuando la
> corrección tiene una dirección conocida, mide un **delta** contra una línea base (ganados/perdidos), no dos totales.
> Cuanto más se acerque un número al esperado, **más** sospechoso debería resultar, no menos.
> **Una puerta que no podía fallar.** Si el corpus de referencia no contiene ningún ejemplo positivo de la forma que
> acabas de tocar, la ejecución limpia prueba **la no-regresión y nada más**. Dilo explícitamente, y nombra qué aporta
> en su lugar la evidencia de corrección. (Caso real: un detector que salta en **0 de 190** documentos del corpus —
> `fires=0` se lee igual tanto si el código es correcto como si está completamente roto.)
> **Un canario que nunca aplicó la perturbación real.** El instrumento puede ser impecable y aun así no probar nada,
> porque lo que hace a los datos **no es lo que hace producción**. Caso real: el test sintético renombró los
> *contenedores* y alteró el 4% de los elementos, recuperó el **100%** del mapeo y se dio por "verificado"; la
> reconstrucción real cambió algo que el test nunca tocó — los **identificadores de los propios elementos**, el 88% de
> ellos — y la recuperación cayó por debajo del **1%**. Antes de fiarte de un canario en verde, di en una frase *qué
> le hace producción a estos datos* y comprueba que el canario hace lo mismo. Si no puedes, la puerta está **sin
> probar**: "el test que pude construir pasó" no es "el riesgo está retirado".
> **Una puerta estructural leída como semántica.** Comprobar que todo está presente, es único y está bien conectado no
> dice **nada** sobre si algo de ello es *correcto*. Caso real: una migración informó un estado de salud impecable —
> todos los grupos emparejados, ninguno perdido, cero huérfanos — mientras el **56%** de los nombres trasladados no
> describían aquello a lo que estaban asociados, porque el emparejamiento había recurrido a un proxy superficial. Un
> nombre erróneo es **peor** que uno ausente: el ausente plantea una pregunta, el erróneo la responde mal y manda a la
> siguiente persona al sitio equivocado. Cuando la corrección de un valor es una cuestión de **significado**, ninguna
> comprobación automática la retira — programa la lectura humana y dilo en la descripción de la puerta.
>
> **El contrato de salida es un documento vivo.** Cuando un cambio altera lo que se emite, consulta la regla que lo
> gobierna **antes** de diseñar la corrección y haz exactamente una de tres cosas: **cumplirla**, **revisarla** como
> parte del mismo cambio, o **registrar** por qué queda fuera de alcance. Las tres son válidas; **el silencio no**.
> Cita la regla por **identificador estable** (nunca por ruta de fichero), y no la conviertas en una puerta de CI: la
> decisión tiene **tres valores**, y una comprobación binaria bloquearía precisamente el resultado correcto de
> "revisar la regla".
>
> **¿De dónde sale el número "esperado"?** "El otro entorno devuelve X" es evidencia **sobre ese entorno**, nunca una
> especificación — y si ese entorno ejecuta la misma ruta de código que estás corrigiendo, igualarlo reproduce el bug.
> Deriva el objetivo de la estructura del documento y del contrato, y dilo claramente cuando la expectativa del ticket
> sea errónea (caso real: el ticket decía 12; la respuesta correcta era 13).

> **El autor no mueve su propia portería** (revisión 2026-12-06.3). Una sesión que escribe el código *y* su
> test también puede hacer pasar el test cambiando el test — quitar un assert, aflojar un valor esperado,
> marcarlo skip. Así que, una vez confirmado el RED, sus aserciones quedan **congeladas**: registra el commit
> RED, ejecuta [`scripts/test_integrity_gate.py`](./docs/ai-agents-code-methodology/scripts/test_integrity_gate.py)
> `--base <red-sha>` desde la herramienta de shell de Codex antes de declarar GREEN, y que **solo la persona** apruebe
> un debilitamiento, con su motivo, en `.test-integrity-allow`. La puerta falla cerrada y se validó a sí misma
> con un fichero de tests vaciado. Para helpers puros sobre *formas* de entrada, añade un test de propiedades
> cuyos generadores incluyan a propósito los bordes (vacío, un carácter, el token al principio/final, longitud
> máxima) — un generador de rango completo rara vez encuentra el borde — y luego planta el bug y míralo ponerse
> en rojo antes de fiarte del verde.
>
> **Haz el canario de lo negativo, no solo de lo positivo.** Un resultado limpio ("nada encontrado", "sin
> regresiones") es la lectura que hay que demostrar capaz de cambiar. Los fallos más caros aquí son
> **instrumentos que informan de éxito sin hacer nada** — una salvaguarda cuya comprobación nunca se ejecuta,
> un contador cuyo patrón nunca coincide, un bloqueo cuyo error de lectura se convierte en "desbloqueado". La
> revisión de código no los ve y los tests afirman lo mismo equivocado; solo un caso de respuesta conocida que
> *debería* fallar puede. Si no puedes construir ese caso, no tienes una puerta — tienes un comentario.
>
> **Persistir = elementos de conocimiento.** La etapa 11 escribe cada lección / restricción / decisión /
> convención duradera una sola vez, como `data/changes/knowledge/<owner>/<fecha>-<slug>.md` con su **dominio**
> (`[product]`, `[methodology]` o ambos); la memoria del agente — en Codex, las memories si están activas — guarda solo el
> estado en curso. `$day end` lo pide cada día.

### Precedencia de herramientas (ver [`methodology/tools.md`](./examples/methodology/tools.md))
`AGENTS.md` no solo dice *qué* hacer, sino **con qué herramienta y en qué orden**
(barato→caro, determinista→probabilista):
```
Orientarse     -> $kg (grafo de conocimiento de tickets) · STATUS.md/registros · git · gh   (sin inferencia)
Navegar        -> CodeGraph codegraph_explore (MCP, enabled_tools): fuente+rutas+radio de impacto (trátalo como YA leído)
Comprob. refac -> Serena find_referencing_symbols (MCP)  OBLIGATORIO antes de renombrar/borrar
Diagnosticar   -> oráculo determinista (parser/validador/_diag_*.py)  (sin inferencia, reproducible)
Entorno        -> CLI cloud (logs, config de funciones, colas/DLQ)   (perfil de solo lectura)
Contrato       -> Playwright (MCP, activado para la compuerta) / navegador contra el endpoint de salida
Desplegado     -> Docker: reproducir dentro de la imagen de runtime (etapa real = wrapper); tests verdes != lo que se envía
Solo al final  -> el turno del agente, para VERIFICAR la corrección (no para diagnosticar)
```

### Permisos del método (mecanismo distinto, misma política)
Claude Code: allowlist curada a mano en `settings.local.json`. Cursor: reglas + aprobaciones + hooks +
`permissions.json`. Pi: sin diálogos, una extensión. **Codex: tres capas** — (1) el **sandbox** (`workspace-write`,
red desactivada) limita lo que puede tocar el proceso; (2) las **aprobaciones** (`on-request`) ponen a una persona
delante de todo lo que sale del sandbox; (3) las **`.rules`** prohíben `git push` y `gh pr create|merge|…`, y el
**hook `block_external_git.py`** caza las formas que una regla de prefijo no ve. AGENTS.md sigue llevando el orden de
herramientas y la regla de "nada de push sin preguntar". No intentes portar el JSON de `allow` — reimplementa la
*política*.

---

## 13. Las herramientas del método

**Setup / smoke test de las herramientas en un repo de demo:**
[`AGENT_SETUP_TOOLS.md`](./docs/ai-agents-code-methodology/AGENT_SETUP_TOOLS.md).

### CodeGraph ([`examples/codegraph/`](./examples/codegraph/)) — inteligencia de código local (vía MCP)
Índice tree-sitter → SQLite en `.codegraph/` (sin API keys). Devuelve símbolos + rutas de llamada + radio de impacto +
**indicadores de cobertura de tests**.
```bash
codegraph init        # crea .codegraph/ y construye el índice   codegraph sync   # incremental tras editar
codegraph explore "<symbol|question>"       # fuente + rutas + radio de impacto, en 1 ida y vuelta
codegraph impact|callers|node <symbol>      # radio de impacto / llamadores / 1 símbolo + rastro
codex mcp add codegraph -- codegraph serve --path "$PWD" --mcp
```
O se declara en `.codex/config.toml` como `[mcp_servers.codegraph]` con `enabled_tools = ["codegraph_explore"]`,
para que al prompt solo entre la herramienta que usa el método. Es la **primera** herramienta de navegación (antes
de grep/read); trata el código que imprime como **ya leído**. Fija `--path` (si no, no hay proyecto por defecto; en
Codex no hay variable `${workspaceFolder}`, NOT DOCUMENTED). En WSL2 `/mnt` el watcher puede perder cambios →
`codegraph sync` después de editar. Los subagentes heredan el servidor. Detalle: [`examples/codegraph/`](./examples/codegraph/).

### Serena ([`examples/serena/`](./examples/serena/)) — navegación semántica vía LSP (MCP)
```toml
[mcp_servers.serena]
command = "uvx"
args = ["--from", "git+https://github.com/oraios/serena", "serena", "start-mcp-server",
        "--context", "codex", "--project", "/ruta/absoluta/al/repo"]
```
No se ha ejecutado con Codex en este volumen. Serena trae un contexto `codex` predefinido. Herramientas clave:
`find_symbol`, `get_symbols_overview`, `search_for_pattern` y, sobre todo, **`find_referencing_symbols`** — la
comprobación **precisa** antes de renombrar o borrar: distingue métodos homónimos por clase, donde el `impact` plano
de CodeGraph los mezcla. Complementa a CodeGraph, no lo sustituye.

### GSD ([`examples/gsd/`](./examples/gsd/)) — el método convertido en herramienta
Ciclo por fases con estado versionado en `.planning/` y agentes especializados (`gsd-planner`, `gsd-plan-checker`,
`gsd-executor`, `gsd-code-reviewer`, `gsd-verifier`, …). La descripción en npm del paquete oficial incluye "Claude
Code, OpenCode, Gemini and Codex" entre sus destinos. **No se ha instalado ni probado en este volumen.**

**Equivalente práctico en Codex (sin paquete):**
```
fichero de plan en data/changes/<id>/  -> puerta de discusión -> plan (la persona aprueba antes de tocar código)
/plan                                  -> modo plan para la fase de planificación (sin ediciones)
$methodology-plan                      -> rellena la plantilla de plan
agente propio (TOML)                   -> revisión del plan y del diff en solo lectura (examples/subagents/)
data/changes/                          -> el mismo estado que en Claude Code (no el .planning/ de GSD)
```
> **Honestidad — ¿lo usamos aquí?** **No.** El proyecto real usa el flujo de 11 etapas + `data/changes/`, ajustado a
> correcciones por ticket sobre un servicio en producción. GSD tiene más sentido en un **greenfield con varios
> componentes**. Si se instala para Codex, las compuertas de la metodología van por encima: GSD organiza el trabajo,
> no es dueño del merge.

---

## 14. Transferir la metodología

Material real: [`docs/ai-agents-code-methodology/`](./docs/ai-agents-code-methodology/) —

- **Codex:** [`CODEX_ADAPTATION.md`](./docs/ai-agents-code-methodology/CODEX_ADAPTATION.md) + superficie
  [`codex/`](./docs/ai-agents-code-methodology/codex/) (`AGENTS.md.example`, `config.toml.example`,
  `hooks.json.example`, `hooks/block_external_git.py` + pruebas, `rules/default.rules`,
  `agents/explorer-readonly.toml`, skills `day`, `atlassian`, `evidence`, `preview`, `kg`, `kg-refresh`,
  `methodology-plan`, `sanitise-diff`, `knowledge-capture`).
- Compartido: [`TRANSFER_AND_BOOTSTRAP.md`](./docs/ai-agents-code-methodology/TRANSFER_AND_BOOTSTRAP.md),
  [`templates/`](./docs/ai-agents-code-methodology/templates/).
- El mismo paquete sigue incluyendo las adaptaciones a Cursor, Pi y Copilot
  ([`CURSOR_ADAPTATION.md`](./docs/ai-agents-code-methodology/CURSOR_ADAPTATION.md),
  [`PI_ADAPTATION.md`](./docs/ai-agents-code-methodology/PI_ADAPTATION.md),
  [`COPILOT_ADAPTATION.md`](./docs/ai-agents-code-methodology/COPILOT_ADAPTATION.md)).

**Lo que viaja sin cambios:** plan→acuerdo→implementar · verificar contra el contrato del consumidor · resolver la
clase general · rastro duradero · el humano es dueño de todo lo externo.

**Lo que cambia — la superficie (de Claude Code a Codex):**
```
CLAUDE.md (+ anidados, @imports)     -> AGENTS.md de la raíz al cwd, uno por dir, tope de 32 KiB (sin @imports)
~/.claude/CLAUDE.md                  -> ~/.codex/AGENTS.md
.claude/rules/ (con ámbito)          -> AGENTS.md en la carpeta del servicio (sin globs)
Skills ~/.claude/skills/  (/kg)      -> ~/.agents/skills/ o .agents/skills/ ($kg) — MISMO SKILL.md
.claude/commands/*.md                -> skills invocadas como $nombre
Allowlist settings.local.json        -> sandbox_mode + approval_policy + .rules (prefix_rule)
Hooks (exit 0/2, stdin JSON)         -> hooks.json, PreToolUse, exit 2 bloquea (confianza por hash)
Modo plan                            -> /plan + fichero de plan + acuerdo humano
Subagentes (Task) + Agent Teams      -> roles incluidos + .codex/agents/*.toml — SIN Agent Teams
claude -p (headless)                 -> codex exec (solo lectura por defecto; --sandbox para editar)
Auto-memoria (MEMORY.md)             -> memories (desactivadas por defecto) + registros
MCP .mcp.json                        -> [mcp_servers.<nombre>] en config.toml
GitHub Action                        -> openai/codex-action@v1
GSD                                  -> opcional; ficheros + /plan + skills + agente de solo lectura
```

**Bootstrap en el repo destino (bash):** ver el bloque en
[`codex/README.md`](./docs/ai-agents-code-methodology/codex/README.md) — skills en `~/.agents/skills/`, el hook y las
reglas en `.codex/`, `config.toml` con la ruta absoluta del repo sustituida, `AGENTS.md` si no existe. Después, marcar
el proyecto como de confianza y ejecutar `codex doctor` y `codex execpolicy check`.

**Alternativa sin grafo de conocimiento de tickets** (el 80% del valor, setup mínimo): `STATUS.md` con lo más reciente
primero + carpetas por ticket · búsqueda léxica por síntoma/símbolo/campo del contrato · historial de commits
(solapamiento de ficheros) · una sección corta de "zonas peligrosas".

**Checklist del primer día:** rellena `STATUS.md` · 3-5 invariantes en `SHARP_EDGES.md` · define el contrato de
salida en `AGENTS.md` · comandos de test acotados · demuestra una vez que la puerta de git salta (`codex execpolicy check` + la prueba del hook) · un issue completo
con RED→GREEN + verificación de contrato.

---

## 15. Sincronización de máquinas

Dos mecanismos, y **no** compiten: **(A)** tarball+USB para la *puesta en marcha completa de una máquina*, y
**(B)** almacenamiento de objetos compartido (S3) para el *registro de ingeniería del día a día*.

### A. Puesta en marcha completa: tarball + USB (asimétrica)

Procedimiento real (saneado) — ver [`methodology/machine-sync.md`](./examples/methodology/machine-sync.md);
runbooks de la instalación real en [`docs/synchro/`](./docs/synchro/). El runbook original nació en Claude Code —
la tabla de adaptación:
```
Claude Code                          Codex
Puntero en CLAUDE.md                 Puntero en AGENTS.md (raíz del repo o carpeta)
Empaquetar ~/.claude (skills+memoria) Empaquetar ~/.codex/ (config.toml, rules/, hooks.json, hooks/, agents/, AGENTS.md) + ~/.agents/skills/
                                     EXCEPTO auth.json (secretos / locales a la máquina, como .aws)
                                     sessions/ y memories/ solo si se quieren en el portátil
MCP codegraph en ~/.claude.json      Volver a fijar --path en .codex/config.toml (o ~/.codex/config.toml) en el portátil
Skill de Claude /kg-refresh          $kg-refresh + mismos scripts kg_refresh.sh (paso de extracción: ver §16)
```
**Asimétrica:**

```bash
# SALIDA (principal -> portátil): COPIA COMPLETA. -h desreferencia enlaces simbólicos (crítico para un .aws enlazado);
# se excluyen venvs/node_modules/cachés.
WS=$(ls -d /mnt/*/WORKSPACE 2>/dev/null | head -1)        # DERIVA la raíz, no la supongas
tar -czhf ~/ws-migration-$(date +%Y%m%d).tar.gz \
  --exclude='*/node_modules' --exclude='*/.codegraph' --exclude='*/.venv' --exclude='*/__pycache__' --exclude='*.pyc' \
  --exclude='.codex/auth.json' \
  -C "$(dirname "$WS")" "$(basename "$WS")" \
  -C /home/$USER .codex .agents .aws .ssh
# USB: WSL no monta automáticamente un USB conectado tras el arranque -> sudo mount -t drvfs F: /mnt/f ; copia, sync,
# y verifica byte a byte (stat -c %s de origen y destino coinciden) antes de expulsar.
# En el destino: target-setup.sh -> reinstala la CLI de CodeGraph, corrige el --path del MCP a la raíz real
# del portátil, reconstruye el índice; luego codex login (las credenciales no viajaron) y volver a dar confianza a los repos.

# ENTRADA (portátil -> principal): SOLO EL DELTA. El código ya está en el host de git.
git fetch origin                                      # la única operación de red (solo lectura)
cp data/changes/STATUS.md data/changes/STATUS.md.mainbak   # copia de seguridad PRIMERO
tar -xzf "$TARBALL" -C "$REPO"                         # solo los docs en gitignore bajo data/
diff data/changes/STATUS.md.mainbak data/changes/STATUS.md # ¿solo añadidos? se queda. ¿ediciones propias? PARA
```

**Dos huecos, dos subcomandos idempotentes** (el workspace lleva un grafo `kg` — §16): en un portátil nuevo,
`kg_refresh.sh bootstrap` instala las herramientas que no viajan y fija el intérprete; y como las memories de Codex son
por máquina (y vienen desactivadas), decide explícitamente qué viaja: `snapshot-memory` aparca las notas de memoria bajo
`data/` (para que viajen) y `restore-memory` las vuelve a fusionar con copia de seguridad en la máquina principal,
antes de `kg-refresh`. Punto de entrada único para el agente del portátil: `LAPTOP_START_HERE.md`. El grafo es un
artefacto **derivado**: se reconstruye allí donde esté el corpus. **Pero la capa de nombres curados sí viaja en
ambos sentidos** — vive dentro del árbol generado y nada la regenera (ver §15B y la Parte 3).

Salvaguardas (el aterrizaje lo conduce **un agente**, con un `INSTRUCTIONS.md` escrito *para* él): solo acciones no
destructivas (renombrar, no borrar; nunca dos operaciones de mover a la vez en un montaje de Windows); sin escrituras
de git al remoto (la puerta global de git impone push/PR); PARA y pregunta en caso de duda; el binario de la CLI cloud
**no** viaja en el paquete (reinstalar + volver a iniciar sesión) — lo mismo para la CLI de CodeGraph y el índice
`.codegraph/`. El humano es dueño de las acciones externas; el agente prepara e informa con evidencias.

### B. El registro compartido: `data/` sobre S3

El tarball resuelve el **transporte**, no la **compartición**. Añade una tercera máquina y una segunda persona y
aparecen tres costes: el registro está en gitignore → **no se puede enlazar** desde un ticket o PR; mover degenera en
archivarlo todo; y cada compañero acaba con **su propio índice privado** de la misma historia. Runbook completo:
[`docs/synchro/s3-sync/README.md`](./docs/synchro/s3-sync/README.md); scripts:
[`examples/methodology/s3-sync/`](./examples/methodology/s3-sync/).

```bash
# Dry-run es el valor POR DEFECTO: nada se transfiere hasta --go
./data-pull.sh            # vista previa  ->  ./data-pull.sh --go
./data-push.sh            # vista previa  ->  ./data-push.sh --go
./mount-data.sh           # vista compartida en vivo, SOLO LECTURA (~/s3-<name>-data)
./validate.sh             # una máquina no está configurada hasta que esto imprima MACHINE READY
```

| Regla | Por qué |
|---|---|
| El alcance crece **en fases revisadas** | Empezó estrecho (`changes/**/*.md` + el grafo) y se amplió en fases revisadas, con el responsable aprobando cada paso. **Cada ampliación es un evento de seguridad**: escanea primero, **pon un canario al escáner** (un escaneo "limpio" no cuenta nada hasta que haya cazado un secreto plantado), y luego **concilia** — un informe de transferencia limpio solo dice *"lo que me pidieron enviar, lo envié"*. |
| **Escribir vía sync, leer vía montaje de solo lectura** | El almacenamiento de objetos no tiene bloqueos ni renombrado atómico: un montaje con escritura corrompe, y te enteras semanas después. |
| Dry-run por defecto; `--delete` es una opción aparte | Un espejo exacto desde una vista local desactualizada **borra** lo que un compañero acaba de subir. |
| **El borrado deliberado es una herramienta, con lápida** | `aws s3 sync` no distingue "borrado a propósito" de "ausente": un fichero borrado a mano **volvió dos veces**. `delete.sh` (solo el publicador) borra **un** fichero y añade una lápida a `_deletions.jsonl`; cada pull lo aparta (nunca `rm`) y cada push lo excluye. Un push que **no puede leer** la lista se niega (`exit 5`). |
| Docs = fuente de verdad; el grafo es **derivado** | Los ficheros por ticket casi nunca colisionan. El grafo generado es el **único** punto real de contención → **una** máquina lo publica. |
| **"Derivado" es una propiedad del fichero, no de la carpeta** | Dentro del árbol generado vive un fichero **escrito a mano** (los nombres curados de las comunidades) que nada regenera: en una reconstrucción sobrevivió **<1%**. Clasifica por fichero — *fuente* / *derivado* / *escrito dentro de derivado* — y trata el tercero como fuente. |
| **Los pares deben moverse juntos** | Sync compara **objeto a objeto** → grafo nuevo + nombres viejos = nombres pegados a la comunidad equivocada, **sin error**. Sella la capa con una **huella del grafo** y haz que el chequeo de salud falle ruidosamente. |
| **Coordinar sin bloqueos** | Cada contribuidor escribe **su propio fichero** en una cola (`kg_refresh.sh request` → `refresh_queue/<utc>-<machine>.request`). Claves distintas nunca colisionan. |
| **La recuperación CADUCA — y cada usuario es dueño de su trabajo** | El versionado suele venir con una regla de ciclo de vida que **caduca las versiones no actuales a los 30 días**. Dilo en el onboarding: *haz pull antes de editar, push de lo que cambiaste, y si desaparece algo tuyo, dilo dentro del mes.* |
| **Los registros compartidos son de solo-añadir** | `STATUS.md`, `FOLLOWUPS.md`… El último en escribir gana, sin fusión: **reescribir uno borra en silencio la línea de otro**. Un aviso en el pull prácticamente no tiene falsos positivos. |
| **El almacén compartido gana en caso de divergencia** | *"Lo tengo en local"* deja de ser un argumento cuando la versión de otro es la publicada. |
| **Protege AMBAS direcciones** | Medido: dos máquinas editaron el registro de estado la misma tarde; el segundo push sustituyó al primero — **11 líneas perdidas, sin conflicto, sin error**. Protege el push: si la copia almacenada cambió desde tu último sync, **niégate (exit 4 / `REFUSED`)**. Vía de escape `--allow-clobber`, documentada con la razón para no usarla. |
| **Un fichero por máquina necesita exactamente UN escritor, impuesto en la herramienta** | Nuestra herramienta subía la copia que cada máquina tenía del fichero de todos, haciendo retroceder el registro de un compañero. **El primer síntoma fue una conclusión errónea sobre una persona.** |
| **Una salvaguarda que da falsas alarmas el primer día enseña a la gente a saltársela** | La salvaguarda ahora pregunta: *¿esta subida cambiaría realmente el objeto almacenado?* **La tasa de falsos positivos de una salvaguarda es una propiedad de seguridad.** |
| **Guarda v2: todos los ficheros, en ambas direcciones** (2026-11-27) | La guarda de ficheros hub cubría un puñado; una máquina que no había hecho pull subió copias viejas de los documentos de ticket de un compañero encima de sus ediciones **tres veces en una semana**. Ahora, por clave: cambiado solo en el almacén → se toma el suyo (push: `stale … skipped`); solo aquí → se conserva el nuestro (pull: `keep …`); en ambos → **pull exit 6 / push exit 4**, se fusiona y luego `--mark-merged`. Una edición del mismo tamaño es invisible para `aws s3 sync`, así que la guarda la descarga ella misma. |
| **Haz reversible una sobrescritura antes de hacerla** | Toda operación masiva que pueda sustituir trabajo local guarda una instantánea de lo que va a sustituir, imprime la lista y dice el comando para deshacerlo. La pérdida de una sincronización rutinaria que "salió bien" es silenciosa y se descubre días después, si se descubre. |
| **Un nombre no es una identidad entre sistemas** | Antes de sincronizar dos sistemas, pregunta si ambos tratan los nombres igual — mayúsculas, normalización Unicode, separadores de ruta, límites de longitud. Un nombre de fichero de macOS llevaba U+202F antes de "PM"; una clave tecleada nunca coincidía. Construye los borrados a partir de un listado (`delete.sh --find`), nunca de una ruta tecleada. |

**La parte específica del agente — la máquina tiene un rol.** Cada máquina declara `MACHINE_NAME` /
`MACHINE_ROLE` en su `config.env`; `identity.sh --write` genera un `IDENTITY.md` **local a la máquina**, y `AGENTS.md`
**apunta a él**, así que cada sesión de Codex lee primero su propio rol. `IDENTITY.md` es el único fichero que **no** debe
ser igual en todas partes: en gitignore, nunca sincronizado, nunca empaquetado. (En Codex el puntero puede vivir en el
`AGENTS.md` del repo o en `~/.codex/AGENTS.md` — el fichero global ya es por máquina.)

**Y el hábito necesita un mecanismo, no un párrafo.** "Pull al empezar, push al terminar" estuvo en el documento de
operaciones **durante meses y no se hacía** en la misma máquina que publicaba. La solución empaqueta los dos momentos
en una rutina invocable y **consciente del rol** — `day start` / `day end` — invocada en Codex como
**`$day start`**. Ejemplo práctico:
[`examples/skills-plugins/.agents/skills/day/SKILL.md`](./examples/skills-plugins/.agents/skills/day/SKILL.md);
scripts (genéricos pero reales): [`examples/methodology/s3-sync/`](./examples/methodology/s3-sync/). Empieza por
`config.env.example`: ese único fichero es donde vive el diseño. Cada paso peligroso está detrás de una pregunta que
responde primero, y cuando la respuesta es ambigua **para y pregunta**.

> **Antes del primer push compartido:** limpia las credenciales incrustadas en los registros — las notas de
> investigación capturan URLs firmadas y tokens **a propósito**, como evidencia. Ejecuta `$sanitise-diff` sobre
> **todo** el registro. Lo mismo para los artefactos propios de Codex: nunca sincronices `auth.json`, y
> trata una sesión exportada como una acción hacia fuera.

> **Una salvaguarda puede desactivar en silencio el instrumento que prueba el hábito.** Un snapshot previo al
> pull instaló su propio `trap ... EXIT`; Bash guarda **un** solo trap EXIT, así que sustituyó al que escribía el log
> de actividad de sync. Los dry runs seguían registrando y **ningún pull real quedó registrado durante dos días**.
> Pregunta qué más reclama el mismo recurso de una sola plaza; y recuerda que **la ruta real y la de ensayo son rutas
> de código distintas**.

> **Mide una optimización antes de citarla.** Se predijo "de dos minutos a segundos"; se midió
> **212 s → 123 s, alrededor del 40%**. Mide una vez, apunta el número, ponle fecha.

---

# PARTE 3 — El grafo de conocimiento de tickets (graphify)

## 16. Grafo de conocimiento de tickets

**Tecnología: `graphify` — no CodeGraph.** CodeGraph es solo la analogía: si CodeGraph indexa el *código*, este grafo
indexa la **memoria del proyecto** — informes por ticket, "sharp edges", runbooks, notas de memoria. Todo el material
real está en [`docs/knowledge-graph/`](./docs/knowledge-graph/):
[`design.md`](./docs/knowledge-graph/design.md), scripts, tests, manifiesto y la salida real (seudonimizada para este
curso: claves de ticket `TKT-1xx`, clientes `ClientX`). Resumen narrativo:
[`docs/KNOWLEDGE_GRAPH.md`](./docs/KNOWLEDGE_GRAPH.md).

### Las piezas

| Pieza | Qué es |
|---|---|
| `kg` (skill) | Consulta: `explain` / `path` / `find` — determinista, **sin LLM** — **funciona en Codex sin cambios** (`$kg`) |
| `kg-refresh` (skill) | Reconstruye el grafo: `prepare` → extracción semántica → `finalize` — el paso de extracción usa subagentes (ver abajo) |
| [`kg_query.sh`](./docs/knowledge-graph/kg_query.sh) | Wrapper de `graphify explain`/`path` sobre `output/graph.json` + `find` |
| [`kg_refresh.sh`](./docs/knowledge-graph/kg_refresh.sh) | Extremos deterministas: `prepare` / `finalize` / `bootstrap` / `snapshot-memory` / `restore-memory` / `request` / `queue` |
| [`build_manifest.py`](./docs/knowledge-graph/build_manifest.py) / [`stage_corpus.py`](./docs/knowledge-graph/stage_corpus.py) | Enumeran y preparan el corpus con nombres que preservan la procedencia |
| `test_kg_corpus.py` · `test_kg_query.py` · `test_kg_refresh.py` | Los extremos están **probados** — el pipeline es infraestructura |
| [`manifest.txt`](./docs/knowledge-graph/manifest.txt) | El corpus explícito y comparable con diff (~116 ficheros, ~196k palabras) |

**¿`kg` es un slash command o una skill? Una skill** — lleva **assets** (los wrappers de shell), tiene una
**`description`** para que el agente la seleccione automáticamente en la etapa de orientación, y `kg-refresh`
**orquesta un paso del propio agente**. En Codex las definiciones viven a nivel de usuario (`~/.agents/skills/kg/`,
`…/kg-refresh/`) — el **mismo `SKILL.md`** que en Claude Code, Cursor y Pi; Codex ignora las claves que no conoce
(nuestra línea `version:`) **[TESTED: aparece con nombre y descripción]**, y se invoca como `$kg` en lugar de `/kg`.

### Construir y consultar

```bash
# construir / refrescar (el único paso del agente es la extracción semántica, con subagentes en paralelo)
kg_refresh.sh prepare        # manifiesto -> preparar _corpus/ -> copiar a un scratch FUERA del repo
                             # extracción de nodos/aristas + clustering -> HTML/JSON/informe   <- paso del agente
kg_refresh.sh finalize       # copiar artefactos a output/ + comprobación de fugas (nada fuera de data/)

# consultar (cero LLM: kg_query.sh lee output/graph.json directamente)
kg explain <ticket|topic>    # los vecinos de un nodo    <- el uso más común
kg path <A> <B>              # camino más corto A<->B
kg find <substr>             # descubrir el nombre exacto de un nodo
```

> **`kg-refresh` en Codex.** La extracción de `/graphify` despacha **subagentes de propósito general**. Codex
> trae subagentes, así que la versión Codex de la skill pide un `worker` por bloque de extracción y deja igual los
> extremos deterministas. Esa ruta está **UNTESTED** con graphify (aquí no hay sesión real); la primera ejecución
> real debe compararse con el último grafo bueno. Alternativa: ejecutar solo el paso de extracción desde Claude Code.
> La ruta del contribuidor (`kg_refresh.sh request`) no necesita subagentes y funciona tal cual.

**El gotcha que sostiene el pipeline:** `graphify` respeta `.gitignore` y todo `data/` está ignorado → ejecutar el
detector in situ encuentra 0 ficheros; el corpus se prepara en un scratch fuera del repo y los artefactos se copian de
vuelta. Por eso `kg-refresh` es una skill y no un script.

### La salida real (ver [`output/`](./docs/knowledge-graph/output/))

- [`graph.html`](./docs/knowledge-graph/output/graph.html) — visualización interactiva con vis-network. La captura de
  la presentación se regenera con [`presentation/capture_kg_graph.py`](./presentation/capture_kg_graph.py) →
  `presentation/kg_graph.png`.
- `graph.json` — node-link de NetworkX; aristas **tipadas** (`relation`) con `confidence`
  (`EXTRACTED`/`INFERRED` + puntuación). Es lo que lee `kg_query.sh`.
- [`GRAPH_REPORT.md`](./docs/knowledge-graph/output/GRAPH_REPORT.md) — **507 nodos · 672 aristas · 35
  comunidades**; **92% `EXTRACTED`** · 7% `INFERRED`; god-nodes y "conexiones sorprendentes". Las comunidades
  corresponden a zonas peligrosas reales ("Letter-End & Run-in Titles", "Title Detection Failures", "PDF Extractor
  Cascade"…).

### Enganche y ciclo de vida

Enganchado a la regla de **historial primero** de `AGENTS.md` (etapa 1, Orientarse): ejecuta `$kg <ticket|topic>`
*antes* de hacer grep en `data/changes/`; una llamada saca a la luz los tickets relacionados + la zona peligrosa que
leer. Honestidad: la ganancia real es el **recall en zonas densas**; `EXTRACTED` = fiable, `INFERRED` = una pista a
verificar. Es un artefacto **derivado**: se reconstruye allí donde esté el corpus (§15).

> **Corrección: "derivado" es una propiedad del fichero, no de la carpeta.** Dentro del árbol generado vive un
> fichero **escrito a mano** — los nombres curados de las comunidades — que nada regenera. Medido en una reconstrucción
> real, **sobrevivió menos del 1%**, e incluso tras corregir la causa solo ~38% se trasladó. Clasifica **por fichero**:
> *fuente*, *derivado*, y **"escrito a mano pero viviendo dentro del árbol derivado"** — el tercero siempre viaja.
> Sella la capa con una **huella del grafo** contra el que se construyó; un sync por fichero no puede expresar
> atomicidad, así que la comprobación tiene que vivir en los datos.

> **Coste — con honestidad.** "Sin LLM al consultar" **no** es "gratis": el razonamiento caro se paga **una vez** al
> construir el grafo; cada consulta `kg` es luego un algoritmo determinista sobre `graph.json` → **cero inferencia**,
> más el coste de leer una salida corta. Se paga una vez y se cobra en cada uso — desde cualquier agente.

---

# Apéndice

## A. Tabla de equivalencias

| Concepto | Claude Code | Pi (1.5.0) | Codex CLI (0.175.0) |
|---|---|---|---|
| Instalación | `npm i -g @anthropic-ai/claude-code` / instalador | instalador o `npm i -g @earendil-works/pi-coding-agent` | `npm i -g @openai/codex` |
| Binario | `claude` | `pi` | `codex` |
| Autenticación | `/login`, `ANTHROPIC_API_KEY` | `/login`, variables del proveedor | `codex login` (ChatGPT o clave de API), `CODEX_API_KEY` para una ejecución |
| Modelos locales | pasarela / `ANTHROPIC_BASE_URL` | proveedor llama.cpp, `models.json` | `--oss --local-provider ollama\|lmstudio` |
| Sin interfaz | `claude -p` | `pi -p </dev/null` | `codex exec` (solo lectura por defecto) |
| Instrucciones globales | `~/.claude/CLAUDE.md` | `~/.pi/agent/AGENTS.md` | `~/.codex/AGENTS.md` (o `AGENTS.override.md`) |
| Instrucciones del proyecto | `CLAUDE.md` (+ anidados, `@imports`) | cwd + ancestros, uno por dir | raíz git → cwd, uno por dir, concatenados, tope 32 KiB |
| Reglas con ámbito | `.claude/rules/` | ninguna | ninguna; AGENTS.md por carpeta |
| Auto-memoria | `MEMORY.md` | ninguna | memories (desactivadas por defecto) |
| Sandbox | opcional | ninguno integrado | `read-only` / `workspace-write` / `danger-full-access` (lo impone el SO) |
| Aprobaciones | diálogos + allowlist | ninguna | `on-request` / `untrusted` / `never`; revisión automática |
| Política de comandos | allow/deny en `settings.json` | extensión | `.rules` `prefix_rule` (forbidden > prompt > allow) |
| Sesiones | `claude -c` / `-r`, `/rewind` | `pi -c`, `/tree`, `/fork` | `codex resume`, `codex fork`, `/side`, `/export` |
| Compactación | automática + `/compact` | automática + `/compact` | automática + `/compact`, `/recap` |
| Modo plan | integrado | ninguno | `/plan` |
| Configuración MCP | `.mcp.json`, `claude mcp add` | `.pi/mcp.json`, `pi mcp add` | `[mcp_servers.<nombre>]` en `config.toml`, `codex mcp add` |
| Skills | `.claude/skills`, `/nombre` | `.pi/skills`, `/skill:nombre` | `.agents/skills`, `~/.agents/skills`, `$nombre` |
| Plugins | `/plugin install` | `pi install` | `codex plugin`, marketplaces |
| Subagentes | `.claude/agents/` | ninguno integrado | roles `default`/`worker`/`explorer` + `.codex/agents/*.toml` |
| Agent Teams | integrado | no | no |
| Hooks | hooks en `settings.json` (exit 2) | extensiones TypeScript | `hooks.json` (PreToolUse… exit 2), confianza por hash |
| CI | GitHub Action | workflow propio | `openai/codex-action@v1` |
| GSD | soportado | no soportado | figura como destino; no probado aquí |

## B. Lista de trampas

1. El `.codex/` del proyecto (config, reglas, hooks, agentes) se carga **solo en proyectos de confianza**; en CI, `--trust` a propósito.
2. `codex exec` es de **solo lectura por defecto**; `--full-auto` desapareció (se usa `--sandbox workspace-write`).
3. `-c clave=valor` está obsoleto en la 0.175.0 y limitado a claves antiguas; `-p` carga ahora `$CODEX_HOME/<nombre>.config.toml`.
4. Una clave TOML escrita después de la cabecera de una tabla pertenece a esa tabla: `project_doc_max_bytes` bajo `[sandbox_workspace_write]` se ignora (`codex doctor` avisa).
5. Las reglas de prefijo no ven `git -C repo push` ni `bash -c "git push"`: van emparejadas con el hook.
6. Los hooks se revisan y se aprueban (`/hooks`); editar el hook cambia su hash y vuelve a preguntar.
7. Un `sandbox_mode` en el fichero de un agente propio se ignora: el subagente conserva los permisos del padre.
8. Codex solo lanza subagentes cuando se le pide; hay que decirlo en AGENTS.md o en la skill cuando se quieran.
9. Las memories vienen desactivadas y son por máquina; son pistas, no el registro.
10. Skills: `$nombre`, no `/nombre`; las claves desconocidas del frontmatter se ignoran; la calidad de la descripción decide la invocación implícita.
11. `.git`, `.agents` y `.codex` quedan en solo lectura en el perfil `:workspace`: el agente no puede editar sus propias reglas ni skills desde dentro del sandbox.
12. El progreso va a stderr y el mensaje final a stdout: hay que capturar stdout o usar `-o`.
13. Codex publica versiones a menudo: tras cada actualización, volver a ejecutar `codex doctor` y las líneas de `execpolicy check`.

## C. Fuentes

Verificado el **2026-12-10, Codex CLI 0.175.0** — volver a comprobar antes de reutilizar.

- Documentación de Codex: <https://developers.openai.com/codex> (páginas citadas por nombre: install, agents-md,
  memories, config, permissions, rules, hooks, skills, plugins, subagents, mcp, non-interactive mode, GitHub Action,
  changelog)
- Código: <https://github.com/openai/codex> (commit `42c3109`, etiqueta `rust-v0.176.0`)
- GitHub Action: <https://github.com/openai/codex-action>
- npm: <https://www.npmjs.com/package/@openai/codex>
- Especificación Agent Skills: <https://agentskills.io>
- Notas de investigación del curso: [`docs/research/CODEX_FINDINGS_2026-12-10.md`](./docs/research/CODEX_FINDINGS_2026-12-10.md)

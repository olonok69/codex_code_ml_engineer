# Codex CLI — Un curso en tres partes (presentación + guías)

> **English version:** [`README.md`](./README.md) · [`SPEAKER_GUIDE.md`](./SPEAKER_GUIDE.md) ·
> [`TECHNICAL_GUIDE.md`](./TECHNICAL_GUIDE.md) · [`DEMO_RUNBOOK.md`](./DEMO_RUNBOOK.md). La presentación (`.pptx`) está
> **solo en inglés**.

> **El volumen de Codex CLI de una serie de cursos.** Mismo curso, mismo método, otra herramienta:
>
> | Volumen | Herramienta | Carpeta |
> |---|---|---|
> | 1 | Claude Code | [`../claude_code_ml_engineer`](https://github.com/olonok69/claude_code_ml_engineer/blob/master/README.md) |
> | 2 | Cursor | [`../cursor_code_ml_engineer`](https://github.com/olonok69/cursor_code_ml_engineer/blob/main/README.md) |
> | 3 | Pi | [`../pi_code_ml_engineer`](https://github.com/olonok69/pi_code_ml_engineer/blob/main/README_ES.md) |
> | 4 | GitHub Copilot | [`../copilot_code_ml_engineer`](https://github.com/olonok69/copilot_code_ml_engineer/blob/main/README_ES.md) |
> | 5 | **Codex CLI** | este repo |
> | 6 | OpenClaw | [`../openclaw_code_ml_engineer`](https://github.com/olonok69/openclaw_code_ml_engineer/blob/main/README_ES.md) |
>
> Los enlaces a los volúmenes hermanos suponen que las carpetas están una al lado de la otra.

Material para un **curso o taller** sobre **Codex CLI**, el agente de programación de terminal de OpenAI, de código
abierto (`codex`, paquete npm `@openai/codex`, código en `github.com/openai/codex`). Una sola presentación (`.pptx`)
con **tres partes diferenciadas**, dos guías escritas, un runbook de demos y ejemplos reales y ejecutables. Dirigido a
**desarrolladores**. Cada afirmación sobre Codex se comprobó con **Codex CLI 0.175.0 el 10 de diciembre de 2026** y es
trazable a [`docs/research/CODEX_FINDINGS_2026-12-10.md`](./docs/research/CODEX_FINDINGS_2026-12-10.md).

Por qué Codex es un quinto volumen interesante: Pi no traía casi nada y obligaba a construir la política a mano. Codex
trae las barandillas como funciones del producto (un sandbox del sistema operativo, políticas de aprobación, un
lenguaje de reglas para comandos, hooks, subagentes y modo plan). Llevar la metodología a Codex enseña qué funciones
pueden **sostener** la disciplina y dónde quedan los huecos entre ellas.

- **Parte 1 — Codex CLI:** instalación, autenticación y modos (TUI, `codex exec`, `codex review`, reanudar y
  bifurcar, app server, GitHub Action) · modelos locales (`--oss` con Ollama o LM Studio) · `AGENTS.md` (de la raíz git
  al cwd, concatenados, 32 KiB) y memories (desactivadas por defecto) · **sandbox, aprobaciones y reglas**
  (`prefix_rule`, verificadas con `codex execpolicy check`) · sesiones · contexto, compactación y modo plan (`/plan`,
  `/goal`) · MCP (`[mcp_servers.<nombre>]`) · skills (`$nombre`) y plugins · subagentes (roles incluidos + agentes en
  TOML) · **hooks** (`hooks.json`, exit 2) · automatización (`codex exec`, `openai/codex-action`).
- **Parte 2 — La metodología (agnóstica):** el flujo real de 11 etapas con puertas · prevalencia de herramientas
  (CodeGraph, Serena, oráculos) · la puerta de salida de cinco comprobaciones · la transferencia, **de Claude Code a
  Codex** ([`CODEX_ADAPTATION.md`](./docs/ai-agents-code-methodology/CODEX_ADAPTATION.md) + la superficie lista para
  copiar [`codex/`](./docs/ai-agents-code-methodology/codex/)) · sincronización de máquinas **y el registro de
  ingeniería compartido sobre S3**.
- **Parte 3 — El grafo de conocimiento de tickets:** el mismo caso construido con **graphify**: corpus con manifiesto,
  pipeline `kg-refresh`, consulta `kg` sin LLM y el grafo real (507 nodos · 35 comunidades, seudonimizado). La skill
  `kg` funciona en Codex sin cambios; `kg-refresh` pide subagentes `worker` de Codex en el paso de extracción
  (UNTESTED con graphify).

## Contenido

| Fichero | Qué es |
|---|---|
| [`GUIA_PRESENTACION.md`](./GUIA_PRESENTACION.md) · EN [`SPEAKER_GUIDE.md`](./SPEAKER_GUIDE.md) | Guía de presentación: narrativa por diapositiva, frases de cierre y enlaces al código. |
| [`GUIA_TECNICA.md`](./GUIA_TECNICA.md) · EN [`TECHNICAL_GUIDE.md`](./TECHNICAL_GUIDE.md) | Referencia de implementación para copiar y pegar, secciones 1–16 + la tabla de equivalencias **Claude Code → Pi → Codex**. |
| [`DEMO_RUNBOOK_ES.md`](./DEMO_RUNBOOK_ES.md) · EN [`DEMO_RUNBOOK.md`](./DEMO_RUNBOOK.md) | Chuleta de demos en vivo: preparación, comando por diapositiva, tiempos y fallos habituales. |
| [`presentation/Codex_Presentation.pptx`](./presentation/) | El deck (16:9, 37 diapositivas), con el mismo sistema visual que los demás volúmenes. |
| [`presentation/build_pptx_codex.py`](./presentation/build_pptx_codex.py) | Generador del deck (regenerable). |
| [`AGENTS.md`](./AGENTS.md) + [`.codex/`](./.codex/) + [`.agents/skills/`](./.agents/skills/) | La superficie Codex de este repo: config, reglas, el hook de git, un agente de solo lectura y skills activas. |
| [`examples/`](./examples/) | Artefactos reales adaptados a Codex, agrupados por sección del curso. |
| [`docs/`](./docs/) | **Referencia**: el paquete de la metodología (con la adaptación a Codex), el grafo de conocimiento, los runbooks de sincronización y las notas de investigación. |

Los ficheros en inglés usan nombres simples y los cuatro documentos principales tienen copia en castellano, como en
los volúmenes de Pi y Copilot. El deck y el material de `examples/` y `docs/` están solo en inglés.

## Ejemplos (por sección del curso)

**Parte 1:** [`examples/local-models/`](./examples/local-models/) (§01) · [`examples/agents-md/`](./examples/agents-md/)
y [`examples/permissions/`](./examples/permissions/) (§02) · [`examples/context/`](./examples/context/) (§03) ·
[`examples/mcp/`](./examples/mcp/) (§04) · [`examples/skills-plugins/`](./examples/skills-plugins/) (§05; activas en
[`.agents/skills/`](./.agents/skills/); destinos de demo [`ex_npm/`](./ex_npm/), [`ex_app/`](./ex_app/),
[`ex_staging/`](./ex_staging/)) · [`examples/subagents/`](./examples/subagents/) (§06) ·
[`examples/hooks/`](./examples/hooks/) y [`examples/automation/`](./examples/automation/) (§07).

**Parte 2:** [`examples/methodology/`](./examples/methodology/) (§08, §11) · [`examples/gsd/`](./examples/gsd/),
[`examples/codegraph/`](./examples/codegraph/) y [`examples/serena/`](./examples/serena/) (§09) ·
[`docs/ai-agents-code-methodology/`](./docs/ai-agents-code-methodology/), con
[`CODEX_ADAPTATION.md`](./docs/ai-agents-code-methodology/CODEX_ADAPTATION.md) y
[`codex/`](./docs/ai-agents-code-methodology/codex/) (§10) · **revisión de la metodología 2026-12-06.3**:
[`METHODOLOGY_REVISION.md`](./docs/ai-agents-code-methodology/METHODOLOGY_REVISION.md) ·
[`docs/synchro/`](./docs/synchro/) (§11).

**Parte 3:** [`docs/knowledge-graph/`](./docs/knowledge-graph/) · [`docs/KNOWLEDGE_GRAPH.md`](./docs/KNOWLEDGE_GRAPH.md) ·
[`presentation/kg_graph.png`](./presentation/).

## Regenerar el deck y los diagramas

```bash
uv run --with python-pptx --with pillow python presentation/build_pptx_codex.py   # -> presentation/Codex_Presentation.pptx
uv run --with pillow python examples/methodology/render_flow.py                   # -> examples/methodology/flow.png
uv run --with playwright python presentation/capture_kg_graph.py                  # -> presentation/kg_graph.png
```

## Verificar la superficie Codex sin llamar al modelo

```bash
codex doctor                                                                      # config, MCP, sandbox
codex execpolicy check --rules .codex/rules/default.rules -- git push origin main # forbidden
codex debug prompt-input "hi" | less                                              # AGENTS.md, skills, roles
python3 -m pytest -q docs/ai-agents-code-methodology/codex/hooks/                 # pruebas del hook
```

## Fuentes

Documentación de Codex <https://developers.openai.com/codex>, código <https://github.com/openai/codex> (commit
`42c3109`, etiqueta `rust-v0.176.0`), npm <https://www.npmjs.com/package/@openai/codex>. **Verificado el 2026-12-10
con Codex CLI 0.175.0. Codex avanza rápido (cinco versiones entre el 20 de noviembre y el 10 de diciembre de 2026):
conviene volver a comprobarlo antes de reutilizarlo.** Marcas: **[TESTED]** (ejecutado en local sin llamar al modelo),
**[docs]**, **[source]**, **UNTESTED** (requiere una sesión con cuenta), **NOT DOCUMENTED**. Notas completas:
[`docs/research/CODEX_FINDINGS_2026-12-10.md`](./docs/research/CODEX_FINDINGS_2026-12-10.md).

> Los ejemplos que proceden de un proyecto profesional real están **saneados**: claves de ticket seudonimizadas
> (`TKT-1xx`), nombres de cliente sustituidos (`ClientX`), sin IDs de cuenta, nombres de buckets, correos ni secretos.

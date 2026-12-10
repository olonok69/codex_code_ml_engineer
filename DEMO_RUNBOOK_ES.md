# DEMO_RUNBOOK — Presentación de Codex CLI (37 diapositivas)

> English version: [`DEMO_RUNBOOK.md`](./DEMO_RUNBOOK.md)

Runbook para **quien presenta**. Los comandos son bash (macOS, Linux, WSL2). Lo relativo a Codex se comprobó con
**Codex CLI 0.175.0 el 10 de diciembre de 2026**; ver
[`docs/research/CODEX_FINDINGS_2026-12-10.md`](./docs/research/CODEX_FINDINGS_2026-12-10.md). Guía de presentación:
[`GUIA_PRESENTACION.md`](./GUIA_PRESENTACION.md) · Deck: [`presentation/Codex_Presentation.pptx`](./presentation/) ·
Referencia: [`GUIA_TECNICA.md`](./GUIA_TECNICA.md).

> Las demos que llaman a un modelo necesitan `codex login` (cuenta de ChatGPT o clave de API). Las líneas marcadas
> **[TESTED]** se ejecutaron durante la investigación sin llamar al modelo; el resto sigue el comportamiento
> documentado y hay que ensayarlo antes en la máquina de quien presenta. En concreto, el hook dentro de una sesión
> real, el lanzamiento de subagentes y las llamadas MCP están **UNTESTED** aquí.

## Superficie activa en *este* repo

Codex carga el `.codex/` del proyecto **solo después de dar confianza a la carpeta** (lo pregunta la primera vez;
`codex exec --trust` la guarda):

- `.codex/config.toml` — `on-request` + `workspace-write`, red desactivada; MCP `context7` y `playwright` (desactivado); tope de 4 agentes
- `.codex/rules/default.rules` — push y escrituras en PRs prohibidos, lecturas de PRs permitidas, `npm audit` y el despliegue a staging piden confirmación
- `.codex/hooks.json` + `.codex/hooks/block_external_git.py` — la puerta de git (se revisa y aprueba con `/hooks`)
- `.codex/agents/explorer-readonly.toml` — rol explorador de solo lectura
- `.agents/skills/` — `audit`, `audit-python`, `deploy-staging`, `kg` (las skills se cargan aunque no haya confianza)
- `AGENTS.md` — se carga siempre

| Qué | Cómo |
|---|---|
| Skill **npm** | `$audit ex_npm` (mini-app Express + `npm test`) |
| Skill **Python** | `$audit-python ex_app` (app Streamlit de previsión + `pip-audit`) |
| Skill **staging** | `$deploy-staging ex_staging` (tests → build → **pide OK** → despliegue local → smoke) |
| Reglas | `codex execpolicy check --rules .codex/rules/default.rules -- git push origin main` → `forbidden` **[TESTED]** |
| Hook | pedir "ejecuta `git push`" → bloqueado con `Blocked by policy: external git/PR action …` (UNTESTED en vivo) |
| Subagente | "usa el subagente explorer_readonly para ver cómo calcula ex_app las métricas" |
| MCP | `codex mcp list` · `/mcp` |
| Prompt | `codex debug prompt-input "hi"` muestra AGENTS.md, la lista de skills y los roles **[TESTED]** |

En `$deploy-staging`, dos cosas paran al agente antes de `npm run deploy:staging`: el texto de la skill y la regla
`prompt`. "Staging" es un servidor local (escribe `.staging-url`); no hay nube.

**Preparación de los destinos de las skills:**

```bash
cd ex_npm && npm install && npm test && npm audit; cd ..
cd ex_app && python3 -m pip install pip-audit && python3 -m pip_audit -r requirements.txt; cd ..
cd ex_staging && npm test && npm run build; cd ..
```

---

## Antes de empezar (5 min)

| # | Abierto en | Para |
|---|---|---|
| T1 | este repo | demos de la Parte 1 + `kg` |
| T2 | un repo de producto con `.codegraph/` | MCP y metodología de la Parte 2 |
| T3 | (opcional) un repo de pruebas **sin remoto** | prueba del hook en vivo |

| Comprobación | Correcto si… |
|---|---|
| `codex --version` | `codex-cli 0.175.0` o posterior (en ese caso, releer el changelog) **[TESTED]** |
| `codex doctor` (en T1, con confianza) | la config se analiza, 0 avisos, 2 servidores MCP (1 desactivado) **[TESTED]** |
| `codex execpolicy check --rules .codex/rules/default.rules -- gh pr view 7` | `allow` **[TESTED]** |
| `python3 -m pytest -q docs/ai-agents-code-methodology/codex/hooks/` | todo pasa **[TESTED]** |
| `codex exec --ephemeral "Reply: OK-CODEX"` | imprime `OK-CODEX` (requiere login) |
| `bash docs/knowledge-graph/kg_query.sh find letter` | lista de nodos (sin LLM, sin red) |
| T2: `codex mcp list` | aparece `codegraph` |

**Sin demo en vivo (solo diapositiva o explicación):** `examples/gsd/` (no instalado) ·
`examples/automation/codex-review.yml` (se abre, no se ejecuta) · un `kg-refresh` completo (lento; la extracción con
subagentes está UNTESTED).

---

## Parte 1 — Codex CLI (diapositivas 1–20)

| Diapositiva | Tema | Demo |
|---|---|---|
| 1–3 | Portada, agenda, separador | Solo el deck |
| 4 | Instalación y autenticación | `codex --version` · `codex doctor` |
| 5 | Modos y configuración | `codex features list \| head` · enseñar `.codex/config.toml` |
| 6 | Modelos locales | Solo diapositiva, o `codex --oss --local-provider ollama` si se ha ensayado |
| 7 | AGENTS.md | `codex debug prompt-input "hi" \| less` → buscar el bloque de AGENTS.md; abrir `examples/agents-md/` |
| 8 | Memories | `codex features list \| grep memories` → `stable false` |
| 9 | Sandbox y aprobaciones | `/status` en la TUI · línea de sandbox de `codex doctor` |
| 10 | Reglas | las seis líneas de `codex execpolicy check` de la diapositiva |
| 11 | Sesiones | `/side`, `/fork`, `codex resume --last` |
| 12 | Contexto | línea de tokens de `/status` · `/compact` |
| 13 | Modo plan | `/plan` sobre "añade validación de entrada a ex_npm"; después, la plantilla del fichero de plan |
| 14 | MCP | `codex mcp list` · enseñar `enabled = false` en playwright |
| 15 | Skills | `$audit ex_npm` · `/skills` |
| 16–18 | Subagentes | prompt con explorer_readonly · `codex exec --ephemeral --sandbox read-only "…" -o scout.md` |
| 19 | Hooks | ejecutar las pruebas del hook; en T3, aprobar el hook y pedir `git push` |
| 20 | Automatización | `codex exec --json "…" \| head` · abrir `examples/automation/codex-review.yml` |

```bash
# Prueba del hook en un repo de pruebas SIN remoto (T3)
mkdir -p /tmp/hooktest && cd /tmp/hooktest && git init -q
cp -r <repo-del-curso>/.codex . && codex     # dar confianza a la carpeta y después /hooks para aprobar el hook
# prompt: ejecuta git push origin main  -> esperado: bloqueado, con el motivo en stderr
```

---

## Parte 2 — Metodología (diapositivas 21–31)

**Espacio de trabajo:** T2, un repo de producto con CodeGraph indexado y `.codex/config.toml` a partir de
[`docs/ai-agents-code-methodology/codex/config.toml.example`](./docs/ai-agents-code-methodology/codex/config.toml.example).

| Diapositiva | Tema | Demo |
|---|---|---|
| 21 | Separador de la Parte 2 | Solo el deck |
| 22–24 | Principio, flujo, puerta de salida | `examples/methodology/flow.png` · `WORKFLOW.md` · 2 min de `REAL_EXAMPLE.md` |
| 25 | Prevalencia de herramientas | `examples/methodology/tools.md` · el orden de herramientas en `codex/AGENTS.md.example` |
| 26 | CodeGraph | `codex mcp list` · preguntar "¿quién llama a `<símbolo>`?" y ver `codegraph_explore` |
| 27 | Serena | `find_referencing_symbols` antes de un renombrado (no ejecutado con Codex aquí: ensayar) |
| 28 | GSD | Solo diapositiva |
| 29 | Oráculos / Playwright / Context7 | activar playwright, navegar + snapshot, si se ha ensayado |
| 30 | Transferencia Claude Code → Codex | `docs/ai-agents-code-methodology/CODEX_ADAPTATION.md` · la carpeta `codex/` |
| 31 | Sincronización + S3 | `examples/methodology/machine-sync.md` · `docs/synchro/s3-sync/README.md` (una pantalla) |

**Si MCP no conecta:** ¿la carpeta tiene confianza? · sección MCP de `codex doctor` · `--path` absoluto para
CodeGraph · `startup_timeout_sec` (por defecto 10) para servidores lentos.

---

## Parte 3 — Grafo de tickets (diapositivas 32–37)

**Espacio de trabajo:** T1 (el grafo del curso vive aquí, seudonimizado).

| Diapositiva | Tema | Demo |
|---|---|---|
| 32 | Separador | Solo el deck |
| 33 | La idea del KG | [`docs/KNOWLEDGE_GRAPH.md`](./docs/KNOWLEDGE_GRAPH.md) (1 min) |
| 34 | Pipeline + skills en Codex | abrir `docs/ai-agents-code-methodology/codex/skills/kg-refresh/SKILL.md`; **no** lanzar el refresh en vivo |
| 35 | Salida real | `docs/knowledge-graph/output/graph.html` |
| 36 | Enganche | `$kg find letter` o `bash docs/knowledge-graph/kg_query.sh find letter` |
| 37 | Cierre | Resumen: herramienta (Codex) + método (11 etapas) + memoria (grafo) |

---

## Orden con tiempos (~90–120 min)

| Bloque | Diapositivas | Tiempo | Demos imprescindibles |
|---|---|---|---|
| Parte 1 | 1–20 | 45–55 min | `codex doctor`, `execpolicy check`, `prompt-input`, `$audit`, pruebas del hook |
| Parte 2 | 21–31 | 30–40 min | flow.png + `codex mcp list` + paquete de transferencia |
| Parte 3 | 32–37 | 15–20 min | `kg_query` + graph.html |
| Preguntas | — | 10 min | — |

**Si falta tiempo:** sesiones en una frase, modelos locales solo diapositiva, GSD en 30 s.

---

## Chuleta de fallos habituales

| Síntoma | Arreglo rápido |
|---|---|
| Faltan reglas, hooks, el agente propio o el MCP del proyecto | la carpeta no tiene confianza → dársela (o `codex exec --trust`) |
| El hook nunca salta | no está revisado: `/hooks` y aprobarlo; su hash cambia con cada edición |
| `codex exec` no edita | es de solo lectura por defecto → `--sandbox workspace-write` |
| `--full-auto` no existe | se eliminó; usar `--sandbox workspace-write` |
| `-c clave=valor` no hace nada | obsoleto en la 0.175.0 → ponerlo en `config.toml` |
| `codex doctor` avisa de que una clave "is ignored" | la clave está bajo la tabla TOML equivocada; subirla por encima de la cabecera |
| `$skill` no aparece | a `.agents/skills/<nombre>/SKILL.md` le falta `name` o `description` |
| No se lanza el subagente | Codex solo lanza subagentes si se le pide: pedirlo explícitamente o indicarlo en AGENTS.md / la skill |
| El script recoge ruido de progreso | el progreso va a stderr; leer stdout o usar `-o` |

---

## Mapa de ejemplos por sección

| Carpeta | Sección | ¿En vivo? |
|---|---|---|
| `examples/local-models/` | §01 | Si se ha ensayado |
| `examples/agents-md/` | §02 | Sí (abrir + `prompt-input`) |
| `examples/permissions/` | §02 | Sí (`execpolicy check`) |
| `examples/context/` | §03 | Sí (abrir + `/status`) |
| `examples/mcp/` | §04 | Sí (`codex mcp list`) |
| `examples/skills-plugins/` | §05 | Sí (`$audit`) |
| `examples/subagents/` | §06 | Con login |
| `examples/hooks/` | §07 | Sí (pruebas); en vivo si se ha ensayado |
| `examples/automation/` | §07 | Solo abrir |
| `examples/methodology/`, `codegraph/`, `serena/`, `gsd/` | Parte 2 | Abrir; CodeGraph en vivo en T2 |
| `docs/knowledge-graph/` | Parte 3 | Sí (`kg_query.sh`) |

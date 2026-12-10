#!/usr/bin/env python
"""Build `presentation/Codex_Presentation.pptx` — the Codex CLI course deck (English).

    uv run --with python-pptx --with pillow python presentation/build_pptx_codex.py
    # or: pip install python-pptx pillow && python presentation/build_pptx_codex.py

37 slides 16:9 in three parts (1 Codex CLI · 2 methodology · 3 ticket knowledge graph).
Slide 35 embeds `presentation/kg_graph.png`, produced by `capture_kg_graph.py`.
Page numbers come from the slide's position in `SLIDES` (the `page` arguments of the
`slide_NN()` functions are historical names, not the printed number).

Adapted from the Pi volume's `build_pptx_pi.py`: the visual system and the components are
unchanged; only the content layer (one `slide_NN()` per slide) differs. Every Codex claim
comes from `docs/research/CODEX_FINDINGS_2026-12-10.md` (Codex CLI 0.175.0, verified
2026-12-10). Codex moves fast, re-check before reuse.

The file is organized in three layers:

1. **Visual system** — shared palette, type, and geometry (`CHROME`).
2. **Components** — `rect`, `tb`, `card`, `code_block`, `quote`… Each reproduces
   a pattern used across the deck; measurements match the original design.
3. **Content** — one `slide_NN()` function per slide. To edit the deck, change
   those: text lives in component calls, not in the components.
"""

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

HERE = Path(__file__).resolve().parent
OUT = HERE / "Codex_Presentation.pptx"
KG_IMAGE = HERE / "kg_graph.png"

# --------------------------------------------------------------------------- #
# 1. Visual system
# --------------------------------------------------------------------------- #

BG = "0F141A"       # slide background
PANEL = "1A212B"    # cards / panels
BORDER = "2E3948"   # panel border
CODE_BG = "0A0E13"  # code blocks
BAND = "222B38"     # quote band and highlights
TEXT = "E8EAED"     # primary text
MUTED = "9AA4B2"    # secondary text
DIM = "66707E"      # footer
ACCENT = "D97757"   # coral — Part 1 and gates
BLUE = "7AA2C7"     # Part 2
GREEN = "8CC28C"    # Part 3 and "this is good"

UI = "Segoe UI"
MONO = "Consolas"

SLIDE_W, SLIDE_H = 13.333, 7.5
FOOTER = "Codex CLI · Course / Workshop"

THIN = Pt(0.75)  # normal border
THICK = Pt(1.0)  # emphasis border


def In(v):
    """Inches → EMU, accepting fractions."""
    return Emu(int(round(v * 914400)))


def R(text, size, color, bold=False, font=UI):
    """Run spec: (text, size, color, bold, font)."""
    return (text, size, color, bold, font)


# --------------------------------------------------------------------------- #
# 2. Components
# --------------------------------------------------------------------------- #


def rect(slide, x, y, w, h, fill, border=None, border_w=THIN):
    """Rectangle with no shadow. `fill=None` => transparent."""
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, In(x), In(y), In(w), In(h))
    if fill is None:
        sh.fill.background()
    else:
        sh.fill.solid()
        sh.fill.fore_color.rgb = RGBColor.from_string(fill)
    if border is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = RGBColor.from_string(border)
        sh.line.width = border_w
    sh.shadow.inherit = False
    return sh


def tb(slide, x, y, w, h, paras, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
       sa=4, ls=1.0):
    """Text box with no margins. `paras` is a list of lists of `R(...)` runs."""
    box = slide.shapes.add_textbox(In(x), In(y), In(w), In(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    for i, runs in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(sa)
        p.space_before = Pt(0)
        p.line_spacing = ls
        for text, size, color, bold, font in runs:
            run = p.add_run()
            run.text = text
            run.font.name = font
            run.font.size = Pt(size)
            run.font.bold = bold
            run.font.color.rgb = RGBColor.from_string(color)
    return box


def line(slide, x, y, w, h, runs, **kw):
    """Shortcut for a single-paragraph text box."""
    return tb(slide, x, y, w, h, [runs], **kw)


# --- slide chrome ----------------------------------------------------------- #


def new_slide(prs, banded=False):
    """Background + side chrome. `banded` = top/bottom stripes (title and
    part dividers); otherwise left vertical bar (content slides)."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # Blank
    rect(slide, -0.1, -0.1, 13.53, SLIDE_H + 0.2, BG)
    if banded:
        rect(slide, 0, 0, SLIDE_W, 0.16, ACCENT)
        rect(slide, 0, SLIDE_H - 0.16, SLIDE_W, 0.16, ACCENT)
    else:
        rect(slide, 0, 0, 0.22, SLIDE_H, ACCENT)
    return slide


def page_number(slide, n):
    line(slide, 11.8, 7.02, 1.2, 0.35, [R(str(n), 9.5, DIM, True)], align=PP_ALIGN.RIGHT)


def chrome(prs, eyebrow, title, page=None):
    """Content slide: left bar, eyebrow, title, rule, and footer.
    The printed page number is the slide's position in the deck."""
    slide = new_slide(prs)
    line(slide, 0.7, 0.55, 11.0, 0.4, [R(eyebrow, 12, ACCENT, True)])
    line(slide, 0.68, 0.92, 12.0, 1.1, [R(title, 30, TEXT, True)])
    rect(slide, 0.72, 1.72, 1.1, 0.045, ACCENT)
    line(slide, 0.7, 7.02, 8.0, 0.35, [R(FOOTER, 9.5, DIM)])
    page_number(slide, len(prs.slides))
    return slide


def part_divider(prs, part, title, subtitle, chips, page=None):
    """Part divider: stripes, part number, large title, and index chips."""
    slide = new_slide(prs, banded=True)
    line(slide, 1.0, 1.3, 11.0, 0.5, [R(part, 16, ACCENT, True)])
    line(slide, 0.95, 1.8, 11.5, 1.2, [R(title, 44, TEXT, True)])
    rect(slide, 1.02, 2.85, 1.4, 0.05, ACCENT)
    line(slide, 1.0, 3.05, 11.3, 0.6, [R(subtitle, 15, MUTED)], ls=1.1)
    for i, text in enumerate(chips):
        x = 1.0 if i % 2 == 0 else 7.0
        y = 3.85 + 0.62 * (i // 2)
        rect(slide, x, y, 5.7, 0.52, PANEL, BORDER)
        line(slide, x + 0.25, y + 0.05, 5.3, 0.42, [R(text, 12.5, TEXT)],
             anchor=MSO_ANCHOR.MIDDLE)
    page_number(slide, len(prs.slides))
    return slide


# --- reusable blocks -------------------------------------------------------- #


def quote(slide, text, y=6.35):
    """Closing quote band at the foot of the slide."""
    rect(slide, 0.7, y, 11.95, 0.52, BAND, BORDER)
    rect(slide, 0.7, y, 0.09, 0.52, ACCENT)
    line(slide, 0.95, y + 0.03, 11.6, 0.46,
         [R("“ ", 13, ACCENT, True), R(text, 12.5, TEXT), R(" ”", 13, ACCENT, True)],
         anchor=MSO_ANCHOR.MIDDLE)


def panel(slide, x, y, w, h, border=BORDER, border_w=THIN, fill=PANEL):
    return rect(slide, x, y, w, h, fill, border, border_w)


def bullets(slide, x, y, w, h, items, color, size=11.5, ls=1.05):
    """List with ▸ marker in the section color."""
    paras = [[R("▸  ", size, color, True), R(t, size, TEXT)] for t in items]
    return tb(slide, x, y, w, h, paras, sa=6, ls=ls)


def card(slide, x, y, w, h, title, items, color, items_h, size=11.5):
    """Panel with colored header + bullet list."""
    panel(slide, x, y, w, h)
    line(slide, x + 0.3, y + 0.22, w - 0.5, 0.4, [R(title, 14, color, True)])
    bullets(slide, x + 0.3, y + 0.72, w - 0.55, items_h, items, color, size)


def num_card(slide, x, y, w, h, badge, title, desc, desc_h):
    """Card with square badge (number, letter, or icon) + title + description."""
    panel(slide, x, y, w, h)
    rect(slide, x + 0.22, y + 0.22, 0.5, 0.5, ACCENT)
    line(slide, x + 0.22, y + 0.24, 0.5, 0.46, [R(badge, 15, BG, True)],
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    line(slide, x + 0.9, y + 0.16, w - 1.05, 0.4, [R(title, 14.5, TEXT, True)])
    line(slide, x + 0.9, y + 0.5, w - 1.05, desc_h, [R(desc, 11, MUTED)], ls=1.02)


def code_block(slide, x, y, w, h, lines):
    """Code block: dark box + monospace lines.

    `lines` is a list of strings or `(text, color)` tuples — color is used
    for gray comments.
    """
    rect(slide, x, y, w, h, CODE_BG, BORDER)
    paras = []
    for item in lines:
        text, color = item if isinstance(item, tuple) else (item, TEXT)
        paras.append([R(text, 11.5, color, font=MONO)])
    tb(slide, x + 0.28, y + 0.2, w - 0.5, h - 0.35, paras, sa=2, ls=1.12)


def label(slide, x, y, w, text, color=BLUE, size=11):
    """Small label above a block."""
    return line(slide, x, y, w, 0.3, [R(text, size, color, True)])


def stack_row(slide, y, name, desc, note, x=0.7, w=7.6, h=0.48):
    """Stacked row (context anatomy): name · description · note on the right."""
    panel(slide, x, y, w, h)
    line(slide, x + 0.25, y + 0.04, 2.6, 0.4, [R(name, 11.5, BLUE, True)],
         anchor=MSO_ANCHOR.MIDDLE)
    line(slide, 3.6, y + 0.04, 4.0, 0.4, [R(desc, 10.5, TEXT)], anchor=MSO_ANCHOR.MIDDLE)
    line(slide, 7.35, y + 0.04, 0.85, 0.4, [R(note, 9.0, MUTED)],
         align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)


def flag_row(slide, y, verdict, headline, detail):
    """Wide row with colored left tab (green = good, coral = watch out)."""
    color = GREEN if verdict else ACCENT
    panel(slide, 0.7, y, 11.95, 0.58)
    rect(slide, 0.7, y, 0.08, 0.58, color)
    line(slide, 0.95, y + 0.05, 4.6, 0.48, [R(headline, 11.5, color, True)],
         anchor=MSO_ANCHOR.MIDDLE)
    line(slide, 5.7, y + 0.05, 6.8, 0.48, [R(detail, 11.5, TEXT)],
         anchor=MSO_ANCHOR.MIDDLE)


def step_row(slide, y, label_text, detail):
    """Real-example row: stage + what happened."""
    panel(slide, 0.7, y, 11.95, 0.48)
    rect(slide, 0.7, y, 0.08, 0.48, ACCENT)
    line(slide, 0.95, y + 0.04, 2.4, 0.4, [R(label_text, 11.5, BLUE, True)],
         anchor=MSO_ANCHOR.MIDDLE)
    line(slide, 3.5, y + 0.04, 9.0, 0.4, [R(detail, 11, TEXT)], anchor=MSO_ANCHOR.MIDDLE)


def tool_row(slide, y, phase, tool, note, highlight=False):
    """Tool-prevalence row: phase · tool · cost."""
    if highlight:
        panel(slide, 0.7, y, 11.95, 0.5, border=ACCENT, border_w=THICK, fill=BAND)
    else:
        panel(slide, 0.7, y, 11.95, 0.5)
    line(slide, 0.95, y + 0.05, 2.9, 0.4,
         [R(phase, 11.5, ACCENT if highlight else BLUE, True)], anchor=MSO_ANCHOR.MIDDLE)
    line(slide, 3.95, y + 0.05, 7.0, 0.4, [R(tool, 11.5, TEXT)], anchor=MSO_ANCHOR.MIDDLE)
    line(slide, 11.1, y + 0.05, 1.4, 0.4, [R(note, 9.5, MUTED)],
         align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)


def compare_row(slide, y, field, left, right):
    """Comparative table row: two options side by side."""
    panel(slide, 0.7, y, 11.95, 0.52)
    line(slide, 0.95, y + 0.05, 3.3, 0.42, [R(field, 11.5, TEXT, True)],
         anchor=MSO_ANCHOR.MIDDLE)
    line(slide, 4.6, y + 0.05, 3.7, 0.42, [R(left, 11, MUTED)],
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    line(slide, 8.6, y + 0.05, 3.7, 0.42, [R(right, 11, MUTED)],
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)


def flow_step(slide, x, y, number, text, gate=False):
    """Step in the 11-stage flow. Coral stages are gates."""
    panel(slide, x, y, 5.85, 0.56,
          border=ACCENT if gate else BORDER, border_w=THICK if gate else THIN)
    rect(slide, x + 0.14, y + 0.11, 0.34, 0.34, ACCENT if gate else BAND)
    line(slide, x + 0.14, y + 0.11, 0.34, 0.34,
         [R(number, 11, BG if gate else TEXT, True)],
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    line(slide, x + 0.62, y + 0.06, 5.1, 0.46, [R(text, 11.5, TEXT)],
         anchor=MSO_ANCHOR.MIDDLE)


def summary_card(slide, x, y, number, title, desc, color):
    """Compact closing card."""
    panel(slide, x, y, 5.85, 0.85)
    rect(slide, x + 0.2, y + 0.18, 0.44, 0.44, color)
    line(slide, x + 0.2, y + 0.19, 0.44, 0.42, [R(number, 13, BG, True)],
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    line(slide, x + 0.8, y + 0.1, 5.0, 0.35, [R(title, 12.5, TEXT, True)])
    line(slide, x + 0.8, y + 0.43, 5.0, 0.38, [R(desc, 10, MUTED)])


# --------------------------------------------------------------------------- #
# 3. Content — one function per slide
# --------------------------------------------------------------------------- #


def slide_01(prs):
    """Title slide."""
    slide = new_slide(prs, banded=True)
    line(slide, 1.0, 1.4, 11.0, 0.5,
         [R("COURSE / WORKSHOP · DEVELOPER TOOLING", 14, ACCENT, True)])
    tb(slide, 0.95, 2.0, 11.5, 2.0, [
        [R("Codex CLI", 60, TEXT, True)],
        [R("a sandboxed agent, ", 26, MUTED), R("the same discipline", 26, TEXT, True)],
    ], sa=10)
    rect(slide, 1.02, 4.2, 1.4, 0.05, ACCENT)
    tb(slide, 1.0, 4.45, 11.5, 1.7, [
        [R("PART 1 — ", 15, ACCENT, True),
         R("Codex: install · modes · local models · AGENTS.md · sandbox, approvals and rules · "
           "sessions · context · MCP · skills · subagents · hooks · automation", 13.5, MUTED)],
        [R("PART 2 — ", 15, BLUE, True),
         R("The methodology (tool-agnostic): gated flow · CodeGraph / Serena / GSD · "
           "transfer to Codex · ops (machine-sync + S3)", 13.5, MUTED)],
        [R("PART 3 — ", 15, GREEN, True),
         R("The ticket knowledge graph, built with graphify: pipeline, "
           "skills kg / kg-refresh, and the real graph", 13.5, MUTED)],
    ], sa=8)
    line(slide, 1.0, 6.7, 11.0, 0.4,
         [R("Course volume 5 (after Claude Code, Cursor, Pi and GitHub Copilot): verified on "
            "2026-12-10 against Codex CLI 0.175.0 — re-check before reuse.", 11, DIM)])


def slide_02(prs):
    """Agenda."""
    slide = chrome(prs, "AGENDA", "One course, three parts", 2)

    def column(x, y0, heading, color, items):
        line(slide, x, y0, 5.85, 0.4, [R(heading, 14, color, True)])
        for i, text in enumerate(items):
            y = y0 + 0.45 + 0.56 * i
            panel(slide, x, y, 5.85, 0.48)
            line(slide, x + 0.25, y + 0.04, 5.5, 0.4, [R(text, 12, TEXT)],
                 anchor=MSO_ANCHOR.MIDDLE)

    column(0.7, 1.95, "PART 1 · Codex CLI", ACCENT, [
        "01  Install, auth, modes, models — and local",
        "02  AGENTS.md, memories, sandbox, approvals, rules",
        "03  Sessions, context, plan mode",
        "04  MCP",
        "05  Skills and plugins",
        "06  Subagents",
        "07  Hooks + automation",
    ])
    column(6.8, 1.95, "PART 2 · The methodology (tool-agnostic)", BLUE, [
        "08  The 11-stage flow + five-check gate",
        "09  The method's tools",
        "10  Transfer: from Claude Code to Codex",
        "11  Ops: machine-sync + S3 record",
    ])
    column(6.8, 4.75, "PART 3 · The ticket graph (graphify)", GREEN, [
        "12  Design · pipeline · skills kg / kg-refresh · the real graph",
        "13  Close",
    ])


def slide_03(prs):
    part_divider(
        prs, "PART 1", "Codex CLI",
        "The tool: OpenAI's terminal agent — sandbox first, approvals second, rules third.",
        ["01 · Install, modes, local models", "02 · Instructions and permissions",
         "03 · Sessions, context, plan mode", "04 · MCP",
         "05 · Skills and plugins", "06 · Subagents",
         "07 · Hooks + automation"],
        3)


def slide_04(prs):
    slide = chrome(prs, "PART 1 · 01 · INSTALL AND AUTH",
                   "Install in one line, sign in once", 4)
    cards = [
        ("1", "npm (wrapper of a Rust binary)",
         "npm i -g @openai/codex  ·  later: codex update  ·  codex --version"),
        ("2", "Sign in",
         "codex login: ChatGPT account or API key · CODEX_API_KEY for one exec run"),
        ("3", "Check the install",
         "codex doctor: config, auth, MCP servers, sandbox — 0 warnings is the target"),
        ("4", "Coming from Claude Code",
         "/import brings setup, the project and recent chats across [source]"),
    ]
    for i, (badge, title, desc) in enumerate(cards):
        x = 0.7 if i % 2 == 0 else 6.815
        y = 2.05 + 1.28 * (i // 2)
        num_card(slide, x, y, 5.835, 1.0, badge, title, desc, 0.45)

    label(slide, 0.7, 4.51, 5.9, "Start in any project")
    code_block(slide, 0.7, 4.85, 5.9, 1.3, [
        "cd your-project && codex",
        "/model            # model + reasoning effort",
        "/status           # sandbox, approvals, tokens",
    ])
    card(slide, 6.9, 4.51, 5.75, 1.55, "Version gotchas (0.175.0)", [
        "-c key=value is deprecated: use config.toml",
        "-p loads $CODEX_HOME/<name>.config.toml",
        "--full-auto is gone from codex exec",
    ], BLUE, 0.65)
    quote(slide, "Install is trivial; what matters is that the sandbox is on before "
                 "the first prompt.")


def slide_05(prs):
    slide = chrome(prs, "PART 1 · 01 · MODES AND MODELS",
                   "Five ways to drive it; one config", 5)
    rows = [
        ("Interactive TUI", "codex — chat, slash commands, approvals", "humans"),
        ("Non-interactive", 'codex exec "…" — read-only unless told otherwise', "scripts"),
        ("Review", "codex review — review a diff without editing", "PR check"),
        ("Resume / fork", "codex resume --last · codex fork", "continuity"),
        ("App server / Action", "app-server (IDE, desktop) · openai/codex-action", "integration"),
    ]
    for i, (name, desc, note) in enumerate(rows):
        stack_row(slide, 2.0 + 0.58 * i, name, desc, note)

    label(slide, 8.6, 2.01, 4.05, "Where the config lives")
    code_block(slide, 8.6, 2.35, 4.05, 2.55, [
        "~/.codex/config.toml",
        "<repo>/.codex/config.toml",
        ("# project layer: trusted only", MUTED),
        "codex -p ci",
        ("# = ~/.codex/ci.config.toml", MUTED),
        "codex features list",
    ])
    line(slide, 0.7, 5.05, 11.95, 0.9, [
        R("Project config loads only for trusted projects: ", 12, TEXT, True),
        R(".codex/config.toml, rules, hooks and custom agents in an untrusted repo are "
          "ignored. Trust it once (or codex exec --trust) and check with codex doctor.",
          12, MUTED),
    ], ls=1.1)
    quote(slide, "One binary, one config.toml — the TUI for you, exec and the Action "
                 "for everything else.")


def slide_05b(prs):
    """Local models."""
    slide = chrome(prs, "PART 1 · 01 · LOCAL MODELS",
                   "Local models: --oss, Ollama or LM Studio")
    label(slide, 0.7, 1.91, 6.0, "Open-weight model on your own machine")
    code_block(slide, 0.7, 2.25, 6.0, 2.05, [
        "ollama pull gpt-oss:20b",
        "codex --oss --local-provider ollama",
        ("# LM Studio: --local-provider lmstudio", MUTED),
        ("#   default model openai/gpt-oss-20b", MUTED),
        'codex exec --oss "summarise README.md"',
    ])
    card(slide, 6.95, 1.91, 5.7, 2.4, "What to expect", [
        "gpt-oss-20b wants ~16 GB of (V)RAM",
        "Sandbox, rules and hooks behave the same",
        "Long AGENTS.md + skills list cost more locally",
        "Scoped edits, not multi-file plans",
    ], ACCENT, 1.5)
    rows = [
        (True, "Same discipline, local weights",
         "Gates are files, rules and hooks — none of them depend on the model"),
        (True, "Keep the prompt small",
         "Disable unused MCP servers (enabled = false), short AGENTS.md"),
        (False, "Not verified here",
         "Model quality on a 4 GB GPU: see the Pi volume for the small-model route"),
    ]
    for i, (verdict, headline, detail) in enumerate(rows):
        flag_row(slide, 4.5 + 0.64 * i, verdict, headline, detail)
    quote(slide, "Defaults from the source: gpt-oss:20b for Ollama — examples/local-models/.",
          y=6.42)


def slide_06(prs):
    slide = chrome(prs, "PART 1 · 02 · MEMORY AND INSTRUCTIONS",
                   "AGENTS.md: root to cwd, closer wins", 6)
    label(slide, 0.7, 1.81, 6.0, "What Codex loads  [TESTED with codex debug prompt-input]")
    code_block(slide, 0.7, 2.15, 6.0, 2.35, [
        "~/.codex/AGENTS.md            # global",
        "<git root>/AGENTS.md          # project",
        "<git root>/sub/AGENTS.md      # … down to cwd",
        ("# per directory, first hit only:", MUTED),
        "AGENTS.override.md > AGENTS.md",
        "  > project_doc_fallback_filenames",
    ])
    card(slide, 7.0, 1.82, 5.65, 2.55, "Differences vs Claude Code / Cursor", [
        "Concatenated root first: closer files win",
        "Cap: project_doc_max_bytes (32 KiB)",
        "NO @imports (NOT DOCUMENTED)",
        "CLAUDE.md only via fallback filenames",
    ], ACCENT, 1.65)
    card(slide, 0.7, 4.6, 11.95, 1.5,
         "The two-level pattern still works — with pointers", [
             "Level 1: small ~/.codex/AGENTS.md + repo-root AGENTS.md (pointers only). "
             "Level 2: data/changes/** read on demand.",
             "A service folder adds its own AGENTS.md; AGENTS.override.md is for a "
             "temporary local change and stays out of git.",
         ], BLUE, 0.6)


def slide_07(prs):
    slide = chrome(prs, "PART 1 · 02 · MEMORIES",
                   "Memories: off by default — and not the record", 7)
    card(slide, 0.7, 2.0, 5.85, 2.6, "What Codex memories are", [
        "Summaries generated from past chats",
        "$CODEX_HOME/memories/ (memories_v2/ on new homes)",
        "Off by default: [features] memories = true",
        "/memories to control it per chat",
    ], ACCENT, 1.7)
    card(slide, 6.8, 2.0, 5.85, 2.6, "What the docs themselves say", [
        "Keep required team guidance in AGENTS.md",
        "Memories are per machine, per user",
        "Nobody reviews what was summarised",
        "Treat them as hints, never as decisions",
    ], BLUE, 1.7)
    card(slide, 0.7, 4.8, 11.95, 1.35, "The methodology's answer (unchanged)", [
        "STATUS.md · FOLLOWUPS.md · SHARP_EDGES.md under data/changes/ — durable, "
        "greppable, tool-independent. $day end sweeps memories into knowledge items.",
    ], GREEN, 0.5)
    quote(slide, "Memory the tool writes for you is a hint; memory you write on purpose "
                 "is the record.")


def slide_08(prs):
    slide = chrome(prs, "PART 1 · 02 · PERMISSIONS",
                   "Sandbox first, approvals second", 8)
    card(slide, 0.7, 1.95, 5.85, 2.3, "Sandbox: what the OS lets it touch", [
        "read-only — default for codex exec",
        "workspace-write — edits in the repo, network off",
        "danger-full-access — only inside a container",
        ".git, .agents, .codex stay read-only (:workspace)",
    ], ACCENT, 1.4)
    card(slide, 6.8, 1.95, 5.85, 2.3, "Approvals: when it must ask", [
        "on-request — asks to leave the sandbox",
        "untrusted — asks for anything not known-safe",
        "never — fails instead of asking (CI)",
        "Auto review can answer instead of you",
    ], BLUE, 1.4)
    label(slide, 0.7, 4.45, 11.95, ".codex/config.toml of this repo  [TESTED: codex doctor, 0 warnings]")
    code_block(slide, 0.7, 4.79, 11.95, 1.35, [
        'approval_policy = "on-request"',
        'sandbox_mode = "workspace-write"',
        "[sandbox_workspace_write]",
        "network_access = false",
    ])
    quote(slide, "The sandbox is a guarantee from the OS; an approval is a question to "
                 "a human. Use both.")


def slide_09(prs):
    slide = chrome(prs, "PART 1 · 02 · RULES",
                   "Rules: the human owns the external", 9)
    label(slide, 0.7, 1.91, 6.2, ".codex/rules/default.rules (Starlark)")
    code_block(slide, 0.7, 2.25, 6.2, 2.6, [
        'prefix_rule(pattern=["git", "push"],',
        '    decision="forbidden",',
        '    justification="The human pushes.")',
        'prefix_rule(pattern=["gh", "pr",',
        '    ["create", "merge", "close"]],',
        '    decision="forbidden")',
        'prefix_rule(pattern=["npm", "audit"],',
        '    decision="prompt")',
    ])
    label(slide, 7.1, 1.91, 5.55, "codex execpolicy check  [TESTED]")
    code_block(slide, 7.1, 2.25, 5.55, 2.6, [
        "git push origin main  → forbidden",
        "gh pr merge 7         → forbidden",
        "gh pr view 7          → allow",
        "npm audit fix         → prompt",
        "npm run deploy:staging → prompt",
        "git status            → no match",
    ])
    rows = [
        (True, "Strictest wins", "forbidden > prompt > allow, across every rules file"),
        (False, "A prefix is a prefix", "git -C repo push and bash -c \"git push\" slip past: "
                                        "the hook (slide 19) covers them"),
    ]
    for i, (verdict, headline, detail) in enumerate(rows):
        flag_row(slide, 5.05 + 0.64 * i, verdict, headline, detail)


def slide_10(prs):
    slide = chrome(prs, "PART 1 · 03 · SESSIONS",
                   "Sessions: resume, fork, side, export", 10)
    cards = [
        ("↻", "Resume",
         "codex resume (picker) · --last · /resume inside the TUI · codex exec resume --last."),
        ("⑂", "Fork",
         "codex fork · /fork: a new thread from the same history; the original stays intact."),
        ("⇢", "Side quests",
         "/side for a question that should not pollute the main thread."),
        ("⇪", "Export / archive",
         "/export (markdown) · /rename · codex archive · codex delete."),
    ]
    for i, (badge, title, desc) in enumerate(cards):
        x = 0.7 if i % 2 == 0 else 6.815
        y = 2.15 + 1.38 * (i // 2)
        num_card(slide, x, y, 5.835, 1.1, badge, title, desc, 0.55)
    line(slide, 0.7, 4.95, 11.95, 0.9, [
        R("The session is not the record: ", 12, TEXT, True),
        R("a resumed thread helps you continue; the plan, the evidence and the handoff "
          "still go to data/changes/, where the next agent (or person) finds them.", 12, MUTED),
    ], ls=1.1)
    quote(slide, "Side quest? /side or /fork — and the main thread stays clean.")


def slide_11(prs):
    slide = chrome(prs, "PART 1 · 03 · CONTEXT",
                   "Context window, compaction and caching", 11)
    rows = [
        ("System + sandbox text", "Fixed; describes sandbox and approvals", "fixed"),
        ("AGENTS.md chain", "Global + root → cwd, capped at 32 KiB", "you decide"),
        ("Skills list", "Name + description + path until used", "≤ 2 %"),
        ("MCP tools", "Every enabled server's tool list", "can grow"),
        ("Conversation + results", "Files read, command output… grows", "grows"),
    ]
    for i, (name, desc, note) in enumerate(rows):
        stack_row(slide, 2.0 + 0.58 * i, name, desc, note)

    label(slide, 8.6, 2.01, 4.05, "Controls")
    code_block(slide, 8.6, 2.35, 4.05, 2.55, [
        "/status   # tokens used",
        "/compact",
        "/recap",
        ("# config.toml:", MUTED),
        "model_auto_compact_",
        "  token_limit",
    ])
    line(slide, 0.7, 5.05, 11.95, 0.9, [
        R("Prompt caching is automatic on the OpenAI side: ", 12, TEXT, True),
        R("a stable prefix (system, AGENTS.md, tools) makes later turns cheaper. Editing "
          "AGENTS.md or toggling MCP servers mid-session changes the prefix.", 12, MUTED),
    ], ls=1.1)
    quote(slide, "Lean context is cheaper and sharper: Part 2's tool order is, at bottom, "
                 "context policy.")


def slide_12(prs):
    slide = chrome(prs, "PART 1 · 03 · PLAN MODE AND GOALS",
                   "Plan mode exists — the gate is still a file", 12)
    cards = [
        ("1", "/plan",
         "Switches to Plan mode: explore and propose, no edits. "
         "plan_mode_reasoning_effort sets its depth."),
        ("2", "/goal",
         "Sets a goal for a long-running task, so the agent keeps checking it."),
        ("3", "The plan file",
         "The plan the human agrees lands in data/changes/<id>/PLAN.md ($methodology-plan)."),
        ("4", "Explicit agreement",
         "Leaving Plan mode is not approval: the human says yes to the file, in words."),
    ]
    for i, (badge, title, desc) in enumerate(cards):
        x = 0.7 if i % 2 == 0 else 6.815
        y = 2.0 + 1.46 * (i // 2)
        num_card(slide, x, y, 5.835, 1.18, badge, title, desc, 0.63)
    panel(slide, 0.7, 5.0, 11.95, 1.05, border=ACCENT, fill=BAND)
    line(slide, 0.95, 5.07, 11.5, 0.9, [
        R("Why both:  ", 12, ACCENT, True),
        R("Plan mode protects the session from premature edits; the plan file protects the "
          "team: it survives the session, it is reviewable and it is what stage 6 "
          "implements against.", 12, TEXT),
    ], ls=1.08)


def slide_13(prs):
    slide = chrome(prs, "PART 1 · 04 · MCP",
                   "MCP: one TOML table per server", 13)
    line(slide, 0.7, 1.9, 11.95, 0.6, [
        R("Same servers as Claude Code / Cursor, different file: ", 12.5, MUTED),
        R("[mcp_servers.<name>]", 12.5, ACCENT, True, MONO),
        R(" in ~/.codex/config.toml or the trusted project .codex/config.toml.", 12.5, MUTED),
    ])
    cards = [
        ("S", "stdio", "command, args, env, cwd — CodeGraph, Serena, Playwright."),
        ("H", "streamable HTTP", "url + bearer_token_env_var — Context7; codex mcp login."),
        ("F", "Filter tools", "enabled_tools / disabled_tools · enabled = false per server."),
        ("A", "Per-tool approval", "approval_mode per tool · required = true fails fast."),
    ]
    for i, (badge, title, desc) in enumerate(cards):
        x = 0.7 if i % 2 == 0 else 6.785
        y = 2.55 + 1.07 * (i // 2)
        num_card(slide, x, y, 5.865, 0.85, badge, title, desc, 0.3)

    label(slide, 0.7, 4.62, 11.95,
          "Timeouts: startup_timeout_sec 10 · tool_timeout_sec 60 · subagents inherit the servers")
    code_block(slide, 0.7, 4.96, 11.95, 1.1, [
        "codex mcp add codegraph -- codegraph serve --path <repo> --mcp   # then: codex mcp list",
        '[mcp_servers.playwright]  enabled = false   # switch on for the outbound gate only',
    ])


def slide_14(prs):
    slide = chrome(prs, "PART 1 · 05 · SKILLS AND PLUGINS",
                   "Skills: the Agent Skills standard", 14)
    cards = [
        ("1", "Where Codex looks",
         ".agents/skills from cwd up to the repo root · ~/.agents/skills · /etc/codex/skills "
         "· bundled."),
        ("2", "Invoke: $name [args]",
         "Or /skills to pick. Implicit when the description matches the task."),
        ("3", "Interop with Claude / Cursor / Pi",
         "Same SKILL.md: name + description required; other keys ignored [TESTED]."),
        ("4", "Plugins",
         "codex plugin · marketplaces · bundle skills, MCP servers and (0.175) hooks."),
    ]
    for i, (badge, title, desc) in enumerate(cards):
        x = 0.7 if i % 2 == 0 else 6.815
        y = 2.05 + 1.43 * (i // 2)
        num_card(slide, x, y, 5.835, 1.15, badge, title, desc, 0.6)

    line(slide, 0.7, 4.75, 11.95, 0.9, [
        R("Progressive disclosure: ", 12.5, ACCENT, True),
        R("only name, description and path enter the prompt (budget ~2 % of the window); "
          "the body is read when the skill is used. A skill that must never fire on its own: "
          "agents/openai.yaml with allow_implicit_invocation: false.", 12.5, MUTED),
    ], ls=1.05)
    quote(slide, "Same SKILL.md as the other volumes — only the invocation changes: "
                 "$day start.")


def slide_15(prs):
    slide = chrome(prs, "PART 1 · 06 · SUBAGENTS",
                   "Subagents: built in, spawned on request", 15)
    card(slide, 0.7, 2.0, 5.85, 2.2, "How Codex behaves  [TESTED prompt text]", [
        "Roles: default, worker, explorer + your own",
        "Spawns only when you, AGENTS.md or a skill ask",
        "Inherit sandbox, approvals, provider and MCP",
        "/subagents to switch between threads",
    ], ACCENT, 1.3)
    label(slide, 6.8, 2.01, 5.85, ".codex/agents/explorer-readonly.toml")
    code_block(slide, 6.8, 2.35, 5.85, 2.2, [
        'name = "explorer_readonly"',
        'description = "Read-only explorer…"',
        'model_reasoning_effort = "low"',
        'developer_instructions = """',
        "Explore and report. Do not edit.",
        'Prefer codegraph_explore…"""',
    ])
    card(slide, 0.7, 4.75, 11.95, 1.4, "Limits", [
        "[agents] max_concurrent_threads_per_session caps fan-out (this repo: 4)",
        "Custom agents load only in trusted projects — explorer_readonly appeared after trust [TESTED]",
    ], BLUE, 0.6)


def slide_16(prs):
    slide = chrome(prs, "PART 1 · 06 · SUBAGENTS",
                   "A read-only scout, two ways", 16)
    card(slide, 0.7, 2.0, 5.85, 2.6, "A · Custom agent (TOML)", [
        "Read-only by instruction, cheap by effort = low",
        "Sandbox is the parent's: a role cannot change it",
        "Asked by name: \"use explorer_readonly to …\"",
        "Returns a summary; the noise stays in its thread",
    ], BLUE, 1.7)
    label(slide, 6.8, 1.81, 5.85, "B · A disposable exec run")
    code_block(slide, 6.8, 2.15, 5.85, 1.9, [
        "codex exec --ephemeral \\",
        "  --sandbox read-only \\",
        '  "map the callers of parse_header" \\',
        "  -o scout.md",
    ])
    card(slide, 6.8, 4.25, 5.85, 1.9, "Why it matters", [
        "Isolated context: only the answer returns",
        "--sandbox read-only: the OS blocks writes",
        "--ephemeral: no session file left behind",
    ], ACCENT, 1.0)
    line(slide, 0.7, 4.75, 5.85, 1.3, [
        R("Same refactor-scout procedure as the other volumes: ", 11.5, MUTED),
        R("CodeGraph → Serena → grep, packaged as a custom agent in "
          "examples/subagents/.", 11.5, TEXT),
    ], ls=1.1)
    quote(slide, "A role narrows the job; only the sandbox guarantees read-only — use B "
                 "when it must be enforced.")


def slide_17(prs):
    slide = chrome(prs, "PART 1 · 06 · SUBAGENTS",
                   "Subagents or parallel exec runs?", 17)
    line(slide, 4.6, 2.0, 3.7, 0.4, [R("SUBAGENTS", 13, BLUE, True)],
         align=PP_ALIGN.CENTER)
    line(slide, 8.6, 2.0, 3.7, 0.4, [R("PARALLEL codex exec", 13, ACCENT, True)],
         align=PP_ALIGN.CENTER)
    rows = [
        ("Context", "Own thread; summary returns", "Full session per process"),
        ("Communication", "Result → parent thread", "Files / JSON (-o, --json)"),
        ("Orchestration", "The parent, on request", "Your script, CI matrix, cron"),
        ("Use it for", "Side-quests: scout, review", "Long or partitioned work"),
        ("Config", ".codex/agents/*.toml", "flags + -p profile"),
    ]
    for i, (field, left, right) in enumerate(rows):
        compare_row(slide, 2.45 + 0.62 * i, field, left, right)
    line(slide, 0.7, 5.68, 11.95, 0.5, [
        R("Same rule as always: ", 11.5, GREEN, True),
        R("partition by branch/file before running in parallel; a human (or the parent "
          "thread) integrates the results.", 11.5, MUTED),
    ])
    quote(slide, "Subagents so noise dies outside; parallel runs for real parallelism. "
                 "The cost is not the same.")


def slide_18(prs):
    slide = chrome(prs, "PART 1 · 07 · HOOKS",
                   "Hooks: the guarantee behind the prompt", 18)
    card(slide, 0.7, 2.0, 5.85, 3.1, "The hook contract", [
        "hooks.json in ~/.codex/ or trusted .codex/",
        "PreToolUse, PostToolUse, PermissionRequest, Stop…",
        "matcher = regex on the tool name (Bash, apply_patch)",
        "Input on stdin: tool_input.command",
        "Block: exit 2 + reason on stderr",
        "Reviewed and trusted per content hash (/hooks)",
    ], ACCENT, 2.2)
    label(slide, 6.8, 2.01, 5.85, ".codex/hooks.json")
    code_block(slide, 6.8, 2.35, 5.85, 2.4, [
        '{"hooks": {"PreToolUse": [{',
        '  "matcher": "Bash",',
        '  "hooks": [{"type": "command",',
        '    "command": "python3 …/',
        '      block_external_git.py",',
        '    "onFailure": "block"}]}]}}',
        ("# git push, gh pr create|merge…", MUTED),
    ])
    quote(slide, "AGENTS.md asks it to behave; rules and the hook enforce it. "
                 "Unit-tested here, live session UNTESTED.")


def slide_19(prs):
    slide = chrome(prs, "PART 1 · 07 · AUTOMATION",
                   "codex exec and the Action — four gotchas", 19)
    cards = [
        ("a", "Read-only by default",
         "codex exec cannot edit unless you pass --sandbox workspace-write."),
        ("b", "Trust in CI",
         "Untrusted checkout = no .codex/ rules, hooks or agents. --trust, deliberately."),
        ("c", "stdout vs stderr",
         "Progress on stderr, final message on stdout; --json for JSONL events."),
        ("d", "Keys out of job env",
         "openai/codex-action takes openai-api-key as an input; keep it step-scoped."),
    ]
    for i, (badge, title, desc) in enumerate(cards):
        x = 0.7 if i % 2 == 0 else 6.785
        y = 2.05 + 1.17 * (i // 2)
        num_card(slide, x, y, 5.865, 0.95, badge, title, desc, 0.4)

    label(slide, 0.7, 4.34, 11.95,
          "CI pattern: the agent writes a review file; a human-owned step decides what to post")
    code_block(slide, 0.7, 4.68, 11.95, 1.3, [
        'codex exec --ephemeral --output-schema review-schema.json -o review.json \\',
        '  "review the diff against main"',
        ("# GitHub: uses: openai/codex-action@v1 with prompt-file, output-file, sandbox", MUTED),
    ])


def slide_20(prs):
    part_divider(
        prs, "PART 2", "The methodology",
        "Tool-agnostic: demonstrated with Codex, but the discipline travels.",
        ["08 · The 11-stage flow + five-check gate",
         "09 · The method's tools",
         "10 · Transfer: from Claude Code to Codex",
         "11 · Ops: machine-sync + shared record (S3)"],
        20)


def slide_21(prs):
    slide = chrome(prs, "PART 2 · 08 · THE METHODOLOGY",
                   "The agent is a disciplined collaborator", 21)
    panel(slide, 0.7, 2.0, 11.95, 1.15, border=ACCENT, border_w=THICK, fill=BAND)
    line(slide, 1.0, 2.18, 11.4, 0.85,
         [R("“Autonomy is earned decision-by-decision, not granted in bulk.”", 17, TEXT,
            True)],
         anchor=MSO_ANCHOR.MIDDLE)
    card(slide, 0.7, 3.4, 5.85, 2.05, "The agent owns", [
        "Investigation and diagnosis",
        "Plans and implementation",
        "Tests and documentation",
    ], BLUE, 1.15)
    card(slide, 6.8, 3.4, 5.85, 2.05, "The human owns", [
        "Go/no-go decisions and scope",
        "Every external action: push, PR, deploy",
        "Plan approval",
    ], GREEN, 1.15)
    line(slide, 0.72, 5.62, 11.9, 0.5, [
        R("Tool-agnostic:  ", 11.5, ACCENT, True),
        R("this is not a Codex flow — it is a way of working with ANY agent. Codex gives "
          "the policy teeth: sandbox, rules and hooks enforce what AGENTS.md "
          "asks for.", 11, MUTED),
    ], ls=1.03)
    quote(slide, "The model does not earn trust for free: it earns it decision by decision, "
                 "with evidence.")


def slide_22(prs):
    slide = chrome(prs, "PART 2 · 08 · THE METHODOLOGY", "The real 11-stage flow", 22)
    steps = [
        ("1", "Orient: $kg + history-first + status-first", False),
        ("2", "Inbound triage: is the symptom in the contract?", True),
        ("3", "Regression vs. pre-existing (prove it)", True),
        ("4", "Investigate: cheap deterministic oracle", False),
        ("5", "Plan in data/changes/ → explicit human agreement", True),
        ("6", "Implement: TDD RED → GREEN; RED is frozen (test-integrity gate)", True),
        ("7", "Verify: outbound gate ×5 (instrument → list → image → look)", True),
        ("8", "Document — each thing once", False),
        ("9", "Sanitize — added lines ($sanitise-diff)", False),
        ("10", "Handoff: the human does push / PR", False),
        ("11", "Review + persist: knowledge items + $day end", True),
    ]
    for i, (number, text, gate) in enumerate(steps):
        x = 0.7 if i < 6 else 6.85
        y = 2.05 + 0.66 * (i if i < 6 else i - 6)
        flow_step(slide, x, y, number, text, gate)
    line(slide, 0.7, 6.02, 11.95, 0.3, [
        R("■ ", 11, ACCENT, True),
        R("Coral boxes are GATES. /plan helps explore, but the plan gate is a FILE the "
          "human agrees in words.", 11, MUTED),
    ])
    quote(slide, "The agent orchestrates and is where inference lives; the expensive work "
                 "concentrates in plan/code/verify, not in search.")


def slide_23(prs):
    slide = chrome(prs, "PART 2 · 08 · THE METHODOLOGY",
                   "The outbound gate is five checks", 23)
    rows = [
        ("0 · Instrument",
         "Canary on a KNOWN-ANSWER case — the negative too: prove a clean result can change"),
        ("1 · Real stage",
         "Reproduce at the wrapper that builds the contract — not an internal extract()"),
        ("2 · Member list",
         "Assert on titles/ids, never on a total: +1 and -1 cancel exactly"),
        ("3 · Deployed image",
         "Re-run inside the runtime image — green tests ≠ what ships"),
        ("4 · Look at it",
         "Render the output and read it; before/after for geometry changes"),
    ]
    for i, (label_text, detail) in enumerate(rows):
        step_row(slide, 2.0 + 0.6 * i, label_text, detail)
    panel(slide, 0.7, 5.08, 11.95, 1.05, border=ACCENT, fill=BAND)
    line(slide, 0.95, 5.15, 11.5, 0.9, [
        R("Five ways a green gate proves nothing: ", 11.5, ACCENT, True),
        R("a broken instrument · a total that matches · a gate that couldn't fail · a canary "
          "that never applied the real perturbation · a structural gate read as a semantic "
          "one.", 11.5, TEXT),
    ], ls=1.08)
    quote(slide, "An instrument that cannot report a problem is indistinguishable from "
                 "one reporting there is none.")


def slide_24(prs):
    slide = chrome(prs, "PART 2 · 09 · METHOD TOOLS",
                   "Which tool the agent uses, and when", 24)
    line(slide, 0.7, 1.9, 11.95, 0.5, [
        R("Rule in AGENTS.md (no scoped rules in Codex): ", 12, MUTED),
        R("codegraph_explore FIRST · Serena find_referencing_symbols before rename. ",
          12, TEXT, True),
        R("Order: cheap → expensive, deterministic → probabilistic.", 12, MUTED),
    ])
    rows = [
        ("Orient",
         "$kg (ticket graph → danger zone) · STATUS.md · git · gh",
         "no inference", False),
        ("Navigate (survey)",
         "CodeGraph codegraph_explore (MCP) — source + blast radius",
         "1 call", False),
        ("Refactor-check",
         "Serena find_referencing_symbols (MCP) — disambiguates by class",
         "precise", False),
        ("Diagnose", "Deterministic oracle: parser / validator / _diag_*.py",
         "no inference", False),
        ("Environment (logs, config)",
         "Cloud CLI, read-only profile — logs · function config · queues", "read-only",
         False),
        ("Output contract", "Playwright MCP (enabled for the gate) against the consumer's endpoint",
         "reproduce", False),
        ("Only at the end",
         "The agent's roll — to VERIFY the fix, not to diagnose",
         "metered", True),
    ]
    for i, (phase, tool, note, highlight) in enumerate(rows):
        tool_row(slide, 2.5 + 0.6 * i, phase, tool, note, highlight)


def slide_25(prs):
    slide = chrome(prs, "PART 2 · 09 · METHOD TOOLS",
                   "CodeGraph in Codex: one MCP table", 25)
    card(slide, 0.7, 2.0, 5.85, 2.4, "tree-sitter → SQLite index (.codegraph/)", [
        "Symbols + edges (calls, imports, inheritance)",
        "Deterministic (from the AST), no API keys",
        "Returns: source + paths + blast radius + coverage",
        "Treat what it prints as ALREADY read",
    ], BLUE, 1.5)
    label(slide, 6.8, 1.86, 5.85, "Register + verify")
    code_block(slide, 6.8, 2.2, 5.85, 1.85, [
        "codex mcp add codegraph -- \\",
        "  codegraph serve --path <repo> --mcp",
        "codex mcp list",
        ("# or in .codex/config.toml:", MUTED),
        ("# [mcp_servers.codegraph]", MUTED),
        ("# enabled_tools = [\"codegraph_explore\"]", MUTED),
    ])
    panel(slide, 6.8, 4.25, 5.85, 1.1)
    line(slide, 7.05, 4.38, 5.4, 0.95, [
        R("Why enabled_tools:  ", 11, ACCENT, True),
        R("one tool in the prompt instead of the whole server; the AGENTS.md rule says "
          "codegraph_explore first, before grep.", 11, TEXT),
    ], ls=1.03)
    tb(slide, 0.7, 4.6, 5.85, 1.4, [
        [R("No ${workspaceFolder} variable", 13, GREEN, True)],
        [R("(not documented) — absolute --path in the project config, or cwd = repo "
           "root. Subagents inherit the server.", 10.5, MUTED)],
    ])
    quote(slide, "One query instead of grep→open→follow-import→repeat — if the tool "
                 "is visible to the model.")


def slide_26(prs):
    slide = chrome(prs, "PART 2 · 09 · METHOD TOOLS",
                   "Serena: semantic navigation, precise check", 26)
    card(slide, 0.7, 2.0, 5.85, 2.6, "Semantic navigation via LSP (MCP)", [
        "Operates on SYMBOLS, not text: IDE precision",
        "find_symbol (body=true) — one method from a big file",
        "get_symbols_overview — skeleton of a file",
        "find_referencing_symbols — who references, BY CLASS",
        "search_for_pattern · activate_project (multi-repo)",
    ], BLUE, 1.7)
    label(slide, 6.8, 2.01, 5.85, "~/.codex/config.toml — not run under Codex here")
    code_block(slide, 6.8, 2.35, 5.85, 1.35, [
        "[mcp_servers.serena]",
        'command = "uvx"',
        'args = ["--from", "git+https://github.com/oraios/serena",',
        '  "serena", "start-mcp-server", "--context", "codex"]',
    ])
    panel(slide, 6.8, 4.0, 5.85, 1.55, border=ACCENT)
    line(slide, 7.05, 4.15, 5.4, 1.3, [
        R("Why it is MANDATORY pre-rename:  ", 11, ACCENT, True),
        R("CodeGraph's flat impact mixes homonymous methods (Invoice.process vs "
          "Refund.process); Serena disambiguates by class. Complementary, "
          "not rivals.", 11, TEXT),
    ], ls=1.05)
    line(slide, 0.7, 4.85, 5.85, 0.9, [
        R("Serena ships a codex context ", 11.5, GREEN, True),
        R("(see examples/serena/); the server shape is the same as in the Cursor "
          "and Claude Code guides.", 11.5, MUTED),
    ], ls=1.05)
    quote(slide, "CodeGraph answers 'what breaks?'; Serena answers "
                 "'exactly who calls THIS process()?'")


def slide_27(prs):
    slide = chrome(prs, "PART 2 · 09 · METHOD TOOLS",
                   "GSD: the reference, not a dependency", 27)
    card(slide, 0.7, 2.0, 5.85, 3.3, "What GSD is", [
        "Born as a Claude Code setup for phased work",
        "Cycle: discuss → plan (gate) → execute → verify",
        "Agents gsd-planner, gsd-executor, gsd-verifier…",
        "Versioned state in .planning/",
        "Its package lists Codex among its targets",
        "Not installed or tested in this volume",
    ], ACCENT, 2.4)
    card(slide, 6.8, 2.0, 5.85, 3.3, "The same cycle with Codex alone", [
        "Phase/plan files in data/changes/ (human agrees)",
        "/plan for the planning phase",
        "$methodology-plan fills the template",
        "A read-only custom agent checks plan and diff",
        "Gates on top: GSD organises, it does not merge",
    ], BLUE, 2.4)
    quote(slide, "Same method, with or without the package: files + skills + a read-only "
                 "subagent replicate GSD's gates.")


def slide_28(prs):
    slide = chrome(prs, "PART 2 · 09 · METHOD TOOLS",
                   "Oracles, Playwright, Context7 — and kg", 28)
    cards = [
        ("Or", "Oracles → diagnose",
         "Own parsers/validators/_diag_*.py: cheap, reproducible answer before "
         "spending the agent's roll."),
        ("Pw", "Playwright (MCP) → triage and outbound",
         "Reproduce where the consumer sees it. enabled = false until the gate "
         "needs it."),
        ("C7", "Context7 (MCP) → library docs",
         "Live docs instead of training-cutoff guesses. Streamable HTTP url "
         "in [mcp_servers.context7]."),
        ("kg", "$kg → orient",
         "Project MEMORY graph (graphify): tickets + sharp edges. History-first "
         "without LLM (Part 3)."),
        ("CG", "CodeGraph → investigate",
         "Survey in 1 call: source + callers + blast radius + coverage."),
        ("Se", "Serena → pre-refactor",
         "find_referencing_symbols disambiguates by class."),
    ]
    for i, (badge, title, desc) in enumerate(cards):
        x = 0.7 if i % 2 == 0 else 6.815
        y = 2.0 + 1.46 * (i // 2)
        num_card(slide, x, y, 5.835, 1.18, badge, title, desc, 0.63)
    quote(slide, "The classic inversion — the model diagnoses — is what this order "
                 "avoids: the model verifies; oracles diagnose.")


def slide_29(prs):
    slide = chrome(prs, "PART 2 · 10 · TRANSFER",
                   "The real proof: from Claude Code to Codex", 29)
    card(slide, 0.7, 2.0, 5.85, 2.75, "Travels UNCHANGED (the 5 rules)", [
        "Plan → agree → implement",
        "Verify on the CONSUMER's contract",
        "Solve the general class, not one input",
        "Durable trail: why, what, how it was verified",
        "The human owns the external (merge, deploy)",
    ], GREEN, 1.85)
    card(slide, 6.8, 2.0, 5.85, 2.75, "What DOES change: the surface", [
        "CLAUDE.md → AGENTS.md (root → cwd, 32 KiB)",
        "Skills → .agents/skills/ (same SKILL.md, $name)",
        "Allowlist → sandbox + approvals + .rules",
        "Hooks → hooks.json (exit 2 blocks)",
        "Subagents → .codex/agents/*.toml (no Teams)",
        "claude -p → codex exec (read-only default)",
    ], BLUE, 1.85)
    card(slide, 0.7, 4.95, 11.95, 1.25,
         "The starter kit: CODEX_ADAPTATION.md (docs/ai-agents-code-methodology/)", [
             "Mapping + codex/ (AGENTS.md, config.toml, rules, hook, read-only agent, 9 skills) "
             "+ test_integrity_gate.py, ready to copy",
             "kg-refresh can run fully in Codex: the extraction step asks for worker subagents "
             "(UNTESTED with graphify)",
         ], ACCENT, 0.35)
    quote(slide, "Fifth agent, same discipline: Claude Code → Cursor → Pi → Copilot → Codex, "
                 "and the gates did not move.")


def slide_30(prs):
    slide = chrome(prs, "PART 2 · 11 · OPS",
                   "From transporting (tarball) to sharing (S3)", 30)
    card(slide, 0.7, 2.0, 5.85, 2.55, "A · Bring-up: tarball + USB", [
        "Outbound = full copy; inbound = data/ delta only",
        "Add ~/.codex/ (config, rules, hooks, agents) + ~/.agents/skills",
        "auth.json, sessions/, memories/ = machine-local",
        "Re-pin the CodeGraph --path in config.toml on the target",
    ], BLUE, 1.65)
    card(slide, 6.8, 2.0, 5.85, 2.55, "B · Day to day: S3-backed record", [
        "Narrow scope: changes/**/*.md + graph (no client data)",
        "Write via sync; read via READ-ONLY mount",
        "Dry-run by default; guard v2: every file, both ways (pull exit 6 · push exit 4)",
        "ONE publisher. Derived is per file, not per folder",
    ], GREEN, 1.65)
    card(slide, 0.7, 4.7, 11.95, 1.5,
         "Agent-specific: machine-local IDENTITY.md", [
             "Each machine declares MACHINE_NAME + MACHINE_ROLE (publisher | contributor)",
             "AGENTS.md points to IDENTITY.md — role read BEFORE acting; "
             "$day start | end: kit check, knowledge items, KG due",
         ], ACCENT, 0.55)
    quote(slide, "When the durable trail moves from one machine to a team, the agent "
                 "must know which machine it is on before acting.")


def slide_31(prs):
    part_divider(
        prs, "PART 3", "The ticket graph",
        "A full case built with graphify — project memory, navigable "
        "from Codex.",
        ["12a · The problem and the design (spike)",
         "12b · Pipeline and skills (kg, kg-refresh)",
         "12c · The real graph, visualized",
         "12d · Usage and how it hooks into the methodology"],
        31)


def slide_32(prs):
    slide = chrome(prs, "PART 3 · 12A · TICKET GRAPH",
                   "The problem, and why graphify", 32)
    card(slide, 0.7, 2.0, 5.85, 2.5, "The problem", [
        "~540 writeup files, sharp edges, runbooks, memory",
        "A 'new' bug almost always has prior context that constrains the fix",
        "Finding it by hand = remembering it exists + grep",
        "The graph makes it EXPLICIT and queryable in 1 call",
    ], ACCENT, 1.6)
    card(slide, 6.8, 2.0, 5.85, 2.5, "The corpus: manifest, not glob", [
        "DIFFABLE manifest.txt: ~116 files, ~196k words",
        "Per-ticket writeups · hubs · runbooks · memory",
        "Hard exclusions: binaries, repeated handovers, stale copies",
        "Density without new knowledge = noise",
    ], BLUE, 1.6)
    panel(slide, 0.7, 4.75, 11.95, 1.35, border=GREEN, fill=BAND)
    line(slide, 1.0, 4.92, 11.4, 1.05, [
        R("The technology is graphify — CodeGraph is only the analogy.  ", 12.5, GREEN,
          True),
        R("Same role (queryable graph before touching anything), different domain (tickets, not "
          "code), different tool. Built originally in Claude Code; query and refresh live "
          "as skills kg / kg-refresh — the same SKILL.md is listed by Codex [TESTED].", 11.5, TEXT),
    ], ls=1.12)
    quote(slide, "Full material (design, scripts, tests, real output): "
                 "docs/knowledge-graph/.")


def slide_33(prs):
    slide = chrome(prs, "PART 3 · 12B · TICKET GRAPH",
                   "Pipeline and skills — kg and kg-refresh in Codex", 33)
    label(slide, 0.7, 1.91, 6.35, "Build ($kg-refresh)")
    code_block(slide, 0.7, 2.25, 6.35, 2.15, [
        "kg_refresh.sh prepare   # manifest -> stage",
        "                        # -> scratch OUTSIDE the repo",
        ("# semantic extraction — needs SUBAGENTS:", MUTED),
        ("#   Codex worker subagents, or Claude Code", MUTED),
        "kg_refresh.sh finalize  # output/ + leak-check",
    ])
    card(slide, 7.35, 1.92, 5.3, 2.5, "In Codex", [
        "$kg — works unchanged (deterministic scripts)",
        "$kg-refresh — bookends TESTED; extraction via worker subagents UNTESTED",
        "Fallback: run the extraction in Claude Code",
        "test_kg_*.py — the bookends, TESTED",
    ], BLUE, 1.6)
    panel(slide, 0.7, 4.62, 11.95, 1.5)
    tb(slide, 1.0, 4.78, 11.4, 1.2, [
        [R("The gotcha that holds it up:  ", 12, ACCENT, True),
         R("graphify respects .gitignore and all of data/ is gitignored → running the detector "
           "in place finds 0 files. So the corpus is staged in a scratch outside "
           "the repo and artifacts are copied back.", 11.5, TEXT)],
        [R("Honest status for Codex:  ", 12, GREEN, True),
         R("queries and bookends are deterministic; the semantic step is new territory until "
           "a first real run. Knowledge items (with a domain) are now part of the corpus.", 11.5, TEXT)],
    ], sa=8, ls=1.12)
    quote(slide, "Staging with provenance: <ticket>__<ticket>.md, hub__STATUS.md, "
                 "memory__x.md — every node traces to its source.")


def slide_34(prs):
    slide = chrome(prs, "PART 3 · 12C · TICKET GRAPH",
                   "The real graph: 507 nodes, 35 communities", 34)
    rect(slide, 0.68, 1.93, 8.84, 4.99, None, BORDER, THICK)
    if not KG_IMAGE.exists():
        raise SystemExit(
            f"Missing {KG_IMAGE.name}: generate it with "
            "`uv run --with playwright python presentation/capture_kg_graph.py`."
        )
    slide.shapes.add_picture(str(KG_IMAGE), In(0.7), In(1.95), In(8.8), In(4.95))

    card(slide, 9.7, 1.95, 2.95, 3.4, "The real output", [
        "507 nodes · 672 edges",
        "35 communities",
        "92% EXTRACTED (reliable)",
        "7% INFERRED (conf. 0.7)",
        "116 files, ~196k words",
    ], GREEN, 2.5)
    tb(slide, 9.7, 5.5, 2.95, 0.8, [
        [R("Interactive graph.html:", 11, BLUE, True)],
        [R("node search, filter by community (vis-network). Names pseudonymised.", 10,
           MUTED)],
    ], ls=1.05)
    quote(slide, "Communities map to real danger zones; god-nodes are "
                 "the free onboarding list.")


def slide_35(prs):
    slide = chrome(prs, "PART 3 · 12D · TICKET GRAPH",
                   "How it is used — and where it hooks in", 35)
    label(slide, 0.7, 1.91, 6.35, "Query: ZERO LLM (kg_query.sh reads graph.json)")
    code_block(slide, 0.7, 2.25, 6.35, 2.0, [
        "kg_query.sh explain <ticket|topic>  # neighbors",
        "kg_query.sh path <A> <B>            # path",
        "kg_query.sh find <substr>           # exact name",
        ("# in Codex: $kg explain <topic>", MUTED),
    ])
    card(slide, 7.35, 1.92, 5.3, 2.5, "Where it hooks in", [
        "Stage 1 (Orient) of the 11-stage flow",
        "history-first rule in AGENTS.md:",
        "$kg <ticket|topic> BEFORE grep",
        "Points to WHAT to read; does not replace reading",
    ], ACCENT, 1.6)
    line(slide, 0.7, 4.45, 6.35, 0.9, [
        R("Real example: kg explain get_letter_end ", 12, GREEN, True),
        R("→ the full danger zone instantly: the 5–6 tickets that share that "
          "code.", 11.5, MUTED),
    ], ls=1.1)
    card(slide, 0.7, 5.2, 11.95, 1.0, "Honesty and lifecycle", [
        "Recall in dense zones · EXTRACTED = reliable, INFERRED = hint · internal "
        "(data/) · derived rebuilds, but hand-authored travels",
    ], BLUE, 0.1)
    quote(slide, "One semantic step at build time, zero LLM at query time. The graph is "
                 "the map; the agent, the guide.")


def slide_36(prs):
    slide = chrome(prs, "CLOSE", "From assistant to system, in any agent", 36)
    line(slide, 0.7, 1.95, 5.85, 0.4, [R("PART 1 · the tool", 13, ACCENT, True)])
    left = [
        ("1", "Install + memory",
         "npm in one line; AGENTS.md root → cwd; memories are hints, off by default."),
        ("2", "Sandbox, approvals, rules",
         "The OS limits, a human answers, .rules forbid push and merge."),
        ("3", "Plan mode, MCP, skills",
         "/plan + plan file; MCP in TOML; same SKILL.md, invoked with $name."),
        ("4", "Subagents, hooks, automation",
         "Read-only TOML agents; hooks.json blocks; codex exec + Action."),
    ]
    for i, (number, title, desc) in enumerate(left):
        summary_card(slide, 0.7, 2.35 + 0.95 * i, number, title, desc, ACCENT)

    line(slide, 6.8, 1.95, 5.85, 0.4,
         [R("PART 2 + 3 · the method and the graph", 13, BLUE, True)])
    right = [
        ("5", "The 11-stage flow",
         "Deterministic gates; five-check outbound; the human owns the decisions."),
        ("6", "The method's tools",
         "CodeGraph · Serena · oracles: cheap→expensive; GSD is optional."),
        ("7", "Transferable, even in ops",
         "CODEX_ADAPTATION.md + codex/; machine-sync + S3 with per-machine identity."),
        ("8", "The series",
         "Claude Code → Cursor → Pi → Copilot → Codex → OpenClaw: same gates."),
    ]
    for i, (number, title, desc) in enumerate(right):
        summary_card(slide, 6.8, 2.35 + 0.95 * i, number, title, desc, BLUE)

    line(slide, 0.7, 6.35, 12.0, 0.4, [
        R("References:  developers.openai.com/codex  ·  github.com/openai/codex  ·  "
          "github.com/openai/codex-action  ·  github.com/colbymchenry/codegraph  ·  "
          "github.com/oraios/serena", 11, DIM)])


SLIDES = [
    slide_01, slide_02, slide_03, slide_04, slide_05, slide_05b, slide_06, slide_07, slide_08,
    slide_09, slide_10, slide_11, slide_12, slide_13, slide_14, slide_15, slide_16,
    slide_17, slide_18, slide_19, slide_20, slide_21, slide_22, slide_23, slide_24,
    slide_25, slide_26, slide_27, slide_28, slide_29, slide_30, slide_31, slide_32,
    slide_33, slide_34, slide_35, slide_36,
]


def build():
    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W)
    prs.slide_height = Inches(SLIDE_H)
    for make in SLIDES:
        make(prs)
    prs.save(str(OUT))
    return len(SLIDES)


if __name__ == "__main__":
    n = build()
    print(f"OK  {OUT}  ({n} slides)")

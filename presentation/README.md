# Presentation — content/design pipeline

`index.html` is **generated**. Don't hand-edit it — edit content or design in
their own layer and regenerate.

```
presentation/
  agenda.yaml            # slide ORDER — the manifest tying it all together
  content/slides/*.md    # one file per slide: the actual words (frontmatter YAML)
  templates/shell.html   # outer page chrome (head, nav bar) with {{SLIDES}} marker
  build.py               # generator: agenda.yaml + content/*.md -> index.html
  styles.css / script.js # visual design + animation engine (hand-authored, stable)
  index.html             # GENERATED — do not edit directly
```

## Why split this way

- **Content lives in Markdown**, one file per slide, so editing a sentence is a
  small, reviewable diff and a good target for AI-agent edits, MCP tools, or a
  CI check — not a search-and-replace inside one big HTML file.
- **Visuals (colors, exact diagram pixel geometry, animation timing, CSS/JS)
  stay in `styles.css`, `script.js`, and the layout tables inside `build.py`.**
  Renaming a command or fixing a typo never touches design code; restyling the
  deck never touches content files.

## Editing content

Open the relevant file under `content/slides/`, change the YAML frontmatter
values, save, then regenerate:

```bash
pip install pyyaml   # once
python3 build.py
```

Reorder, add, or remove slides by editing the `slides:` list in `agenda.yaml`
(add a new `content/slides/NN-name.md` file with a `layout:` you already use
below, or a new one — see `TEMPLATES` in `build.py`).

## Slide layouts (`layout:` field)

`cover`, `bio`, `agenda`, `section`, `section-half`, `columns`, `table`,
`diagram-compare`, `flow` (variant: `short` | `full`), `compare2`, `callouts`,
`references`, `disclaimer`, `thankyou`.

Each content file's frontmatter is the full spec for that layout — open any
existing file of the same `layout:` as a working example. Inline text supports
`` `code` ``, `**bold**`, and `{{highlight:text}}` (renders in accent cyan).

Icons are referenced by name (e.g. `icon: target`) from the `ICONS` dictionary
in `build.py` — add new SVGs there rather than inlining markup in content files.

# CLAUDE.md — MESQUAL Website

Public-facing landing page for the MESQUAL framework. Hosted as a static site.

## Purpose

Showcases MESQUAL's platform-agnostic multi-scenario analysis through an interactive code-viewer and module overview. The key demo: the same API on every platform. Only the study setup and the flag names change.

## Structure

```
mesqual-website/
├── index.html              # Single-page landing site
├── llms.txt                # Short description for agents, links to docs.mesqual.io/llms.txt
├── css/style.css           # All styling (Inter font, dark code theme, responsive)
├── js/main.js              # Tab switching, code loading, preview iframe management
├── code/
│   ├── setup/              # Study setup per platform: synthetic (mesqual.testing), pypsa, plexos
│   ├── analyze/            # Analysis snippets, one per tab, with the flag names of the synthetic platform
│   └── extend/             # Extension cards of #extensibility, in display order; 0_study_dataset is the shared base
├── checks/run_snippets.py  # Runs the snippets against mesqual 2.0.0 and writes the previews
└── previews/               # HTML output previews, one per analysis tab, written by the check
```

## Interactive Code-Viewer

Two-pane layout with a preview area below:
- **Left pane**: Study setup. Tabs switch between `synthetic` (default), `pypsa` and `plexos` (`code/setup/{setup}.py`).
- **Right pane**: Analysis snippets. Tabs switch between `explore` (default), `fetch`, `heat`, `line` and `map` (`code/analyze/{pipeline}.py`). They use the flag names of the synthetic platform and stay the same when the setup tab changes. At page load the code shows without the typewriter.
- **Preview pane**: Shows the output (`previews/{pipeline}.html`) of the selected analysis tab.

The PyPSA and Plexos setups are illustrative: no mesqual 2.0 package for PyPSA or Plexos is released.

To add an analysis tab: add `code/analyze/<name>.py`, a button with `data-pipeline="<name>"` and an entry in `pipelines` in `js/main.js`, then write the previews. The check finds the new file by itself.

The extension cards load their code from `code/extend/` (`data-src`). They are short forms of the docs guides and link to them. `6_platform_package.py` is a skeleton of a platform package that runs but has no flags.

The page also has an "Onboard Your Agent" section (`#agents`) with the skill install commands and a prompt that lets an agent install mesqual and the skill (its copy button has a small inline script in that section), and a "humans and agents" block in the Project Family card.

## Check and previews

From the repo root:

```
uv run --no-project --with mesqual==2.0.0 python checks/run_snippets.py                    # run the snippets
uv run --no-project --with mesqual==2.0.0 python checks/run_snippets.py --write-previews   # also write previews/
```

The check fails if a snippet raises, does not compile, or has more than 15 lines. Its docstring says which snippets it runs and how it writes each preview.

## Tech Stack

- Pure HTML/CSS/JS (no build step)
- [Lucide](https://lucide.dev/) for icons
- Inter font from Google Fonts
- Python syntax highlighting via custom CSS classes + JS highlighter

## Conventions

- Code snippets are self-explanatory.
- One analysis snippet per tab. It uses the flag names of the synthetic platform; on another platform the flag names follow that platform's package. Setup snippets differ only in the import, the dataset class and how it reads a run.
- Use only API that is public in the mesqual release named in the check command.
- Previews are written by the check, never by hand.
- Private interfaces must never appear in public content. public packages (mesqual, mesqual-vanilla-studies, mesqual-pypsa, mesqual-plexos, mesqual-antares, mesqual-repset, mesqual-ai) may be mentioned in public.

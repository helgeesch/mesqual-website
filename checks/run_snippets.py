"""Run the code snippets of the website against mesqual and write the output previews.

Every snippet under `code/` must compile and have at most `MAX_LINES` lines.
`SETUP_FILE` runs before each analysis snippet, each pair in a fresh namespace.
The extension snippets run in file order in one namespace. The PyPSA and
Plexos setups are only compiled: they need a mesqual 2.0 platform package.

With `--write-previews`, each analysis snippet gets `previews/<name>.html`:
a plotly page if it defines `fig`, a folium page if it defines `m`, and else a console page with what it printed.
"""

from __future__ import annotations

import argparse
import contextlib
import html
import io
from pathlib import Path

import pandas as pd

SITE_DIR = Path(__file__).resolve().parent.parent
CODE_DIR = SITE_DIR / 'code'
PREVIEW_DIR = SITE_DIR / 'previews'
SETUP_FILE = CODE_DIR / 'setup' / 'synthetic.py'
MAX_LINES = 15
CONSOLE_WIDTH = 240
CONSOLE_MAX_COLUMNS = 16

CONSOLE_TEMPLATE = """<!DOCTYPE html>
<html lang="en" style="height: 100%;">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title} preview</title>
    <link rel="stylesheet" href="../css/style.css">
</head>
<body style="margin: 0; padding: 0; height: 100%;">
<div class="code-content" style="height: 100%; display: flex; flex-direction: column; padding: 0;">
    <div class="console-header"><span>python3</span></div>
    <div class="console-body" style="flex: 1; overflow: auto;">
        <pre><code>{output}</code></pre>
    </div>
</div>
</body>
</html>
"""


def compile_all() -> None:
    """Compile every snippet and raise `ValueError` if one has more than `MAX_LINES` lines."""
    for path in sorted(CODE_DIR.rglob('*.py')):
        source = path.read_text()
        n_lines = len(source.splitlines())
        if n_lines > MAX_LINES:
            raise ValueError(f'{path.relative_to(CODE_DIR)} has {n_lines} lines, more than {MAX_LINES}.')
        compile(source, str(path), 'exec')
    print(f'ok    all snippets compile and have at most {MAX_LINES} lines')


def run_snippets(paths: list[Path]) -> tuple[dict, str]:
    """Run the snippets in order in one fresh namespace; return the namespace and what they printed."""
    namespace: dict = {}
    with contextlib.redirect_stdout(io.StringIO()) as stdout:
        for path in paths:
            exec(compile(path.read_text(), str(path), 'exec'), namespace)
    print('ok    ran ' + ' + '.join(str(path.relative_to(CODE_DIR)) for path in paths))
    return namespace, stdout.getvalue()


def write_preview(name: str, namespace: dict, stdout: str) -> None:
    """Write `previews/<name>.html` from the result of an analysis snippet."""
    path = PREVIEW_DIR / f'{name}.html'
    if 'fig' in namespace:
        namespace['fig'].write_html(path, include_plotlyjs='cdn')
    elif 'm' in namespace:
        namespace['m'].save(str(path))
    else:
        path.write_text(CONSOLE_TEMPLATE.format(title=name.capitalize(), output=html.escape(stdout)))
    print(f'wrote {path.relative_to(SITE_DIR)} ({path.stat().st_size // 1024} KB)')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--write-previews', action='store_true', help='Write previews/<analysis snippet>.html.')
    args = parser.parse_args()
    pd.set_option('display.width', CONSOLE_WIDTH)
    pd.set_option('display.max_columns', CONSOLE_MAX_COLUMNS)

    compile_all()
    analysis_files = sorted(CODE_DIR.glob('analyze/*.py'))
    analysis_runs = {path.stem: run_snippets([SETUP_FILE, path]) for path in analysis_files}
    run_snippets(sorted(CODE_DIR.glob('extend/*.py')))
    if args.write_previews:
        for name, (namespace, stdout) in analysis_runs.items():
            write_preview(name, namespace, stdout)
    print('All snippets passed.')

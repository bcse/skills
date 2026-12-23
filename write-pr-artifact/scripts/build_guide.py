"""Fill a guide page with its figures, its commit list and its links.

python3 build_guide.py --page page.html --repo owner/name --out guide.html
                       [--figures figures.py --labels labels.json] [--repo-dir .] [--base origin/main]

In the page, `<!--FIG:name-->` becomes the figure of that name, `<!--COMMITS-->` the list of the branch's commits,
`{{SHA}}` the head commit and `{{REPO}}` the repository. Every short hash of a branch commit in the text becomes a link.
The checkout must be on the PR's head commit. The figures file defines `figures(labels) -> {name: svg}` and may import `diagram`.
"""

import argparse
import html
import importlib.util
import json
import pathlib
import re
import subprocess
import sys

p = argparse.ArgumentParser()
for flag in ("--page", "--repo", "--out"):
    p.add_argument(flag, required=True)
p.add_argument("--figures")
p.add_argument("--labels")
p.add_argument("--repo-dir", default=".")
p.add_argument("--base", default="origin/main")
a = p.parse_args()


def git(*args):
    return subprocess.run(["git", "-C", a.repo_dir, *args], capture_output=True, text=True, check=True).stdout.strip()


sha = git("rev-parse", "HEAD")
log = [line.split("\t", 1) for line in git("log", "--reverse", "--format=%H\t%s", f"{a.base}..HEAD").splitlines()]
url = f"https://github.com/{a.repo}"
short = {h[:9]: h for h, _ in log}

figures = {}
if a.figures:
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    spec = importlib.util.spec_from_file_location("figures", a.figures)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    figures = module.figures(json.loads(pathlib.Path(a.labels).read_text()))

page = pathlib.Path(a.page).read_text()
wanted = set(re.findall(r"<!--FIG:([\w-]+)-->", page))
if wanted != set(figures):
    sys.exit(f"figures in the page and in {a.figures} differ: {sorted(wanted ^ set(figures))}")
for name, svg in figures.items():
    page = page.replace(f"<!--FIG:{name}-->", svg)
page = re.sub(
    r"(?<![/\w])([0-9a-f]{9})(?![\w]|</a>)",
    lambda m: f'<a href="{url}/commit/{short[m[1]]}">{m[1]}</a>' if m[1] in short else m[0],
    page,
)
commits = "".join(f'<li><a href="{url}/commit/{h}"><code>{h[:9]}</code></a> {html.escape(s)}</li>\n' for h, s in log)
page = page.replace("<!--COMMITS-->", f"<ol>\n{commits}</ol>").replace("{{SHA}}", sha).replace("{{REPO}}", a.repo)
pathlib.Path(a.out).write_text(page)
print(f"{a.out}: {len(figures)} figures, {len(log)} commits, head {sha[:9]}")

"""Builds the website into target/site. Run from the repo root: python3 misc/site/build.py

The API comes from the code, the version from package.blood,
the install command and example from the README.
"""
import html
import json
import pathlib
import re
import shutil
import subprocess

FIRST = ["Position", "Game", "Move", "Square"]  # the other types follow alphabetically


def blood(*args):
    result = subprocess.run(["blood", *args], check=True, capture_output=True, text=True)
    return json.loads(result.stdout)


def rich(text):
    """Escapes text, turns Markdown `code` into HTML and drops the `**` of bold text."""
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", html.escape(text))
    return text.replace("**", "")


def entry(name, rest, doc):
    rest = html.escape(rest).replace("-&gt;", "<span>-&gt;</span>")  # keeps the arrow on one line
    row = f"<dt><code><b>{html.escape(name)}</b>{rest}</code></dt>"
    return row + (f"<dd>{rich(doc)}</dd>" if doc else "")


def api():
    symbols = blood("map", "--json", "--sig", "bchess.*")["sigs"]
    names = [s["name"] for s in symbols if s["kind"] != "impl"]
    items = {i["name"].removeprefix("bchess."): i for i in blood("show", "--json", "--docs", *names)["items"]}
    types = sorted((n for n in items if "." not in n), key=lambda n: (FIRST.index(n) if n in FIRST else len(FIRST), n))
    nav = "".join(f'<a href="#{t}">{t}</a>' for t in types)
    parts = []
    for t in types:
        item = items[t]
        kind, _, definition = item["sig"].removeprefix("pub ").partition(f" bchess.{t}")
        fields = "".join(
            entry(m["name"], (" " if m.get("ty", "").startswith("{") else ": ") + m["ty"].replace("std.", "") if m.get("ty") else "", m["doc"])
            for m in item["member_docs"]
            if f"\n  priv {m['name']}:" not in item["text"]
        )
        functions = "".join(
            entry(n.removeprefix(f"{t}."), i["sig"].partition(n)[2], i["doc"]) for n, i in items.items() if n.startswith(f"{t}.")
        )
        parts.append(f'<h3 id="{t}">{t} <small>{kind}{html.escape(definition)}</small></h3>')
        if item["doc"]:
            parts.append(f"<p>{rich(item['doc'])}</p>")
        parts += [f"<dl>{rows}</dl>" for rows in (fields, functions) if rows]
    return f'<nav aria-label="Types">{nav}</nav>', "\n".join(parts)


def find(pattern, path):
    match = re.search(pattern, pathlib.Path(path).read_text(), re.S | re.M)
    if not match:
        raise SystemExit(f"{path} no longer matches: {pattern}")
    return match[1]


site = pathlib.Path("misc/site")
out = pathlib.Path("target/site")
nav, reference = api()
values = {
    "install": html.escape(find(r"```sh\n(.*?)\n```", "README.md")),
    "version": find(r'^    version: "(.*?)"$', "package.blood"),
    "blood": rich(find(r"^(\*\*Made for Blood .*?)$", "README.md")),
    "example": html.escape(find(r"```blood\n(.*?)\n```", "README.md")),
    "fails": rich(find(r"^(The function around this code .*?)$", "README.md")),
    "nav": nav,
    "api": reference,
}
page = re.sub(r"\{\{(\w+)\}\}", lambda m: values[m[1]], (site / "index.html").read_text())
out.mkdir(parents=True, exist_ok=True)
(out / "index.html").write_text(page)
shutil.copy("misc/img/readme.gif", out)
print(f"built {out / 'index.html'}")

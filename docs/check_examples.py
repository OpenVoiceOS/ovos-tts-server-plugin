#!/usr/bin/env python3
"""Compare the tables, lists and examples of README.md and docs/ with the source.

Standard library only. The script reads the source as text and as an AST.
"""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = (ROOT / "ovos_tts_plugin_server" / "__init__.py").read_text(encoding="utf-8")
PROJECT = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
PAGES = {p: (ROOT / p).read_text(encoding="utf-8") for p in
         ["README.md"] + sorted(f"docs/{f.name}" for f in (ROOT / "docs").glob("*.md"))}

# keys that the TTS base class of ovos-plugin-manager reads, not this source
BASE_KEYS = {"voice", "lang", "enable_cache"}

errors = []


def check(what, documented, actual):
    print(f"compared {what}: {actual}")
    if documented != actual:
        errors.append(f"{what}: documented {documented!r}, source {actual!r}")


tree = ast.parse(SOURCE)
keys = {}
for node in ast.walk(tree):
    if (isinstance(node, ast.Call) and ast.unparse(node.func) == "self.config.get"):
        keys[node.args[0].value] = ast.literal_eval(node.args[1]) if len(node.args) > 1 else None

# README key table and JSON block
rows = dict(re.findall(r"^\| `(\w+)` \| (.+?) \|", PAGES["README.md"], re.M))
documented = {k: None if v == "not set" else json.loads(v.strip("`"))
              for k, v in rows.items() if k not in BASE_KEYS}
check("config keys and defaults", documented, keys)

entry_points = PROJECT["entry-points"]
module = next(iter(entry_points["opm.tts"]))
for page, text in PAGES.items():
    for block in re.findall(r"^ *```json\n(.*?)^ *```", text, re.M | re.S):
        tts = json.loads(block)["tts"]
        section = tts[module]
        check(f"{page} module name", tts["module"], module)
        check(f"{page} config block keys", sorted(set(section) - set(keys) - BASE_KEYS), [])
        check(f"{page} config block defaults",
              {k: v for k, v in section.items() if k != "host"},
              {k: keys[k] for k in section if k != "host"})

# public servers
servers = next(ast.literal_eval(n.value) for n in tree.body
               if isinstance(n, ast.Assign) and n.targets[0].id == "PUBLIC_TTS_SERVERS")
check("public servers", re.findall(r"^- `(https://[^`]+)`$", PAGES["docs/servers.md"], re.M), servers)

# entry points
table = re.findall(r"^\| `(opm\.[\w.]+)` \| `([^`]+)` \| `([^`]+)` \|", PAGES["docs/python.md"], re.M)
check("entry points", sorted(table),
      sorted((group, name, obj) for group, items in entry_points.items() for name, obj in items.items()))

# signature, endpoints, error message
get_tts = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "get_tts")
args = [a.arg for a in get_tts.args.args[1:]]
defaults = [ast.unparse(d) for d in get_tts.args.defaults]
required = len(args) - len(defaults)
signature = ", ".join(args[:required] + [f"{a}={d}" for a, d in zip(args[required:], defaults)])
check("get_tts signature", re.search(r"`get_tts\(([^)]*)\)`", PAGES["docs/python.md"]).group(1), signature)
urls = [ast.unparse(n.value)[2:-1] for n in ast.walk(tree)
        if isinstance(n, ast.Assign) and ast.unparse(n.targets[0]) == "url"]
endpoints = re.findall(r"^\| `GET <host>([^`]+)`", PAGES["docs/requests.md"], re.M)
check("endpoints", sorted(e.replace("<text>", "{sentence}") for e in endpoints),
      sorted(u.replace("{base_url}", "") for u in urls))
sent = {k.value for n in ast.walk(tree) if isinstance(n, ast.Dict) for k in n.keys if isinstance(k, ast.Constant)}
parameters = re.findall(r"^\| `(\w+)` \|", PAGES["docs/requests.md"], re.M)
check("query parameters", sorted(parameters), sorted(sent))
message = re.search(r'RemoteTTSException\("([^"]+)"\)', SOURCE).group(1)
check("error message", f"`{message}`" in PAGES["docs/requests.md"], True)

# install line and Python examples
package = PROJECT["name"].replace("_", "-")
names = {n.name for n in tree.body if isinstance(n, ast.ClassDef)}
names |= {a.name for n in tree.body if isinstance(n, ast.ImportFrom) for a in n.names}
check("README install line", f"uv pip install --prerelease=allow {package}\n" in PAGES["README.md"], True)
for page, text in PAGES.items():
    for block in re.findall(r"^ *```python\n(.*?)^ *```", text, re.M | re.S):
        for node in ast.walk(ast.parse(block)):
            if isinstance(node, ast.ImportFrom) and node.module == "ovos_tts_plugin_server":
                check(f"{page} imported names", [a.name for a in node.names if a.name not in names], [])

print("not compared:", ", ".join(sorted(BASE_KEYS)), "(read by ovos-plugin-manager), and the shell commands "
      "(they need a network, a package index or a server)")
for error in errors:
    print("FAIL", error)
print(f"differences: {len(errors)}")
sys.exit(1 if errors else 0)

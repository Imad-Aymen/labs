"""Extract translatable strings (templates + python) without GNU gettext."""
import re, ast
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
msgs = {}
TRANS = re.compile(r"""{%\s*trans\s+(?:"((?:[^"\\]|\\.)*)"|'((?:[^'\\]|\\.)*)')""")
BLOCK = re.compile(r"{%\s*blocktrans(?:late)?([^%]*)%}(.*?){%\s*endblocktrans(?:late)?\s*%}", re.S)
for f in list(ROOT.glob("templates/**/*.html")) + list(ROOT.glob("labs/templates/**/*.html")):
    t = f.read_text(encoding="utf-8")
    for m in TRANS.finditer(t):
        s = m.group(1) if m.group(1) is not None else m.group(2)
        s = s.replace('\\"', '"').replace("\\'", "'")
        msgs.setdefault(s, f.name)
    for m in BLOCK.finditer(t):
        body = re.sub(r"{{\s*(\w+)\s*}}", r"%(\1)s", m.group(2))
        msgs.setdefault(body, f.name)
for f in ROOT.glob("labs/**/*.py"):
    if "migrations" in f.parts: continue
    tree = ast.parse(f.read_text(encoding="utf-8"))
    for n in ast.walk(tree):
        if isinstance(n, ast.Call) and getattr(n.func, "id", None) in ("_", "gettext", "gettext_lazy") and n.args and isinstance(n.args[0], ast.Constant) and isinstance(n.args[0].value, str):
            msgs.setdefault(n.args[0].value, f.name)
if __name__ == "__main__":
    for k, v in msgs.items(): print(repr(k), "#", v)

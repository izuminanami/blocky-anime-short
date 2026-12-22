# ショットの絵に関わる中身の目印。render.sh が描いたときに残し、check.py が「描いた後に3Dを変えたショット」を見つけるのに使う
#   scenes / stage / lib のうち、そのショットの関数から呼ばれている部分だけを見る（別のショットの変更では変わらない。コメントの変更も無視）
#   python3 shotsig.py s05   → 目印を表示
import ast, hashlib, os, sys
import episode as EP, shots as SH

HERE = os.path.dirname(os.path.abspath(__file__))
_defs, _always = {}, []

def _load():
    for mod in ("lib", "stage", "scenes"):
        for n in ast.parse(open(os.path.join(HERE, mod + ".py")).read()).body:
            if isinstance(n, (ast.FunctionDef, ast.ClassDef)): names = [n.name]
            elif isinstance(n, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
                names = [x.id for t in getattr(n, "targets", [getattr(n, "target", None)]) for x in ast.walk(t) if isinstance(x, ast.Name)]
            elif isinstance(n, (ast.Import, ast.ImportFrom)): names = []
            elif isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant): continue
            else: names = []
            ids = {x.id for x in ast.walk(n) if isinstance(x, ast.Name)}
            strs = {x.value for x in ast.walk(n) if isinstance(x, ast.Constant) and isinstance(x.value, str)}
            item = (ast.dump(n), ids, strs, {x.attr for x in ast.walk(n) if isinstance(x, ast.Attribute) and isinstance(x.value, ast.Name) and x.value.id == "EP"})
            for k in names: _defs.setdefault(k, []).append(item)
            if not names: _always.append(item)

def sig(sid):
    if not _defs: _load()
    h, seen, todo, pics, eps = [], set(), [sid, "sc"], set(), set()
    def take(it):
        h.append(it[0]); todo.extend(it[1]); eps.update(it[3])
        pics.update(s for s in it[2] if s.endswith((".png", ".jpg")))
    for it in _always: take(it)
    while todo:
        k = todo.pop()
        if k in seen: continue
        seen.add(k)
        for it in _defs.get(k, []): take(it)
    for p in sorted(pics):
        f = os.path.join(HERE, "tex", p)
        if os.path.exists(f): h.append(p + hashlib.md5(open(f, "rb").read()).hexdigest())
    h += [f"{e}={getattr(EP, e, None)!r}" for e in sorted(eps)]
    h.append(str(next(s["dur"] for s in SH.SHOTS if s["id"] == sid)))
    return hashlib.md5("\n".join(sorted(h)).encode()).hexdigest()

if __name__ == "__main__": print(sig(sys.argv[1]))

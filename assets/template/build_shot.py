# 1ショットを組み立てて描く:  blender -b -P build_shot.py -- s05 [preview|final] [still [秒 [名前]]]   静止画は test/still_s05.png（名前を付けると still_s05_名前.png）
import glob, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 前のコマは組み立てる前に消す（途中で失敗しても、古い絵のまま合格しないように）
_a = sys.argv[sys.argv.index("--") + 1:]
if "still" not in _a:
    _d = "render" if _a[1:2] == ["final"] else "preview"
    for f in glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), _d, _a[0], "f_*.png")) + glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), _d, _a[0], "sig.txt")):
        os.remove(f)

import stage, scenes
from stage import args, sc, SID, MODE, NF, HERE, F, bpy

getattr(scenes, SID)()
if "still" in args:
    k = args.index("still")
    sc.frame_set(F(float(args[k + 1])) if len(args) > k + 1 else NF // 2)
    sc.render.filepath = os.path.join(HERE, "test", f"still_{SID}" + ("_" + args[k + 2] if len(args) > k + 2 else "") + ".png")
    bpy.ops.render.render(write_still=True)
else:
    out = os.path.join(HERE, "render" if MODE == "final" else "preview", SID)
    os.makedirs(out, exist_ok=True)
    sc.render.filepath = os.path.join(out, "f_")
    bpy.ops.render.render(animation=True)
print("SHOT_OK", SID, NF)

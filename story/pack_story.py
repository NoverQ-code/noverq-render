"""Pack one story film for the cloud: code, timings and only the pictures/clips it uses, no sound.
python pack_story.py <story name> <key>.tar [yt|short|fb]   then: gh release upload <tag> <key>.tar ; gh workflow run story.yml -f tag=<tag> -f name=<story> -f key=<key> -f fmt=<yt|short|fb>"""
import sys, os, re, shutil, subprocess, importlib, tarfile
NAME, OUT, FMT = sys.argv[1], sys.argv[2], (sys.argv[3] if len(sys.argv) > 3 else "yt"); FMT = "" if FMT == "fb" else FMT
C0 = "E:/Claude/"; D = C0 + "noverq-studio/out/doc/doc01-age-of-ai/"; SH = D + "shorts/"; DAY = C0 + "noverq-studio/out/day60/"
SPC = "C:/Users/adibm/AppData/Local/Temp/claude/s/437893952014/scratchpad/"
sys.path[:0] = [SH, SH + "stories", DAY + "d23-fb/v3"]; sys.argv = [sys.argv[0]]
C = importlib.import_module(NAME); EN = getattr(C, "LANG", "bn") == "en"
W = OUT + "_dir"; shutil.rmtree(W, ignore_errors=True)
def dst(p):
    q = W + "/" + (p.replace(C0, "root/") if p.startswith(C0) else p.replace(SPC, "tmp/")); os.makedirs(os.path.dirname(q), exist_ok=True); return q
def code(p):
    s = open(p, encoding="utf-8").read().replace(C0, "root/").replace(SPC, "tmp/")
    if p.endswith("v3lib.py"):   # Linux skia ignores variation args: bake one static font per weight
        a, b = s.index("        tf = skia.Typeface.MakeFromFile(FONT)"), s.index("    return _cache[wght]")
        s = s[:a] + '''        out = f"{FONT}_{int(wght)}.ttf"
        if not os.path.exists(out):
            from fontTools.ttLib import TTFont; from fontTools.varLib.instancer import instantiateVariableFont
            instantiateVariableFont(TTFont(FONT), {"wght": float(wght)}).save(out + str(os.getpid())); os.replace(out + str(os.getpid()), out)
        _cache[wght] = (f, skia.Typeface.MakeFromFile(out))
''' + s[b:]
    open(dst(p), "w", encoding="utf-8").write(s)
def copy(p): shutil.copy2(p, dst(p))
def silent(p): subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, "-map", "0:v:0", "-c", "copy", dst(p)], check=True)
for f in os.listdir(SH):
    if f.endswith(".py"): code(SH + f)
code(SH + f"stories/{NAME}.py"); code(DAY + "d23-fb/v3/v3lib.py"); copy(DAY + "d23-fb/thumb/BalooDa2.ttf"); copy(SPC + "choff.json")
for d in ("img", "a"):
    for f in os.listdir(DAY + f"d03-bn/assets/{d}"): copy(DAY + f"d03-bn/assets/{d}/{f}")
for v in (getattr(C, "VO", NAME), "intro_" + NAME, "intro3", *[o for o in os.listdir(SH + "vo") if o.startswith("outro")]):
    for j in ("timing.json", "parts.json"):
        if os.path.exists(SH + f"vo/{v}/{j}"): copy(SH + f"vo/{v}/{j}")
for f in os.listdir(SH + "faces"): copy(SH + "faces/" + f)
seen = set()
for v in C.V.values():
    if v[0] == "anim" or v[:2] in seen: continue
    seen.add(v[:2])
    if v[0] == "vid": silent(D + "film/assets/stock/" + v[1])
    elif v[0] == "doc": silent(D + ("en/cloud/out/" if EN else "doc-hf/renders/") + v[1])
    elif v[0] == "ph": copy(D + "film/assets/photos/" + v[1])
    elif v[0] == "shot": copy(SH + "src/" + v[1] + ".png")
if FMT:
    ci = C0 + "NoverQ Templates/channel-intro/NoverQ_Intro_" + ("en" if EN else "bn") + ("_vertical" if FMT == "short" else "") + ".mp4"; silent(ci)
    L = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", ci], capture_output=True, text=True).stdout.strip(); open(W + "/intro_len", "w").write(L)
with tarfile.open(OUT, "w") as t: t.add(W, arcname="story")
shutil.rmtree(W); print(OUT, round(os.path.getsize(OUT) / 1e6), "MB")

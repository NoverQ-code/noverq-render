"""Parallel cloud render. python cloud.py part <i> <N>  -> parts/p<scene>_<f0>.mp4 ; python cloud.py join -> out/<scene>.mp4"""
import json, subprocess, sys, os, glob
SC = ["hook", "re", "cta"]
fr = json.loads(subprocess.run([sys.executable, "cards2.py", "frames"], capture_output=True, text=True, check=True).stdout)
if sys.argv[1] == "part":
    i, N = int(sys.argv[2]), int(sys.argv[3])
    tot = sum(fr[s] for s in SC); g0, g1 = tot * i // N, tot * (i + 1) // N
    os.makedirs("parts", exist_ok=True); base = 0
    for s in SC:
        a, b = max(g0, base) - base, min(g1, base + fr[s]) - base
        if a < b:
            subprocess.run([sys.executable, "cards2.py", "chunk", s, str(a), str(b), f"parts/p{s}_{a:06d}.mp4"], check=True)
        base += fr[s]
else:
    os.makedirs("out", exist_ok=True)
    for s in SC:
        ps = sorted(glob.glob(f"parts/p{s}_*.mp4"))
        open("l.txt", "w").write("".join(f"file '{p}'\n" for p in ps))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "l.txt", "-c", "copy", f"out/{s}.mp4"], check=True)
        print(s, len(ps), "parts")

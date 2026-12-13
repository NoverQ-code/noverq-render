import sys
"""Render the new hook and CTA segments (Day 3 look) as MP4s with their voice.
python cards.py  -> hook.mp4, cta.mp4"""
import json, math, subprocess, sys
import numpy as np, skia, uharfbuzz as hb

A = "../d03-bn/assets/"
W, H, FPS = 1920, 1080, 30
WHITE = (240, 244, 248); TEAL = (94, 234, 212); MUTED = (150, 170, 190); RED = (248, 113, 113)
PANEL = (22, 40, 58); BORDER = (94, 234, 212)

FONT = A + "fonts/BalooDa2.ttf"
_blob = hb.Blob.from_file_path(FONT); _face = hb.Face(_blob)
_cache = {}
def font(wght):
    if wght not in _cache:
        f = hb.Font(_face); f.set_variations({"wght": wght})
        if sys.platform == "win32":
            tf = skia.Typeface.MakeFromFile(FONT)
            VP = skia.FontArguments.VariationPosition
            fa = skia.FontArguments(); fa.setVariationDesignPosition(VP(VP.Coordinates([VP.Coordinate(0x77676874, float(wght))])))
            tf = tf.makeClone(fa)
        else:  # Linux skia ignores variation args: bake a static instance per weight
            import os
            from fontTools.ttLib import TTFont
            from fontTools.varLib.instancer import instantiateVariableFont
            out = os.path.join(os.path.dirname(FONT), f"_baloo_{int(wght)}.ttf")
            if not os.path.exists(out):
                instantiateVariableFont(TTFont(FONT), {"wght": float(wght)}).save(out)
            tf = skia.Typeface.MakeFromFile(out)
        _cache[wght] = (f, tf)
    return _cache[wght]

def shape(text, size, wght=700):
    f, tf = font(wght)
    buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
    hb.shape(f, buf, {})
    upem = _face.upem; sc = size / upem
    gl, ps = [], []; x = 0
    for info, p in zip(buf.glyph_infos, buf.glyph_positions):
        gl.append(info.codepoint); ps.append((x + p.x_offset * sc, -p.y_offset * sc)); x += p.x_advance * sc
    return gl, ps, x, tf

def text(cv, s, x, y, size, rgb=WHITE, a=1.0, wght=700, align="center"):
    """s may contain [teal] segments marked with *...*"""
    parts = []; hi = False
    for i, seg in enumerate(s.split("*")):
        if seg: parts.append((seg, hi))
        hi = not hi
    shaped = [(shape(p, size, wght), h) for p, h in parts]
    total = sum(sh[2] for sh, _ in shaped)
    cx = x - total / 2 if align == "center" else (x - total if align == "right" else x)
    for (gl, ps, w, tf), h in shaped:
        f = skia.Font(tf, size)
        b = skia.TextBlobBuilder(); run = b.allocRunPos(f, gl, [skia.Point(px, py) for px, py in ps])
        blob = b.make()
        c = TEAL if h else rgb
        sh = skia.Paint(Color=skia.Color(0, 0, 0, int(140 * a)), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, size * 0.06))
        cv.drawTextBlob(blob, cx + 2, y + 4, sh)
        cv.drawTextBlob(blob, cx, y, skia.Paint(Color=skia.Color(*c, int(255 * a)), AntiAlias=True))
        cx += w
    return total

def width(s, size, wght=700):
    return shape(s.replace("*", ""), size, wght)[2]

def ease(t): t = max(0.0, min(1.0, t)); return 1 - (1 - t) ** 3
def win(t, t0, t1, fade=0.35):
    if t < t0 or t > t1: return 0.0
    return min(ease((t - t0) / fade), ease((t1 - t) / fade))

def img(path, size=None):
    im = skia.Image.open(path)
    if size: im = im.resize(*size)
    return im
def draw_img(cv, im, x, y, w, h, a=1.0, r=0, border=None):
    cv.save()
    rect = skia.Rect.MakeXYWH(x, y, w, h)
    if r: cv.clipRRect(skia.RRect.MakeRectXY(rect, r, r), True)
    p = skia.Paint(AntiAlias=True); p.setAlphaf(a)
    cv.drawImageRect(im, rect, skia.SamplingOptions(skia.FilterMode.kLinear), p)
    cv.restore()
    if border:
        cv.drawRRect(skia.RRect.MakeRectXY(rect, r, r), skia.Paint(Color=skia.Color(*border, int(255 * a)), Style=skia.Paint.kStroke_Style, StrokeWidth=4, AntiAlias=True))

def panel(cv, x, y, w, h, a=1.0, border=BORDER, fill=PANEL, r=22):
    rect = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r)
    cv.drawRRect(rect, skia.Paint(Color=skia.Color(*fill, int(235 * a)), AntiAlias=True))
    cv.drawRRect(rect, skia.Paint(Color=skia.Color(*border, int(255 * a)), Style=skia.Paint.kStroke_Style, StrokeWidth=3, AntiAlias=True))

BG = skia.GradientShader.MakeRadial(skia.Point(W / 2, H * 0.42), W * 0.75, [skia.Color(22, 50, 68), skia.Color(12, 22, 34)])
LOGO = img(A + "img/noverq.png")
def background(cv):
    cv.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=BG))
    cv.save(); cv.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(34, 26, 40, 40), 20, 20), True)
    cv.drawImageRect(LOGO, skia.Rect.MakeXYWH(34, 26, 40, 40), skia.SamplingOptions(skia.FilterMode.kLinear)); cv.restore()
    text(cv, "NoverQ", 86, 58, 30, (200, 214, 228), 0.9, 700, "left")

def caption(cv, t, items):
    for it in items:
        a = win(t, it["start"] - 0.05, it["end"] + 0.25, 0.12)
        if a <= 0: continue
        s = it.get("cap", it["text"]); size = 50
        if width(s, size) > 1700:
            words = s.split(" "); best = None
            for k in range(1, len(words)):
                l1, l2 = " ".join(words[:k]), " ".join(words[k:])
                m = max(width(l1, size), width(l2, size))
                if best is None or m < best[0]: best = (m, l1, l2)
            text(cv, best[1], W / 2, 968, size, WHITE, a); text(cv, best[2], W / 2, 1036, size, WHITE, a)
        else:
            text(cv, s, W / 2, 1010, size, WHITE, a)

def file_card(cv, cx, cy, s, a, name="AI-OFFICE-DAY-03.md"):
    if a <= 0: return
    w, h = 300 * s, 380 * s; x, y = cx - w / 2, cy - h / 2
    path = skia.Path(); fold = 70 * s
    path.moveTo(x, y); path.lineTo(x + w - fold, y); path.lineTo(x + w, y + fold); path.lineTo(x + w, y + h); path.lineTo(x, y + h); path.close()
    cv.drawPath(path, skia.Paint(Color=skia.Color(240, 244, 248, int(255 * a)), AntiAlias=True))
    fp = skia.Path(); fp.moveTo(x + w - fold, y); fp.lineTo(x + w - fold, y + fold); fp.lineTo(x + w, y + fold); fp.close()
    cv.drawPath(fp, skia.Paint(Color=skia.Color(*TEAL, int(255 * a)), AntiAlias=True))
    for i in range(6):
        lw = (w - 80 * s) * (0.95 if i % 3 else 0.6)
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x + 40 * s, y + (130 + i * 36) * s, lw, 12 * s), 6, 6), skia.Paint(Color=skia.Color(150, 165, 180, int(255 * a)), AntiAlias=True))
    text(cv, ".md", cx, y + 100 * s, 54 * s, (20, 40, 58), a)
    text(cv, name, cx, y + h + 64 * s, 46 * s, TEAL, a)

AV = [img(A + "a/" + n + ".jpg") for n in ["manager", "trend-researcher", "channel-analyst", "script-writer", "voice-producer", "seo-thumbnails", "video-director", "quality-reviewer", "publisher-report", "growth-hacker"]]
CEO = img(A + "img/ceo-stand.png"); CHEER = img(A + "img/robot-cheer.png"); POINT = img(A + "img/robot-point.png")
DASH = img(A + "dash/office-full.png")

def cross(cv, x, y, s, a):
    p = skia.Paint(Color=skia.Color(*RED, int(255 * a)), StrokeWidth=12 * s, AntiAlias=True, StrokeCap=skia.Paint.kRound_Cap)
    cv.drawLine(x - 30 * s, y - 30 * s, x + 30 * s, y + 30 * s, p); cv.drawLine(x + 30 * s, y - 30 * s, x - 30 * s, y + 30 * s, p)

def tick(cv, x, y, s, a):
    p = skia.Paint(Color=skia.Color(*TEAL, int(255 * a)), StrokeWidth=9 * s, AntiAlias=True, StrokeCap=skia.Paint.kRound_Cap, Style=skia.Paint.kStroke_Style)
    path = skia.Path(); path.moveTo(x - 18 * s, y); path.lineTo(x - 4 * s, y + 14 * s); path.lineTo(x + 22 * s, y - 16 * s); cv.drawPath(path, p)

def hook_frame(cv, t, it):
    S = {(i["p"], i["s"]): i for i in it}
    s0, s1, s2, s3 = S[(0, 0)], S[(0, 1)], S[(0, 2)], S[(0, 3)]
    # beat 1: the whole office
    a = win(t, 0, s1["start"] - 0.1)
    if a:
        text(cv, "এক ভিডিওতে পুরো *এআই অফিস*", W / 2, 150, 92, WHITE, a)
        ca = a * ease((t - 0.2) / 0.5)
        draw_img(cv, CEO, 250, 250, 380, 580, ca)
        text(cv, "বস", 440, 870, 48, TEAL, ca)
        for k, im in enumerate(AV[1:] + ["TT", "TP"]):
            st = 1.2 + k * 0.4
            aa = a * ease((t - st) / 0.35)
            if aa <= 0: continue
            col, row = k % 6, k // 6
            sz = 160 * (0.8 + 0.2 * ease((t - st) / 0.35))
            x = 735 + col * 184 + (160 - sz) / 2; y = 330 + row * 220 + (160 - sz) / 2
            if isinstance(im, str):
                panel(cv, x, y, sz, sz, aa, BORDER, (30, 52, 72), 22); text(cv, im, x + sz / 2, y + sz / 2 + 22, 60, MUTED, aa)
            else:
                draw_img(cv, im, x, y, sz, sz, aa, 22, BORDER)
        ca2 = a * ease((t - 5.8) / 0.5)
        if ca2: text(cv, "বস + ১১ জন এজেন্ট + ড্যাশবোর্ড", 1287, 820, 48, TEAL, ca2)
    # beat 2: no code, no prompt
    a = win(t, s1["start"] - 0.05, s2["start"] - 0.1)
    if a:
        for k, (lbl, st) in enumerate([("কোড", s1["start"] + 1.6), ("প্রম্পট", s1["start"] + 3.4)]):
            aa = a * ease((t - st + 0.9) / 0.35)
            x = 560 + k * 800
            panel(cv, x - 300, 330, 600, 300, aa, RED)
            text(cv, lbl, x, 470, 110, WHITE, aa)
            text(cv, "লাগবে না", x, 575, 56, MUTED, aa)
            ca = a * ease((t - st) / 0.25)
            if ca: cross(cv, x + 230, 380, 1.2, ca)
    # beat 3: one file
    a = win(t, s2["start"] - 0.05, 99)
    if a:
        sc = 1.15 * (0.85 + 0.15 * ease((t - s2["start"]) / 0.5))
        file_card(cv, W / 2, 470, sc, a)
        ca = a * ease((t - s3["start"]) / 0.4)
        if ca: text(cv, "ফাইলটা কোথায় পাবেন, শেষে বলছি", W / 2, 860, 50, MUTED, ca)
    caption(cv, t, it)

def cta_frame(cv, t, it):
    S = {(i["p"], i["s"]): i for i in it}
    p1 = [S[(1, k)] for k in range(4)]; p2 = [S[(2, k)] for k in range(4)]; p3 = [S[(3, k)] for k in range(3)]
    # p1: what is in the file + where
    a = win(t, p1[0]["start"] - 0.3, p2[0]["start"] - 0.1)
    if a:
        text(cv, "একটা ফাইলেই *পুরো অফিস*", W / 2, 150, 84, WHITE, a)
        file_card(cv, 520, 500, 1.0, a)
        rows = ["বস (ম্যানেজার)", "১১ জন এজেন্ট", "টেস্ট রান + রিভিউয়ার", "টিকটক ডেস্ক", "এপিআই কি রাখার নিয়ম", "ড্যাশবোর্ড"]
        for k, r in enumerate(rows):
            st = p1[1]["start"] + 0.6 + k * 1.0
            aa = a * ease((t - st) / 0.3)
            if aa <= 0: continue
            y = 300 + k * 90
            tick(cv, 960, y - 14, 1.2, aa); text(cv, r, 1010, y, 50, WHITE, aa, 700, "left")
        aa = a * ease((t - p1[3]["start"] + 0.1) / 0.35)
        if aa:
            panel(cv, 960, 830, 720, 96, aa, TEAL, (16, 70, 74), 48)
            text(cv, "লিংক: প্রথম কমেন্টে", 1320, 896, 52, WHITE, aa)
    # p2: three steps
    a = win(t, p2[0]["start"] - 0.05, p3[0]["start"] - 0.1)
    if a:
        text(cv, "মাত্র ৩টা ধাপ", W / 2, 150, 84, WHITE, a)
        steps = [("১", "Claude Desktop খুলুন", "খালি ফোল্ডারে নতুন সেশন", p2[0]["start"]),
                 ("২", "ফাইলটা অ্যাটাচ করুন", "+ বাটন দিয়ে", p2[0]["start"] + 3.4),
                 ("৩", "লিখুন:", "Read this file and do everything it says", p2[0]["start"] + 5.4)]
        for k, (n, l1, l2, st) in enumerate(steps):
            aa = a * ease((t - st) / 0.35)
            if aa <= 0: continue
            y = 250 + k * 170
            panel(cv, 260, y, 1400, 140, aa)
            cv.drawCircle(340, y + 70, 44, skia.Paint(Color=skia.Color(*TEAL, int(255 * aa)), AntiAlias=True))
            text(cv, n, 340, y + 90, 56, (12, 30, 40), aa)
            text(cv, l1, 420, y + 62, 46, WHITE, aa, 700, "left")
            text(cv, l2, 420, y + 116, 38 if k < 2 else 42, TEAL if k == 2 else MUTED, aa, 600 if k < 2 else 700, "left")
        aa = a * ease((t - p2[2]["start"]) / 0.4)
        if aa:
            text(cv, "ক্লড প্রশ্ন করবে, তারপর পুরো অফিস নিজেই বানাবে", W / 2, 840, 48, WHITE, aa)
        aa = win(t, p2[3]["start"] - 0.1, p3[0]["start"] - 0.1)
        if aa:
            cv.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=skia.Color(10, 18, 28, int(200 * aa))))
            text(cv, "অফিসটা দেখুন *নিজের ল্যাপটপেই*", W / 2, 140, 72, WHITE, aa)
            dw = 1300; dh = dw * DASH.height() / DASH.width()
            draw_img(cv, DASH, (W - dw) / 2, 190, dw, min(dh, 680), aa, 16, BORDER)
    # p3: comment + follow
    a = win(t, p3[0]["start"] - 0.05, 999)
    if a:
        text(cv, "কোন কাজের জন্য এআই অফিস বানাবেন?", W / 2, 300, 78, WHITE, a)
        text(cv, "কমেন্টে লিখুন", W / 2, 400, 64, TEAL, a)
        aa = a * ease((t - p3[1]["start"]) / 0.35)
        if aa:
            for k, lbl in enumerate(["সেভ করুন", "শেয়ার করুন", "পেজ ফলো করুন"]):
                x = 560 + k * 400
                panel(cv, x - 175, 530, 350, 110, aa, TEAL, (16, 70, 74), 55)
                text(cv, lbl, x, 600, 46, WHITE, aa)
        aa = a * ease((t - p3[0]["start"] - 0.3) / 0.5)
        draw_img(cv, CHEER, 1540, 640, 300, 360, aa)
    caption(cv, t, it)

def render(name, fn, t0, t1, audio):
    items = json.load(open("vo/timing.json", encoding="utf-8"))["items"]
    it = [dict(i, start=i["start"] - t0, end=i["end"] - t0) for i in items]
    dur = t1 - t0; n = int(dur * FPS)
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-ss", str(t0), "-t", str(dur), "-i", audio, "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-shortest", name], stdin=subprocess.PIPE)
    surf = skia.Surface(W, H)
    for k in range(n):
        t = k / FPS
        cv = surf.getCanvas(); background(cv); fn(cv, t, it)
        ff.stdin.write(surf.makeImageSnapshot().tobytes())
    ff.stdin.close(); ff.wait()

if __name__ == "__main__":
    T = json.load(open("vo/timing.json", encoding="utf-8"))
    items = T["items"]
    hook_end = [i for i in items if i["p"] == 0][-1]["end"] + 0.7
    cta_start = [i for i in items if i["p"] == 1][0]["start"] - 0.5
    which = sys.argv[1] if len(sys.argv) > 1 else "both"
    if which in ("hook", "both"): render("hook.mp4", hook_frame, 0, hook_end, "vo/voice.wav")
    if which in ("cta", "both"): render("cta.mp4", cta_frame, cta_start, T["total"] + 0.8, "vo/voice.wav")
    print("ok", hook_end, cta_start)

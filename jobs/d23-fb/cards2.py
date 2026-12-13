"""v2 animated scenes: hook2.mp4, reassure.mp4, cta2.mp4 (voice vo2/)."""
import json, math, subprocess, sys
import numpy as np, skia
from cards import (W, H, FPS, WHITE, TEAL, MUTED, RED, PANEL, BORDER, A, text, width, ease, win, img, draw_img,
                   panel, background, caption, file_card, cross, tick, AV, CEO, CHEER, POINT, DASH)

GOLD = (246, 196, 83)
I = A + "img/"
SHOCK, NERV, THUMB, WAVE, LOVE = [img(I + f"robot-{n}.png") for n in ["shock", "nervous", "thumb", "wave", "love"]]
WALK = [img(I + "ceo-walk1.png"), img(I + "ceo-walk2.png")]
CLAUDE = img("rec/claude_still.png")
MONO = skia.Typeface("Consolas") if sys.platform == "win32" else skia.Typeface("DejaVu Sans Mono")

def back(t):  # ease-out-back
    t = max(0.0, min(1.0, t)); c = 1.70158
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2

def pop(t, st, d=0.45): return back((t - st) / d)

def ring(cv, x, y, t, st, dur=1.6):
    if t < st or t > st + dur: return
    k = (t - st)
    for j in range(2):
        ph = ((k * 1.4) + j * 0.5) % 1.0
        r = 26 + ph * 46
        cv.drawCircle(x, y, r, skia.Paint(Color=skia.Color(*GOLD, int(255 * (1 - ph))), Style=skia.Paint.kStroke_Style, StrokeWidth=6, AntiAlias=True))
    cv.drawCircle(x, y, 14, skia.Paint(Color=skia.Color(*GOLD, 200), AntiAlias=True))

def pill(cv, s, x, y, size, fill, fg=WHITE, a=1.0, sc=1.0):
    if a <= 0: return
    w = width(s, size) + size * 1.2; h = size * 1.6
    cv.save(); cv.translate(x, y); cv.scale(sc, sc)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), h / 2, h / 2), skia.Paint(Color=skia.Color(*fill, int(240 * a)), AntiAlias=True))
    text(cv, s, 0, size * 0.36, size, fg, a)
    cv.restore()

def peek(cv, im, t, st, side="right", y=640, size=330, a=1.0):
    """robot slides in from the edge and bobs"""
    k = ease((t - st) / 0.5)
    if k <= 0: return
    bob = math.sin(t * 5) * 8
    w, h = size, size * im.height() / im.width()
    x = W - w * k + 20 if side == "right" else -w + w * k - 20
    draw_img(cv, im, x, y + bob, w, h, a)

def strike(cv, x0, y0, x1, y1, k, a):
    if k <= 0: return
    p = skia.Paint(Color=skia.Color(*RED, int(255 * a)), StrokeWidth=18, AntiAlias=True, StrokeCap=skia.Paint.kRound_Cap)
    cv.drawLine(x0, y0, x0 + (x1 - x0) * k, y0 + (y1 - y0) * k, p)

def glow(cv, x, y, r, t, a):
    ph = 0.5 + 0.5 * math.sin(t * 4)
    cv.drawCircle(x, y, r * (1 + 0.08 * ph), skia.Paint(Color=skia.Color(*TEAL, int(70 * a * (0.6 + 0.4 * ph))), AntiAlias=True,
                                                         MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 40)))

# ---------------- hook ----------------
def hook2(cv, t, it):
    S = {(i["p"], i["s"]): i for i in it}
    s1, s2, s3 = S[(0, 1)], S[(0, 2)], S[(0, 3)]
    a = win(t, 0, s1["start"] - 0.1)
    if a:
        k = pop(t, 0.1, 0.5)
        cv.save(); cv.translate(W / 2, 150); cv.scale(k, k); text(cv, "এক ভিডিওতে পুরো *এআই অফিস*", 0, 0, 92, WHITE, a); cv.restore()
        # boss walks in
        wk = ease((t - 0.2) / 1.2)
        x = -400 + (250 + 400) * wk
        im = WALK[int(t * 6) % 2] if wk < 1 else CEO
        draw_img(cv, im, x, 250 + (math.sin(t * 12) * 6 if wk < 1 else 0), 380, 580, a)
        if wk >= 1: pill(cv, "বস", 440, 880, 44, (16, 70, 74), WHITE, a, pop(t, 1.4))
        for k2, im2 in enumerate(AV[1:] + ["TT", "TP"]):
            st = 1.5 + k2 * 0.42
            sc = pop(t, st, 0.4)
            if sc <= 0: continue
            col, row = k2 % 6, k2 // 6
            cx = 735 + col * 184 + 80; cy = 330 + row * 220 + 80
            cv.save(); cv.translate(cx, cy); cv.scale(sc, sc)
            if isinstance(im2, str):
                panel(cv, -80, -80, 160, 160, a, BORDER, (30, 52, 72), 22); text(cv, im2, 0, 22, 60, MUTED, a)
            else:
                draw_img(cv, im2, -80, -80, 160, 160, a, 22, BORDER)
            cv.restore()
        k3 = pop(t, 6.2)
        if k3 > 0:
            cv.save(); cv.translate(1287, 820); cv.scale(k3, k3); text(cv, "বস + ১১ জন এজেন্ট + ড্যাশবোর্ড", 0, 0, 50, TEAL, a); cv.restore()
        peek(cv, POINT, t, 5.0, "right", 600, 300, a)
    a = win(t, s1["start"] - 0.05, s2["start"] - 0.1)
    if a:
        for k2, (lbl, st) in enumerate([("কোড", s1["start"] + 1.6), ("প্রম্পট", s1["start"] + 3.4)]):
            sl = ease((t - s1["start"] + 0.05 - k2 * 0.25) / 0.45)
            x = 560 + k2 * 800 + (1 - sl) * (-900 if k2 == 0 else 900)
            panel(cv, x - 300, 330, 600, 300, a, RED)
            text(cv, lbl, x, 470, 110, WHITE, a)
            text(cv, "লাগবে না", x, 575, 56, MUTED, a * ease((t - st) / 0.3))
            strike(cv, x - 250, 380, x + 250, 590, ease((t - st + 0.5) / 0.35), a)
        peek(cv, SHOCK, t, s1["start"] + 0.3, "left", 640, 300, a)
    a = win(t, s2["start"] - 0.05, 99)
    if a:
        dk = back((t - s2["start"]) / 0.6)
        y = -300 + (470 + 300) * dk
        glow(cv, W / 2, 480, 260, t, a * ease((t - s2["start"] - 0.4) / 0.4))
        file_card(cv, W / 2, y, 1.15, a)
        k4 = pop(t, s3["start"])
        if k4 > 0:
            cv.save(); cv.translate(W / 2, 880); cv.scale(k4, k4); text(cv, "ফাইলটা কীভাবে পাবেন, *শেষে বলছি*", 0, 0, 54, WHITE, a); cv.restore()
        peek(cv, LOVE, t, s2["start"] + 0.5, "right", 600, 300, a)
    caption(cv, t, it)

# ---------------- reassure ----------------
JUNK = ["$ git clone https://github.com/... agents.git", "Cloning into 'vendor/agents'... done.", "> cp agents/*.md .claude/agents/",
        "grep -rn \"tools:\" .claude/agents | wc -l", "  32 files changed, 1840 insertions(+)", "{ \"model\": \"sonnet\", \"tools\": [\"Read\",\"Write\"] }",
        "npm i -g hyperframes@latest", "added 214 packages in 9s", "python scripts/check.py --all", "OK  trend-researcher.md", "OK  script-writer.md",
        "OK  quality-reviewer.md", "WARN api key missing -> [setup needed]", "git commit -m \"office: hire team\"", "[master 3f9a2c1] office: hire team"]

def terminal(cv, x, y, w, h, t, a):
    panel(cv, x, y, w, h, a, (60, 80, 100), (8, 14, 20), 18)
    for k, c in enumerate([(248, 113, 113), (246, 196, 83), (94, 234, 212)]):
        cv.drawCircle(x + 30 + k * 28, y + 28, 9, skia.Paint(Color=skia.Color(*c, int(255 * a)), AntiAlias=True))
    f = skia.Font(MONO, 26)
    off = (t * 2.2) % len(JUNK)
    cv.save(); cv.clipRect(skia.Rect.MakeXYWH(x + 10, y + 56, w - 20, h - 66))
    for r in range(14):
        line = JUNK[int(off + r) % len(JUNK)]
        yy = y + 96 + r * 38 - (off % 1) * 38
        col = (94, 234, 212) if line.startswith(("$", ">")) else (170, 185, 200)
        cv.drawString(line, x + 30, yy, f, skia.Paint(Color=skia.Color(*col, int(255 * a)), AntiAlias=True))
    cv.restore()

def reassure(cv, t, it):
    S = {(i["p"], i["s"]): i for i in it}
    p = [S[(1, k)] for k in range(4)]
    a = win(t, 0, p[1]["start"] - 0.1)
    if a:
        draw_img(cv, WAVE, W / 2 - 200, 240 + math.sin(t * 4) * 10, 400, 480 * WAVE.height() / WAVE.width() * 400 / 480, a * ease(t / 0.4))
        k = pop(t, 0.3)
        if k > 0:
            cv.save(); cv.translate(W / 2, 170); cv.scale(k, k); text(cv, "একটা কথা *আগেই বলে রাখি*", 0, 0, 84, WHITE, a); cv.restore()
    t1, t2, t3 = p[1]["start"], p[2]["start"], p[3]["start"]
    a = win(t, t1 - 0.05, t3 + 0.6)
    if a:
        tk = pop(t, t1, 0.5)
        blur = ease((t - t2) / 0.8) * 14
        shrink = ease((t - t3 + 0.3) / 0.7)
        cv.save()
        cx, cy = 780, 470
        sc = tk * (1 - 0.6 * shrink)
        cv.translate(cx, cy); cv.scale(sc, sc); cv.translate(-cx, -cy)
        if blur > 0.3:
            cv.saveLayer(None, skia.Paint(ImageFilter=skia.ImageFilters.Blur(blur, blur)))
        terminal(cv, 280, 190, 1000, 560, t, a * (1 - shrink))
        if blur > 0.3: cv.restore()
        cv.restore()
        if t < t2 + 0.2:
            peek(cv, SHOCK, t, t1 + 0.2, "right", 560, 360, a)
        k = pop(t, t1 + 1.6, 0.4)
        if k > 0 and t < t2 + 0.3:
            cv.save(); cv.translate(1530, 300); cv.rotate(-6); cv.scale(k, k)
            panel(cv, -270, -70, 540, 130, a, (255, 255, 255), (200, 40, 50), 20)
            text(cv, "ভয় পাবেন না!", 0, 24, 70, WHITE, a); cv.restore()
        if t >= t2:
            k = pop(t, t2 + 0.6)
            if k > 0:
                cv.save(); cv.translate(1500, 330); cv.scale(k, k)
                text(cv, "এগুলো আপনাকে", 0, -40, 58, WHITE, a); text(cv, "*দেখতে হবে না*", 0, 40, 66, WHITE, a); cv.restore()
            k = pop(t, t2 + 2.6)
            if k > 0:
                cv.save(); cv.translate(1500, 500); cv.scale(k, k)
                tick(cv, -230, -14, 1.5, a); text(cv, "আমি আগেই করে রেখেছি", 30, 0, 46, TEAL, a); cv.restore()
    a = win(t, t3 - 0.2, 99)
    if a:
        k = back((t - t3) / 0.6)
        if k > 0:
            w = 1100 * k; h = w * CLAUDE.height() / CLAUDE.width()
            x, y = 560 - w / 2 + 230, 470 - h / 2 - 20
            draw_img(cv, CLAUDE, x, y, w, h, a, 16, (90, 110, 130))
            pill(cv, "Claude Desktop", x + w / 2, y - 34, 40, (217, 119, 87), WHITE, a)
        fk = ease((t - t3 - 1.6) / 0.7)
        if fk > 0:
            file_card(cv, 1500 + (790 - 1500) * fk, 360 + (760 - 360) * fk, 0.6 - 0.3 * fk, a)
        k2 = pop(t, t3 + 2.4)
        if k2 > 0:
            cv.save(); cv.translate(1560, 300); cv.scale(k2, k2)
            text(cv, "শুধু Claude Desktop", 0, 0, 52, WHITE, a); text(cv, "+ *ফাইলটা*", 0, 74, 60, WHITE, a); cv.restore()
        peek(cv, THUMB, t, t3 + 0.8, "right", 600, 300, a)
    caption(cv, t, it)

# ---------------- CTA with the real Claude Desktop recording ----------------
class Rec:
    def __init__(self, path, w=1300, h=854):
        self.w, self.h = w, h; self.n = -1; self.p = None; self.path = path; self.img = None
    def frame(self, k):
        if self.p is None:
            k0 = max(0, k)
            self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{k0 / FPS:.4f}", "-i", self.path, "-f", "rawvideo", "-pix_fmt", "rgba", "-"], stdout=subprocess.PIPE)
            self.n = k0 - 1
        while self.n < k:
            buf = self.p.stdout.read(self.w * self.h * 4)
            if len(buf) < self.w * self.h * 4: break
            self.n += 1
            arr = np.frombuffer(buf, np.uint8).reshape(self.h, self.w, 4)
            self.img = skia.Image.fromarray(arr, colorType=skia.kRGBA_8888_ColorType)
        return self.img
REC = Rec("rec/rec_cut.mp4")
RX, RY, RS = 310, 96, 1.0  # window position (clip already 1300x854)

def cta2(cv, t, it):
    S = {(i["p"], i["s"]): i for i in it}
    p2 = [S[(2, k)] for k in range(3)]; p3 = [S[(3, k)] for k in range(7)]; p4 = [S[(4, k)] for k in range(5)]
    # p2: file contents
    a = win(t, p2[0]["start"] - 0.4, p3[0]["start"] - 0.5)
    if a:
        k = pop(t, p2[0]["start"] - 0.3)
        cv.save(); cv.translate(W / 2, 150); cv.scale(k, k); text(cv, "একটা ফাইলেই *পুরো অফিস*", 0, 0, 84, WHITE, a); cv.restore()
        glow(cv, 520, 480, 230, t, a)
        dk = back((t - p2[0]["start"]) / 0.6)
        file_card(cv, 520, -300 + 800 * dk, 1.0, a)
        rows = ["বস (ম্যানেজার)", "১১ জন এজেন্ট", "টেস্ট রান + রিভিউয়ার", "টিকটক ডেস্ক", "এপিআই কি রাখার নিয়ম", "ড্যাশবোর্ড"]
        for k2, r in enumerate(rows):
            st = p2[1]["start"] + 0.9 + k2 * 1.05
            sl = ease((t - st) / 0.35)
            if sl <= 0: continue
            y = 300 + k2 * 92; x = 960 + (1 - sl) * 600
            tick(cv, x, y - 14, 1.2 * pop(t, st + 0.1, 0.3), a); text(cv, r, x + 50, y, 50, WHITE, a * sl, 700, "left")
        peek(cv, POINT, t, p2[1]["start"], "right", 640, 260, a)
    # p3: recording
    w0 = p3[0]["start"] - 0.45
    a = win(t, w0 - 0.05, p4[0]["start"] - 0.45, 0.3)
    if a:
        lt = t - w0
        fr = REC.frame(int(lt * FPS))
        b1 = p3[1]["start"] - 0.2 - w0; b2 = p3[2]["start"] - 0.2 - w0; b3 = p3[3]["start"] - 0.2 - w0; b4 = p3[4]["start"] - 0.2 - w0
        FULL = (0, 0, 1300, 854)
        def R(cx, cy, w):
            h = w * 854 / 1300; x = min(max(cx - w / 2, 0), 1300 - w); y = min(max(cy - h / 2, 0), 854 - h); return (x, y, w, h)
        keys = [(0, FULL), (b1 + 0.1, R(574, 330, 640)), (b2 - 0.15, R(400, 700, 700)), (b2 + 1.3, FULL),
                (b3 - 0.1, R(640, 760, 900)), (b4 + 0.6, R(650, 760, 900)), (b4 + 1.4, FULL)]
        cam = FULL
        for (ta, ra), (tb, rb) in zip(keys, keys[1:] + [(999, keys[-1][1])]):
            if lt >= ta:
                e = ease((lt - ta) / 0.6) if lt < ta + 0.6 else 1.0
                prev = ra
                cam = tuple(pa + (pb - pa) * e for pa, pb in zip(prevcam, ra)) if False else ra
        # smooth: interpolate from previous key rect
        cam = FULL
        for j in range(len(keys)):
            ta, ra = keys[j]
            if lt >= ta:
                pr = keys[j - 1][1] if j else FULL
                e = ease((lt - ta) / 0.6)
                cam = tuple(pa + (pb - pa) * e for pa, pb in zip(pr, ra))
        WX, WY, WW, WH = 340, 100, 1240, 815
        k = back(lt / 0.6)
        cv.save(); cx, cy = WX + WW / 2, WY + WH / 2; cv.translate(cx, cy); cv.scale(0.6 + 0.4 * k, 0.6 + 0.4 * k); cv.translate(-cx, -cy)
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(WX - 8, WY - 8, WW + 16, WH + 16), 22, 22), skia.Paint(Color=skia.Color(0, 0, 0, int(150 * a)), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 24)))
        if fr is not None:
            cv.save(); dst = skia.Rect.MakeXYWH(WX, WY, WW, WH); cv.clipRRect(skia.RRect.MakeRectXY(dst, 14, 14), True)
            p = skia.Paint(AntiAlias=True); p.setAlphaf(a)
            cv.drawImageRect(fr, skia.Rect.MakeXYWH(*cam), dst, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kNone), p, skia.Canvas.kFast_SrcRectConstraint)
            cv.restore()
            cv.drawRRect(skia.RRect.MakeRectXY(dst, 14, 14), skia.Paint(Color=skia.Color(90, 110, 130, int(255 * a)), Style=skia.Paint.kStroke_Style, StrokeWidth=4, AntiAlias=True))
        cv.restore()
        def M(x, y): return (WX + (x - cam[0]) / cam[2] * WW, WY + (y - cam[1]) / cam[3] * WH)
        if lt < b1:
            k2 = pop(lt, 0.2)
            if k2 > 0:
                cv.save(); cv.translate(WX + WW / 2, WY + 600); cv.scale(k2, k2)
                panel(cv, -520, -80, 1040, 130, a, TEAL, (10, 40, 50), 30); text(cv, "এবার দেখুন *কীভাবে বানাবেন*", 0, 20, 64, WHITE, a); cv.restore()
        steps = [(b1, b2, "১", "নতুন সেশন খুলে ফোল্ডার বেছে নিন"), (b2, b3, "২", "+ চাপুন → Add files → ফাইলটা"),
                 (b3, b4, "৩", "লিখুন: do everything whatever it says"), (b4, 99, "৪", "এন্টার চাপুন, ব্যস!")]
        for s0, s1_, n, lbl in steps:
            if s0 <= lt < s1_:
                k3 = pop(lt, s0, 0.4)
                cv.save(); cv.translate(WX + 30, WY + 60); cv.scale(k3, k3)
                ww = width(lbl, 44) + 150
                cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(0, -40, ww, 84), 42, 42), skia.Paint(Color=skia.Color(217, 119, 87, int(245 * a)), AntiAlias=True))
                cv.drawCircle(42, 2, 30, skia.Paint(Color=skia.Color(255, 255, 255, int(255 * a)), AntiAlias=True))
                text(cv, n, 42, 18, 40, (217, 119, 87), a); text(cv, lbl, 90, 16, 44, WHITE, a, 700, "left"); cv.restore()
        ring(cv, *M(574, 374), lt, b1 + 0.6, 3.4)            # folder
        ring(cv, *M(268, 824), lt, b2 - 0.1, 0.9)            # +
        ring(cv, *M(362, 660), lt, b2 + 0.6, 0.8)            # Add files
        ring(cv, *M(1012, 824), lt, b4 + 0.1, 1.0)           # Enter
        # dashboard payoff
        da = win(t, p3[6]["start"] - 0.3, 999, 0.4)
        if da:
            cv.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=skia.Color(10, 18, 28, int(210 * da))))
            k4 = back((t - p3[6]["start"] + 0.3) / 0.6)
            dw = 1300 * (0.7 + 0.3 * k4); dh = dw * DASH.height() / DASH.width()
            text(cv, "অফিসটা দেখুন *নিজের ল্যাপটপেই*", W / 2, 130, 72, WHITE, da)
            draw_img(cv, DASH, (W - dw) / 2, 175, dw, min(dh, 700), da, 16, BORDER)
            peek(cv, CHEER, t, p3[6]["start"], "right", 620, 280, da)
    # p4: comment "অফিস" -> inbox
    a = win(t, p4[0]["start"] - 0.45, 999, 0.3)
    if a:
        q0, q1, q2, q3 = p4[0]["start"], p4[1]["start"], p4[2]["start"], p4[3]["start"]
        if t < q2 - 0.1:
            k = pop(t, q0 - 0.4)
            cv.save(); cv.translate(W / 2, 150); cv.scale(k, k); text(cv, "ফাইলটা পেতে কমেন্টে লিখুন *অফিস*", 0, 0, 78, WHITE, a); cv.restore()
            # comment box
            bk = pop(t, q0)
            cv.save(); cv.translate(700, 430); cv.scale(bk, bk)
            cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-520, -70, 1040, 140), 70, 70), skia.Paint(Color=skia.Color(240, 242, 245, int(255 * a)), AntiAlias=True))
            cv.drawCircle(-440, 0, 46, skia.Paint(Color=skia.Color(94, 234, 212, int(255 * a)), AntiAlias=True))
            word = "অফিস"; nch = int(max(0, min(1, (t - q0 - 0.9) / 0.8)) * len(word) + 0.001)
            typed = word[:nch] if nch < len(word) else word
            if t > q0 + 0.9:
                text(cv, typed, -360, 22, 64, (20, 30, 40), a, 700, "left")
                if int(t * 3) % 2 == 0 and t < q0 + 2.0: cv.drawRect(skia.Rect.MakeXYWH(-360 + width(typed, 64) + 6, -30, 5, 66), skia.Paint(Color=skia.Color(20, 30, 40, int(255 * a))))
            else:
                text(cv, "একটা কমেন্ট লিখুন...", -360, 20, 48, (140, 150, 160), a, 600, "left")
            sk = ease((t - q0 - 2.0) / 0.2)
            cv.drawCircle(440, 0, 46, skia.Paint(Color=skia.Color(24, 119, 242, int(255 * a * (0.5 + 0.5 * sk))), AntiAlias=True))
            text(cv, "➤" if False else ">", 444, 22, 60, WHITE, a)
            cv.restore()
            ring(cv, 700 + 440, 430, t, q0 + 1.9, 0.8)
            # inbox flight
            fk = ease((t - q1) / 0.9)
            if fk > 0:
                x = 700 + (1460 - 700) * fk; y = 560 + (720 - 560) * fk - math.sin(fk * math.pi) * 220
                file_card(cv, x, y, 0.45, a)
            ik = pop(t, q1 - 0.3)
            if ik > 0:
                cv.save(); cv.translate(1460, 720); cv.scale(ik, ik)
                cv.drawCircle(0, 0, 120, skia.Paint(Color=skia.Color(24, 119, 242, int(255 * a)), AntiAlias=True))
                text(cv, "ইনবক্স", 0, 18, 50, WHITE, a); cv.restore()
                if t > q1 + 0.9:
                    bk2 = pop(t, q1 + 0.9, 0.3)
                    cv.save(); cv.translate(1560, 620); cv.scale(bk2, bk2)
                    cv.drawCircle(0, 0, 38, skia.Paint(Color=skia.Color(*RED, int(255 * a)), AntiAlias=True)); text(cv, "১", 0, 16, 46, WHITE, a); cv.restore()
                    k5 = pop(t, q1 + 1.2)
                    cv.save(); cv.translate(700, 720); cv.scale(k5, k5); text(cv, "সাথে সাথে *ইনবক্সে* পাঠিয়ে দেবো", 0, 0, 56, WHITE, a); cv.restore()
        else:
            k = pop(t, q2 - 0.1)
            cv.save(); cv.translate(W / 2, 300); cv.scale(k, k)
            text(cv, "কোন কাজের জন্য এআই অফিস বানাবেন?", 0, 0, 76, WHITE, a); text(cv, "কমেন্টে লিখুন", 0, 100, 64, TEAL, a); cv.restore()
            for k2, lbl in enumerate(["সেভ করুন", "শেয়ার করুন", "পেজ ফলো করুন"]):
                sc = pop(t, q3 + k2 * 0.6, 0.4)
                if sc <= 0: continue
                x = 560 + k2 * 400
                cv.save(); cv.translate(x, 585); cv.scale(sc, sc)
                panel(cv, -175, -55, 350, 110, a, TEAL, (16, 70, 74), 55); text(cv, lbl, 0, 16, 46, WHITE, a); cv.restore()
            peek(cv, CHEER, t, q2, "right", 640, 300, a)
            sa = ease((t - p4[4]["start"] + 0.1) / 0.4)
            if sa > 0: text(cv, "আসসালামু আলাইকুম", W / 2, 820, 64, GOLD, a * sa)
    caption(cv, t, it)

CAP = {(3, 3): "তারপর লিখুন: do everything whatever it says, and build everything"}

def render(name, fn, t0, t1, f0=None, f1=None):
    items = json.load(open("vo2/timing.json", encoding="utf-8"))["items"]
    it = [dict(i, start=i["start"] - t0, end=i["end"] - t0, **({"cap": CAP[(i["p"], i["s"])]} if (i["p"], i["s"]) in CAP else {})) for i in items]
    dur = t1 - t0; n = int(round(dur * FPS))
    if f0 is None:
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                               "-ss", f"{t0:.3f}", "-t", f"{dur:.3f}", "-i", "vo2/voice.wav", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
                               "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", name], stdin=subprocess.PIPE)
        rng = range(n)
    else:  # video-only chunk for parallel cloud render
        pf = "bgra"  # skia N32 is BGRA on both Windows and Linux x86
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", pf, "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                               "-c:v", "libx264", "-crf", "18", "-preset", "fast", "-pix_fmt", "yuv420p", name], stdin=subprocess.PIPE)
        rng = range(f0, min(f1, n))
    surf = skia.Surface(W, H)
    for k in rng:
        t = k / FPS
        cv = surf.getCanvas(); cv.clear(skia.ColorBLACK); background(cv); fn(cv, t, it)
        ff.stdin.write(surf.makeImageSnapshot().tobytes())
    ff.stdin.close(); ff.wait()

def make_tag():
    surf = skia.Surface(W, H); cv = surf.getCanvas(); cv.clear(skia.ColorTRANSPARENT)
    lbl = "এটা Claude নিজে করছে, আপনাকে করতে হবে না"; w = width(lbl, 40) + 120
    x = W - 40 - w; y = 40
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, 76), 38, 38), skia.Paint(Color=skia.Color(217, 119, 87, 245), AntiAlias=True))
    tick(cv, x + 46, y + 36, 1.1, 1.0)
    cv.drawCircle(x + 46, y + 38, 26, skia.Paint(Color=skia.Color(255, 255, 255, 60), AntiAlias=True))
    text(cv, lbl, x + 86, y + 52, 40, WHITE, 1.0, 700, "left")
    surf.makeImageSnapshot().save("tag_claude.png")

if __name__ == "__main__":
    T = json.load(open("vo2/timing.json", encoding="utf-8")); its = T["items"]
    first = lambda p: [i for i in its if i["p"] == p][0]["start"] - 0.45
    B = [0, first(1), first(2), T["total"] + 0.8]
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    if which == "tag": make_tag(); sys.exit()
    if which == "frames":  # frame counts per scene, for the cloud job planner
        print(json.dumps({"hook": round((B[1] - B[0]) * FPS), "re": round((B[2] - B[1]) * FPS), "cta": round((B[3] - B[2]) * FPS)})); sys.exit()
    if which == "chunk":  # chunk <scene> <f0> <f1> <out>
        sc, f0, f1, out = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
        fn, t0, t1 = {"hook": (hook2, B[0], B[1]), "re": (reassure, B[1], B[2]), "cta": (cta2, B[2], B[3])}[sc]
        render(out, fn, t0, t1, f0, f1); sys.exit()
    if which.startswith("still"):  # still:<scene>:<t>
        _, sc, tt = which.split(":"); fn, t0 = {"hook": (hook2, B[0]), "re": (reassure, B[1]), "cta": (cta2, B[2])}[sc]
        items = [dict(i, start=i["start"] - t0, end=i["end"] - t0) for i in its]
        surf = skia.Surface(W, H); cv = surf.getCanvas(); background(cv)
        if sc == "cta":
            for k in range(int(float(tt) * FPS) + 1): pass
        fn(cv, float(tt), items); surf.makeImageSnapshot().save(f"st_{sc}_{tt}.png"); sys.exit()
    if which in ("hook", "all"): render("hook2.mp4", hook2, B[0], B[1])
    if which in ("re", "all"): render("reassure.mp4", reassure, B[1], B[2])
    if which in ("cta", "all"): render("cta2.mp4", cta2, B[2], B[3])
    print("ok", B)

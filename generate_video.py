#!/usr/bin/env python3
"""Generate the Astral Age Sprint entry video (procedural, end to end).

A 45-second vertical 1080x1920 MP4, H.264 + AAC: one continuous shot.
A hooded traveller stands on a ridge under a living 80s New Age sky —
indigo, magenta and cyan nebulae, a starfield that streams past as the
camera pushes in, and a golden portal that opens and pulls the viewer in
(the astral journey moment), with the traveller still there, reaching for
the light, in the final frames. Everything is drawn in code: no stock
footage, no borrowed art or music, no real people. The soundtrack is a
synthesised ambient pad with chimes, also generated here.

Outputs (in this directory): video.mp4, keyframes.jpg (exact commands from
the bounty RULES.txt), still-*.png (intermediates, not for the repo).
"""
import math
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
DUR = 45.0
FPS = 24
NFRAMES = int(DUR * FPS)
RW, RH = 720, 1280          # render resolution; ffmpeg upscales to 1080x1920
OUT_W, OUT_H = 1080, 1920
SR = 44100

rng = np.random.default_rng(20261208)


# ---------------------------------------------------------------- nebula
def _blob(shape, cy, cx, sy, sx):
    yy, xx = np.mgrid[0:shape[0], 0:shape[1]].astype(np.float32)
    return np.exp(-(((yy - cy) / sy) ** 2 + ((xx - cx) / sx) ** 2))


def build_nebula():
    """A tall nebula (extra height so it can drift vertically without a seam)."""
    H = RH + 240
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    xx = np.linspace(0, 1, RW, dtype=np.float32)[None, :]
    base = np.zeros((H, RW, 3), dtype=np.float32)
    # vertical gradient: deep indigo top -> violet -> magenta dusk at bottom
    top = np.array([0.030, 0.015, 0.10], dtype=np.float32)
    mid = np.array([0.10, 0.02, 0.22], dtype=np.float32)
    bot = np.array([0.22, 0.03, 0.16], dtype=np.float32)
    grad = np.where(yy < 0.55,
                    top + (mid - top) * (yy / 0.55),
                    mid + (bot - mid) * ((yy - 0.55) / 0.45))
    base += grad[:, None, :]  # grad is (H,3) -> (H,1,3), broadcasts across width
    blobs = [
        (_blob((H, RW), H * 0.22, RW * 0.78, 260, 300), (0.55, 0.10, 0.55)),  # magenta
        (_blob((H, RW), H * 0.45, RW * 0.15, 300, 260), (0.05, 0.55, 0.75)),  # cyan
        (_blob((H, RW), H * 0.68, RW * 0.70, 320, 340), (0.45, 0.12, 0.60)),  # violet
        (_blob((H, RW), H * 0.85, RW * 0.30, 260, 300), (0.65, 0.20, 0.25)),  # rose
    ]
    for b, col in blobs:
        for c in range(3):
            base[:, :, c] += b * col[c] * 0.55
    return np.clip(base, 0, 1)


# ---------------------------------------------------------------- stars
class Starfield:
    def __init__(self, n=1400):
        self.n = n
        self.x = rng.uniform(-1.1, 1.1, n)
        self.y = rng.uniform(-1.3, 1.3, n)
        self.z = rng.uniform(0.15, 1.0, n)
        self.r = rng.uniform(0.6, 2.6, n)
        self.tw = rng.uniform(0, 2 * math.pi, n)
        self.tint = rng.choice(
            [0, 1, 2, 3], n, p=[0.55, 0.15, 0.15, 0.15])  # white/cyan/magenta/gold

    def draw(self, img, speed, t, cx, cy):
        d = ImageDraw.Draw(img)
        self.z -= speed
        gone = self.z < 0.12
        if gone.any():
            self.z[gone] = rng.uniform(0.85, 1.0, gone.sum())
            self.x[gone] = rng.uniform(-1.1, 1.1, gone.sum())
            self.y[gone] = rng.uniform(-1.3, 1.3, gone.sum())
        f = 620.0
        sx = cx + self.x / self.z * f * 0.55
        sy = cy + self.y / self.z * f * 0.55
        bright = np.clip(1.15 - self.z, 0.15, 1.0)
        tw = 0.75 + 0.25 * np.sin(t * 2.0 + self.tw)
        cols = [(255, 255, 255), (120, 230, 255), (255, 120, 220), (255, 210, 130)]
        for i in range(self.n):
            px, py = sx[i], sy[i]
            if px < -4 or px > RW + 4 or py < -4 or py > RH + 4:
                continue
            rr = self.r[i] * (0.6 + 0.9 * (1.0 - self.z[i]))
            a = int(235 * bright[i] * tw[i])
            col = cols[int(self.tint[i])]
            d.ellipse([px - rr, py - rr, px + rr, py + rr],
                      fill=col + (a,))
            if rr > 1.8 and a > 150:  # sparkle cross on the brightest stars
                L = rr * 2.6
                d.line([px - L, py, px + L, py], fill=col + (90,), width=1)
                d.line([px, py - L, px, py + L], fill=col + (90,), width=1)


# ---------------------------------------------------------------- traveller
def build_traveller():
    """Hooded traveller silhouette with a small glowing orb, RGBA, ~340x560."""
    W, H = 360, 580
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx = W // 2
    # cloak: tapered robe from shoulders to a pooling hem
    d.polygon([(cx - 62, 190), (cx + 62, 190), (cx + 118, H - 30),
               (cx + 150, H - 6), (cx - 150, H - 6), (cx - 118, H - 30)],
              fill=(8, 6, 18, 255))
    # shoulders / torso
    d.ellipse([cx - 66, 150, cx + 66, 250], fill=(8, 6, 18, 255))
    # hood: rounded head with a point
    d.polygon([(cx - 46, 120), (cx, 18), (cx + 46, 120)], fill=(8, 6, 18, 255))
    d.ellipse([cx - 44, 62, cx + 44, 150], fill=(8, 6, 18, 255))
    # face shadow (a darker hollow under the hood)
    d.ellipse([cx - 24, 92, cx + 24, 140], fill=(2, 2, 8, 255))
    # raised arm holding a small glowing orb (the light it carries)
    d.line([cx + 40, 210, cx + 118, 150], fill=(8, 6, 18, 255), width=26)
    d.ellipse([cx + 100, 118, cx + 140, 158], fill=(255, 214, 130, 255))
    # rim light: cyan on the left edge, magenta on the right
    rim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rim)
    rd.line([cx - 62, 190, cx - 118, H - 30], fill=(90, 220, 255, 200), width=3)
    rd.line([cx - 44, 70, cx - 46, 120], fill=(90, 220, 255, 200), width=3)
    rd.line([cx + 62, 190, cx + 118, H - 30], fill=(255, 90, 200, 200), width=3)
    rd.line([cx + 44, 70, cx + 46, 120], fill=(255, 90, 200, 200), width=3)
    img = Image.alpha_composite(img, rim)
    return img


def build_portal_glow():
    yy, xx = np.mgrid[0:RH, 0:RW].astype(np.float32)
    dx = (xx - RW * 0.5) / (RW * 0.5)
    dy = (yy - RH * 0.42) / (RH * 0.42)
    r = np.sqrt(dx * dx + dy * dy)
    return np.clip(1.0 - r, 0, 1) ** 2.2


# ---------------------------------------------------------------- audio
def build_audio(path):
    t = np.arange(int(DUR * SR), dtype=np.float32) / SR
    # slow ambient pad: Cmaj9-ish chord with slow swells
    freqs = [130.81, 164.81, 196.00, 246.94, 293.66]  # C3 E3 G3 B3 D4
    sig = np.zeros_like(t)
    for i, f in enumerate(freqs):
        lfo = 0.5 + 0.5 * np.sin(2 * np.pi * (0.05 + 0.02 * i) * t + i)
        sig += (0.16 * lfo) * np.sin(2 * np.pi * f * t)
        sig += (0.05 * lfo) * np.sin(2 * np.pi * f * 2.0 * t + 0.7)
    # gentle chime arpeggio, one note every ~3 s
    notes = [523.25, 659.25, 783.99, 1046.50, 880.00, 783.99, 659.25, 587.33]
    for k, f in enumerate(notes):
        start = 4.0 + k * 5.0
        idx = (t >= start) & (t < start + 4.0)
        env = np.exp(-(t[idx] - start) * 1.1) * np.minimum(1.0, (t[idx] - start) * 40)
        sig[idx] += 0.12 * env * np.sin(2 * np.pi * f * (t[idx] - start))
    # master fade in/out
    fade = np.minimum(1.0, t / 3.0) * np.minimum(1.0, (DUR - t) / 4.0)
    sig = sig * fade
    sig = np.clip(sig, -0.9, 0.9)
    pcm = (sig * 32767).astype(np.int16)
    stereo = np.stack([pcm, pcm], axis=1)
    import wave
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(stereo.tobytes())
    print("audio written:", path)


# ---------------------------------------------------------------- render
def render():
    nebula = build_nebula()
    glow = build_portal_glow()
    stars = Starfield()
    traveller = build_traveller()
    trav_base_w, trav_base_h = traveller.size

    wav = os.path.join(HERE, "pad.wav")
    build_audio(wav)

    cmd = ["ffmpeg", "-v", "error", "-y",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{RW}x{RH}",
           "-r", str(FPS), "-i", "-",
           "-i", wav,
           "-vf", f"scale={OUT_W}:{OUT_H}:flags=lanczos",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
           "-preset", "medium", "-movflags", "+faststart",
           "-c:a", "aac", "-b:a", "128k",
           "-shortest", os.path.join(HERE, "video.mp4")]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        for fi in range(NFRAMES):
            t = fi / FPS
            u = t / DUR  # 0..1 progress
            # star speed: slow -> fast (journey) -> gentle (arrival)
            speed = 0.0016 + 0.010 * (math.sin(math.pi * min(u * 1.15, 1.0)) ** 2)
            # portal intensity: opens ~25%, peaks ~85%, eases at the end
            portal = 0.0
            if u > 0.22:
                portal = min(1.0, (u - 0.22) / 0.45)
                portal = portal * (1.0 - 0.25 * max(0.0, (u - 0.88) / 0.12))
            # nebula: slow vertical drift + gentle hue breathing
            drift = int(200 * u)
            frame = nebula[drift:drift + RH].copy()
            breathe = 1.0 + 0.10 * math.sin(t * 0.35)
            frame[:, :, 0] *= (0.95 + 0.08 * math.sin(t * 0.21)) * breathe
            frame[:, :, 1] *= (0.95 + 0.08 * math.sin(t * 0.17 + 1.3))
            frame[:, :, 2] *= breathe
            # portal gold glow
            if portal > 0:
                g = glow * (0.55 * portal)
                frame[:, :, 0] += g * 1.0
                frame[:, :, 1] += g * 0.72
                frame[:, :, 2] += g * 0.30
            img = Image.fromarray(np.clip(frame * 255, 0, 255).astype(np.uint8), "RGB")
            # stars
            layer = Image.new("RGBA", (RW, RH), (0, 0, 0, 0))
            stars.draw(layer, speed, t, RW * 0.5, RH * 0.42)
            img = Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")
            # portal rings
            if portal > 0.05:
                ov = Image.new("RGBA", (RW, RH), (0, 0, 0, 0))
                od = ImageDraw.Draw(ov)
                cx, cy = RW * 0.5, RH * 0.42
                for k, (frac, col) in enumerate([(0.30, (255, 214, 130)),
                                                 (0.42, (140, 235, 255)),
                                                 (0.55, (255, 120, 220))]):
                    rr = frac * RW * (0.55 + 0.45 * portal) * (1 + 0.03 * math.sin(t + k))
                    a = int(200 * portal * (1 - k * 0.22))
                    od.ellipse([cx - rr, cy - rr * 1.35, cx + rr, cy + rr * 1.35],
                               outline=col + (a,), width=3)
                img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
            # traveller: bottom centre, slowly growing (camera push-in)
            scale = 0.92 + 0.22 * u
            tw = int(trav_base_w * scale)
            th = int(trav_base_h * scale)
            tr = traveller.resize((tw, th), Image.LANCZOS)
            # lift slightly as the portal opens (reaching for the light)
            lift = int(26 * portal)
            img.paste(tr, ((RW - tw) // 2, RH - th - 60 - lift), tr)
            # floor glow under the traveller
            fl = Image.new("RGBA", (RW, RH), (0, 0, 0, 0))
            fd = ImageDraw.Draw(fl)
            fd.ellipse([RW * 0.5 - 260, RH - 130, RW * 0.5 + 260, RH - 20],
                       fill=(120, 80, 255, 60))
            img = Image.alpha_composite(img.convert("RGBA"), fl).convert("RGB")
            # gentle global push-in zoom
            z = 1.0 + 0.07 * u
            zw, zh = int(RW * z), int(RH * z)
            img = img.resize((zw, zh), Image.LANCZOS)
            left, top = (zw - RW) // 2, (zh - RH) // 2
            img = img.crop((left, top, left + RW, top + RH))
            proc.stdin.write(img.tobytes())
            if fi % 120 == 0:
                print(f"frame {fi}/{NFRAMES} ({100*fi/NFRAMES:.0f}%)", flush=True)
    finally:
        proc.stdin.close()
        proc.wait()
    if proc.returncode != 0:
        sys.exit(f"ffmpeg failed with code {proc.returncode}")
    print("video written:", os.path.join(HERE, "video.mp4"))


def make_keyframes():
    v = os.path.join(HERE, "video.mp4")
    d = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", v], text=True).strip()
    dur = float(d)
    print("duration:", dur)
    for i in range(8):
        t = (i + 0.5) * dur / 8
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}",
                        "-i", v, "-frames:v", "1",
                        "-vf", "scale=248:441:force_original_aspect_ratio=decrease,"
                                "pad=248:441:(ow-iw)/2:(oh-ih)/2:black",
                        os.path.join(HERE, f"still-{i}.png")], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i",
                    os.path.join(HERE, "still-%d.png"),
                    "-vf", "tile=4x2:padding=4:color=black",
                    "-frames:v", "1", "-q:v", "3",
                    os.path.join(HERE, "keyframes.jpg")], check=True)
    kf = os.path.join(HERE, "keyframes.jpg")
    im = Image.open(kf)
    print("keyframes:", im.size, os.path.getsize(kf), "bytes")


if __name__ == "__main__":
    render()
    make_keyframes()

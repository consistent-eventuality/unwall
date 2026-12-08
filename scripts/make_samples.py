"""Generate three original sample videos: local recommendations from a fictional creator.

The creator and every place in them are made up; only the neighborhoods are real.

Each one stresses a different extraction path:
  narrated   - the knowledge is in speech
  onscreen   - the knowledge is only in on-screen text (no speech)
  demo       - speech and visuals each carry facts the other lacks
"""
from __future__ import annotations

import math
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parents[1] / "samples"
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
W, H, FPS = 720, 1280, 12
FONT = "/System/Library/Fonts/Helvetica.ttc"


@dataclass
class Scene:
    kicker: str
    title: str
    body: str = ""
    seconds: float = 5.0


VIDEOS = {
    "narrated": {
        "bg": (24, 26, 24),
        "accent": (226, 240, 120),
        "voice": (
            "The best breakfast burrito in the Mission right now is at Ventanita Azul, a walk-up window on 22nd Street. "
            "Get the chorizo and potato. It's eleven dollars. "
            "They only make breakfast burritos until 11 a.m., and the line is shortest before 8:30. "
            "Ask for the green salsa on the side. It's the hottest one they have. "
            "There's no seating, so take it to Dolores Park."
        ),
        "scenes": [
            Scene("MARA VOSS", "Best breakfast burrito in the Mission"),
            Scene("THE SPOT", "Ventanita Azul", "Walk-up window, 22nd St"),
            Scene("ORDER", "Chorizo + potato"),
            Scene("TIMING", "Go early"),
            Scene("PRO TIP", "Green salsa on the side"),
        ],
    },
    "onscreen": {
        "bg": (46, 32, 25),
        "accent": (244, 176, 112),
        "voice": None,
        "scenes": [
            Scene("MARA VOSS", "Richmond District bakery crawl", "3 stops before noon. No talking, just eating.", 3.5),
            Scene("STOP 1 · CLEMENT ST", "Fogwell Bakery", "Black sesame morning bun, $6. Sells out by 10 a.m.", 5.5),
            Scene("STOP 2 · BALBOA ST", "Owlet Bake House", "Egg tarts, 3 for $7. Get them warm, out at 9 and 11.", 5.5),
            Scene("STOP 3 · GEARY BLVD", "Two Tides Bread", "Country sourdough, $12. Thursday to Sunday only.", 5.5),
            Scene("THE VERDICT", "Start at Fogwell", "The morning bun goes first. Cash is faster at all three.", 5),
        ],
    },
    "demo": {
        "bg": (22, 34, 44),
        "accent": (130, 214, 232),
        "voice": (
            "If your sneakers need a real deep clean, take them to Midsole Clinic on Telegraph Avenue in Temescal. "
            "The price for a standard clean is on screen. "
            "Suede and nubuck cost extra, so ask before you drop them off. "
            "Turnaround is shown here, and they text you when your pair is ready. "
            "Mine came back with the midsoles looking brand new."
        ),
        "scenes": [
            Scene("MARA VOSS", "Where to get sneakers cleaned in Oakland"),
            Scene("THE SHOP", "Midsole Clinic", "Telegraph Ave, Temescal"),
            Scene("PRICE", "Standard clean $35", "Suede or nubuck +$15"),
            Scene("TURNAROUND", "Ready in 3 days", "Closed Mondays"),
            Scene("RESULT", "Midsoles like new"),
        ],
    },
}


def wrap(draw: ImageDraw.ImageDraw, text: str, font, width: int) -> list[str]:
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=font) <= width:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    return lines + ([cur] if cur else [])


def draw_pin(draw: ImageDraw.ImageDraw, x: float, y: float, color, light) -> None:
    """A map pin over a few streets: the place is the point."""
    for i in range(4):
        draw.line((x - 240, y + 120 + i * 62, x + 240, y + 80 + i * 62), fill=light, width=5)
    draw.line((x - 60, y - 10, x + 40, y + 330), fill=light, width=5)
    draw.ellipse((x - 70, y - 20, x + 70, y + 120), fill=color)
    draw.polygon([(x - 56, y + 80), (x + 56, y + 80), (x, y + 200)], fill=color)
    draw.ellipse((x - 26, y + 24, x + 26, y + 76), fill=light)


def frame(scene: Scene, t: float, progress: float, bg, accent) -> Image.Image:
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)
    kicker, title_font, body_font = (ImageFont.truetype(FONT, s) for s in (30, 72, 40))
    d.rectangle((48, 72, 48 + (W - 96) * progress, 78), fill=accent)
    d.text((48, 118), scene.kicker, font=kicker, fill=accent)
    y = 190
    for line in wrap(d, scene.title, title_font, W - 96):
        d.text((48, y), line, font=title_font, fill=(246, 244, 236))
        y += 84
    y += 22
    for line in wrap(d, scene.body, body_font, W - 96):
        d.text((48, y), line, font=body_font, fill=(208, 206, 196))
        y += 54
    bob = math.sin(t * 2.2) * 9
    glow = tuple(min(255, c + 22) for c in bg)
    d.ellipse((60, 690, 660, 1180), fill=glow)
    street = tuple(min(255, c + 46) for c in bg)
    draw_pin(d, 360 + math.sin(t) * 10, 800 + bob, accent, street)
    return img


def build(name: str, spec: dict) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        audio = Path(tmp) / "audio.aiff"
        if spec["voice"]:
            subprocess.run(["say", "-v", "Samantha", "-r", "165", "-o", str(audio), spec["voice"]], check=True)
            out = subprocess.run([FFMPEG, "-i", str(audio)], capture_output=True, text=True).stderr
            stamp = out.split("Duration: ")[1].split(",")[0]
            h, m, s = stamp.split(":")
            total = int(h) * 3600 + int(m) * 60 + float(s) + 0.6
            weight = total / len(spec["scenes"])
            for scene in spec["scenes"]:
                scene.seconds = weight
        total = sum(s.seconds for s in spec["scenes"])

        input_audio = (
            ["-i", str(audio)]
            if spec["voice"]
            else ["-f", "lavfi", "-t", f"{total:.2f}", "-i",
                  "sine=frequency=196:sample_rate=44100,tremolo=f=2:d=0.7,volume=0.08"]
        )
        cmd = [FFMPEG, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
               "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0", *input_audio,
               "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-crf", "24",
               "-c:a", "aac", "-b:a", "96k", "-shortest", "-movflags", "+faststart",
               str(OUT / f"{name}.mp4")]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        elapsed = 0.0
        for scene in spec["scenes"]:
            for i in range(int(scene.seconds * FPS)):
                now = elapsed + i / FPS
                proc.stdin.write(frame(scene, now, now / total, spec["bg"], spec["accent"]).tobytes())
            elapsed += scene.seconds
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError(f"ffmpeg failed for {name}")
    print(f"{name}: {total:.1f}s")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for key, value in VIDEOS.items():
        build(key, value)

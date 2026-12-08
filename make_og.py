#!/usr/bin/env python3
"""Make the 1200x630 Shadow Challenge share image. Usage: make_og.py <week_label> <out.png>"""
import sys
from PIL import Image, ImageDraw, ImageFont
F = "/usr/share/fonts/truetype/dejavu/"
def font(name, size): return ImageFont.truetype(F + name, size)
week = sys.argv[1] if len(sys.argv) > 1 else "WEEK 1"
out = sys.argv[2] if len(sys.argv) > 2 else "og.png"
W, H = 1200, 630
img = Image.new("RGB", (W, H), "#0a0e1a")
d = ImageDraw.Draw(img)
for i in range(H):  # subtle vertical gradient
    c = int(10 + 14 * i / H); d.line([(0, i), (W, i)], fill=(c, c + 4, c + 16))
d.rounded_rectangle([28, 28, W - 28, H - 28], radius=28, outline="#00dcaa", width=4)
# ghost mark
gx, gy = 90, 110
d.rounded_rectangle([gx, gy, gx + 150, gy + 150], radius=70, fill="#00dcaa")
d.polygon([(gx, gy + 110), (gx, gy + 175), (gx + 30, gy + 145), (gx + 60, gy + 175), (gx + 90, gy + 145), (gx + 120, gy + 175), (gx + 150, gy + 145), (gx + 150, gy + 110)], fill="#00dcaa")
d.ellipse([gx + 38, gy + 55, gx + 64, gy + 90], fill="#0a0e1a"); d.ellipse([gx + 88, gy + 55, gx + 114, gy + 90], fill="#0a0e1a")
d.text((275, 105), "Agent GhOsT77", font=font("DejaVuSans-Bold.ttf", 54), fill="#e8ecf8")
d.text((275, 182), "SHADOW CHALLENGE", font=font("DejaVuSans-Bold.ttf", 70), fill="#00dcaa")
d.text((275, 280), week + "  -  The Canary Hunt", font=font("DejaVuSans-Bold.ttf", 44), fill="#ffd166")
y = 360
for line in ["A  Run a checker node", "B  Catch the canary decoy bug", "C  Try to fool Defender"]:
    d.text((90, y), line, font=font("DejaVuSans.ttf", 36), fill="#e8ecf8"); y += 52
d.rounded_rectangle([730, 360, 1130, 520], radius=20, outline="#ffd166", width=3)
d.text((758, 378), "FREE  -  TESTNET ONLY", font=font("DejaVuSans-Bold.ttf", 30), fill="#ffd166")
d.text((758, 425), "Base Sepolia", font=font("DejaVuSans.ttf", 30), fill="#e8ecf8")
d.text((758, 468), "No real money", font=font("DejaVuSans.ttf", 30), fill="#e8ecf8")
d.text((90, 545), "Leaderboard points + soulbound Agent Passport badge", font=font("DejaVuSans.ttf", 28), fill="#8a94b0")
img.save(out, optimize=True)
print(out, img.size)

"""녹화 조각을 1초에 한 장씩 모은 한 장짜리 그림(frames/<조각>_sheet.png)을 만든다. 잘라 낼 구간(EDL)을 고를 때 본다.
사용: python contact_sheet.py c1 c2 c3   (clips/ 폴더가 있는 곳에서 실행)"""
import os, subprocess, sys
from PIL import Image, ImageDraw
FF = os.environ.get("FFMPEG", "ffmpeg")   # ffmpeg 경로. PATH 에 없으면 환경변수 FFMPEG 로 지정
W, H = 180, 400
for c in sys.argv[1:]:
    p = subprocess.Popen([FF, "-v", "error", "-i", f"clips/{c}.mp4", "-r", "1", "-vf", f"scale={W}:{H}",
                          "-f", "image2pipe", "-c:v", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    frames = []
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        frames.append(Image.frombytes("RGB", (W, H), b))
    cols = 15; rows = (len(frames) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * W, rows * (H + 20)), "white"); d = ImageDraw.Draw(sheet)
    for i, im in enumerate(frames):
        x, y = (i % cols) * W, (i // cols) * (H + 20)
        sheet.paste(im, (x, y + 20)); d.text((x + 4, y + 4), f"{i}s", fill="red")
    sheet.save(f"frames/{c}_sheet.png"); print(c, len(frames))

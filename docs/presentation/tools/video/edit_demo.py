"""에뮬레이터 녹화 조각(clips/c1.mp4 …)을 잘라 붙이고, 빠르게 돌리고, 위쪽 상태 표시줄 자리에 단계 이름 띠를 얹어 MP4 하나로 만든다.
사용: python edit_demo.py 출력.mp4          (clips/ 폴더가 있는 곳에서 실행)
      python edit_demo.py x --preview      (구간마다 가운데 장면 한 장씩 frames/edl_XX.png 로)
아래 EDL 은 2026-12-08 임시본(글자 답변) 기준이다. 새로 찍으면 contact_sheet.py 로 초 단위 장면을 보고 EDL 을 새로 쓴다.
(clip, 시작초, 끝초, 배속, 띠 문구) — 배속 3 은 3배 빠르게."""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

FF = os.environ.get("FFMPEG", "ffmpeg")   # ffmpeg 경로. PATH 에 없으면 환경변수 FFMPEG 로 지정
FPS = 30
W, H = 720, 1600          # output size (source 1080x2400)
BAND = 92                 # caption band height in output px (covers the status bar)
OUT = sys.argv[1] if len(sys.argv) > 1 else "demo.mp4"
PREVIEW = "--preview" in sys.argv

S1, S2, S3, S4, S5, S6, S7 = ("1  지원 정보 입력", "2  AI 면접관 질문", "3  답변 입력", "4  답변 평가와 꼬리질문",
                              "5  다음 질문", "6  결과 리포트", "7  점수가 낮은 개념 학습")
# 음성으로 다시 찍으면 S3 을 "3  음성으로 답변" 처럼 바꾼다
# (clip, start, end, speed, caption)
EDL = [
    ("c1", 0.0, 1.5, 1, S1),
    ("c1", 6.3, 8.8, 1, S1),
    ("c1", 10.6, 11.8, 1, S1),
    ("c1", 15.0, 37.5, 5, S1),
    ("c1", 37.5, 48.5, 3, S1),
    ("c1", 61.6, 65.6, 1, S1),
    ("c1", 65.6, 75.4, 4, S2),
    ("c1", 75.4, 80.0, 1, S2),
    ("c2", 9.0, 15.2, 2, S3),
    ("c2", 15.2, 20.0, 3, S4),
    ("c2", 20.0, 25.0, 1, S4),
    ("c2", 37.0, 43.2, 3, S3),
    ("c2", 43.2, 47.6, 3, S5),
    ("c3", 0.5, 3.5, 1, S5),
    ("c3", 9.0, 15.2, 3, S3),
    ("c3", 15.2, 20.0, 3, S4),
    ("c3", 20.0, 24.0, 1, S4),
    ("c4", 9.0, 15.2, 3, S3),
    ("c4", 15.2, 20.0, 3, S4),
    ("c4", 20.0, 38.6, 6, S6),
    ("c4", 38.6, 43.0, 1, S6),
    ("c4", 52.6, 57.0, 1, S6),
    ("c4", 68.0, 73.5, 1.5, S6),
    ("c4", 73.5, 81.0, 2, S6),
    ("c4", 81.0, 92.4, 3, S7),
    ("c4", 92.4, 97.0, 1, S7),
]

font = ImageFont.truetype(r"C:\Windows\Fonts\malgunbd.ttf", 38)
NAVY = (31, 56, 100)


def band(caption):
    im = Image.new("RGB", (W, BAND), NAVY)
    d = ImageDraw.Draw(im)
    d.text((32, BAND // 2), caption, font=font, fill="white", anchor="lm")
    return im


bands = {}


def segment_frames(clip, t0, t1):
    p = subprocess.Popen([FF, "-v", "error", "-ss", str(t0), "-i", f"clips/{clip}.mp4", "-t", str(t1 - t0),
                          "-r", str(FPS), "-vf", f"scale={W}:{H}", "-f", "image2pipe", "-c:v", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    n = W * H * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n:
            break
        yield Image.frombytes("RGB", (W, H), b)
    p.wait()


if PREVIEW:
    # one still per segment (middle frame) into frames/edl_XX.png
    for i, (clip, t0, t1, sp, cap) in enumerate(EDL):
        mid = (t0 + t1) / 2
        fr = next(segment_frames(clip, mid, mid + 0.2))
        fr.paste(bands.setdefault(cap, band(cap)), (0, 0))
        fr.resize((W // 2, H // 2)).save(f"frames/edl_{i:02d}.png")
    sys.exit()

enc = subprocess.Popen([FF, "-v", "error", "-y", "-f", "image2pipe", "-c:v", "bmp",
                        "-framerate", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                        "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
total = 0
for clip, t0, t1, sp, cap in EDL:
    nxt = 0.0
    bd = bands.setdefault(cap, band(cap))
    for k, fr in enumerate(segment_frames(clip, t0, t1)):
        if k + 1e-6 < nxt:
            continue
        nxt += sp
        fr.paste(bd, (0, 0))
        fr.save(enc.stdin, "BMP")
        total += 1
enc.stdin.close()
enc.wait()
print("frames", total, "seconds", round(total / FPS, 1), "->", OUT)

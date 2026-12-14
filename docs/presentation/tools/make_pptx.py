"""render_slides.py 로 그린 PNG + 발표자 노트 + 시연 영상을 묶어 PPTX 를 만든다.
슬라이드는 그림이라 PowerPoint 에서 글자를 고칠 수 없다. 글자를 고치려면 덱 원본(../deck)을 고치고 다시 만든다.
사용: python make_pptx.py <render 폴더> <출력.pptx> [시연 영상.mp4]
필요: pip install python-pptx
"""
import json, pathlib, re, sys
from pptx import Presentation
from pptx.util import Emu

HERE = pathlib.Path(__file__).resolve().parent
DECK = HERE.parent / "deck"
rdir, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
video = pathlib.Path(sys.argv[3]) if len(sys.argv) > 3 else None

order = json.loads((DECK / "project/deck.json").read_text(encoding="utf-8"))["order"]
boxes = json.loads((rdir / "video_boxes.json").read_text(encoding="utf-8"))
prs = Presentation()
prs.slide_width, prs.slide_height = Emu(12192000), Emu(6858000)   # 16:9
px = prs.slide_width / 1920
for i, sid in enumerate(order, 1):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.shapes.add_picture(str(rdir / f"{i:02d}.png"), 0, 0, prs.slide_width, prs.slide_height)
    html = (DECK / "project/slides" / f"{sid}.html").read_text(encoding="utf-8")
    m = re.search(r"<aside>(.*?)</aside>", html, re.S)
    if m:
        s.notes_slide.notes_text_frame.text = m.group(1).strip()
    if video and str(i) in boxes:
        x, y, w, h = boxes[str(i)]
        poster = rdir / f"poster_{i}.png"
        from PIL import Image
        Image.open(rdir / f"{i:02d}.png").crop((int(x), int(y), int(x + w), int(y + h))).save(poster)
        s.shapes.add_movie(str(video), int(x * px), int(y * px), int(w * px), int(h * px),
                           poster_frame_image=str(poster), mime_type="video/mp4")
prs.save(out)
print("slides", len(order), "->", out)

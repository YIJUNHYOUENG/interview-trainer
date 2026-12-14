"""덱 원본(../deck/project)을 1920x1080 PNG 로 그린다. 실제 덱 화면과 줄바꿈이 조금 다를 수 있다.
사용: python render_slides.py <출력 폴더>
필요: pip install playwright, PC 에 Chrome 설치
"""
import json, pathlib, re, shutil, sys
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
DECK = HERE.parent / "deck"
out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "rendered").resolve()
out.mkdir(parents=True, exist_ok=True)

order = json.loads((DECK / "project/deck.json").read_text(encoding="utf-8"))["order"]
css = """* { margin: 0 } body { font: 32px/1.2 sans-serif }
body > section { width: 1920px !important; height: 1080px !important; overflow: hidden !important; box-sizing: border-box !important; position: relative; isolation: isolate }
aside { display: none !important }
h1 { font-size: 96px; font-weight: 600 } h2 { font-size: 64px; font-weight: 600 } h3 { font-size: 44px; font-weight: 600 }
p, li, h1, h2, h3, td, th { overflow-wrap: break-word; text-wrap: pretty }
table { width: 100%; border-collapse: separate; border-spacing: 0; border: solid #0003; border-width: 2px 0 0 2px }
th, td { padding: .35em .6em; text-align: left; border: solid #0003; border-width: 0 2px 2px 0 }
x-shape { display: block }
x-shape[kind=arrow-right] { clip-path: polygon(0 32%, 58% 32%, 58% 0, 100% 50%, 58% 100%, 58% 68%, 0 68%) }
x-shape[kind=arrow-down] { clip-path: polygon(32% 0, 68% 0, 68% 55%, 100% 55%, 50% 100%, 0 55%, 32% 55%) }"""
body = ""
for sid in order:
    s = (DECK / "project/slides" / f"{sid}.html").read_text(encoding="utf-8")
    body += re.sub(r'src="/_blob/([0-9a-f]+)"', r'src="blob/\1.png"', s)
work = out / "_work"
if work.exists():
    shutil.rmtree(work)
shutil.copytree(DECK / "blob", work / "blob")
(work / "project").mkdir()
shutil.copy(DECK / "project/deck.css", work / "project/deck.css")
(work / "index.html").write_text(f"<!doctype html><html><head><meta charset=utf-8><style>{css}</style>"
                                 f"<link rel=stylesheet href='project/deck.css'></head><body>{body}</body></html>", encoding="utf-8")
boxes = {}
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    pg = b.new_page(viewport={"width": 1920, "height": 1080})
    pg.goto((work / "index.html").as_uri())
    pg.wait_for_timeout(300)
    secs = pg.locator("body > section")
    for i in range(secs.count()):
        sec = secs.nth(i)
        sec.scroll_into_view_if_needed()
        pg.wait_for_timeout(80)
        sec.screenshot(path=str(out / f"{i + 1:02d}.png"), animations="disabled")
        v = sec.locator("img[data-video]")
        if v.count():
            sb, vb = sec.bounding_box(), v.first.bounding_box()
            boxes[i + 1] = [vb["x"] - sb["x"], vb["y"] - sb["y"], vb["width"], vb["height"]]
    b.close()
(out / "video_boxes.json").write_text(json.dumps(boxes), encoding="utf-8")
shutil.rmtree(work)
print("slides", len(order), "->", out)

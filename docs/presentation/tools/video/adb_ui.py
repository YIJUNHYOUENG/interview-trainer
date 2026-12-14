"""에뮬레이터 조작 도우미 (adb).
사용: python adb_ui.py dump | tap X Y | tapt 글자나_리소스ID | swipe x1 y1 x2 y2 ms | paste 글자 | key 코드 | shot 이름 | sleep 초
여러 개는 ' ;; ' 로 이어 쓴다. paste 는 Windows 클립보드에 넣고 붙여넣기(한글 입력용)."""
import os, re, subprocess, sys, time, html
sys.stdout.reconfigure(encoding="utf-8")

ADB = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe")
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "rec")


def adb(*a, **kw):
    return subprocess.run([ADB, *a], capture_output=True, **kw)


def shot(name):
    from PIL import Image
    import io
    png = adb("exec-out", "screencap", "-p").stdout
    im = Image.open(io.BytesIO(png))
    im = im.resize((im.width // 3, im.height // 3))
    p = os.path.join(OUT, name + ".png")
    im.save(p)
    print("shot", p)


def nodes():
    adb("shell", "uiautomator", "dump", "/sdcard/ui.xml")
    xml = adb("shell", "cat", "/sdcard/ui.xml").stdout.decode("utf-8", "replace")
    res = []
    for m in re.finditer(r"<node ([^>]*?)/?>", xml):
        at = dict(re.findall(r'(\S+?)="([^"]*)"', m.group(1)))
        b = re.findall(r"\d+", at.get("bounds", ""))
        if len(b) != 4:
            continue
        x1, y1, x2, y2 = map(int, b)
        res.append((html.unescape(at.get("text", "")), at.get("resource-id", "").split("/")[-1],
                    html.unescape(at.get("content-desc", "")), (x1 + x2) // 2, (y1 + y2) // 2, at.get("clickable")))
    return res


def dump():
    for t, rid, d, x, y, c in nodes():
        if t or rid or d:
            print(f"{x},{y} [{rid}] {t[:60]!r} {d[:30]!r} {'C' if c == 'true' else ''}")


def tapt(text):
    for t, rid, d, x, y, c in nodes():
        if text in (t, rid, d):
            adb("shell", "input", "tap", str(x), str(y))
            print("tap", text, x, y)
            return
    for t, rid, d, x, y, c in nodes():
        if text in t:
            adb("shell", "input", "tap", str(x), str(y))
            print("tap~", t[:40], x, y)
            return
    print("NOT FOUND", text)


def paste(text):
    # put text on the Windows clipboard; emulator syncs it, then send PASTE
    subprocess.run(["powershell", "-NoProfile", "-Command",
                    "Set-Clipboard -Value ([Text.Encoding]::UTF8.GetString([Convert]::FromBase64String('%s')))"
                    % __import__("base64").b64encode(text.encode()).decode()])
    time.sleep(0.8)
    adb("shell", "input", "keyevent", "279")
    print("paste", len(text))


def run(cmd):
    p = cmd.split(" ", 1)
    op, arg = p[0], (p[1] if len(p) > 1 else "")
    if op == "shot": shot(arg)
    elif op == "dump": dump()
    elif op == "tap": adb("shell", "input", "tap", *arg.split())
    elif op == "tapt": tapt(arg)
    elif op == "swipe": adb("shell", "input", "swipe", *arg.split())
    elif op == "paste": paste(arg)
    elif op == "key": adb("shell", "input", "keyevent", arg)
    elif op == "sleep": time.sleep(float(arg))
    else: print("?", op)


for c in " ".join(sys.argv[1:]).split(" ;; "):
    run(c.strip())

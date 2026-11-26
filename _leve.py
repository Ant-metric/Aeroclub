import re
import shutil
from pathlib import Path
from PIL import Image

root = Path(__file__).resolve().parent
html_path = root / "AEREOCLUB.html"
backup_dir = root / "_backup"
backup_dir.mkdir(exist_ok=True)
if not (backup_dir / "AEREOCLUB.html").exists():
    shutil.copy2(html_path, backup_dir / "AEREOCLUB.html")

text = html_path.read_text(encoding="utf-8")
before_len = len(text)

# Lottie: o SVG salvo junto com a página é redesenhado pelo Webflow a partir do data-src.
out, pos, removed = [], 0, 0
while True:
    i = text.find('data-animation-type="lottie"', pos)
    if i < 0:
        break
    gt = text.find(">", i) + 1
    out.append(text[pos:gt])
    if text.startswith("<svg", gt):
        end = text.find("</svg>", gt) + len("</svg>")
        assert text.startswith("</div>", end), text[end:end + 80]
        removed += end - gt
        pos = end
    else:
        pos = gt
out.append(text[pos:])
text = "".join(out)
print("lottie svg removido:", removed, "bytes")

text, n = re.subn(
    r'<iframe class="embedly-embed"(?![^>]*loading=)',
    '<iframe class="embedly-embed" loading="lazy"',
    text,
)
print("iframes lazy:", n)

text = re.sub(r"[ \t]+\n", "\n", text)
text = re.sub(r"\n{3,}", "\n\n", text)

html_path.write_text(text, encoding="utf-8", newline="\n")
print("html:", before_len, "->", len(text))

for name in ("hangar-lakeland.jpg", "hangar-manutencao.jpg", "hangar-raron.jpg"):
    p = root / "AEREOCLUB_files" / name
    bk = backup_dir / name
    if not bk.exists():
        shutil.copy2(p, bk)
    im = Image.open(bk).convert("RGB")
    edge = 1400
    if max(im.size) > edge:
        scale = edge / max(im.size)
        im = im.resize((round(im.width * scale), round(im.height * scale)), Image.Resampling.LANCZOS)
    tmp = p.with_suffix(".tmp.jpg")
    im.save(tmp, "JPEG", quality=74, optimize=True, progressive=True)
    if tmp.stat().st_size < bk.stat().st_size:
        tmp.replace(p)
    else:
        tmp.unlink()
    print(name, im.size, bk.stat().st_size, "->", p.stat().st_size)

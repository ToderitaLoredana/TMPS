from pathlib import Path
import sys
from PIL import Image, ImageDraw

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "rg-final"
for lang in ("ro", "en"):
    pages = sorted((root / lang).glob("page-*.png"), key=lambda p: int(p.stem.split("-")[-1]))
    for batch_no, start in enumerate(range(0, len(pages), 20), 1):
        batch = pages[start:start + 20]
        sheet = Image.new("RGB", (5 * 270, 4 * 390), "#d7e1e7")
        draw = ImageDraw.Draw(sheet)
        for i, path in enumerate(batch):
            image = Image.open(path).convert("RGB")
            image.thumbnail((250, 354))
            x = (i % 5) * 270 + 10
            y = (i // 5) * 390 + 24
            sheet.paste(image, (x, y))
            draw.text((x, 5 + (i // 5) * 390), f"Page {start + i + 1}", fill="#11263d")
        sheet.save(root / f"contact-{lang}-{batch_no}.jpg", quality=88)

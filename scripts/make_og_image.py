"""Generate a social preview image (1200x630) from images/Mattia.jpg.

The PNG is generated into dist by build_site.py on every build.
Run manually with: python3 scripts/make_og_image.py
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
BOLD_CANDIDATES = (
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
)
REGULAR_CANDIDATES = (
    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "C:/Windows/Fonts/arial.ttf",
)


def font(candidates, size):
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default(size=size)


def main(output=ROOT / "images/og-image.png"):
    width, height = 1200, 630
    img = Image.new("RGB", (width, height), (17, 25, 35))  # dark theme #111923
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, 14, height], fill=(56, 189, 248))
    for diameter in (680, 520, 360):
        draw.ellipse(
            [640 - diameter // 2, -diameter // 2, 640 + diameter // 2, diameter // 2],
            outline=(30, 45, 65), width=2,
        )
    portrait = ImageOps.fit(Image.open(ROOT / "images/Mattia.jpg").convert("RGB"), (430, 430))
    mask = Image.new("L", (430, 430), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, 430, 430], fill=255)
    img.paste(portrait, (700, 100), mask)
    draw = ImageDraw.Draw(img)
    draw.ellipse([700, 100, 1130, 530], outline=(56, 189, 248), width=6)
    draw.text((70, 150), "Mattia Rengo", font=font(BOLD_CANDIDATES, 72), fill=(240, 246, 252))
    draw.text((70, 245), "DevSecOps Engineer", font=font(BOLD_CANDIDATES, 44), fill=(56, 189, 248))
    draw.text((70, 320), "Kubernetes · GitOps · AI infrastructure",
              font=font(REGULAR_CANDIDATES, 32), fill=(180, 195, 212))
    draw.text((70, 400), "MLOps · Open source", font=font(REGULAR_CANDIDATES, 32),
              fill=(180, 195, 212))
    draw.text((70, 520), "mrcolorr.github.io", font=font(REGULAR_CANDIDATES, 28),
              fill=(130, 150, 170))
    output.parent.mkdir(parents=True, exist_ok=True)
    img.save(output, optimize=True)


if __name__ == "__main__":
    main()

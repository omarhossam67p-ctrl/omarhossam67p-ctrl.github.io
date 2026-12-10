"""Create smaller web previews without modifying full-resolution artwork."""
from pathlib import Path
from PIL import Image, ImageOps
ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "assets/projects"
OUT = ROOT / "assets/previews"
def main():
    paths = sorted([*SOURCE.glob("*.webp"), *SOURCE.glob("griffon/*.jpg")])
    assert len(paths) == 14, f"Expected 14 artwork sources, got {len(paths)}"
    for path in paths:
        with Image.open(path) as source:
            im = ImageOps.exif_transpose(source).convert("RGB")
            rel = path.relative_to(SOURCE).with_suffix(".webp")
            for limit in (480, 960):
                preview = im.copy()
                preview.thumbnail((limit, limit), Image.Resampling.LANCZOS)
                target = OUT / str(limit) / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                preview.save(target, "WEBP", quality=82, method=6)
                print(f"{target.relative_to(ROOT)}: {preview.width}x{preview.height}, {target.stat().st_size} bytes")
if __name__ == "__main__":
    main()

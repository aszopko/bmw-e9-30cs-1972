import json
from pathlib import Path

from PIL import Image, ImageOps


ROOT = Path(__file__).resolve().parent
SOURCE_DIR = ROOT / "raw_images"
OUTPUT_DIR = ROOT / "assets" / "images"
GALLERY_FILE = ROOT / "gallery.json"
MAX_SIZE = 1920
QUALITY = 85
CATEGORIES = (
    ("exterior", "Exterior"),
    ("interior", "Interior"),
    ("underbody", "Underbody"),
    ("trunk", "Trunk"),
    ("engine bay", "Engine Bay"),
)


def optimize_image(source: Path, destination: Path) -> None:
    with Image.open(source) as image:
        image = ImageOps.exif_transpose(image)
        image.thumbnail((MAX_SIZE, MAX_SIZE), Image.Resampling.LANCZOS)

        if "A" in image.getbands():
            image = image.convert("RGBA")
        else:
            image = image.convert("RGB")

        destination.parent.mkdir(parents=True, exist_ok=True)
        image.save(destination, format="WEBP", quality=QUALITY)


def main() -> None:
    gallery = []

    for source_name, title in CATEGORIES:
        source_category = SOURCE_DIR / source_name
        if not source_category.is_dir():
            raise FileNotFoundError(f"Missing image category directory: {source_category}")

        slug = source_name.replace(" ", "-")
        category_output = OUTPUT_DIR / slug
        image_paths = []

        for source in sorted(path for path in source_category.rglob("*") if path.is_file()):
            relative_source = source.relative_to(source_category)
            destination = (category_output / relative_source).with_suffix(".webp")
            optimize_image(source, destination)
            image_paths.append(destination.relative_to(ROOT).as_posix())

        gallery.append(
            {
                "title": title,
                "slug": slug,
                "images": sorted(image_paths),
            }
        )

    GALLERY_FILE.write_text(
        json.dumps(gallery, indent=2) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()

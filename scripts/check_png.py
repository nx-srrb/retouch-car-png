"""Inspect, never modify, a proposed transparent car cutout. Requires Pillow."""
import argparse
import json
from pathlib import Path

from PIL import Image


def inspect_png(path):
    with Image.open(path) as im:
        if im.format != "PNG":
            raise ValueError("The file is not a PNG.")
        im.verify()
    with Image.open(path) as im:
        if getattr(im, "n_frames", 1) != 1:
            raise ValueError("Expected one still image.")
        if "A" not in im.getbands() and "transparency" not in im.info:
            raise ValueError("No alpha channel or PNG transparency.")
        # Decode palette and tRNS in memory for inspection. Never write pixels.
        alpha = im.getchannel("A") if "A" in im.getbands() else im.convert("RGBA").getchannel("A")
        hist = alpha.histogram()
        w, h = im.size
        total = w * h
        if hist[0] == 0:
            raise ValueError("No fully transparent background pixels.")
        if hist[0] == total:
            raise ValueError("Image is empty.")
        if not sum(hist[245:]):
            raise ValueError("No solid or near-solid subject pixels.")
        x0, y0, x1, y1 = alpha.getbbox()
        warnings = []
        if x0 == 0 or y0 == 0 or x1 == w or y1 == h:
            warnings.append("Check canvas edges for clipping or residual background.")
        if hist[0] / total < 0.03:
            warnings.append("Very little is transparent. Check for a baked-in backdrop.")
        if hist[0] + hist[255] == total:
            warnings.append("Binary alpha. Inspect thin details for jagged edges.")
        if sum(hist[245:]) / total < 0.02:
            warnings.append("Very few solid pixels. Inspect the body for holes or excessive transparency.")
        return dict(size_px=[w, h], mode=im.mode, visible_bounds=[x0, y0, x1, y1],
                    transparent_pixels=hist[0], partial_pixels=total-hist[0]-hist[255],
                    opaque_pixels=hist[255], warnings=warnings)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("png", type=Path)
    args = parser.parse_args()
    try:
        data = inspect_png(args.png)
    except (ValueError, OSError, SyntaxError, Image.DecompressionBombError) as exc:
        parser.exit(1, f"PNG check failed: {exc}\n")
    print(json.dumps(data))


if __name__ == "__main__":
    main()

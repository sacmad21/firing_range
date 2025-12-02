import os
import os
import sys, os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from core.image_generator import generate_composite_image

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


from PIL import Image

from core.image_generator import generate_composite_image


DISTANCES = [10, 25, 50, 100, 150, 200, 300]


def create_dummy_images(tmpdir: str):
    """Generate a blue background and a red square target with transparency."""
    os.makedirs(tmpdir, exist_ok=True)

    # Background image (light blue sky)
    bg_path = os.path.join(tmpdir, "background.png")
    Image.new("RGBA", (800, 600), (135, 206, 235, 255)).save(bg_path)

    # Target image (red square with transparency in rest of area)
    target_path = os.path.join(tmpdir, "target.png")
    img = Image.new("RGBA", (200, 200), (255, 0, 0, 0))
    for x in range(50, 150):
        for y in range(50, 150):
            img.putpixel((x, y), (255, 0, 0, 255))
    img.save(target_path)

    return target_path, bg_path


def run_simulation():
    tmpdir = os.path.join(os.getcwd(), "tmp")
    os.makedirs(tmpdir, exist_ok=True)

    target_path, bg_path = create_dummy_images(tmpdir)

    results = []
    for dist in DISTANCES:
        out_path = os.path.join(tmpdir, f"composite_{dist}m.png")
        result = generate_composite_image(target_path, bg_path, dist, out_path)
        results.append(result)
        print(f"[OK] Generated {out_path}")

    return results






if __name__ == "__main__":
    run_video_simulation("ladakh")


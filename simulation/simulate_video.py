import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import gc

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from core.image_generator import generate_composite_image, DISTANCE_SCALE

# Distances: 10 → 300 in steps of 5m
DISTANCE_SCALE = list(range(10, 100, 1))


def add_labels_pil(img: Image.Image, distance: int, location: str) -> Image.Image:
    """Overlay distance & location labels on a PIL image."""
    draw = ImageDraw.Draw(img)

    try:
        font = ImageFont.truetype("arial.ttf", 28)
    except IOError:
        font = ImageFont.load_default()

    text = f"Distance: {distance}m | Location: {location}"
    margin = 15
    draw.text((margin, margin), text, fill=(255, 255, 255, 255), font=font)

    return img


def generate_composite_frame(target_path: str, bg_path: str, distance: int) -> np.ndarray:
    """
    Generate composite frame (NumPy array) for video without saving to disk.
    """

    if distance not in DISTANCE_SCALE:
        raise ValueError(f"Unsupported distance: {distance}")

    # Load images
    background = Image.open(bg_path).convert("RGBA")
    target = Image.open(target_path).convert("RGBA")

    # Scale target
    scale = DISTANCE_SCALE[distance]
    new_size = (int(target.width * scale), int(target.height * scale))
    target_scaled = target.resize(new_size, Image.Resampling.LANCZOS)

    # Place target at bottom-center
    pos_x = (background.width - target_scaled.width) // 2
    pos_y = background.height - target_scaled.height - 50

    # Merge layers
    composite = background.copy()
    composite.paste(target_scaled, (pos_x, pos_y), target_scaled)

    # Add labels
    composite = add_labels_pil(composite, distance, "Center-Bottom")

    # Convert to RGB NumPy array for OpenCV
    composite_rgb = composite.convert("RGB")
    return np.array(composite_rgb)


def run_simulation(location: str, video_filename="simulation.mp4"):
    tmpdir = os.path.join(os.getcwd(), f"asset/location/{location}")
    os.makedirs(tmpdir, exist_ok=True)

    target_path = os.path.join(tmpdir, "target.png")
    bg_path = os.path.join(tmpdir, "bg.png")

    # Create first frame to initialize video writer
    first_frame = generate_composite_frame(target_path, bg_path, DISTANCE_SCALE[0])
    height, width, _ = first_frame.shape

    video_path = os.path.join(tmpdir, video_filename)
    fps = 2  # 500 ms per frame
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    video_writer = cv2.VideoWriter(video_path, fourcc, fps, (width, height))

    # Write frames directly to video
    for dist in DISTANCE_SCALE:
        frame = generate_composite_frame(target_path, bg_path, dist)
        video_writer.write(cv2.cvtColor(frame, cv2.COLOR_RGB2BGR))  # OpenCV expects BGR
        print(f"[OK] Added frame for {dist}m")
        del frame
#       gc.collect()

    video_writer.release()
    print(f"[OK] Video generated: {video_path}")

    return video_path

if __name__ == "__main__":
    run_simulation("ladakh")

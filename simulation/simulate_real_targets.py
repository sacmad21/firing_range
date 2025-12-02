
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


from PIL import Image, ImageDraw, ImageFont
from core.image_generator import generate_composite_image, generate_composite_image_autoscale
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from core.image_generator import generate_composite_image

DISTANCES = [10, 25, 50, 100, 150, 200, 300]


def add_labels(image_path: str, distance: int, location: str):
    """Add distance and location text to the composite image."""
    img = Image.open(image_path).convert("RGB")
    draw = ImageDraw.Draw(img)

    # Try default font (can be replaced with a TTF if needed)
    try:
        font = ImageFont.truetype("arial.ttf", 32)
    except IOError:
        font = ImageFont.load_default()

    text_distance = f"Distance: {distance}m"
    text_location = f"Location: {location}"

    # White text with black outline for better visibility
    def draw_text_with_outline(x, y, text):
        draw.text((x - 1, y - 1), text, font=font, fill="black")
        draw.text((x + 1, y - 1), text, font=font, fill="black")
        draw.text((x - 1, y + 1), text, font=font, fill="black")
        draw.text((x + 1, y + 1), text, font=font, fill="black")
        draw.text((x, y), text, font=font, fill="white")

    # Add at top-left
    draw_text_with_outline(20, 20, text_distance)
    draw_text_with_outline(20, 60, text_location)

    img.save(image_path)
    return image_path



def run_simulation(location):
    tmpdir = os.path.join(os.getcwd(), "asset/location/" + location)
    os.makedirs(tmpdir, exist_ok=True)

    target_path = os.path.join(tmpdir, "target.png")
    bg_path = os.path.join(tmpdir, "bg.png")

    results = []
    for dist in DISTANCES:
        out_path = os.path.join(tmpdir, f"composite_{dist}m.png")

        result = generate_composite_image(target_path, bg_path, dist, out_path)

        labeled_result = add_labels(result, dist, location)
        results.append(labeled_result)        
        
        print(f"[OK] Generated {out_path}")

    return results


def run_video_simulation(location: str, video_filename="simulation.mp4"):
    tmpdir = os.path.join(os.getcwd(), f"asset/location/{location}")
    os.makedirs(tmpdir, exist_ok=True)

    target_path = os.path.join(tmpdir, "target.png")
    bg_path = os.path.join(tmpdir, "bg.png")

    results = []

    DISTANCES = list(range(10, 100, 1))
    for dist in DISTANCES:
        out_path = os.path.join(tmpdir, f"composite_{dist}m.png")

        result = generate_composite_image_autoscale(target_path, bg_path, dist, out_path, 10)
        labeled_result = add_labels(result, dist, location)
        results.append(labeled_result)

        print(f"[OK] Generated {out_path}")

    # --- Build video ---
    if results:
        # Read first image to get dimensions
        first_frame = cv2.imread(results[0])
        height, width, _ = first_frame.shape

        video_path = os.path.join(tmpdir, video_filename)
        fps = 2  # 500ms per frame = 2 frames/sec
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        video_writer = cv2.VideoWriter(video_path, fourcc, fps, (width, height))

        for img_path in results:
            frame = cv2.imread(img_path)
            video_writer.write(frame)
            del frame                          # release memory reference
            os.remove(img_path)                # delete file from disk            

        video_writer.release()
        print(f"[OK] Video generated: {video_path}")

    return results



if __name__ == "__main__":
    run_simulation("ladakh")
    run_video_simulation("ladakh")

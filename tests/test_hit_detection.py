# tests/test_hit_detection.py
import os
import tempfile
from PIL import Image, ImageDraw
import numpy as np
import cv2
from firing_range_app.core.hit_detection import full_pipeline_detect_and_reconstruct


def create_synthetic_scene(tmpdir):
    # Background (scene) - bigger than paper
    scene_w, scene_h = 1280, 720
    scene = Image.new("RGB", (scene_w, scene_h), (120, 180, 200))

    # Paper size (in pixels) and position
    paper_px = 450
    px_x = (scene_w - paper_px) // 2 + 10  # slight offset
    px_y = (scene_h - paper_px) // 2 - 20

    draw = ImageDraw.Draw(scene)
    # draw white paper rectangle (simulate slight rotation)
    paper_coords = [px_x, px_y, px_x + paper_px, px_y + paper_px]
    draw.rectangle(paper_coords, fill=(255, 255, 255))


    # Draw simulated bullet holes (dark blobs) on paper area
    holes = [(200, 120), (250, 300), (120, 360)]  # relative to paper top-left
    paper_top_left = (px_x, px_y)
    for hx, hy in holes:
        # draw a filled dark circle
        cx = paper_top_left[0] + hx
        cy = paper_top_left[1] + hy
        r = 12
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(10, 10, 10))

    scene_path = os.path.join(tmpdir, "scene.png")
    scene.save(scene_path, format="PNG")


    # Create transparent target image (we'll create a simple silhouette)
    target = Image.new("RGBA", (450, 450), (0, 0, 0, 0))
    td = ImageDraw.Draw(target)
    # draw a simple target (circle rings)
    center = (225, 200)
    for r in [120, 90, 60, 30]:
        td.ellipse([center[0] - r, center[1] - r, center[0] + r, center[1] + r], outline=(0, 0, 0, 255), width=3)
    target_path = os.path.join(tmpdir, "target.png")
    target.save(target_path, format="PNG")


    # Create background image to composite on
    bg = Image.new("RGBA", (800, 600), (180, 200, 210))
    bg_path = os.path.join(tmpdir, "bg.png")
    bg.save(bg_path, format="PNG")

    return scene_path, target_path, bg_path


def test_full_pipeline(tmpdir):
    scene_path, target_path, bg_path = create_synthetic_scene(str(tmpdir))
    out_path = os.path.join(str(tmpdir), "composite_out.png")

    result = full_pipeline_detect_and_reconstruct(
        scene_img_path=scene_path,
        target_png_path=target_path,
        background_path=bg_path,
        output_composite_path=out_path,
        observed_distance_m=100.0,  # assume camera at 1m => observed target distance 1m. But for scale test pass something reasonable
        base_target_distance_m=1.0,  # base image taken at 1m
        paper_output_px=450,
        min_hit_area=10
    )

    assert os.path.exists(result["composite_image"])
    assert result["num_hits"] >= 1
    print("Detected hits:", result["hits"])

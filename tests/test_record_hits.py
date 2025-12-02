import mongomock
import pytest
import os
from PIL import Image, ImageDraw
from firing_range_app.core import database
from firing_range_app.core.firing_logic import record_hit


def setup_module(module):
    database._client = mongomock.MongoClient()


def create_dummy_images(tmpdir):
    # Scene image: white paper with one black dot
    scene = Image.new("RGB", (600, 600), (200, 200, 200))
    draw = ImageDraw.Draw(scene)
    draw.rectangle([100, 100, 500, 500], fill=(255, 255, 255))
    draw.ellipse([280, 280, 320, 320], fill=(0, 0, 0))
    scene_path = os.path.join(tmpdir, "scene.png")
    scene.save(scene_path)

    # Target PNG (transparent)
    target = Image.new("RGBA", (450, 450), (0, 0, 0, 0))
    td = ImageDraw.Draw(target)
    td.ellipse([150, 150, 300, 300], outline=(0, 0, 0, 255), width=3)
    target_path = os.path.join(tmpdir, "target.png")
    target.save(target_path)

    # Background
    bg = Image.new("RGBA", (800, 600), (180, 200, 210))
    bg_path = os.path.join(tmpdir, "bg.png")
    bg.save(bg_path)

    return scene_path, target_path, bg_path


def test_manual_record_hit():
    rec = record_hit(
        session_id="S500",
        trainee_id="TR500",
        method="manual",
        manual_hits=[{"cx_norm": 0.5, "cy_norm": 0.5}],
    )
    assert rec["method"] == "manual"
    assert len(rec["hits"]) == 1


def test_camera_record_hit(tmpdir):
    scene_path, target_path, bg_path = create_dummy_images(str(tmpdir))
    rec = record_hit(
        session_id="S501",
        trainee_id="TR501",
        method="camera",
        scene_img_path=scene_path,
        target_png_path=target_path,
        background_path=bg_path,
        observed_distance_m=1.0,
        base_target_distance_m=1.0,
    )
    assert rec["method"] == "camera"
    assert "hits" in rec
    assert isinstance(rec["hits"], list)

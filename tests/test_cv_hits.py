# tests/test_cv_hits.py
import os
import numpy as np
import cv2
from PIL import Image
from firing_range_app.core.cv_hits import (
    find_and_warp_paper,
    detect_bullet_holes,
    normalize_hits,
    reconstruct_target_with_hits
)



def create_synthetic_camera_frame(tmpdir):
    # Create a blank color scene
    canvas = np.full((800, 1200, 3), 200, dtype=np.uint8)  # gray background

    # Draw a white 45x45cm paper simulated as rectangle occupying say 400x400 px.
    # We'll place it rotated a bit to test perspective warp.
    paper = np.full((400, 400, 3), 255, dtype=np.uint8)

    # draw a few dark circular 'holes' on the paper at known positions
    cv2.circle(paper, (100, 120), 8, (0, 0, 0), -1)  # hole 1
    cv2.circle(paper, (250, 200), 10, (0, 0, 0), -1) # hole 2

    # rotate and place paper onto canvas with perspective transform
    src_pts = np.array([[0,0],[399,0],[399,399],[0,399]], dtype=np.float32)
    dst_pts = np.array([[300,150],[820,120],[780,600],[320,620]], dtype=np.float32)
    M = cv2.getPerspectiveTransform(src_pts, dst_pts)
    warped_paper = cv2.warpPerspective(paper, M, (1200,800))
    mask = (warped_paper.sum(axis=2) > 250*3).astype(np.uint8)  # white areas
    for c in range(3):
        canvas[:,:,c] = np.where(mask==1, warped_paper[:,:,c], canvas[:,:,c])

    in_path = os.path.join(tmpdir, "camera.png")
    cv2.imwrite(in_path, canvas)
    return in_path


def test_full_pipeline(tmpdir):
    cam_path = create_synthetic_camera_frame(str(tmpdir))
    warped_rgb, H = find_and_warp_paper(cam_path, output_size=(800,800), debug_save=str(tmpdir / "dbg_orig.png"))
    # detect holes
    hits_px = detect_bullet_holes(warped_rgb, debug_save=str(tmpdir / "dbg_detect.png"))
    assert len(hits_px) >= 2

    hits_norm = normalize_hits(hits_px, (800,800))
    # now reconstruct a final composite: use a dummy target and background images
    bg = Image.new("RGBA", (1200,800), (100,160,200,255))
    bg_path = str(tmpdir / "bg.png")
    bg.save(bg_path)
    # target image: create a simple transparent square with target drawn
    target = Image.new("RGBA", (600,600), (0,0,0,0))
    tdraw = Image.fromarray(np.zeros((600,600,4), dtype=np.uint8))  # not used
    # draw a bullseye for clarity
    from PIL import ImageDraw
    d = ImageDraw.Draw(target)
    d.ellipse((50,50,550,550), outline=(0,0,0,255), width=4)
    tpath = str(tmpdir / "target.png")
    target.save(tpath)

    out = reconstruct_target_with_hits(tpath, bg_path, hits_norm, base_distance=100, target_distance=300, output_path=str(tmpdir / "final.png"))
    assert os.path.exists(out)

# firing_range_app/core/cv_hits.py
import cv2
import numpy as np
from PIL import Image, ImageDraw
from typing import Tuple, List, Dict

from .image_generator import calculate_scaling_factor, generate_composite_image

# 1) Find the largest white rectangular paper in the image and warp to square
def find_and_warp_paper(
    camera_image_path: str,
    output_size: Tuple[int, int] = (900, 900),
    debug_save: str = None
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Locate white paper in camera image and return a top-down warped RGB image of the paper
    plus the homography (3x3) matrix mapping paper->camera.

    Args:
      camera_image_path: path to input camera frame
      output_size: desired (width, height) of warped paper image in pixels
      debug_save: optional path to save intermediate debug (visualization)

    Returns:
      warped_rgb (H x W x 3 ndarray), H (3x3 homography from warped->camera)
    Raises:
      ValueError if paper not found.
    """
    src = cv2.imread(camera_image_path, cv2.IMREAD_COLOR)
    if src is None:
        raise ValueError("Cannot open image")

    h, w = src.shape[:2]
    gray = cv2.cvtColor(src, cv2.COLOR_BGR2GRAY)
    # Strong blur to remove texture
    blur = cv2.GaussianBlur(gray, (9, 9), 0)
    # Adaptive threshold to find bright regions
    _, th = cv2.threshold(blur, 200, 255, cv2.THRESH_BINARY)

    # Morphology to close holes
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (15, 15))
    closed = cv2.morphologyEx(th, cv2.MORPH_CLOSE, kernel)

    # Find contours and pick the largest approx-quad with big area
    contours, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    contours = sorted(contours, key=cv2.contourArea, reverse=True)

    paper_cnt = None
    for cnt in contours:
        area = cv2.contourArea(cnt)
        if area < 0.05 * (w * h):  # skip small blobs
            continue
        peri = cv2.arcLength(cnt, True)
        approx = cv2.approxPolyDP(cnt, 0.02 * peri, True)
        if len(approx) == 4:
            paper_cnt = approx.reshape(4, 2)
            break

    if paper_cnt is None:
        raise ValueError("Paper (4-corner rectangle) not found")

    # Order points (tl, tr, br, bl)
    def order_pts(pts):
        s = pts.sum(axis=1)
        diff = np.diff(pts, axis=1).reshape(-1)
        tl = pts[np.argmin(s)]
        br = pts[np.argmax(s)]
        tr = pts[np.argmin(diff)]
        bl = pts[np.argmax(diff)]
        return np.array([tl, tr, br, bl], dtype=np.float32)

    dst_pts = order_pts(paper_cnt)
    width, height = output_size
    dst_rect = np.array([[0, 0], [width - 1, 0], [width - 1, height - 1], [0, height - 1]], dtype=np.float32)

    H, _ = cv2.findHomography(dst_rect, dst_pts)  # maps warped->camera
    # warp camera->paper: inverse H
    H_inv, _ = cv2.findHomography(dst_pts, dst_rect)
    warped = cv2.warpPerspective(src, H_inv, (width, height))
    warped_rgb = cv2.cvtColor(warped, cv2.COLOR_BGR2RGB)

    if debug_save:
        # overlay detected contour on original for debug
        vis = src.copy()
        cv2.drawContours(vis, [paper_cnt.astype(int)], -1, (0, 255, 0), 4)
        cv2.imwrite(debug_save, vis)

    return warped_rgb, H  # return H mapping from warped->camera (useful if needed)


# 2) Detect dark holes (bullet holes) on the warped paper
def detect_bullet_holes(
    warped_rgb: np.ndarray,
    min_area: int = 10,
    max_area: int = 5000,
    debug_save: str = None
) -> List[Tuple[int, int]]:
    """
    Return list of (x,y) pixel coordinates of detected holes in the warped image.

    Args:
      warped_rgb: numpy RGB image (paper top-down)
      min_area/max_area: filter blob size
      debug_save: optional path to save detection visualization

    Returns:
      List of (x, y) pixel centers
    """
    img = cv2.cvtColor(warped_rgb, cv2.COLOR_RGB2GRAY)
    # because paper is white, holes are dark; use adaptive threshold and invert
    blur = cv2.GaussianBlur(img, (5, 5), 0)
    _, th = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    th_inv = cv2.bitwise_not(th)

    # Morphology to remove speckle
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    opened = cv2.morphologyEx(th_inv, cv2.MORPH_OPEN, kernel)

    contours, _ = cv2.findContours(opened, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    hits = []
    vis = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
    for cnt in contours:
        area = cv2.contourArea(cnt)
        if area < min_area or area > max_area:
            continue
        (x, y), r = cv2.minEnclosingCircle(cnt)
        cx, cy = int(x), int(y)
        hits.append((cx, cy))
        cv2.circle(vis, (cx, cy), int(max(2, r)), (0, 0, 255), 2)
    if debug_save:
        cv2.imwrite(debug_save, vis)
    return hits


# 3) Normalize hit pixel coordinates to 0..1 range (0,0 top-left)
def normalize_hits(hit_pixels: List[Tuple[int, int]], warped_size: Tuple[int, int]) -> List[Dict]:
    """
    Convert pixel coords to normalized coordinates and (optional) physical cm coords.

    Args:
      hit_pixels: list of (x, y) pixels in warped image
      warped_size: (width, height) of warped image

    Returns:
      list of dict {x_norm, y_norm, x_px, y_px}
    """
    w, h = warped_size
    out = []
    for (x, y) in hit_pixels:
        out.append({
            "x_px": int(x),
            "y_px": int(y),
            "x_norm": float(x) / float(w),
            "y_norm": float(y) / float(h)
        })
    return out


# 4) Reconstruct final target composite with hits placed accurately
def reconstruct_target_with_hits(
    target_image_path: str,
    background_image_path: str,
    hits_normalized: List[Dict],
    base_distance: int,
    target_distance: int,
    output_path: str
) -> str:
    """
    Use generate_composite_image to create the target at target_distance, then draw hit markers
    at mapped positions and save final composite to output_path.

    Steps:
      - load target image (assumed to match warped paper physical size ratio)
      - call generate_composite_image (this will scale target & place on background)
      - compute pixel positions in final composite for each normalized hit
      - draw red circle markers
    """
    # First, generate the composite target (this saves a file with target placed)
    # We need to produce a composite where the target image retains its scale and we can compute pixel mapping.
    # To get pixel mapping we will:
    #   - load target image and background
    #   - scale target by factor
    #   - paste it at the same coords generate_composite_image uses (center aligned, bottom margin 50 px)
    # We'll replicate that logic here so we can draw exact markers.

    # Load images
    background = Image.open(background_image_path).convert("RGBA")
    target = Image.open(target_image_path).convert("RGBA")

    # compute scale (use calculate_scaling_factor)
    scale = calculate_scaling_factor(base_distance, target_distance)
    new_size = (int(target.width * scale), int(target.height * scale))
    target_scaled = target.resize(new_size, Image.Resampling.LANCZOS)

    # compute position exactly as in image_generator: center horizontally, bottom margin 50px
    bg_w, bg_h = background.size
    pos_x = (bg_w - target_scaled.width) // 2
    pos_y = bg_h - target_scaled.height - 50

    # Compose
    composite = background.copy()
    composite.paste(target_scaled, (pos_x, pos_y), target_scaled)

    # Now map normalized hits -> pixel positions on target_scaled
    draw = ImageDraw.Draw(composite)
    for h in hits_normalized:
        x_norm = h["x_norm"]
        y_norm = h["y_norm"]
        # target pixel coords relative to target_scaled size
        tx = int(pos_x + x_norm * target_scaled.width)
        ty = int(pos_y + y_norm * target_scaled.height)
        # Draw hit marker (circle)
        r = max(6, int(0.01 * (target_scaled.width + target_scaled.height) / 2))
        draw.ellipse((tx - r, ty - r, tx + r, ty + r), outline=(255, 0, 0, 255), width=3)
        # Optional small filled dot
        draw.ellipse((tx - 3, ty - 3, tx + 3, ty + 3), fill=(255, 0, 0, 255))

    composite.save(output_path, format="PNG")
    return output_path

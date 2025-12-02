# firing_range_app/core/hit_detection.py
import cv2
import numpy as np
from PIL import Image, ImageDraw
import json
import os
from typing import List, Dict, Tuple




def extract_paper_contour(img: np.ndarray) -> np.ndarray:
    """
    Find the contour of the largest white-ish rectangular paper in the image.
    Returns contour (4 points) in clockwise order or raises ValueError.
    """
    h, w = img.shape[:2]
    # Convert to grayscale & blur
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (7, 7), 0)

    # Adaptive threshold to isolate bright regions (paper)
    th = cv2.adaptiveThreshold(blur, 255, cv2.ADAPTIVE_THRESH_MEAN_C,
                               cv2.THRESH_BINARY, 351, -10)

    # Morphology to close holes
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (15, 15))
    closed = cv2.morphologyEx(th, cv2.MORPH_CLOSE, kernel)

    # Find contours
    cnts, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    # Choose the largest contour by area with approx polygon of 4 points
    max_area = 0
    best = None
    for c in cnts:
        area = cv2.contourArea(c)
        if area < (w * h * 0.01):  # ignore tiny
            continue
        # approx poly
        peri = cv2.arcLength(c, True)
        approx = cv2.approxPolyDP(c, 0.02 * peri, True)
        if len(approx) == 4 and area > max_area:
            max_area = area
            best = approx

    if best is None:
        raise ValueError("Paper contour not found")

    # return 4x2 array in consistent order
    pts = best.reshape(4, 2)
    # order points (tl, tr, br, bl)
    rect = order_points(pts)
    return rect





def order_points(pts: np.ndarray) -> np.ndarray:
    # pts: (4,2)
    rect = np.zeros((4, 2), dtype="float32")
    s = pts.sum(axis=1)
    rect[0] = pts[np.argmin(s)]
    rect[2] = pts[np.argmax(s)]
    diff = np.diff(pts, axis=1)
    rect[1] = pts[np.argmin(diff)]
    rect[3] = pts[np.argmax(diff)]
    return rect


def warp_paper(img: np.ndarray, contour_pts: np.ndarray, output_size_px: int = 450) -> np.ndarray:
    """
    Perspective warp the detected paper to a square output_size_px x output_size_px image.
    Returns warped BGR image.
    """
    dst = np.array([
        [0, 0],
        [output_size_px - 1, 0],
        [output_size_px - 1, output_size_px - 1],
        [0, output_size_px - 1]
    ], dtype="float32")

    M = cv2.getPerspectiveTransform(contour_pts, dst)
    warped = cv2.warpPerspective(img, M, (output_size_px, output_size_px))
    return warped


def detect_hit_clusters(warped_img: np.ndarray, min_area: int = 20) -> List[Dict]:
    """
    Given warped paper image (BGR), detect dark clusters (bullet hits).
    Returns list of clusters: {centroid: (x_px,y_px), area, bbox}
    """
    gray = cv2.cvtColor(warped_img, cv2.COLOR_BGR2GRAY)

    # Enhance contrast via histogram equalization
    gray_eq = cv2.equalizeHist(gray)

    # Invert to make holes bright if needed (holes are dark on white paper)
    # Use adaptive threshold to find dark spots
    th = cv2.adaptiveThreshold(gray_eq, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                               cv2.THRESH_BINARY_INV, 51, 12)

    # Morphological opening to remove small noise
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    opened = cv2.morphologyEx(th, cv2.MORPH_OPEN, kernel, iterations=1)

    # Connected components
    num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(opened)
    clusters = []
    for i in range(1, num_labels):  # skip background 0
        area = int(stats[i, cv2.CC_STAT_AREA])
        if area < min_area:
            continue
        x = int(stats[i, cv2.CC_STAT_LEFT])
        y = int(stats[i, cv2.CC_STAT_TOP])
        w = int(stats[i, cv2.CC_STAT_WIDTH])
        h = int(stats[i, cv2.CC_STAT_HEIGHT])
        cx, cy = float(centroids[i, 0]), float(centroids[i, 1])
        clusters.append({
            "centroid_px": (cx, cy),
            "area": area,
            "bbox": (x, y, w, h)
        })
    # Sort clusters by area descending (largest = most likely dense impact)
    clusters.sort(key=lambda c: c["area"], reverse=True)
    return clusters


def normalize_hits(clusters: List[Dict], width: int, height: int) -> List[Dict]:
    """
    Convert pixel centroids to normalized coords in [0,1] relative to width,height.
    Returns list of {cx, cy, area, bbox}
    """
    norm = []
    for c in clusters:
        cx_px, cy_px = c["centroid_px"]
        norm.append({
            "cx": float(cx_px) / float(width),
            "cy": float(cy_px) / float(height),
            "area": c["area"],
            "bbox": c["bbox"]
        })
    return norm


def render_hits_on_target_image(target_png_path: str, clusters: List[Dict], output_path: str = None,
                                marker_radius_px: int = None, marker_color=(255, 0, 0, 200)) -> str:
    """
    Render circular markers on target PNG (which may have transparent bg).
    clusters: list with centroid_px (x,y) in pixels relative to target size.
    Returns path to saved image.
    """
    pil = Image.open(target_png_path).convert("RGBA")
    draw = ImageDraw.Draw(pil, "RGBA")
    w, h = pil.size
    if marker_radius_px is None:
        marker_radius_px = max(4, int(min(w, h) * 0.02))

    for c in clusters:
        cx, cy = c["centroid_px"]
        # Ensure numeric ints
        x = int(round(cx))
        y = int(round(cy))
        r = marker_radius_px
        draw.ellipse([x - r, y - r, x + r, y + r], fill=marker_color, outline=(0, 0, 0, 255))

    if not output_path:
        output_path = "target_with_hits.png"
    pil.save(output_path, format="PNG")
    return output_path


def full_pipeline_detect_and_reconstruct(scene_img_path: str,
                                         target_png_path: str,
                                         background_path: str,
                                         output_composite_path: str,
                                         observed_distance_m: float,
                                         base_target_distance_m: float = 10.0,
                                         paper_output_px: int = 450,
                                         min_hit_area: int = 20) -> Dict:
    """
    End-to-end:
    - load scene image,
    - extract paper,
    - warp to known square,
    - detect hits,
    - normalize hit positions,
    - generate scaled target composite (using PIL) and draw hit markers in correct place,
    - save composite and return metadata.

    Returns metadata dict with detected hits (normalized coords) and filepaths.
    """
    scene = cv2.imread(scene_img_path)
    if scene is None:
        raise ValueError(f"Cannot read scene image: {scene_img_path}")

    # 1. extract paper contour
    contour = extract_paper_contour(scene)

    # 2. warp to square (pixels)
    warped = warp_paper(scene, contour, output_size_px=paper_output_px)

    # 3. detect hits on warped
    clusters = detect_hit_clusters(warped, min_area=min_hit_area)

    # 4. normalize hits
    norm_hits = normalize_hits(clusters, paper_output_px, paper_output_px)

    # 5. generate composite target scaled to observed_distance vs base_distance
    # calculate scale factor: base_distance / observed_distance (same rule we used earlier)
    scale_factor = base_target_distance_m / float(observed_distance_m)
    scale_factor = max(min(scale_factor, 1.0), 0.01)

    # Create PIL images
    background = Image.open(background_path).convert("RGBA")
    target = Image.open(target_png_path).convert("RGBA")

    # scale target
    target_w, target_h = target.size
    new_size = (max(1, int(target_w * scale_factor)), max(1, int(target_h * scale_factor)))
    target_scaled = target.resize(new_size, Image.Resampling.LANCZOS)

    # Position target centered on background with the same logic used earlier
    bg_w, bg_h = background.size
    pos_x = (bg_w - target_scaled.width) // 2
    pos_y = bg_h - target_scaled.height - 50

    # Now map normalized target coords (0..1 on paper_output_px) to pixel on scaled target
    # Note: clusters were detected on a rectified paper image; we assume the rectified paper
    # corresponds spatially to the target image area. If paper size differs from original target
    # pixels, we must rescale.
    # Determine mapping from paper px to target_scaled px:
    scale_px_x = target_scaled.width / float(paper_output_px)
    scale_px_y = target_scaled.height / float(paper_output_px)

    # Build new image and paste target
    composite = background.copy()
    composite.paste(target_scaled, (pos_x, pos_y), target_scaled)

    # Draw hits on composite at mapped positions
    draw = ImageDraw.Draw(composite, "RGBA")
    for c in clusters:
        cx_px, cy_px = c["centroid_px"]
        # Map to scaled target pixel coordinates relative to full background
        hit_x_on_target = pos_x + int(round(cx_px * scale_px_x))
        hit_y_on_target = pos_y + int(round(cy_px * scale_px_y))
        r = max(4, int(min(target_scaled.width, target_scaled.height) * 0.02))
        # draw semi-transparent black/ red ring
        draw.ellipse([hit_x_on_target - r, hit_y_on_target - r, hit_x_on_target + r, hit_y_on_target + r],
                     outline=(0, 0, 0, 255), width=2)
        draw.ellipse([hit_x_on_target - (r // 2), hit_y_on_target - (r // 2),
                      hit_x_on_target + (r // 2), hit_y_on_target + (r // 2)],
                     fill=(0, 0, 0, 180))

    # Save composite
    composite.save(output_composite_path, format="PNG")

    # Prepare metadata
    hits_meta = []
    for c in norm_hits:
        hits_meta.append({"cx_norm": c["cx"], "cy_norm": c["cy"], "area": c["area"]})

    out = {
        "composite_image": output_composite_path,
        "num_hits": len(hits_meta),
        "hits": hits_meta,
        "scale_factor": scale_factor
    }
    return out

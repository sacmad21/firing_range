from PIL import Image
import os

# Example scale mapping (can later be pulled from MongoDB)
DISTANCE_SCALE = {
    10: 1.0,
    25: 0.8,
    50: 0.6,
    100: 0.4,
    150: 0.3,
    200: 0.25,
    300: 0.2
}


TARGET_IMAGE_MARGIN = 200


def calculate_scaling_factor(base_distance: int, target_distance: int) -> float:
    """
    Calculate scaling factor for target image based on distances.

    """
    if base_distance <= 0 or target_distance <= 0:
        raise ValueError("Distances must be positive integers")

    scale = base_distance / target_distance

    # Cap scale between 0.01 and 1.0 (so it never disappears or exceeds original size)
    return max(min(scale, 1.0), 0.01)






def generate_composite_image(
    target_path: str,
    background_path: str,
    distance: int,
    output_path: str = None
) -> str:
    """
    Generate final composite image of scaled target on background.

    """
    if distance not in DISTANCE_SCALE:
        raise ValueError(f"Unsupported distance: {distance}")

    # Load images
    background = Image.open(background_path).convert("RGBA")
    target = Image.open(target_path).convert("RGBA")

    # Scale target based on distance
    scale = DISTANCE_SCALE[distance]
    new_size = (
        int(target.width * scale),
        int(target.height * scale)
    )
    target_scaled = target.resize(new_size, Image.Resampling.LANCZOS)

    # Position target in center of background
    pos_x = (background.width - target_scaled.width) // 2
#   pos_y = background.height - target_scaled.height - TARGET_IMAGE_MARGIN
    pos_y = background.height // 2 
    
    # keep some margin from bottom

 # Composite in RGBA
    composite = background.copy()
    composite.paste(target_scaled, (pos_x, pos_y), target_scaled)

    # Flatten transparency → RGB (checkerboard will disappear)
    composite_rgb = Image.new("RGB", composite.size, (255, 255, 255))  # white bg base
    composite_rgb.paste(composite, mask=composite.split()[3])  # paste with alpha

    # Save final
    if not output_path:
        output_path = "composite.png"

    composite_rgb.save(output_path, format="PNG")
    return output_path




def generate_composite_image_autoscale(
    target_path: str,
    background_path: str,
    distance: int,
    output_path: str = None,
    base_distance: int = 10
) -> str:
    """
    Generate composite image using auto-calculated scaling factor.
    If DISTANCE_SCALE map has value, use it; otherwise calculate dynamically.
    """
    scale = calculate_scaling_factor(base_distance, distance)

    # Load images
    background  = Image.open(background_path).convert("RGBA")
    target      = Image.open(target_path).convert("RGBA")

    # Scale target
    new_size = (
        int(target.width * scale),
        int(target.height * scale)
    )
    target_scaled = target.resize(new_size, Image.Resampling.LANCZOS)

    # Position target centered
    pos_x = (background.width - target_scaled.width) // 2
    pos_y = background.height - target_scaled.height - 50

    composite = background.copy()
    composite.paste(target_scaled, (pos_x, pos_y), target_scaled)

    if not output_path:
        output_path = "composite.png"
    composite.save(output_path, format="PNG")
    return output_path

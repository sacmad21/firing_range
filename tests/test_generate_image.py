import os
import pytest
from PIL import Image
import matplotlib.pyplot as plt
from firing_range_app.core.image_generator import generate_composite_image


def create_dummy_images(tmpdir):
    # Background image (solid color)
    bg_path = os.path.join(tmpdir, "background.png")
    Image.new("RGBA", (800, 600), (135, 206, 235, 255)).save(bg_path)

    # Target image (red square with transparency)
    target_path = os.path.join(tmpdir, "target.png")
    img = Image.new("RGBA", (200, 200), (255, 0, 0, 0))
    for x in range(50, 150):
        for y in range(50, 150):
            img.putpixel((x, y), (255, 0, 0, 255))
    img.save(target_path)

    return target_path, bg_path


def show_images(images_with_titles, main_title="Visualization of Image Generation", save_path=None):
    """Helper function to save images side by side with titles."""
    plt.figure(figsize=(15, 5))
    for idx, (img_path, title) in enumerate(images_with_titles, start=1):
        img = Image.open(img_path)
        plt.subplot(1, len(images_with_titles), idx)
        plt.imshow(img)
        plt.title(title)
        plt.axis("off")
    plt.suptitle(main_title, fontsize=16)

    if save_path:
        plt.savefig(save_path, bbox_inches="tight")
        print(f"[INFO] Visualization saved at: {save_path}")
    plt.close()



def test_generate_composite_image_success(tmpdir):
    target_path, bg_path = create_dummy_images(tmpdir)
    out_path = os.path.join(tmpdir, "composite.png")

    result_path = generate_composite_image(target_path, bg_path, 100, out_path)

    assert os.path.exists(result_path)
    img = Image.open(result_path)
    assert img.size == (800, 600)  # background size preserved

    # Visualize for understanding
    show_images(
        [
            (bg_path, "Background (Sky Blue)"),
            (target_path, "Target (Red Square)"),
            (result_path, "Composite Result"),
        ],
        main_title="Composite Image Generation Process",
        save_path=os.path.join(tmpdir, "visualization.png"),
    )



def test_generate_composite_invalid_distance(tmpdir):
    target_path, bg_path = create_dummy_images(tmpdir)
    with pytest.raises(ValueError):
        generate_composite_image(target_path, bg_path, 999, os.path.join(tmpdir, "fail.png"))

import os
from PIL import Image, ImageDraw

def draw_shield_icon(size: int) -> Image.Image:
    # High resolution canvas for super smooth antialiasing
    scale = 4
    canvas_size = size * scale
    img = Image.new("RGBA", (canvas_size, canvas_size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Teal Rounded Background (#0D9488)
    teal_color = (13, 148, 136, 255)
    corner_radius = int(canvas_size * 0.22)
    draw.rounded_rectangle(
        [(0, 0), (canvas_size - 1, canvas_size - 1)],
        radius=corner_radius,
        fill=teal_color
    )

    # 2. White Shield Outline
    # Shield shape points relative to canvas
    cx = canvas_size / 2
    top_y = canvas_size * 0.18
    shoulder_y = canvas_size * 0.26
    left_x = canvas_size * 0.22
    right_x = canvas_size * 0.78
    waist_y = canvas_size * 0.55
    bottom_y = canvas_size * 0.82

    shield_points = [
        (cx, top_y),
        (right_x, shoulder_y),
        (right_x, waist_y),
        (cx, bottom_y),
        (left_x, waist_y),
        (left_x, shoulder_y),
    ]

    stroke_width = max(2, int(canvas_size * 0.08))
    draw.polygon(shield_points, outline=(255, 255, 255, 255), width=stroke_width)

    # 3. White Checkmark Inside Shield
    # Checkmark points: left (0.38, 0.50) -> bottom (0.47, 0.60) -> top-right (0.64, 0.40)
    p1 = (int(canvas_size * 0.38), int(canvas_size * 0.50))
    p2 = (int(canvas_size * 0.47), int(canvas_size * 0.60))
    p3 = (int(canvas_size * 0.64), int(canvas_size * 0.40))

    draw.line([p1, p2, p3], fill=(255, 255, 255, 255), width=stroke_width, joint="miter")

    # Downsample with Lanczos for perfect anti-aliasing
    final_img = img.resize((size, size), Image.Resampling.LANCZOS)
    return final_img

def generate_all_icons():
    img16 = draw_shield_icon(16)
    img32 = draw_shield_icon(32)
    img48 = draw_shield_icon(48)
    img180 = draw_shield_icon(180)

    app_dir = os.path.abspath("frontend/src/app")
    public_dir = os.path.abspath("frontend/public")

    # 1. Save favicon.ico (containing 16x16, 32x32, 48x48)
    ico_path_app = os.path.join(app_dir, "favicon.ico")
    ico_path_pub = os.path.join(public_dir, "favicon.ico")
    img32.save(ico_path_app, format="ICO", sizes=[(16, 16), (32, 32), (48, 48)])
    img32.save(ico_path_pub, format="ICO", sizes=[(16, 16), (32, 32), (48, 48)])

    # 2. Save icon.png
    png_path_app = os.path.join(app_dir, "icon.png")
    png_path_pub = os.path.join(public_dir, "icon.png")
    img32.save(png_path_app, format="PNG")
    img32.save(png_path_pub, format="PNG")

    # 3. Save apple-icon.png
    apple_path_app = os.path.join(app_dir, "apple-icon.png")
    apple_path_pub = os.path.join(public_dir, "apple-icon.png")
    img180.save(apple_path_app, format="PNG")
    img180.save(apple_path_pub, format="PNG")

    print(f"Generated icons in {app_dir} and {public_dir}")

if __name__ == "__main__":
    generate_all_icons()

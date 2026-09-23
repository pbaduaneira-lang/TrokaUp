import os
from PIL import Image, ImageDraw, ImageOps

# Source image
src_path = 'assets/images/playstore_icon_512.png'
src = Image.open(src_path).convert('RGBA')

# Target sizes for Android mipmaps
# Density: (legacy_size, adaptive_size)
densities = {
    'mipmap-mdpi': (48, 108),
    'mipmap-hdpi': (72, 162),
    'mipmap-xhdpi': (96, 216),
    'mipmap-xxhdpi': (144, 324),
    'mipmap-xxxhdpi': (192, 432),
}

# Target sizes for Android splash screens
splash_densities = {
    'drawable-mdpi': 288,
    'drawable-hdpi': 432,
    'drawable-xhdpi': 576,
    'drawable-xxhdpi': 864,
    'drawable-xxxhdpi': 1152,
}

res_base = 'android/app/src/main/res'
bg_color = (14, 15, 33, 255) # #0E0F21

# 1. Generate updated assets/images/icon.png and assets/images/adaptive-icon.png (1024x1024)
icon_1024 = src.resize((1024, 1024), Image.Resampling.LANCZOS)
icon_1024.save('assets/images/icon.png', 'PNG')

# Adaptive icon foreground 1024x1024: content placed in central safe zone (approx 70% of 1024 = ~716px)
adaptive_1024 = Image.new('RGBA', (1024, 1024), (0, 0, 0, 0))
content_scaled_1024 = src.resize((720, 720), Image.Resampling.LANCZOS)
pos_1024 = ((1024 - 720) // 2, (1024 - 720) // 2)
adaptive_1024.paste(content_scaled_1024, pos_1024, content_scaled_1024)
adaptive_1024.save('assets/images/adaptive-icon.png', 'PNG')

# 2. Generate each density for Android mipmaps
for folder, (legacy_size, adaptive_size) in densities.items():
    dir_path = os.path.join(res_base, folder)
    os.makedirs(dir_path, exist_ok=True)
    
    # a) ic_launcher.webp (legacy full icon)
    legacy_img = src.resize((legacy_size, legacy_size), Image.Resampling.LANCZOS)
    legacy_img.save(os.path.join(dir_path, 'ic_launcher.webp'), 'WEBP', quality=100)
    
    # b) ic_launcher_round.webp (circular mask for legacy round launcher)
    round_mask = Image.new('L', (legacy_size, legacy_size), 0)
    draw_round = ImageDraw.Draw(round_mask)
    draw_round.ellipse((0, 0, legacy_size - 1, legacy_size - 1), fill=255)
    round_img = Image.new('RGBA', (legacy_size, legacy_size), (0, 0, 0, 0))
    round_img.paste(legacy_img, (0, 0), round_mask)
    round_img.save(os.path.join(dir_path, 'ic_launcher_round.webp'), 'WEBP', quality=100)
    
    # c) ic_launcher_background.webp (adaptive background)
    bg_img = Image.new('RGBA', (adaptive_size, adaptive_size), bg_color)
    bg_img.save(os.path.join(dir_path, 'ic_launcher_background.webp'), 'WEBP', quality=100)
    
    # d) ic_launcher_foreground.webp (adaptive foreground centered in safe zone ~70%)
    target_fg_content_size = int(adaptive_size * 0.70)
    fg_content = src.resize((target_fg_content_size, target_fg_content_size), Image.Resampling.LANCZOS)
    fg_img = Image.new('RGBA', (adaptive_size, adaptive_size), (0, 0, 0, 0))
    fg_pos = ((adaptive_size - target_fg_content_size) // 2, (adaptive_size - target_fg_content_size) // 2)
    fg_img.paste(fg_content, fg_pos, fg_content)
    fg_img.save(os.path.join(dir_path, 'ic_launcher_foreground.webp'), 'WEBP', quality=100)
    
    # e) ic_launcher_monochrome.webp (monochrome version)
    mono_content = fg_content.convert('L')
    mono_img = Image.new('RGBA', (adaptive_size, adaptive_size), (0, 0, 0, 0))
    mono_tinted = ImageOps.colorize(mono_content, black="#000000", white="#FFFFFF")
    mono_img.paste(mono_tinted, fg_pos, fg_content.split()[3]) # use alpha mask
    mono_img.save(os.path.join(dir_path, 'ic_launcher_monochrome.webp'), 'WEBP', quality=100)

# 3. Generate splashscreen_logo.png for all drawable folders
for folder, size in splash_densities.items():
    dir_path = os.path.join(res_base, folder)
    os.makedirs(dir_path, exist_ok=True)
    splash_logo = src.resize((size, size), Image.Resampling.LANCZOS)
    splash_logo.save(os.path.join(dir_path, 'splashscreen_logo.png'), 'PNG')

print("Successfully generated all Android mipmaps, drawables, and asset icons!")

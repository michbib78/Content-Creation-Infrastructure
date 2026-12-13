# -*- coding: utf-8 -*-
# ------------------------------------------------------------------
# إيه ده؟
#   بيصغّر أو يكبّر كل الصور في مجلد واحد لمقاس العرض المطلوب،
#   وبيحافظ على نسبة الطول والعرض، ويحفظ الناتج في مجلد output.
#   بيستخدم Pillow.
#
# إزاي تشغله؟
#   pip install pillow
#   python resize_images.py ./images 1080
# ------------------------------------------------------------------
import os
import sys

from PIL import Image

EXTS = (".jpg", ".jpeg", ".png", ".webp")


def main() -> None:
    if len(sys.argv) < 3:
        print("الاستخدام: python resize_images.py <مجلد الصور> <العرض>")
        raise SystemExit(1)

    folder = sys.argv[1]
    width = int(sys.argv[2])
    out_dir = os.path.join(folder, "output")
    os.makedirs(out_dir, exist_ok=True)

    count = 0
    for name in sorted(os.listdir(folder)):
        if not name.lower().endswith(EXTS):
            continue
        path = os.path.join(folder, name)
        with Image.open(path) as img:
            img = img.convert("RGB")
            ratio = width / img.width
            height = int(img.height * ratio)
            resized = img.resize((width, height), Image.LANCZOS)
            out_path = os.path.join(out_dir, name)
            resized.save(out_path, quality=90)
        print("تم:", out_path)
        count += 1

    print("خلصنا.", count, "صورة.")


if __name__ == "__main__":
    main()

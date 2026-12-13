# -*- coding: utf-8 -*-
# ------------------------------------------------------------------
# إيه ده؟
#   بيشيل خلفية الصورة ويسيب العنصر لوحده بخلفية شفافة (PNG)،
#   باستخدام rembg. مفيد للصور والمنتجات واللوجو.
#
# إزاي تشغله؟
#   pip install rembg pillow
#   python remove_background.py photo.jpg
#   python remove_background.py photo.jpg out.png
#
# أول مرة بس هينزّل موديل صغير (حوالي 170 ميجا).
# ------------------------------------------------------------------
import os
import sys

from PIL import Image
from rembg import remove


def main() -> None:
    if len(sys.argv) < 2:
        print("الاستخدام: python remove_background.py photo.jpg [out.png]")
        raise SystemExit(1)

    source = sys.argv[1]
    output = sys.argv[2] if len(sys.argv) > 2 else os.path.splitext(source)[0] + "_no_bg.png"

    if not os.path.exists(source):
        print("الملف مش موجود:", source)
        raise SystemExit(1)

    result = remove(Image.open(source))
    result.save(output)
    print("تم:", output)


if __name__ == "__main__":
    main()

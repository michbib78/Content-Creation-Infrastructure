# -*- coding: utf-8 -*-
# ------------------------------------------------------------------
# إيه ده؟
#   سكربت بيولّد صورة من وصف مكتوب (نص انجليزي بيطلع نتيجة أحسن)،
#   باستخدام مكتبة Diffusers وموديل مفتوح.
#
# إزاي تشغله؟
#   pip install diffusers transformers accelerate torch
#   python generate_image.py "a travel poster of cairo at sunset"
#   python generate_image.py "وصف الصورة" --steps 4 --size 1024
#
# ملاحظة: توليد الصور محتاج جهاز قوي (كارت شاشة). أول تشغيل بينزّل
# الموديل وحجمه كبير، وبعد كده بيشتغل من غير إنترنت.
# ------------------------------------------------------------------
import argparse
import datetime

import torch
from diffusers import AutoPipelineForText2Image

MODEL = "black-forest-labs/FLUX.1-schnell"  # موديل مفتوح برخصة Apache-2.0


def main() -> None:
    parser = argparse.ArgumentParser(description="توليد صورة من وصف مكتوب")
    parser.add_argument("prompt", help="وصف الصورة")
    parser.add_argument("--steps", type=int, default=4, help="عدد خطوات التوليد")
    parser.add_argument("--size", type=int, default=1024, help="مقاس الصورة")
    args = parser.parse_args()

    dtype = torch.bfloat16 if torch.cuda.is_available() else torch.float32
    pipe = AutoPipelineForText2Image.from_pretrained(MODEL, torch_dtype=dtype)
    if torch.cuda.is_available():
        pipe = pipe.to("cuda")

    image = pipe(
        prompt=args.prompt,
        num_inference_steps=args.steps,
        height=args.size,
        width=args.size,
    ).images[0]

    stamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M")
    path = f"image_{stamp}.png"
    image.save(path)
    print("تم:", path)


if __name__ == "__main__":
    main()

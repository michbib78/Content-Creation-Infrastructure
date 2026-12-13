# -*- coding: utf-8 -*-
# ------------------------------------------------------------------
# إيه ده؟
#   سكربت بيحوّل نص مكتوب لصوت بشري (تعليق صوتي) على جهازك،
#   باستخدام Piper. الناتج ملف wav جاهز يتحط في الفيديو.
#
# إزاي تشغله؟
#   1) pip install piper-tts
#   2) نزّل صوت عربي مرة واحدة من:
#      https://huggingface.co/rhasspy/piper-voices/tree/main/ar/ar_JO/kareem/medium
#      هتحتاج ملفين: ar_JO-kareem-medium.onnx و ar_JO-kareem-medium.onnx.json
#      وحطهم جنب السكربت ده.
#   3) python text_to_speech.py "النص اللي عايزه يتقال" out.wav
#      أو من ملف:  python text_to_speech.py script.txt out.wav
# ------------------------------------------------------------------
import os
import subprocess
import sys

VOICE = "ar_JO-kareem-medium.onnx"


def read_text(value: str) -> str:
    """لو القيمة دي مسار ملف موجود، نقراه. غير كده نعتبرها النص نفسه."""
    if os.path.exists(value):
        with open(value, "r", encoding="utf-8") as f:
            return f.read()
    return value


def main() -> None:
    if len(sys.argv) < 2:
        print('الاستخدام: python text_to_speech.py "النص" [out.wav]')
        raise SystemExit(1)

    text = read_text(sys.argv[1])
    output = sys.argv[2] if len(sys.argv) > 2 else "voice.wav"

    if not os.path.exists(VOICE):
        print("ملف الصوت مش موجود:", VOICE)
        print("نزّله من اللينك اللي فوق وحطه جنب السكربت.")
        raise SystemExit(1)

    subprocess.run(
        ["piper", "--model", VOICE, "--output_file", output],
        input=text.encode("utf-8"),
        check=True,
    )
    print("تم:", output)


if __name__ == "__main__":
    main()

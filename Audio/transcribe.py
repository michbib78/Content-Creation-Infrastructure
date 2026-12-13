# -*- coding: utf-8 -*-
# ------------------------------------------------------------------
# إيه ده؟
#   سكربت بيحوّل أي ملف صوت أو فيديو لكلام مكتوب، وبيطلع ملفين:
#   - ملف .txt فيه النص كله
#   - ملف .srt فيه الترجمة بالتوقيت، جاهز تحرقه على الفيديو
#   بيستخدم faster-whisper (نسخة سريعة من Whisper).
#
# إزاي تشغله؟
#   pip install faster-whisper
#   python transcribe.py input.mp3
#   python transcribe.py input.mp4 medium ar     (موديل أكبر ودقة أعلى)
#
# أول مرة بس هينزّل الموديل (حجمه بيختلف حسب الحجم اللي تختاره).
# ------------------------------------------------------------------
import os
import sys

from faster_whisper import WhisperModel


def srt_time(seconds: float) -> str:
    """بيحوّل الثواني لصيغة التوقيت اللي بيفهمها ملف srt."""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = seconds % 60
    return f"{hours:02d}:{minutes:02d}:{secs:06.3f}".replace(".", ",")


def main() -> None:
    if len(sys.argv) < 2:
        print("الاستخدام: python transcribe.py input.mp3 [small|medium|large-v3] [ar]")
        raise SystemExit(1)

    source = sys.argv[1]
    model_size = sys.argv[2] if len(sys.argv) > 2 else "small"
    language = sys.argv[3] if len(sys.argv) > 3 else "ar"

    if not os.path.exists(source):
        print("الملف مش موجود:", source)
        raise SystemExit(1)

    print("بجهّز الموديل:", model_size)
    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments, info = model.transcribe(source, language=language, vad_filter=True)
    print("اللغة اللي اتكشفت:", info.language)

    base = os.path.splitext(source)[0]
    srt_path = base + ".srt"
    txt_path = base + ".txt"

    with open(srt_path, "w", encoding="utf-8") as srt, open(
        txt_path, "w", encoding="utf-8"
    ) as txt:
        for index, segment in enumerate(segments, start=1):
            text = segment.text.strip()
            srt.write(
                f"{index}\n{srt_time(segment.start)} --> {srt_time(segment.end)}\n{text}\n\n"
            )
            txt.write(text + "\n")
            print(text)

    print("\nتم:", txt_path)
    print("تم:", srt_path)


if __name__ == "__main__":
    main()

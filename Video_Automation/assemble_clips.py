# -*- coding: utf-8 -*-
# ------------------------------------------------------------------
# إيه ده؟
#   بيجمع أكتر من مقطع فيديو في فيديو واحد بالترتيب، ولو حبيت
#   بيحط موسيقى خلفية بصوت واطي. بيستخدم MoviePy.
#
# إزاي تشغله؟
#   pip install moviepy
#   python assemble_clips.py out.mp4 clip1.mp4 clip2.mp4 clip3.mp4
#   python assemble_clips.py out.mp4 clip1.mp4 clip2.mp4 --music song.mp3
# ------------------------------------------------------------------
import argparse
import os

try:
    from moviepy import AudioFileClip, VideoFileClip, concatenate_videoclips
except ImportError:  # نسخة MoviePy الأقدم
    from moviepy.editor import AudioFileClip, VideoFileClip, concatenate_videoclips


def main() -> None:
    parser = argparse.ArgumentParser(description="تجميع مقاطع الفيديو في فيديو واحد")
    parser.add_argument("output", help="اسم ملف الناتج")
    parser.add_argument("clips", nargs="+", help="ملفات المقاطع بالترتيب")
    parser.add_argument("--music", help="ملف موسيقى خلفية (اختياري)")
    args = parser.parse_args()

    for clip in args.clips:
        if not os.path.exists(clip):
            print("المقطع مش موجود:", clip)
            raise SystemExit(1)

    loaded = [VideoFileClip(path) for path in args.clips]
    final = concatenate_videoclips(loaded, method="compose")

    if args.music and os.path.exists(args.music):
        music = AudioFileClip(args.music).with_volume_scaled(0.15) if hasattr(
            AudioFileClip(args.music), "with_volume_scaled"
        ) else AudioFileClip(args.music).volumex(0.15)
        music = music.subclipped(0, min(music.duration, final.duration)) if hasattr(
            music, "subclipped"
        ) else music.subclip(0, min(music.duration, final.duration))
        final = final.with_audio(music) if hasattr(final, "with_audio") else final.set_audio(music)

    final.write_videofile(args.output, codec="libx264", audio_codec="aac")
    print("تم:", args.output)


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
# ------------------------------------------------------------------
# إيه ده؟
#   ده الـ pipeline كامل في كوماند واحد: بيقص المقاطع ويوحّدها على
#   1080×1920 / 30fps، بيحط اللوجو بجلو أبيض، بيرسم شريط أرقام
#   الواتساب تحت، بيمكس الصوت لو فيه تعليق/موسيقى، وبيطلع شيت فريمات
#   للمراجعة. بيستخدم باقي السكربتات اللي في نفس المجلد.
#
# إزاي تشغله؟
#   python build_reel.py --shot a.mp4:3-5.3 --shot b.mp4:8-10.4 ^
#       --logo ../Visuals/soliman_logo_white.png ^
#       --number 01050500639 --number 01227877540 --out reel.mp4
#   ولو فيه صوت:
#   python build_reel.py --shot a.mp4:3-5.3 --voice voice.wav --music track.mp3 ^
#       --logo ../Visuals/soliman_logo_white.png -n 01050500639 -n 01227877540 --out reel.mp4
#   (^ في ويندوز، و \ في ماك/لينكس)
# ------------------------------------------------------------------
import argparse
import os
import subprocess
import sys
import tempfile

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from brand_overlay import render_overlay_png, has_audio  # noqa: E402
from whatsapp_pill import render_pill_png  # noqa: E402


def run(cmd):
    print("> " + " ".join(cmd))
    p = subprocess.run(cmd, text=True)
    if p.returncode != 0:
        raise SystemExit("فشل: " + " ".join(cmd))


def main():
    ap = argparse.ArgumentParser(description="الـ pipeline الكامل للريل")
    ap.add_argument("--shot", action="append", required=True,
                    help="مقطع: file.mp4:start-end (كررها لكل مقطع)")
    ap.add_argument("--logo", help="لوجو أبيض PNG (من غيره مفيش لوجو)")
    ap.add_argument("--logo-position", default="top-right")
    ap.add_argument("--logo-width", type=int, default=300)
    ap.add_argument("--logo-glow", type=int, default=26)
    ap.add_argument("-n", "--number", action="append", default=[],
                    help="رقم واتساب (كررها لكل رقم)")
    ap.add_argument("--glyph", default=os.path.join(
        os.path.dirname(HERE), "Visuals", "whatsapp_glyph.png"))
    ap.add_argument("--pill-bottom", type=int, default=150)
    ap.add_argument("--voice", help="تعليق صوتي wav/mp3")
    ap.add_argument("--music", help="موسيقى mp3/wav")
    ap.add_argument("--music-gain", type=float, default=-20.0)
    ap.add_argument("--size", default="1080x1920")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--crf", type=int, default=18)
    ap.add_argument("--preset", default="veryfast")
    ap.add_argument("--sheet", help="مسار شيت الفريمات (اختياري)")
    ap.add_argument("--sheet-count", type=int, default=8)
    ap.add_argument("--out", required=True, help="الفيديو النهائي")
    args = ap.parse_args()

    W, H = [int(v) for v in args.size.lower().split("x")]
    tmp = tempfile.mkdtemp(prefix="reel_")
    cut = os.path.join(tmp, "cut.mp4")
    try:
        # 1) القص والتوحيد والجمع
        run([sys.executable, os.path.join(HERE, "vertical_cut.py"), cut,
             "--width", str(W), "--height", str(H), "--fps", str(args.fps),
             "--crf", str(args.crf), "--preset", args.preset] + args.shot)

        # 2) طبقة اللوجو + الشريط في صورة واحدة (كودّة واحدة بس)
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        if args.logo:
            p = os.path.join(tmp, "logo.png")
            render_overlay_png(args.logo, p, (W, H), args.logo_position,
                               args.logo_width, 48, args.logo_glow)
            layer.alpha_composite(Image.open(p).convert("RGBA"))
        if args.number:
            p = os.path.join(tmp, "pill.png")
            render_pill_png(p, args.number, size=(W, H), glyph_path=args.glyph,
                            bottom=args.pill_bottom)
            layer.alpha_composite(Image.open(p).convert("RGBA"))
        branded = os.path.join(tmp, "branded.mp4")
        if args.logo or args.number:
            layer_png = os.path.join(tmp, "layer.png")
            layer.save(layer_png)
            audio = ["-c:a", "copy"] if has_audio(cut) else ["-an"]
            run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", cut,
                 "-i", layer_png, "-filter_complex",
                 "[0:v][1:v]overlay=0:0:format=auto", "-c:v", "libx264",
                 "-preset", args.preset, "-crf", str(args.crf), "-pix_fmt",
                 "yuv420p"] + audio + ["-movflags", "+faststart", branded])
        else:
            branded = cut

        # 3) الصوت
        if args.voice or args.music:
            cmd = [sys.executable, os.path.join(HERE, os.pardir, "Audio",
                                                "mix_audio.py"),
                   branded, args.out, "--music-gain", str(args.music_gain)]
            if args.voice:
                cmd += ["--voice", args.voice]
            if args.music:
                cmd += ["--music", args.music]
            run(cmd)
        else:
            run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i",
                 branded, "-c", "copy", "-movflags", "+faststart", args.out])

        # 4) شيت الفريمات للمراجعة
        if args.sheet:
            run([sys.executable, os.path.join(HERE, "frame_sheet.py"), args.out,
                 args.sheet, "--count", str(args.sheet_count)])
    finally:
        for name in os.listdir(tmp):
            try:
                os.remove(os.path.join(tmp, name))
            except OSError:
                pass
        try:
            os.rmdir(tmp)
        except OSError:
            pass

    print("خلص الريل: " + args.out)


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
# ------------------------------------------------------------------
# إيه ده؟
#   بيحط اللوجو على الفيديو: لوجو أبيض من غير أي بوكس وراه، حواليه
#   جلو أبيض ناعم، وتحته شادو خفيف عشان يبان على أي خلفية.
#   بيستخدم Pillow + FFmpeg.
#
# إزاي تشغله؟
#   python brand_overlay.py in.mp4 out.mp4 --logo Visuals/soliman_logo_white.png
#   python brand_overlay.py in.mp4 out.mp4 --logo logo.png --position top-left --width 280
#   ولو عايز صورة اللوجو لوحدها (من غير فيديو) عشان تركّبها انت:
#   python brand_overlay.py --logo logo.png --render-png overlay.png
# ------------------------------------------------------------------
import argparse
import os
import subprocess
import sys

from PIL import Image, ImageFilter

POSITIONS = ("top-right", "top-left", "bottom-right", "bottom-left")


def hex_rgba(value, alpha=255):
    v = value.lstrip("#")
    return (int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16), alpha)


def load_logo(path, width):
    logo = Image.open(path).convert("RGBA")
    ratio = width / float(logo.width)
    return logo.resize((int(width), max(1, int(round(logo.height * ratio)))),
                       Image.LANCZOS)


def place(size, logo_size, position, margin):
    W, H = size
    lw, lh = logo_size
    if position.endswith("right"):
        x = W - lw - margin
    else:
        x = margin
    if position.startswith("top"):
        y = margin
    else:
        y = H - lh - margin
    return x, y


def render_overlay_png(logo_path, out_png, size=(1080, 1920),
                       position="top-right", width=300, margin=48,
                       glow=26, glow_opacity=0.95, shadow=0.55,
                       shadow_offset=10, background=None):
    """يرسم طبقة شفافة فيها الشادو + الجلو + اللوجو ويحفظها PNG."""
    if position not in POSITIONS:
        raise SystemExit("مكان غلط: %s (الاختيارات: %s)" % (position, ", ".join(POSITIONS)))
    canvas = Image.new("RGBA", size, (0, 0, 0, 0))
    logo = load_logo(logo_path, width)
    x, y = place(size, logo.size, position, margin)
    alpha = logo.split()[3]

    # 1) الشادو: نسخة سودة من اللوجو، متبهدلة، متزحزحة لتحت شوية.
    if shadow > 0:
        pad = glow * 3
        big = Image.new("L", (logo.width + pad * 2, logo.height + pad * 2), 0)
        big.paste(alpha, (pad, pad))
        big = big.filter(ImageFilter.GaussianBlur(max(1, glow * 0.9)))
        sh = Image.new("RGBA", big.size, (0, 0, 0, 0))
        sh.putalpha(big.point(lambda v: int(v * shadow)))
        canvas.alpha_composite(sh, (x - pad, y - pad + shadow_offset))

    # 2) الجلو الأبيض: نسخة من اللوجو متكبيرة ومتبهدلة، لونها أبيض.
    if glow > 0:
        pad = glow * 3
        big = Image.new("L", (logo.width + pad * 2, logo.height + pad * 2), 0)
        big.paste(alpha, (pad, pad))
        big = big.filter(ImageFilter.MaxFilter(3))          # يوسّع الشكل شوية
        big = big.filter(ImageFilter.GaussianBlur(glow * 0.5))
        soft = big.filter(ImageFilter.GaussianBlur(glow))    # هالة أوسع وأخف
        layer = Image.new("RGBA", big.size, (255, 255, 255, 0))
        a = Image.blend(big, soft, 0.45).point(lambda v: int(v * glow_opacity))
        layer.putalpha(a)
        canvas.alpha_composite(layer, (x - pad, y - pad))

    # 3) اللوجو نفسه فوقهم.
    canvas.alpha_composite(logo, (x, y))

    if background:
        bg = Image.new("RGBA", size, hex_rgba(background))
        bg.alpha_composite(canvas)
        canvas = bg
    canvas.save(out_png)
    return out_png


def has_audio(path):
    p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a",
                        "-show_entries", "stream=index", "-of", "csv=p=0", path],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return bool(p.stdout.strip())


def run(cmd):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if p.returncode != 0:
        sys.stderr.write(p.stderr[-4000:])
        raise SystemExit("ffmpeg فشل:\n" + " ".join(cmd))


def apply_png(video_in, video_out, png, crf=18):
    audio = ["-c:a", "copy"] if has_audio(video_in) else ["-an"]
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", video_in,
         "-i", png, "-filter_complex", "[0:v][1:v]overlay=0:0:format=auto",
         "-c:v", "libx264", "-preset", "medium", "-crf", str(crf),
         "-pix_fmt", "yuv420p"] + audio + ["-movflags", "+faststart", video_out])
    return video_out


def main():
    ap = argparse.ArgumentParser(description="لوجو أبيض بجلو وشادو على الفيديو")
    ap.add_argument("video_in", nargs="?", help="الفيديو الأصلي")
    ap.add_argument("video_out", nargs="?", help="الفيديو الناتج")
    ap.add_argument("--logo", required=True, help="ملف اللوجو PNG بخلفية شفافة")
    ap.add_argument("--position", default="top-right", choices=POSITIONS)
    ap.add_argument("--width", type=int, default=300, help="عرض اللوجو بالبكسل")
    ap.add_argument("--margin", type=int, default=48, help="المسافة من الحرف")
    ap.add_argument("--glow", type=int, default=26, help="حجم الجلو الأبيض")
    ap.add_argument("--glow-opacity", type=float, default=0.95)
    ap.add_argument("--shadow", type=float, default=0.40, help="قوة الشادو (0 = من غيره)")
    ap.add_argument("--shadow-offset", type=int, default=6)
    ap.add_argument("--size", default="1080x1920", help="مقاس الكادر: عرضxطول")
    ap.add_argument("--crf", type=int, default=18)
    ap.add_argument("--render-png", dest="render_png", help="احفظ طبقة اللوجو PNG بس واقف")
    args = ap.parse_args()

    W, H = [int(v) for v in args.size.lower().split("x")]
    if args.render_png:
        render_overlay_png(args.logo, args.render_png, (W, H), args.position,
                           args.width, args.margin, args.glow,
                           args.glow_opacity, args.shadow, args.shadow_offset)
        print("اتحفظت طبقة اللوجو: " + args.render_png)
        return

    if not args.video_in or not args.video_out:
        raise SystemExit("محتاج in.mp4 و out.mp4 (أو استخدم --render-png)")

    tmp_png = args.video_out + ".logo.png"
    try:
        render_overlay_png(args.logo, tmp_png, (W, H), args.position, args.width,
                           args.margin, args.glow, args.glow_opacity,
                           args.shadow, args.shadow_offset)
        apply_png(args.video_in, args.video_out, tmp_png, args.crf)
    finally:
        if os.path.exists(tmp_png):
            os.remove(tmp_png)
    print("خلص: " + args.video_out)


if __name__ == "__main__":
    main()

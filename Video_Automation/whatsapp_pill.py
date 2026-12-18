# -*- coding: utf-8 -*-
# ------------------------------------------------------------------
# إيه ده؟
#   بيرسم شريط (بيل) كحلي غامق تحت الفيديو، جواه أيقونة واتساب ذهبية
#   وأرقام التليفونات بالأبيض. بيستخدم Pillow + FFmpeg.
#
# إزاي تشغله؟
#   python whatsapp_pill.py in.mp4 out.mp4 --number 01050500639 --number 01227877540
#   python whatsapp_pill.py in.mp4 out.mp4 -n 01050500639 -n 01227877540 --bottom 150
#   ولو عايز الشريط لوحده PNG:
#   python whatsapp_pill.py --number 01050500639 --number 01227877540 --render-png pill.png
# ------------------------------------------------------------------
import argparse
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
    "C:/Windows/Fonts/segoeuib.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/Library/Fonts/Arial Bold.ttf",
]


def hex_rgba(value, alpha=255):
    v = value.lstrip("#")
    return (int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16), alpha)


def find_font(explicit=None):
    if explicit:
        if not os.path.isfile(explicit):
            raise SystemExit("ملف الخط مش موجود: " + explicit)
        return explicit
    for path in FONT_CANDIDATES:
        if os.path.isfile(path):
            return path
    raise SystemExit("مفيش خط مناسب. مرّر --font بمسار خط TTF.")


def render_pill_png(out_png, numbers, size=(1080, 1920), glyph_path=None,
                    bg="#0B1B33", gold="#D4AF37", text_color="#FFFFFF",
                    height=104, bottom=150, font_path=None, text_size=46,
                    glyph_size=58, opacity=235, shadow=0.45):
    if not numbers:
        raise SystemExit("محتاج رقم واحد على الأقل: --number 01xxxxxxxxx")
    font = ImageFont.truetype(find_font(font_path), text_size)

    # قيس النصوص الأول عشان نعرف عرض الشريط
    probe = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    widths = []
    for n in numbers:
        box = probe.textbbox((0, 0), n, font=font)
        widths.append(box[2] - box[0])
    text_h = probe.textbbox((0, 0), numbers[0], font=font)[3]

    pad = int(height * 0.34)
    gap = int(height * 0.20)
    divider_w = int(height * 0.16)
    glyph_w = glyph_size if glyph_path and os.path.isfile(glyph_path) else 0

    content = glyph_w + (gap if glyph_w else 0)
    content += sum(widths) + divider_w * (len(numbers) - 1)
    pill_w = content + pad * 2
    pill_h = height
    radius = pill_h // 2

    pill = Image.new("RGBA", (pill_w, pill_h), (0, 0, 0, 0))
    d = ImageDraw.Draw(pill)
    d.rounded_rectangle([0, 0, pill_w - 1, pill_h - 1], radius=radius,
                        fill=hex_rgba(bg, opacity))

    x = pad
    cy = pill_h // 2
    if glyph_w:
        glyph = Image.open(glyph_path).convert("RGBA").resize(
            (glyph_w, glyph_w), Image.LANCZOS)
        pill.alpha_composite(glyph, (x, cy - glyph_w // 2))
        x += glyph_w + gap

    for i, n in enumerate(numbers):
        box = d.textbbox((0, 0), n, font=font)
        ty = cy - (box[3] - box[1]) // 2 - box[1]
        d.text((x, ty), n, font=font, fill=hex_rgba(text_color))
        x += widths[i]
        if i < len(numbers) - 1:
            dx = x + divider_w // 2
            d.line([(dx, cy - height * 0.22), (dx, cy + height * 0.22)],
                   fill=hex_rgba(gold, 190), width=max(2, height // 40))
            x += divider_w

    canvas = Image.new("RGBA", size, (0, 0, 0, 0))
    px = (size[0] - pill_w) // 2
    py = size[1] - bottom - pill_h
    if shadow > 0:
        sh = Image.new("RGBA", pill.size, (0, 0, 0, 0))
        sh.putalpha(pill.split()[3].point(lambda v: int(v * shadow)))
        sh = sh.filter(ImageFilter.GaussianBlur(12))
        canvas.alpha_composite(sh, (px, py + 6))
    canvas.alpha_composite(pill, (px, py))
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


def main():
    ap = argparse.ArgumentParser(description="شريط أرقام الواتساب تحت الفيديو")
    ap.add_argument("video_in", nargs="?", help="الفيديو الأصلي")
    ap.add_argument("video_out", nargs="?", help="الفيديو الناتج")
    ap.add_argument("-n", "--number", action="append", required=True,
                    help="رقم تليفون (كررها لكل رقم)")
    ap.add_argument("--glyph", default=os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "Visuals", "whatsapp_glyph.png"), help="أيقونة واتساب ذهبية PNG")
    ap.add_argument("--bg", default="#0B1B33", help="لون الشريط (كحلي)")
    ap.add_argument("--gold", default="#D4AF37", help="لون الأيقونة والخط الفاصل")
    ap.add_argument("--text-color", default="#FFFFFF")
    ap.add_argument("--height", type=int, default=104)
    ap.add_argument("--bottom", type=int, default=150, help="المسافة من تحت")
    ap.add_argument("--text-size", type=int, default=46)
    ap.add_argument("--glyph-size", type=int, default=58)
    ap.add_argument("--font", help="مسار خط TTF (اختياري)")
    ap.add_argument("--opacity", type=int, default=235)
    ap.add_argument("--size", default="1080x1920")
    ap.add_argument("--crf", type=int, default=18)
    ap.add_argument("--render-png", dest="render_png")
    args = ap.parse_args()

    W, H = [int(v) for v in args.size.lower().split("x")]
    kw = dict(size=(W, H), glyph_path=args.glyph, bg=args.bg, gold=args.gold,
              text_color=args.text_color, height=args.height, bottom=args.bottom,
              font_path=args.font, text_size=args.text_size,
              glyph_size=args.glyph_size, opacity=args.opacity)

    if args.render_png:
        render_pill_png(args.render_png, args.number, **kw)
        print("اتحفظ الشريط: " + args.render_png)
        return
    if not args.video_in or not args.video_out:
        raise SystemExit("محتاج in.mp4 و out.mp4 (أو استخدم --render-png)")

    tmp = args.video_out + ".pill.png"
    try:
        render_pill_png(tmp, args.number, **kw)
        audio = ["-c:a", "copy"] if has_audio(args.video_in) else ["-an"]
        run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
             "-i", args.video_in, "-i", tmp, "-filter_complex",
             "[0:v][1:v]overlay=0:0:format=auto", "-c:v", "libx264",
             "-preset", "medium", "-crf", str(args.crf), "-pix_fmt", "yuv420p"]
            + audio + ["-movflags", "+faststart", args.video_out])
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    print("خلص: " + args.video_out)


if __name__ == "__main__":
    main()

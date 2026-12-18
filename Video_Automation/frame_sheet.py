# -*- coding: utf-8 -*-
# ------------------------------------------------------------------
# إيه ده؟
#   بيطلع شيت فريمات (صور صغيرة من الفيديو جنب بعض) عشان تراجع
#   الفيديو بسرعة قبل ما تنزله: كل كادر مكتوب جنبه وقته.
#   بيستخدم FFmpeg + Pillow.
#
# إزاي تشغله؟
#   python frame_sheet.py in.mp4 sheet.jpg
#   python frame_sheet.py in.mp4 sheet.jpg --count 12 --cols 4 --thumb-width 320
# ------------------------------------------------------------------
import argparse
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont


def probe_duration(path):
    p = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "format=duration", "-of", "default=nw=1:nk=1", path],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return float(p.stdout.strip())


def main():
    ap = argparse.ArgumentParser(description="شيت فريمات للمراجعة")
    ap.add_argument("video")
    ap.add_argument("out", help="صورة الناتج، مثال sheet.jpg")
    ap.add_argument("--count", type=int, default=8, help="عدد الفريمات")
    ap.add_argument("--cols", type=int, default=4, help="عدد الأعمدة")
    ap.add_argument("--thumb-width", type=int, default=300)
    ap.add_argument("--gap", type=int, default=8)
    args = ap.parse_args()

    duration = probe_duration(args.video)
    tmp = tempfile.mkdtemp(prefix="sheet_")
    frames = []
    try:
        for i in range(args.count):
            t = duration * (i + 0.5) / args.count
            out = os.path.join(tmp, "%02d.png" % i)
            subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                            "-ss", "%.3f" % t, "-i", args.video, "-frames:v", "1",
                            "-vf", "scale=%d:-1" % args.thumb_width, out],
                           check=True)
            frames.append((t, Image.open(out).convert("RGB")))

        tw, th = frames[0][1].size
        rows = (len(frames) + args.cols - 1) // args.cols
        label_h = 26
        W = args.cols * tw + (args.cols + 1) * args.gap
        H = rows * (th + label_h) + (rows + 1) * args.gap
        sheet = Image.new("RGB", (W, H), (18, 18, 18))
        d = ImageDraw.Draw(sheet)
        try:
            font = ImageFont.truetype(
                "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
        except OSError:
            font = ImageFont.load_default()

        for i, (t, img) in enumerate(frames):
            r, c = divmod(i, args.cols)
            x = args.gap + c * (tw + args.gap)
            y = args.gap + r * (th + label_h + args.gap)
            sheet.paste(img, (x, y))
            d.text((x + 4, y + th + 3), "%.2fs" % t, fill=(235, 235, 235), font=font)

        sheet.save(args.out, quality=90)
    finally:
        for i in range(args.count):
            p = os.path.join(tmp, "%02d.png" % i)
            if os.path.exists(p):
                os.remove(p)
        try:
            os.rmdir(tmp)
        except OSError:
            pass
    print("خلص: %s  (%d فريم من %s)" % (args.out, args.count, args.video))


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
# ------------------------------------------------------------------
# إيه ده؟
#   بيقص اللحظات اللي انت عايزها من مقاطع الفيديو، ويحوّل كل مقطع
#   لمقاس ريلز عمودي 1080×1920 بـ 30 فريم في الثانية (قص من النص
#   من غير ما الصورة تتلخبط)، وبعدين بيجمعهم في فيديو واحد بالترتيب.
#   بيستخدم FFmpeg، فلازم يكون متسطّب على الجهاز.
#
# إزاي تشغله؟
#   python vertical_cut.py out.mp4 shot1.mp4:3.0-5.3 shot2.mp4:8.0-10.4
#   python vertical_cut.py out.mp4 clip.mp4:0-6 --width 1080 --height 1920
#   اللحظة بتتكتب كده: الملف:من-لـ (بالثواني).
#   لو كتبت الملف لوحده، بياخد من أوله --seconds ثانية (افتراضي 4).
# ------------------------------------------------------------------
import argparse
import os
import re
import subprocess
import sys
import tempfile

RANGE_RE = re.compile(r"^\d+(?:\.\d+)?-\d+(?:\.\d+)?$")


def run(cmd):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if p.returncode != 0:
        sys.stderr.write(p.stderr[-4000:])
        raise SystemExit("ffmpeg فشل. الكوماند اللي اتوقف:\n" + " ".join(cmd))
    return p.stdout


def probe_duration(path):
    p = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", path],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        return float(p.stdout.strip())
    except ValueError:
        return 0.0


def parse_shot(arg, default_seconds):
    """'clip.mp4:3.0-5.3' -> ('clip.mp4', 3.0, 2.3)"""
    path, start, dur = arg, 0.0, default_seconds
    if ":" in arg:
        head, _, tail = arg.rpartition(":")
        if RANGE_RE.match(tail):
            path = head
            a, b = tail.split("-")
            start, end = float(a), float(b)
            if end <= start:
                raise SystemExit("لحظة غلط: " + arg)
            dur = end - start
    if not os.path.isfile(path):
        raise SystemExit("الملف مش موجود: " + path)
    return path, start, dur


def main():
    ap = argparse.ArgumentParser(description="قص وتوحيد المقاطع لمقاس ريلز عمودي وجمعها")
    ap.add_argument("out", help="الفيديو الناتج، مثال out.mp4")
    ap.add_argument("shots", nargs="+", help="مقطع لكل لازمة: file.mp4:start-end")
    ap.add_argument("--width", type=int, default=1080)
    ap.add_argument("--height", type=int, default=1920)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--seconds", type=float, default=4.0,
                    help="لو المقطع مكتوب من غير لحظة، خد أول كام ثانية")
    ap.add_argument("--crf", type=int, default=18, help="جودة الصورة (أقل = أحسن وأكبر)")
    ap.add_argument("--preset", default="veryfast",
                    help="سرعة الترميز: veryfast أسرع، medium أحسن شوية")
    args = ap.parse_args()

    tmp = tempfile.mkdtemp(prefix="vcut_")
    parts = []
    try:
        for i, shot in enumerate(args.shots):
            path, start, dur = parse_shot(shot, args.seconds)
            out = os.path.join(tmp, "%03d.mp4" % i)
            vf = ("scale=%d:%d:force_original_aspect_ratio=increase,"
                  "crop=%d:%d,setsar=1,fps=%d" % (args.width, args.height,
                                                  args.width, args.height, args.fps))
            run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                 "-ss", "%.3f" % start, "-t", "%.3f" % dur, "-i", path,
                 "-vf", vf, "-an", "-c:v", "libx264", "-preset", args.preset,
                 "-crf", str(args.crf), "-pix_fmt", "yuv420p", out])
            parts.append(out)
            print("مقطع %d: %s  من %.2f لمدة %.2f ثانية" % (i + 1, path, start, dur))

        lst = os.path.join(tmp, "list.txt")
        with open(lst, "w", encoding="utf-8") as f:
            for p in parts:
                f.write("file '%s'\n" % p.replace("'", "'\\''"))
        run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
             "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
             "-movflags", "+faststart", args.out])
    finally:
        for p in parts:
            try:
                os.remove(p)
            except OSError:
                pass
        try:
            os.remove(os.path.join(tmp, "list.txt"))
            os.rmdir(tmp)
        except OSError:
            pass

    print("خلص: %s  (%.2f ثانية، %dx%d، %d fps)" % (
        args.out, probe_duration(args.out), args.width, args.height, args.fps))


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
# ------------------------------------------------------------------
# إيه ده؟
#   بيمكس الموسيقى تحت التعليق الصوتي: بينزّل الموسيقى لوحدها، ولما
#   الصوت يتكلم الموسيقى تهدى لوحدها (ducking)، وفي الآخر بيظبط
#   مستوى الصوت كله لمستوى السوشيال ميديا. بيستخدم FFmpeg.
#
# إزاي تشغله؟
#   python mix_audio.py in.mp4 out.mp4 --voice voice.wav --music track.mp3
#   python mix_audio.py in.mp4 out.mp4 --music track.mp3 --music-gain -22
#   python mix_audio.py in.mp4 out.mp4 --voice voice.wav
#   الصورة بتتنقل زي ما هي (-c:v copy)، الصوت بس هو اللي بيتغير.
# ------------------------------------------------------------------
import argparse
import subprocess
import sys


def run(cmd):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if p.returncode != 0:
        sys.stderr.write(p.stderr[-4000:])
        raise SystemExit("ffmpeg فشل:\n" + " ".join(cmd))


def main():
    ap = argparse.ArgumentParser(description="مكس موسيقى تحت الصوت مع ducking")
    ap.add_argument("video_in")
    ap.add_argument("video_out")
    ap.add_argument("--voice", help="ملف التعليق الصوتي (wav/mp3)")
    ap.add_argument("--music", help="ملف الموسيقى")
    ap.add_argument("--music-gain", type=float, default=-20.0,
                    help="مستوى الموسيقى بالديسيبل (افتراضي -20)")
    ap.add_argument("--voice-gain", type=float, default=0.0)
    ap.add_argument("--duck", dest="duck", action="store_true", default=True,
                    help="الموسيقى تهدى وقت الكلام (شغال افتراضيًا)")
    ap.add_argument("--no-duck", dest="duck", action="store_false")
    ap.add_argument("--loudness", type=float, default=-14.0,
                    help="مستوى الصوت النهائي LUFS (سوشيال ميديا: -14)")
    ap.add_argument("--bitrate", default="192k")
    args = ap.parse_args()

    if not args.voice and not args.music:
        raise SystemExit("محتاج --voice و/أو --music")

    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", args.video_in]
    idx = 1
    voice_i = music_i = None
    if args.voice:
        cmd += ["-i", args.voice]
        voice_i, idx = idx, idx + 1
    if args.music:
        cmd += ["-i", args.music]
        music_i = idx

    afmt = "aformat=sample_rates=48000:channel_layouts=stereo"
    ln = "loudnorm=I=%.1f:TP=-1.5:LRA=11" % args.loudness
    parts = []

    if voice_i is not None and music_i is not None and args.duck:
        # الصوت بيتقسم نسختين: واحدة بتحرّك الموسيقى، وواحدة بتنزل في المكس
        parts.append("[%d:a]%s,volume=%.1fdB,asplit=2[vkey][vmix]"
                     % (voice_i, afmt, args.voice_gain))
        parts.append("[%d:a]%s,volume=%.1fdB[mus]" % (music_i, afmt, args.music_gain))
        parts.append("[mus][vkey]sidechaincompress=threshold=0.06:ratio=8:"
                     "attack=25:release=500:makeup=1[musduck]")
        parts.append("[vmix][musduck]amix=inputs=2:duration=first:"
                     "dropout_transition=0,%s[aout]" % ln)
    elif voice_i is not None and music_i is not None:
        parts.append("[%d:a]%s,volume=%.1fdB[v]" % (voice_i, afmt, args.voice_gain))
        parts.append("[%d:a]%s,volume=%.1fdB[m]" % (music_i, afmt, args.music_gain))
        parts.append("[v][m]amix=inputs=2:duration=first:dropout_transition=0,"
                     "%s[aout]" % ln)
    elif voice_i is not None:
        parts.append("[%d:a]%s,volume=%.1fdB,%s[aout]"
                     % (voice_i, afmt, args.voice_gain, ln))
    else:
        parts.append("[%d:a]%s,volume=%.1fdB,%s[aout]"
                     % (music_i, afmt, args.music_gain, ln))

    cmd += ["-filter_complex", ";".join(parts), "-map", "0:v", "-map", "[aout]",
            "-c:v", "copy", "-c:a", "aac", "-b:a", args.bitrate,
            "-ar", "48000", "-shortest", "-movflags", "+faststart", args.video_out]
    run(cmd)
    print("خلص: " + args.video_out)


if __name__ == "__main__":
    main()

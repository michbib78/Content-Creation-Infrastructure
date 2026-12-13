#!/usr/bin/env bash
# ------------------------------------------------------------------
# إيه ده؟
#   بيحرق ملف الترجمة .srt على الفيديو نفسه، يعني السب تايتل بيبقى
#   جزء من الصورة ومش محتاج تشغيله في المشغل.
#   بيستخدم FFmpeg.
#
# إزاي تشغله؟
#   chmod +x burn_subtitles.sh
#   ./burn_subtitles.sh video.mp4 subs.srt out.mp4
#
# ملاحظة: خلي أسماء الملفات من غير مسافات ولا رموز غريبة.
# ------------------------------------------------------------------
set -euo pipefail

if [ "$#" -lt 3 ]; then
  echo "الاستخدام: ./burn_subtitles.sh video.mp4 subs.srt out.mp4"
  exit 1
fi

video="$1"
subs="$2"
output="$3"

ffmpeg -y -i "$video" \
  -vf "subtitles=${subs}:force_style='FontName=Cairo,FontSize=20,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=2,Shadow=0,MarginV=40'" \
  -c:v libx264 -preset medium -crf 20 -c:a copy "$output"

echo "تم: $output"

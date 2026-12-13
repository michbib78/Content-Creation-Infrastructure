#!/usr/bin/env bash
# ------------------------------------------------------------------
# إيه ده؟
#   بينضف الصوت: بيشيل الدوشة والهوا، وبيقص الترددات الواطية،
#   وبيظبط مستوى الصوت لمستوى مناسب للسوشيال ميديا.
#   بيستخدم FFmpeg، فلازم يكون متسطّب على الجهاز.
#
# إزاي تشغله؟
#   chmod +x clean_audio.sh
#   ./clean_audio.sh input.wav output.wav
# ------------------------------------------------------------------
set -euo pipefail

if [ "$#" -lt 2 ]; then
  echo "الاستخدام: ./clean_audio.sh input.wav output.wav"
  exit 1
fi

input="$1"
output="$2"

ffmpeg -y -i "$input" \
  -af "afftdn=nf=-25,highpass=f=80,loudnorm=I=-16:TP=-1.5:LRA=11" \
  -ar 48000 "$output"

echo "تم: $output"

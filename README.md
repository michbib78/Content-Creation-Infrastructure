# البنية الأساسية لصناعة المحتوى

الريبو ده فيه كل الأدوات اللي هنستخدمها عشان نعمل محتوى كامل: من الفكرة، للسكربت، للصوت، للصور، للفيديو النهائي.

كل الأدوات اللي هنا **مجانية ومفتوحة المصدر**. يعني مفيش اشتراك، ومفيش تجربة مجانية بتنتهي، ومفيش فلوس بتتدفع. ولينك المصدر بتاع كل أداة مكتوب جنبها عشان ترجعله وقت ما تحتاج.

## الريبو متقسم أربع مجلدات

- **Scripts**: التفكير وكتابة السكربت.
- **Audio**: الصوت، تحويل الكلام لمكتوب، وتوليد صوت من نص، وتنظيف الصوت.
- **Visuals**: الصور، توليد صور، شيل الخلفية، تعديل الصور.
- **Video_Automation**: الفيديو، المونتاج، الترجمة، تجميع المقاطع.

## قبل ما تبدأ

1. نزّل Python نسخة 3.10 أو أحدث من [python.org](https://www.python.org/downloads/).
2. نزّل [FFmpeg](https://ffmpeg.org/download.html) وحطه في الـ PATH بتاع الجهاز (ده اللي بيشتغل عليه معظم حاجات الصوت والفيديو).
3. افتح Terminal في مجلد الريبو واكتب: `pip install -r requirements.txt`
4. كل سكربت في الريبو مكتوب في أوله بالعربي بيعمل إيه وإزاي تشغله. اقرا أول عشر سطور في أي سكربت قبل ما تشغله.

---

## 1) Scripts: الأفكار والبحث وكتابة السكربت

### Ollama
برنامج بيشغّل موديلات ذكاء اصطناعي على جهازك انت، من غير إنترنت ومن غير حساب ومن غير فلوس. هنستخدمه إنه يطلع لنا أفكار للفيديوهات ويكتب السكربت، ويعدّل النص العربي، ويلخص أي بحث. بيشتغل على ويندوز وماك ولينكس.
- المصدر: https://github.com/ollama/ollama
- الرخصة: MIT
- السكربت الجاهز: `Scripts/generate_script.py`

### Crawl4AI
أداة بتفتح صفحات الويب وتجيب منها النص اللي انت محتاجه، عشان نعمل بحث سريع عن موضوع الفيديو أو نتابع أخبار أو نافس. مكتوبة بالبايثون وبتشتغل على جهازك.
- المصدر: https://github.com/unclecode/crawl4ai
- الرخصة: Apache-2.0

---

## 2) Audio: الصوت

### Whisper و faster-whisper
Whisper موديل من OpenAI بيحوّل الكلام لمكتوب بدقة عالية وبيعرف عربي، وfaster-whisper نسخة أسرع منه بنفس النتيجة. هنستخدمه إنه يطلع لنا نص الفيديو، وكمان ملف ترجمة `.srt` جاهز للحرق على الفيديو.
- المصدر: https://github.com/openai/whisper
- faster-whisper: https://github.com/SYSTRAN/faster-whisper
- الرخصة: MIT
- السكربت الجاهز: `Audio/transcribe.py`

### Piper
برنامج بيحوّل النص لصوت بشري (Text to Speech) بيشتغل على جهازك، وبيعرف عربي، وسريع جدًا. هنستخدمه في التعليق الصوتي للفيديوهات وفي نسخ الصوت من غير ما نسجل بصوتنا.
- المصدر: https://github.com/OHF-Voice/piper1-gpl
- الرخصة: GPL-3.0
- السكربت الجاهز: `Audio/text_to_speech.py`

### FFmpeg لتنظيف الصوت
نفس FFmpeg اللي في مجلد الفيديو، بنستخدمه هنا في تنضيف الصوت: نشيل الدوشة والهوا، ونرفع مستوى الصوت لمستوى مناسب للسوشيال ميديا.
- السكربت الجاهز: `Audio/clean_audio.sh`

---

## 3) Visuals: الصور

### Diffusers
مكتبة من Hugging Face بتولّد صور من وصف مكتوب، وبتشتغل مع موديلات مفتوحة كتير. هنستخدمها في عمل صور وخلفيات وأفكار بصرية من غير أي اشتراك.
- المصدر: https://github.com/huggingface/diffusers
- الرخصة: Apache-2.0
- السكربت الجاهز: `Visuals/generate_image.py`

### ComfyUI
برنامج بواجهة سهلة بيخليك تولّد صور بخطوات مرسومة (زي خريطة) من غير ما تكتب كود. مفيد لما نحتاج نكرر نفس الشكل البصري في تصميمات كتير.
- المصدر: https://github.com/Comfy-Org/ComfyUI
- الرخصة: GPL-3.0

### rembg
أداة بتشيل خلفية الصورة وتسيب العنصر لوحده بخلفية شفافة، من غير فوتوشوب. هنستخدمها في تجهيز الصور واللوجو والمنتجات قبل ما نحطها في التصميم.
- المصدر: https://github.com/danielgatis/rembg
- الرخصة: MIT
- السكربت الجاهز: `Visuals/remove_background.py`

### Pillow
مكتبة بايثون لتعديل الصور: تغيير المقاس، القص، تحويل الصيغة، إضافة علامة مائية. بنستخدمها في تجهيز الصور بمقاسات السوشيال ميديا.
- المصدر: https://github.com/python-pillow/Pillow
- الرخصة: MIT-CMU (رخصة متساهلة)
- السكربت الجاهز: `Visuals/resize_images.py`

---

## 4) Video_Automation: الفيديو

### FFmpeg
البرنامج الأشهر والأقوى في التعامل مع الصوت والفيديو من سطر الأوامر: قص، دمج، ضغط، تحويل صيغة، وحرق الترجمة على الفيديو. أغلب شغل الفيديو الآلي بيعتمد عليه.
- المصدر: https://github.com/FFmpeg/FFmpeg
- الرخصة: LGPL-2.1 (أو GPL-2 لو النسخة اللي فيها كل الإضافات)
- السكربت الجاهز: `Video_Automation/burn_subtitles.sh`

### MoviePy
مكتبة بايثون بتخليك تجمع المقاطع وتقصها وتحط موسيقى ونصوص برمجيًا، يعني تعمل فيديو كامل بكود واحد. هنستخدمها في تجميع مقاطع الفيديو بالترتيب.
- المصدر: https://github.com/Zulko/moviepy
- الرخصة: MIT
- السكربت الجاهز: `Video_Automation/assemble_clips.py`

### auto-editor
أداة بتشيل أوتوماتيك الأجزاء الساكتة من الفيديو، فبيطلع الفيديو مقصوص وسريع من غير مونتاج يدوي. مفيدة جدًا في فيديوهات الشرح والريلز.
- المصدر: https://github.com/WyattBlue/auto-editor
- الرخصة: Unlicense (يعني ملك عام، حر تمامًا)

---

## 5) خط الريل الجاهز: من المقاطع للفيديو المنشور

الملفات دي هي اللي بنشتغل بيها فعليًا في كل ريل. كل سكربت بيشتغل لوحده من سطر الأوامر، وفيه كمان سكربت واحد بيشغلهم كلهم ورا بعض.

| السكربت | بيعمل إيه | مثال |
|---|---|---|
| `Video_Automation/vertical_cut.py` | بيقص اللحظات ويحوّل كل مقطع لـ 1080×1920 / 30fps ويجمعهم بالترتيب | `python vertical_cut.py out.mp4 a.mp4:3-5.3 b.mp4:8-10.4` |
| `Video_Automation/brand_overlay.py` | اللوجو الأبيض بجلو أبيض وشادو خفيف، من غير أي بوكس وراه | `python brand_overlay.py in.mp4 out.mp4 --logo Visuals/soliman_logo_white.png` |
| `Video_Automation/whatsapp_pill.py` | شريط كحلي تحت الفيديو فيه أيقونة واتساب ذهبية وأرقام التليفونات | `python whatsapp_pill.py in.mp4 out.mp4 -n 01xxxxxxxxx -n 01xxxxxxxxy` |
| `Audio/mix_audio.py` | الموسيقى تحت التعليق الصوتي، والموسيقى تهدى لوحدها وقت الكلام | `python mix_audio.py in.mp4 out.mp4 --voice v.wav --music m.mp3` |
| `Video_Automation/frame_sheet.py` | شيت فريمات (صور من الفيديو جنب بعض) للمراجعة قبل النشر | `python frame_sheet.py in.mp4 sheet.jpg --count 8` |
| `Video_Automation/build_reel.py` | الـ pipeline كله بكوماند واحد | `python build_reel.py --shot a.mp4:3-5.3 --logo ../Visuals/soliman_logo_white.png -n 01xxxxxxxxx -n 01xxxxxxxxy --out reel.mp4` |

**ملفات مساعدة:** `Visuals/soliman_logo_white.png` (اللوجو الأبيض بخلفية شفافة) و `Visuals/whatsapp_glyph.png` (أيقونة واتساب ذهبية، ومصدرها SVG في نفس المجلد).

**قواعد ثابتة في الشغل:** مفيش أي نص محروق على الفيديو غير اللوجو والأرقام، مفيش موشن صناعي، والقطع هادي وكل لقطة بتاخد وقتها. اللوجو فوق يمين بحجم صغير، والأرقام في شريط تحت.

---

## The reel pipeline (English)

These are the scripts that actually build every reel. Each one runs standalone from the command line; `build_reel.py` chains them.

| Script | What it does | Example |
|---|---|---|
| `Video_Automation/vertical_cut.py` | Trims shots and normalises them to a 1080×1920 / 30fps vertical cut, then concatenates | `python vertical_cut.py out.mp4 a.mp4:3-5.3 b.mp4:8-10.4` |
| `Video_Automation/brand_overlay.py` | White logo with a white glow and a soft drop shadow, no box behind it | `python brand_overlay.py in.mp4 out.mp4 --logo Visuals/soliman_logo_white.png` |
| `Video_Automation/whatsapp_pill.py` | Dark navy pill at the bottom with a gold WhatsApp glyph and the phone numbers | `python whatsapp_pill.py in.mp4 out.mp4 -n 01xxxxxxxxx -n 01xxxxxxxxy` |
| `Audio/mix_audio.py` | Music under a voiceover, ducking the music while the voice speaks | `python mix_audio.py in.mp4 out.mp4 --voice v.wav --music m.mp3` |
| `Video_Automation/frame_sheet.py` | Frame sheet for review before posting | `python frame_sheet.py in.mp4 sheet.jpg --count 8` |
| `Video_Automation/build_reel.py` | The whole pipeline in one command | `python build_reel.py --shot a.mp4:3-5.3 --logo ../Visuals/soliman_logo_white.png -n 01xxxxxxxxx -n 01xxxxxxxxy --out reel.mp4` |

Shot syntax is `file.mp4:start-end` in seconds (`file.mp4` alone takes the first `--seconds` seconds). Requirements: Python 3.10+, FFmpeg on PATH, Pillow.

**Fixed house rules:** nothing burned on the video except the logo and the numbers, no artificial motion, slow clean cuts. Logo top-right, small; numbers in the pill at the bottom.

---

## سير العمل الكامل

1. فكرة وسكربت: `Scripts/generate_script.py` (بـ Ollama).
2. تعليق صوتي: `Audio/text_to_speech.py` (بـ Piper)، أو تسجيل بصوتك.
3. تنضيف الصوت: `Audio/clean_audio.sh` (بـ FFmpeg).
4. ترجمة تلقائية: `Audio/transcribe.py` (بـ faster-whisper) بيطلع `.srt`.
5. صور وخلفيات: `Visuals/generate_image.py` و `Visuals/remove_background.py`.
6. الريل النهائي: `Video_Automation/build_reel.py` (قص + لوجو + أرقام + صوت + شيت فريمات).
7. حرق الترجمة: `Video_Automation/burn_subtitles.sh` (بـ FFmpeg).
8. الناتج النهائي: فيديو جاهز للنشر.

## ملاحظات مهمة

- مفيش أي كلمة سر أو بيانات شخصية في الريبو، ومش بنحط أي مفاتيح أو حسابات هنا.
- الموديلات نفسها بتتنزل أول مرة بتاخد وقت وحجم كبير، وبعد كده بتشتغل من غير إنترنت.
- توليد الصور بالـ Diffusers محتاج جهاز فيه كارت شاشة قوي. لو الجهاز عادي، استخدم ComfyUI أو خليها خطوة لاحقة.

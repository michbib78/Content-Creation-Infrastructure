# -*- coding: utf-8 -*-
# ------------------------------------------------------------------
# إيه ده؟
#   سكربت بياخد فكرة الفيديو، ويبعت سؤال لموديل ذكاء اصطناعي شغال على
#   جهازك (عن طريق Ollama)، ويرجع لك سكربت فيديو كامل بالعربي.
#
# إزاي تشغله؟
#   1) نزّل Ollama من https://ollama.com
#   2) حمّل موديل مرة واحدة من الـ Terminal:  ollama pull qwen2.5:7b
#   3) شغّل السكربت:  python generate_script.py "فكرة الفيديو بتاعتك"
#   4) هتلاقي ملف جديد في نفس المجلد اسمه script_<التاريخ>.md
# ------------------------------------------------------------------
import datetime
import json
import sys
import urllib.error
import urllib.request

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "qwen2.5:7b"


def ask_ollama(prompt: str) -> str:
    """بيبعت السؤال لموديل Ollama ويرجع الرد كنص."""
    body = json.dumps({"model": MODEL, "prompt": prompt, "stream": False}).encode("utf-8")
    req = urllib.request.Request(
        OLLAMA_URL, data=body, headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=600) as resp:
        return json.loads(resp.read().decode("utf-8"))["response"]


def build_prompt(idea: str) -> str:
    return (
        "انت كاتب محتوى محترف للسوشيال ميديا المصرية. "
        f"اكتب سكربت فيديو قصير عن الفكرة دي: {idea}\n"
        "قسم السكربت كده: هوك قوي في أول 3 ثواني، بعدين المتن، "
        "وفي الآخر خاتمة فيها دعوة للتفاعل. "
        "اكتبه بالعامية المصرية البسيطة، سطر سطر، وخلي كل سطر قصير ينفع يتحط كسبتايتل."
    )


def main() -> None:
    if len(sys.argv) < 2:
        print('الاستخدام: python generate_script.py "فكرة الفيديو"')
        raise SystemExit(1)

    idea = " ".join(sys.argv[1:])
    try:
        text = ask_ollama(build_prompt(idea))
    except urllib.error.URLError:
        print("مش قادر أوصل لـ Ollama. اتأكد إنه شغال (ollama serve) وإنك حمّلت الموديل.")
        raise SystemExit(1)

    stamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M")
    path = f"script_{stamp}.md"
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"# {idea}\n\n{text}\n")
    print("تم الحفظ في:", path)


if __name__ == "__main__":
    main()

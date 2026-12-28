
"""Glowix Reel Batch v3 - Arabic beauty reels, black & champagne gold."""

import datetime as dt
import os
import subprocess
import tempfile
import math
import wave
import struct
import json
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
BLACK = (12, 11, 10)
GOLD = (212, 185, 140)
CREAM = (245, 238, 225)
PANEL = (24, 22, 20)

AR_FONT = "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf"
LATIN_FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

SCENE_DURATION = 4.5
TOTAL_DURATION = 22.5


LIBRARY = [
    (
        "روتين بسيط للبشرة",
        [
            "بشرتك مو محتاجة عشر خطوات حتى تهتم بيها",
            "اختار غسول لطيف يناسب نوع بشرتك",
            "المرطب يساعد يحافظ على حاجز البشرة",
            "بالنهار استخدم واقي شمس واسع الطيف",
            "الثبات والبساطة أهم من كثرة المنتجات"
        ],
        "شنو أهم خطوة بروتينك؟",
        "#Glowix #عناية_بالبشرة #روتين_البشرة"
    ),
    (
        "معلومات عن الليزر",
        [
            "مو كل بشرة أو شعر يناسبه نفس الإعداد",
            "لون البشرة ونوع الشعر عوامل مهمة",
            "التقييم الصحيح يساعد على اختيار الإجراء",
            "اتباع تعليمات العناية قبل وبعد الجلسة مهم",
            "اسأل المختص عن الخيارات والمخاطر"
        ],
        "عندك سؤال عن التحضير لليزر؟",
        "#Glowix #ليزر #تجميل #توعية"
    ),
    (
        "خرافة وحقيقة",
        [
            "خرافة: البشرة الدهنية ما تحتاج ترطيب",
            "الحقيقة: البشرة الدهنية هم تحتاج ترطيب",
            "الغسل المتكرر والفرك القوي قد يهيجان البشرة",
            "اختيار المنتجات يعتمد على احتياجات بشرتك",
            "مو كل ترند يناسب كل أنواع البشرة"
        ],
        "شنو معلومة تحب تتحقق منها؟",
        "#Glowix #خرافات_البشرة #عناية"
    ),
    (
        "واقي الشمس",
        [
            "الحماية من الشمس جزء مهم من روتين النهار",
            "اختار واقي واسع الطيف ضد UVA وUVB",
            "استخدم كمية كافية حسب تعليمات المنتج",
            "أعد التطبيق حسب التعليمات وبعد التعرق",
            "الظل والملابس الواقية تساعد أيضاً"
        ],
        "تتذكر تعيد تطبيق الواقي؟",
        "#Glowix #واقي_الشمس #SPF"
    ),
    (
        "العناية بعد الليزر",
        [
            "قد تظهر حساسية مؤقتة بعد الجلسة",
            "اتبع تعليمات العناية من المختص",
            "احم المنطقة من الشمس حسب الإرشادات",
            "تجنب المنتجات المهيجة إذا أوصاك المختص",
            "الألم الشديد أو الفقاعات تحتاج تقييماً طبياً"
        ],
        "تحب فيديو عن التحضير للجلسة؟",
        "#Glowix #ليزر #العناية_بعد_الليزر"
    ),
    (
        "اختيار منتجات البشرة",
        [
            "لا تشتري كل منتج تشوفه بالترند",
            "ابدأ بهدف واضح مثل الترطيب أو الحماية",
            "اقرأ المكونات والتحذيرات وطريقة الاستخدام",
            "أدخل منتجاً واحداً كل مرة لتقييم التحمل",
            "المشاكل المستمرة تحتاج استشارة مختص"
        ],
        "شنو المنتج اللي محتار بيه؟",
        "#Glowix #منتجات_البشرة #توعية"
    ),
    (
        "عادات لطيفة للبشرة",
        [
            "اغسل وجهك بلطف بدون فرك قوي",
            "تجنب الماء شديد الحرارة إذا يسبب جفافاً",
            "لا تعصر الحبوب حتى لا تزيد التهيج",
            "نظف الأدوات التي تلامس الوجه بانتظام",
            "اختار روتيناً بسيطاً تقدر تستمر عليه"
        ],
        "أي عادة تطبقها يومياً؟",
        "#Glowix #عادات_البشرة #عناية"
    ),
    (
        "البشرة الحساسة",
        [
            "البشرة الحساسة قد تتفاعل مع بعض المنتجات",
            "العطور وبعض المكونات قد تسبب تهيجاً للبعض",
            "جرب المنتج على مساحة صغيرة حسب التعليمات",
            "لا تضيف عدة منتجات جديدة بنفس الوقت",
            "الاحمرار المستمر يحتاج تقييماً مختصاً"
        ],
        "بشرتك تتأثر بسرعة من المنتجات؟",
        "#Glowix #بشرة_حساسة #عناية"
    ),
    (
        "العناية بالشفاه",
        [
            "الشفاه تحتاج عناية لطيفة مثل باقي البشرة",
            "مرطب الشفاه يساعد على تقليل الجفاف",
            "تجنب لعق الشفاه باستمرار لأنه قد يزيد الجفاف",
            "واقي الشمس للشفاه مفيد عند التعرض للشمس",
            "التشقق المستمر قد يحتاج تقييم السبب"
        ],
        "تستخدم مرطب شفاه يومياً؟",
        "#Glowix #العناية_بالشفاه #جمال"
    ),
    (
        "معلومة تجميلية",
        [
            "النتائج تختلف من شخص إلى آخر",
            "نوع البشرة واحتياجاتها تختلف بين الأشخاص",
            "الروتين البسيط قد يكون كافياً لبعض الناس",
            "الاستمرارية أهم من تبديل المنتجات باستمرار",
            "اختيار الإجراء يحتاج تقييماً مناسباً"
        ],
        "تحب سلسلة معلومات تجميلية قصيرة؟",
        "#Glowix #تجميل #معلومات_جمالية"
    )
]



def ar_font(size):
    if not Path(AR_FONT).exists():
        raise FileNotFoundError(f"Arabic font missing: {AR_FONT}")
    return ImageFont.truetype(
        AR_FONT, size, layout_engine=ImageFont.Layout.RAQM
    )


def latin_font(size):
    if not Path(LATIN_FONT).exists():
        raise FileNotFoundError(f"Latin font missing: {LATIN_FONT}")
    return ImageFont.truetype(LATIN_FONT, size)


def wrap(draw, text, font, max_width):
    lines = []
    current = ""

    for word in text.split():
        candidate = (current + " " + word).strip()
        width = draw.textlength(
            candidate, font=font, direction="rtl", language="ar"
        )

        if current and width > max_width:
            lines.append(current)
            current = word
        else:
            current = candidate

    if current:
        lines.append(current)

    return lines


def make_scene(topic, text, scene_no, total, index, path):
    im = Image.new("RGB", (W, H), BLACK)
    d = ImageDraw.Draw(im)

    # Elegant subtle gold glow
    for r in range(420, 40, -25):
        alpha = int(5 * (420 - r) / 420)
        col = (12 + alpha, 11 + alpha, 10 + alpha)
        d.ellipse(
            (W // 2 - r, 400 - r, W // 2 + r, 400 + r),
            fill=col
        )

    # Gold frame
    d.rounded_rectangle(
        (48, 48, W - 48, H - 48),
        radius=38, outline=GOLD, width=3
    )

    # Brand logo
    d.text(
        (W // 2, 155), "GLOWIX",
        font=latin_font(58), fill=GOLD, anchor="mm"
    )

    # Topic
    d.text(
        (W // 2, 300), topic,
        font=ar_font(52), fill=CREAM,
        anchor="mm", direction="rtl", language="ar"
    )

    # Adaptive Arabic text
    size = 78
    lines = wrap(d, text, ar_font(size), 820)

    if len(lines) > 4:
        size = 66
        lines = wrap(d, text, ar_font(size), 820)

    if len(lines) > 5:
        size = 56
        lines = wrap(d, text, ar_font(size), 820)

    line_h = int(size * 1.75)
    card_h = len(lines) * line_h + 100
    y = 870 - card_h // 2

    d.rounded_rectangle(
        (95, y, W - 95, y + card_h),
        radius=38, fill=PANEL, outline=GOLD, width=3
    )

    for j, line in enumerate(lines):
        d.text(
            (W // 2, y + 50 + j * line_h + line_h // 2),
            line,
            font=ar_font(size),
            fill=GOLD if scene_no == 0 else CREAM,
            anchor="mm", direction="rtl", language="ar"
        )

    # Educational notice - no scene counter or progress bar
    d.text(
        (W // 2, 1500), "محتوى توعوي عام",
        font=ar_font(38), fill=CREAM,
        anchor="mm", direction="rtl", language="ar"
    )
    im.save(path)
def generate_music(path, duration=22.5):
    sample_rate = 22050
    notes = [
        (174.61, 220.00, 261.63),
        (196.00, 246.94, 293.66),
        (164.81, 207.65, 246.94),
        (174.61, 220.00, 261.63),
        (196.00, 246.94, 329.63),
    ]

    frames = bytearray()

    for i in range(int(sample_rate * duration)):
        t = i / sample_rate
        section = int(t // 4.5) % len(notes)
        chord = notes[section]

        sound = 0.0

        for freq in chord:
            sound += math.sin(2 * math.pi * freq * t) * 0.16

        melody_freq = chord[int(t * 0.8) % 3] * 2
        melody = math.sin(2 * math.pi * melody_freq * t) * 0.07

        pulse = 0.75 + 0.25 * math.sin(2 * math.pi * 0.25 * t)

        fade_in = min(1.0, t / 2)
        fade_out = min(1.0, (duration - t) / 2)

        sample = (sound + melody) * pulse * fade_in * fade_out
        sample = max(-1.0, min(1.0, sample))

        frames.extend(struct.pack("<h", int(sample * 32767)))

    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
        wav.writeframes(frames)




def render_reel(topic, scenes, outpath):
    with tempfile.TemporaryDirectory() as tmp:
        clips = []

        for i, text in enumerate(scenes):
            png = Path(tmp) / f"scene_{i}.png"
            mp4 = Path(tmp) / f"clip_{i}.mp4"

            make_scene(topic, text, i, len(scenes), i, png)

            subprocess.run([
                "ffmpeg", "-y", "-v", "error",
                "-loop", "1", "-i", str(png),
                "-t", str(SCENE_DURATION),
                "-r", "30",
                "-c:v", "libx264",
                "-preset", "veryfast",
                "-crf", "23",
                "-pix_fmt", "yuv420p",
                str(mp4)
            ], check=True)

            clips.append(mp4)

        listfile = Path(tmp) / "list.txt"
        listfile.write_text(
            "".join(f"file '{p}'\n" for p in clips),
            encoding="utf-8"
        )

        silent_video = Path(tmp) / "video.mp4"

        subprocess.run([
            "ffmpeg", "-y", "-v", "error",
            "-f", "concat", "-safe", "0",
            "-i", str(listfile),
            "-c", "copy",
            str(silent_video)
        ], check=True)

        music = Path(tmp) / "glowix_music.wav"
        generate_music(music)

        subprocess.run([
            "ffmpeg", "-y", "-v", "error",
            "-i", str(silent_video),
            "-i", str(music),
            "-map", "0:v",
            "-map", "1:a",
            "-c:v", "copy",
            "-c:a", "aac",
            "-b:a", "128k",
            "-af", "volume=0.8,afade=t=in:st=0:d=2,afade=t=out:st=20:d=2",
            "-shortest",
            "-movflags", "+faststart",
            str(outpath)
        ], check=True)


def main():
    day = dt.datetime.now(dt.timezone.utc).date().toordinal()
    force = os.getenv("FORCE_BATCH", "true").lower() == "true"

    if not force and day % 10 != 0:
        print("Not a 10-day batch day; exiting successfully.")
        return

    out = Path("output")
    out.mkdir(exist_ok=True)

    history_file = out / "used_topics.json"

    if history_file.exists():
        used = json.loads(history_file.read_text(encoding="utf-8"))
    else:
        used = []

    available = [
        i for i in range(len(LIBRARY))
        if i not in used
    ]

    if len(available) < 3:
        used = []
        available = list(range(len(LIBRARY)))

    selected_indices = random.sample(available, 3)
    selected = [LIBRARY[i] for i in selected_indices]

    used.extend(selected_indices)

    history_file.write_text(
        json.dumps(used, ensure_ascii=False),
        encoding="utf-8"
    )

    for n, (topic, scenes, question, tags) in enumerate(selected, 1):
        render_reel(topic, scenes, out / f"Glowix_Reel_{n}.mp4")

        caption = (
            question
            + "\n\nالمحتوى للتوعية العامة ولا يغني عن استشارة المختص."
            + "\n\n" + tags
        )

        (out / f"Glowix_Reel_{n}_caption.txt").write_text(
            caption, encoding="utf-8"
        )

        print(f"Created reel {n}: {topic}")

    (out / "REVIEW_BEFORE_POSTING.txt").write_text(
        "راجع المحتوى قبل النشر. الصوت الحالي مولد إلكترونياً "
        "وليس موسيقى تجارية أو تعليقاً صوتياً. "
        "لا تنشر ادعاءات علاجية أو وعود نتائج.\n",
        encoding="utf-8"
    )


if __name__ == "__main__":
    main()


"""Glowix Reel Batch v3 - Arabic beauty reels, black & champagne gold."""

import datetime as dt
import os
import subprocess
import tempfile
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
    ("روتين بسيط للبشرة", [
        "البشرة مو محتاجة عشر خطوات حتى تهتم بيها",
        "اختار غسول لطيف يناسب نوع بشرتك",
        "المرطب يساعد يحافظ على حاجز البشرة",
        "بالنهار استخدم واقي شمس واسع الطيف",
        "الثبات والبساطة أهم من كثرة المنتجات"
    ], "شنو أهم خطوة بروتينك؟", "#Glowix #عناية_بالبشرة #روتين_البشرة"),

    ("معلومة عن الليزر", [
        "مو كل بشرة أو شعر يناسبه نفس الإعداد",
        "لون البشرة ونوع الشعر عوامل مهمة",
        "التسمير الحديث قد يزيد احتمال التهيج",
        "اتبع تعليمات العيادة قبل وبعد الجلسة",
        "التقييم الفردي مهم لمعرفة الخيارات والمخاطر"
    ], "عندك سؤال عن التحضير لليزر؟", "#Glowix #ليزر #تجميل #توعية"),

    ("خرافة وحقيقة", [
        "خرافة: البشرة الدهنية ما تحتاج ترطيب",
        "الحقيقة: ممكن تتعرض البشرة الدهنية للجفاف",
        "الغسل المتكرر والفرك القوي قد يهيجان البشرة",
        "أدخل المنتجات بالتدريج وراقب التفاعل",
        "مو كل ترند يناسب كل أنواع البشرة"
    ], "شنو معلومة تحب نتحقق منها؟", "#Glowix #خرافات_البشرة #عناية"),

    ("واقي الشمس", [
        "الحماية من الشمس جزء مهم من روتين النهار",
        "اختار واقياً واسع الطيف ضد UVA وUVB",
        "استخدم كمية كافية حسب تعليمات المنتج",
        "أعد التطبيق حسب التعليمات وبعد التعرق",
        "الظل والملابس والقبعة تساعد أيضاً"
    ], "تتذكر تعيد تطبيق الواقي؟", "#Glowix #واقي_الشمس #SPF"),

    ("العناية بعد الليزر", [
        "قد تظهر حساسية مؤقتة بعد الجلسة",
        "تعليمات العيادة هي الأساس",
        "احمِ المنطقة من الشمس حسب إرشادات المختص",
        "تجنب المنتجات القوية إذا أوصاك المختص",
        "الألم الشديد أو الفقاعات تحتاج تقييماً طبياً"
    ], "تحب فيديو عن التحضير للجلسة؟", "#Glowix #ليزر #العناية_بعد_الليزر"),

    ("اختيار منتجات البشرة", [
        "لا تشتري كل منتج رائج",
        "ابدأ بهدف واضح مثل الترطيب أو الحماية",
        "اقرأ المكونات والتحذيرات وطريقة الاستخدام",
        "أدخل منتجاً واحداً كل مرة لتراقب التفاعل",
        "المشاكل المستمرة تحتاج استشارة مختص"
    ], "شنو المنتج اللي محتار بيه؟", "#Glowix #منتجات_البشرة #توعية"),

    ("عادات لطيفة للبشرة", [
        "اغسل وجهك بلطف بدون فرك قوي",
        "تجنب الماء شديد الحرارة إذا يسبب جفافاً",
        "لا تعصر الحبوب حتى لا تزيد التهيج",
        "نظف الأدوات التي تلامس الوجه بانتظام",
        "اختار روتيناً بسيطاً تقدر تستمر عليه"
    ], "أي عادة تطبقها يومياً؟", "#Glowix #عادات_البشرة #عناية"),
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


def render_reel(topic, scenes, outpath):
    with tempfile.TemporaryDirectory() as tmp:
        clips = []

        # Create each static text scene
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

        # Join all scenes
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
            "-movflags", "+faststart",
            str(silent_video)
        ], check=True)

        # Generate gentle synthetic ambient sound and transition chimes
        audio_filter = (
            "[1:a]volume=0.035,"
            "afade=t=in:st=0:d=1,"
            "afade=t=out:st=20:d=2[bed];"
            "[2:a]volume=0.018,"
            "afade=t=in:st=0:d=2,"
            "afade=t=out:st=20:d=2[soft];"
            "[3:a]volume=0.045,"
            "adelay=4500|4500,"
            "apad=pad_dur=22.5,"
            "atrim=duration=22.5[chime1];"
            "[4:a]volume=0.045,"
            "adelay=9000|9000,"
            "apad=pad_dur=22.5,"
            "atrim=duration=22.5[chime2];"
            "[5:a]volume=0.045,"
            "adelay=13500|13500,"
            "apad=pad_dur=22.5,"
            "atrim=duration=22.5[chime3];"
            "[6:a]volume=0.045,"
            "adelay=18000|18000,"
            "apad=pad_dur=22.5,"
            "atrim=duration=22.5[chime4];"
            "[bed][soft][chime1][chime2][chime3][chime4]"
            "amix=inputs=6:duration=longest,"
            "afade=t=in:st=0:d=1,"
            "afade=t=out:st=20:d=2,"
            "aformat=channel_layouts=stereo[aout]"
        )

        subprocess.run([
            "ffmpeg", "-y", "-v", "error",
            "-i", str(silent_video),
            "-f", "lavfi", "-i",
            f"sine=frequency=174:sample_rate=48000:duration={TOTAL_DURATION}",
            "-f", "lavfi", "-i",
            f"sine=frequency=261:sample_rate=48000:duration={TOTAL_DURATION}",
            "-f", "lavfi", "-i",
            "sine=frequency=880:sample_rate=48000:duration=0.35",
            "-f", "lavfi", "-i",
            "sine=frequency=880:sample_rate=48000:duration=0.35",
            "-f", "lavfi", "-i",
            "sine=frequency=880:sample_rate=48000:duration=0.35",
            "-f", "lavfi", "-i",
            "sine=frequency=880:sample_rate=48000:duration=0.35",
            "-filter_complex", audio_filter,
            "-map", "0:v",
            "-map", "[aout]",
            "-c:v", "copy",
            "-c:a", "aac",
            "-b:a", "128k",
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

    start = (day // 10 * 3) % len(LIBRARY)
    selected = [LIBRARY[(start + i) % len(LIBRARY)] for i in range(3)]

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

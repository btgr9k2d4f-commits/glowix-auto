"""Glowix Reel Batch - Arabic educational reels, no paid API."""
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
FONT = "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf"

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


def font(size):
    if not Path(FONT).exists():
        raise FileNotFoundError(f"Arabic font missing: {FONT}")
    return ImageFont.truetype(
        FONT, size, layout_engine=ImageFont.Layout.RAQM
    )


def wrap(draw, text, f, max_width):
    words = text.split()
    lines = []
    current = ""

    for word in words:
        candidate = (current + " " + word).strip()
        if current and draw.textlength(
            candidate, font=f, direction="rtl", language="ar"
        ) > max_width:
            lines.append(current)
            current = word
        else:
            current = candidate

    if current:
        lines.append(current)

    return lines


def make_scene(topic, text, index, total, scene_no, path):
    im = Image.new("RGB", (W, H), BLACK)
    d = ImageDraw.Draw(im)

    for r in range(520, 0, -20):
        factor = (1 - r / 520) * 0.10
        col = tuple(
            int(BLACK[c] + (GOLD[c] - BLACK[c]) * factor)
            for c in range(3)
        )
        d.ellipse(
            (W // 2 - r, 420 - r, W // 2 + r, 420 + r),
            fill=col
        )

    d.rounded_rectangle(
        (42, 42, W - 42, H - 42),
        radius=34, outline=GOLD, width=3
    )

    d.text(
        (W // 2, 150), "GLOWIX",
        font=font(58), fill=GOLD, anchor="mm"
    )

    d.text(
        (W // 2, 300), topic,
        font=font(52), fill=CREAM,
        anchor="mm", direction="rtl", language="ar"
    )

    lines = wrap(d, text, font(78), 850)
    size = 78

    if len(lines) > 5:
        lines = wrap(d, text, font(64), 850)
        size = 64

    line_h = 145
    y = 760 - len(lines) * line_h // 2

    box = (
        95, y - 45,
        W - 95, y + len(lines) * line_h + 45
    )

    d.rounded_rectangle(
        box, radius=36,
        fill=(22, 20, 18), outline=GOLD, width=2
    )

    for j, line in enumerate(lines):
        d.text(
            (W // 2, y + j * line_h + line_h // 2),
            line,
            font=font(size),
            fill=GOLD if scene_no == 0 else CREAM,
            anchor="mm",
            direction="rtl",
            language="ar"
        )

    d.text(
        (W // 2, 1550), "محتوى توعوي عام",
        font=font(38), fill=CREAM,
        anchor="mm", direction="rtl", language="ar"
    )

    for j in range(total):
        x1 = 150 + j * 260
        d.rounded_rectangle(
            (x1, 1710, x1 + 220, 1724),
            radius=7,
            fill=GOLD if j <= index else (90, 80, 65)
        )

    im.save(path)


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
                "-f", "lavfi", "-i",
                "anullsrc=r=48000:cl=stereo",
                "-t", "4.5", "-r", "30",
                "-c:v", "libx264", "-preset", "veryfast",
                "-crf", "23", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-shortest", str(mp4)
            ], check=True)

            clips.append(mp4)

        listfile = Path(tmp) / "list.txt"
        listfile.write_text(
            "".join(f"file '{p}'\n" for p in clips),
            encoding="utf-8"
        )

        subprocess.run([
            "ffmpeg", "-y", "-v", "error",
            "-f", "concat", "-safe", "0",
            "-i", str(listfile),
            "-c", "copy", "-movflags", "+faststart",
            str(outpath)
        ], check=True)


def main():
    day = dt.datetime.now(dt.timezone.utc).date().toordinal()

    force = os.getenv(
        "FORCE_BATCH", "true"
    ).lower() == "true"

    if not force and day % 10 != 0:
        print("Not a 10-day batch day; exiting successfully.")
        return

    out = Path("output")
    out.mkdir(exist_ok=True)

    start = (day // 10 * 3) % len(LIBRARY)
    selected = [
        LIBRARY[(start + i) % len(LIBRARY)]
        for i in range(3)
    ]

    for n, (topic, scenes, question, tags) in enumerate(
        selected, 1
    ):
        render_reel(
            topic, scenes,
            out / f"Glowix_Reel_{n}.mp4"
        )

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
        "راجع المحتوى قبل النشر. هذه فيديوهات نصية بلا تعليق "
        "صوتي أو موسيقى، ولا تنشر ادعاءات علاجية أو وعود نتائج.\n",
        encoding="utf-8"
    )


if __name__ == "__main__":
    main()

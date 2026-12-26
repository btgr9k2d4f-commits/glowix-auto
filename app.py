"""Glowix Reel renderer: branded 1080x1920 MP4 with Arabic captions. Internal service only."""
import base64, io, json, os, re, subprocess, tempfile, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse
from PIL import Image, ImageDraw, ImageFont, ImageOps

W, H, FPS = 1080, 1920, 30
GOLD, CREAM, BLACK = (212, 185, 140), (245, 238, 225), (11, 10, 9)
DATA = os.environ.get("DATA_DIR", "/data")
TOKEN = os.environ.get("RENDER_TOKEN", "")
HOSTS = tuple(os.environ.get("MEDIA_HOSTS", "fal.media,fal.ai,fal.run").split(","))
FD = "/usr/share/fonts/truetype/noto/"
def font(name, size): return ImageFont.truetype(FD + name, size, layout_engine=ImageFont.Layout.RAQM)

def clean(t):  # on-screen text: Arabic, digits, punctuation only (no emoji / missing glyphs)
    return " ".join(re.sub(r"[^\u0600-\u06FF0-9 .,!?:%()\-\"«»]", " ", t or "").split())

def wrap(d, text, f, width):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if cur and d.textlength(t, font=f, direction="rtl", language="ar") > width:
            lines.append(cur); cur = w
        else: cur = t
    return lines + ([cur] if cur else [])

def fetch(url, path):
    u = urlparse(url)
    if u.scheme != "https" or not any(u.hostname == h or u.hostname.endswith("." + h) for h in HOSTS):
        raise ValueError("media host not allowed")
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "glowix"}), timeout=180) as r, open(path, "wb") as o:
        o.write(r.read(150_000_000))

def background(path):
    if path:
        im = ImageOps.fit(Image.open(path).convert("RGB"), (W, H))
        return Image.blend(im, Image.new("RGB", (W, H), BLACK), 0.30)
    im = Image.new("RGB", (W, H), BLACK); d = ImageDraw.Draw(im)
    for r in range(900, 0, -12):  # soft champagne glow
        k = (1 - r / 900) * 0.16
        d.ellipse([W//2 - r, 760 - r, W//2 + r, 760 + r], fill=tuple(int(BLACK[i] + (GOLD[i]-BLACK[i])*k) for i in range(3)))
    return im

def overlay(headline, caption, idx, total):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([40, 40, W-40, H-40], outline=GOLD + (210,), width=3)
    d.rounded_rectangle([370, 130, 710, 230], 50, fill=BLACK + (225,), outline=GOLD, width=2)
    d.text((W//2, 180), "GLOWIX", font=font("NotoSerifDisplay-Bold.ttf", 52), fill=GOLD, anchor="mm")
    for text, f, y, color in ((clean(headline), font("NotoKufiArabic-Bold.ttf", 68), 300, GOLD),
                              (clean(caption), font("NotoNaskhArabic-Bold.ttf", 58), 1220, CREAM)):
        lines = wrap(d, text, f, 860)[:4]
        if not lines: continue
        lh = int(f.size * 1.75); box = [70, y, W-70, y + lh*len(lines) + 40]
        d.rounded_rectangle(box, 34, fill=BLACK + (205,))
        d.line([W//2 - 90, box[3], W//2 + 90, box[3]], fill=GOLD, width=5)
        for i, line in enumerate(lines):
            d.text((W//2, y + 20 + lh*i + lh//2), line, font=f, fill=color, anchor="mm", direction="rtl", language="ar")
    seg = (W - 200) / total
    for i in range(total):  # progress bar
        d.rounded_rectangle([100+i*seg+5, 1740, 100+(i+1)*seg-5, 1750], 5, fill=GOLD + (255 if i <= idx else 70,))
    return im

def run(*args):
    p = subprocess.run(["ffmpeg", "-y", "-v", "error", *args], capture_output=True, text=True, timeout=600)
    if p.returncode: raise RuntimeError(p.stderr[-800:])

def duration(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]))

def render(job, out):
    scenes = job["scenes"]
    if not 1 <= len(scenes) <= 8: raise ValueError("need 1-8 scenes")
    with tempfile.TemporaryDirectory() as tmp:
        parts = []
        for i, s in enumerate(scenes):
            p = lambda n: os.path.join(tmp, f"{i}_{n}")
            narration = clean(s.get("narration", ""))
            audio = None
            if s.get("audio_b64"):
                audio = p("a.mp3"); open(audio, "wb").write(base64.b64decode(s["audio_b64"]))
            dur = duration(audio) + 0.35 if audio else max(3.0, len(narration.split()) / 2.3)
            img = vid = None
            try:
                if s.get("video_url"): vid = p("bg.mp4"); fetch(s["video_url"], vid)
                elif s.get("image_b64"): img = p("bg.img"); open(img, "wb").write(base64.b64decode(s["image_b64"])); Image.open(img).verify()
                elif s.get("image_url"): img = p("bg.img"); fetch(s["image_url"], img); Image.open(img).verify()
            except Exception as e:
                print("background fallback:", type(e).__name__); img = vid = None
            # captions: groups of 6 words, timed in proportion to their length
            words = narration.split()
            chunks = [" ".join(words[k:k+6]) for k in range(0, len(words), 6)] or [""]
            total_chars = sum(len(c) for c in chunks) or 1
            inputs, filters = [], []
            if vid:
                inputs += ["-stream_loop", "-1", "-i", vid]
                filters.append(f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},eq=brightness=-0.12[v0]")
            else:
                background(img).save(p("bg.png")); inputs += ["-loop", "1", "-framerate", str(FPS), "-i", p("bg.png")]
                filters.append(f"[0:v]scale=1188:2112,crop={W}:{H}:x='(iw-ow)*t/{dur}':y='(ih-oh)/2'[v0]")
            t = 0.0
            for k, c in enumerate(chunks):
                overlay(s.get("headline", ""), c, i, len(scenes)).save(p(f"o{k}.png")); inputs += ["-i", p(f"o{k}.png")]
                end = dur + 1 if k == len(chunks)-1 else t + dur * len(c) / total_chars
                filters.append(f"[v{k}][{k+1}:v]overlay=enable='gte(t,{t:.3f})*lt(t,{end:.3f})'[v{k+1}]"); t = end
            a = len(chunks) + 1
            inputs += ["-i", audio] if audio else ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
            filters.append(f"[{a}:a]aresample=48000,apad[a]")
            run(*inputs, "-filter_complex", ";".join(filters), "-map", f"[v{len(chunks)}]", "-map", "[a]", "-t", f"{dur:.3f}",
                "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "128k", "-ac", "2", p("part.mp4"))
            parts.append(p("part.mp4"))
        lst = os.path.join(tmp, "list.txt")
        open(lst, "w").write("".join(f"file '{x}'\n" for x in parts))
        run("-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-movflags", "+faststart", out)

class Api(BaseHTTPRequestHandler):
    def send(self, code, body, ctype="application/json"):
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
    def ok(self): return bool(TOKEN) and self.headers.get("X-Render-Token") == TOKEN
    def path_for(self, i):
        if not re.fullmatch(r"gx-\d{8}", i or ""): raise ValueError("bad id")
        return os.path.join(DATA, i + ".mp4")
    def do_GET(self):
        if self.path == "/health": return self.send(200, b'{"ok":true}')
        if not self.ok(): return self.send(401, b"{}")
        try: self.send(200, open(self.path_for(self.path.rsplit("/", 1)[-1]), "rb").read(), "video/mp4")
        except (OSError, ValueError): self.send(404, b'{"error":"not found"}')
    def do_POST(self):
        if not self.ok(): return self.send(401, b"{}")
        try:
            job = json.loads(self.rfile.read(min(int(self.headers["Content-Length"]), 30_000_000)))
            out = self.path_for(job["id"]); render(job, out + ".tmp.mp4"); os.replace(out + ".tmp.mp4", out)
            self.send(200, open(out, "rb").read(), "video/mp4")
        except Exception as e:
            self.send(500, json.dumps({"error": str(e)[:500]}).encode())

if __name__ == "__main__":
    if not TOKEN: raise SystemExit("RENDER_TOKEN is required")
    os.makedirs(DATA, exist_ok=True)
    ThreadingHTTPServer(("0.0.0.0", 8000), Api).serve_forever()

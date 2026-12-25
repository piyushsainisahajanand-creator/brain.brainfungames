"""Builds site/ (static Brain Fun Games) from the saved pages in src/."""
import re, shutil
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
SRC, OUT = ROOT / "src", ROOT / "site"
DOMAIN = "https://brainfungames.com"
NAME = "Brain Fun Games"
ADSENSE = ('<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js'
           '?client=ca-pub-3425709319024255" data-ad-frequency-hint="30s" crossorigin="anonymous"></script>')

PAGES = {"index.html": "/", "page_home": "/home/", "page_coins-ready": "/coins-ready/",
         "page_well-played": "/well-played/", "page_wallet": "/wallet/",
         "page_recent-winners": "/recent-winners/", "page_quiz-rules": "/quiz-rules/",
         "page_contact": "/contact/", "page_partner": "/partner/", "page_terms": "/terms/",
         "page_privacy": "/privacy/", "page_cookie": "/cookie/", "page_login": "/login/",
         "page_register": "/register/", "page_forgot-password": "/forgot-password/"}
for n in range(1, 9):
    for step in ("entry", "play"):
        PAGES[f"page_quiz_{n}_{step}"] = f"/quiz/{n}/{step}/"


def brand(t):
    # works whether src/ holds the old brand name or has already been find-and-replaced
    t = re.sub(r"Just<span([^>]*)>Woow</span>", r"Brain<span\1>Fun</span>Games", t)
    t = re.sub(r"(?i)brainfungames(?=\.com)", "brainfungames", t)
    t = re.sub(r"(?:brainfungames|brainfungames)(?=Ads|Interstitial|Rewarded|Fetch)", "bfg", t)
    t = re.sub(r"(?i)(?<![@./_-])(?:brainfungames|brainfungames)(?!\.com|\.jpg)", NAME, t)
    return t.replace("JustWoo", NAME)


def slot(unit, extra=False):
    style = ' style="margin:16px 0"' if extra else ""
    return f'<div data-bfg-ad="{unit}"{style}></div>'


def unit_for(path):
    """Which ad unit takes the place of the original display ad on each page."""
    if path == "/" or path.endswith("/play/"):
        return "bfg_top"
    if path.endswith("/entry/"):
        return "bfg_quiz_start"
    if path == "/home/":
        return "bfg_quiz_home"
    if path in ("/coins-ready/", "/well-played/"):
        return "bfg_result"
    return "bfg_content"


def place_ads(h, path):
    if path == "/":
        h = h.replace('<div id="legalStrip"', slot("bfg_result", True) + '\n        <div id="legalStrip"', 1)
    if path == "/home/":
        cards = [m.end() for m in re.finditer(r"</article>", h)]
        h = h[:cards[3]] + slot("bfg_quiz_home", True) + h[cards[3]:]
        h = h.replace('<div id="emptyFilteredQuizzes"', slot("bfg_quiz_home", True) + '\n            <div id="emptyFilteredQuizzes"', 1)
    return h.replace("</head>", f"    {ADSENSE}\n</head>", 1)


def page(name, path):
    h = (SRC / name).read_text(encoding="utf-8")
    # old tracking and ad code, CSRF token and Laravel bundle
    h = re.sub(r"<!-- Google Tag Manager.*?<!-- End Google Tag Manager(?: \(noscript\))? -->", "", h, flags=re.S)
    h = re.sub(r"<script[^>]*adsbygoogle\.js[^>]*></script>", "", h)
    h = re.sub(r"<script>\s*window\.adsbygoogle = window\.adsbygoogle \|\| \[\];\s*window\.adBreak.*?</script>",
               '<script src="/js/config.js"></script>\n    <script src="/js/ads.js"></script>', h, flags=re.S)
    h = re.sub(r'<meta name="csrf-token"[^>]*>', "", h)
    h = re.sub(r'<link rel="(?:preload|modulepreload)"[^>]*app-[^>]*>', "", h)
    h = re.sub(r'<script type="module" src="[^"]*app-[^"]*"></script>', "", h)
    # display ad units become slots filled by ads.js
    h = re.sub(r'<ins class="adsbygoogle".*?</ins>\s*<script>.*?</script>', slot(unit_for(path)), h, flags=re.S)
    h = place_ads(h, path)
    # metadata points at this page on the new domain
    h = re.sub(r'(<link rel="canonical" href=|<meta property="og:url" content=)"[^"]*"',
               rf'\1"{DOMAIN}{path}"', h)
    h = re.sub(r'https://1009\.brainquiz\.brainfungames\.com/img/img/featured_brainfungames\.jpg(?=">)',
               f"{DOMAIN}/img/featured.jpg", h)
    # quiz start / finish ran on the old server; do them in the browser
    h = re.sub(r"const csrfToken = document\.querySelector\('meta\[name=\"csrf-token\"\]'\)\.content;\s*"
               r"const response = await fetch.*?localStorage\.setItem\('ubal', String\(data\.coins \?\? \(balance - fee\)\)\);",
               "localStorage.setItem('ubal', String(balance - fee));", h, flags=re.S)
    h = re.sub(r"const csrfToken = document[^\n]*\n\s*await fetch\(finishUrl.*?\.catch\(\(\) => \{\}\);", "", h, flags=re.S)
    h = re.sub(r"\s*const finishUrl = [^\n]*", "", h)
    # URLs: absolute old-domain links become root-relative
    h = h.replace("https:\\/\\/1009.brainquiz.brainfungames.com", "").replace("\\/", "/")
    h = h.replace("/css/css/wowo.css", "/css/wowo.css").replace("/build/assets/app-CBzqT1S6.css", "/css/app.css")
    h = h.replace("/img/img/featured_brainfungames.jpg", "/img/featured.jpg").replace("/img/img/", "/img/")
    h = re.sub(r'https://1009\.brainquiz\.brainfungames\.com(?=/)', "", h)
    h = h.replace("https://1009.brainquiz.brainfungames.com", "/")
    h = re.sub(r'(href|action)="(/[a-z0-9/-]*[a-z0-9-])"', r'\1="\2/"', h)
    h = re.sub(r'((?:href = |Url = )")(/[a-z0-9/-]*[a-z0-9-])"', r'\1\2/"', h)
    # accounts need a server: never send or keep what is typed
    h = re.sub(r'<input type="hidden" name="_token"[^>]*>', "", h)
    if path in ("/login/", "/register/", "/forgot-password/"):
        h = h.replace("</body>", '<script src="/js/forms.js"></script>\n</body>')
    h = brand(h)
    dest = OUT / path.strip("/") / "index.html"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(h, encoding="utf-8")


def art():
    gold, teal, ink = (245, 158, 11), (15, 118, 110), (15, 23, 42)
    bold = lambda s: ImageFont.truetype("C:/Windows/Fonts/ariblk.ttf", s)
    icon = Image.new("RGBA", (384, 384), (0, 0, 0, 0))
    d = ImageDraw.Draw(icon)
    d.rounded_rectangle((0, 0, 383, 383), 90, fill=teal)
    d.text((192, 192), "BF", font=bold(170), fill="white", anchor="mm")
    d.ellipse((290, 40, 345, 95), fill=gold)
    icon.resize((96, 96), Image.LANCZOS).save(OUT / "favicon/favicon-96x96.png")

    card = Image.new("RGB", (1200, 630), (236, 253, 249))
    d = ImageDraw.Draw(card)
    d.text((600, 250), NAME, font=bold(96), fill=ink, anchor="mm")
    d.text((600, 370), "Play quizzes. Collect coins.", font=bold(44), fill=teal, anchor="mm")
    d.rounded_rectangle((520, 450, 680, 470), 10, fill=gold)
    card.save(OUT / "img/featured.jpg", quality=90)


if OUT.exists():
    shutil.rmtree(OUT)
for sub in ("css", "img", "js", "favicon"):
    (OUT / sub).mkdir(parents=True)
for name, path in PAGES.items():
    page(name, path)
(OUT / "css/wowo.css").write_text(brand((SRC / "wowo.css").read_text(encoding="utf-8")), encoding="utf-8")
shutil.copy(SRC / "app-CBzqT1S6.css", OUT / "css/app.css")
for img in ("coin", "coin1", "treasure_chest", "culture", "logic", "nostalgia", "personality", "gk"):
    shutil.copy(SRC / f"{img}.png", OUT / f"img/{img}.png")
art()
shutil.copytree(ROOT / "static", OUT, dirs_exist_ok=True)
(OUT / "ads.txt").write_text("google.com, pub-3425709319024255, DIRECT, f08c47fec0942fa0\n", encoding="utf-8")
print(len(PAGES), "pages built")

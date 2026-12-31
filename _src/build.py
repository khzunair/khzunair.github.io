"""Builds the shared parts of the site. Standard library only.

  python _src/build.py            ready to deploy: posts dated later than today are left out
  python _src/build.py --preview  local review at http://localhost:8124: every post is shown, future
                                  ones marked "Scheduled". Works on a copy, so nothing here changes.

It refreshes the header, footer and icons on every page, fills the <!-- gallery --> and
<!-- posts --> markers, and writes /blog/, /feed.xml and /sitemap.xml. It stops on a broken link.
To add a post, copy a file in _src/posts/ and change the lines above the first ---.
Files in _src/drafts/ appear only in the preview and stay out of Git; move one to _src/posts/ to approve it.
"""
import datetime, functools, glob, html, http.server, json, os, re, shutil, sys, tempfile, urllib.parse

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SITE = "https://khzunair.github.io"
TODAY = datetime.date.today().isoformat()
PREVIEW = "--preview" in sys.argv
if PREVIEW:
    copy = os.path.join(tempfile.gettempdir(), "khzunair-preview")
    shutil.copytree(".", copy, dirs_exist_ok=True, ignore=shutil.ignore_patterns(".git", "__pycache__"))
    os.chdir(copy)
AUTHOR = {"@type": "Person", "@id": SITE + "/#person", "name": "Zunair Bin Zubair", "url": SITE + "/"}
SYMBOLS = dict(re.findall(r'<symbol id="i-([^"]+)".*?>(.*?)</symbol>', open("_src/icons.svg", encoding="utf-8").read()))


def read(p):
    return open(p, encoding="utf-8").read()


def write(p, s):
    os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
    open(p, "w", encoding="utf-8", newline="\n").write(s)


def ic(n, cls=""):
    return f'<svg class="icon{" " + cls if cls else ""}" aria-hidden="true"><use href="#i-{n}" /></svg>'


def nice(d):
    d = datetime.date.fromisoformat(d)
    return f"{d.day} {d:%B %Y}"


MEET = "https://calendly.com/zunairkhawajaa"
WA = "https://wa.me/923324543705?text=Hello%20Zunair%2C%20I%20would%20like%20to%20arrange%20a%20discussion."
NAV = [("/work/", "globe", '<span class="nav-live">Live </span>projects'), ("/blog/", "pen", "Blog"), ("/tools/", "sparkles", "Tools"),
       ("/consulting/", "compass", "Consulting"), ("/about/", "user", "About"), ("/#contact", "mail", "Contact")]


def header(url):
    li = ""
    for h, i, t in NAV:
        cur = ' aria-current="page"' if h == url else ' aria-current="true"' if "#" not in h and url.startswith(h) else ""
        li += f'\n            <li><a href="{h}"{cur}>{ic(i)}<span>{t}</span></a></li>'
    return f'''<header class="site-header">
      <div class="container header-inner">
        <a href="/" class="wordmark" aria-label="Zunair Bin Zubair, home"><span class="mark">ZBZ</span><span class="wordmark-name">Zunair Bin Zubair</span></a>
        <nav class="nav" aria-label="Main">
          <ul class="nav-list">{li}
          </ul>
        </nav>
        <a class="btn btn-primary header-cta" href="{MEET}">{ic("calendar")}Book a meeting</a>
      </div>
    </header>'''


FOOTER = f'''<footer class="site-footer">
      <div class="container">
        <div class="footer-grid">
          <div class="footer-about">
            <p class="footer-name"><span class="mark">ZBZ</span>Zunair Bin Zubair</p>
            <p>Entrepreneur, software engineer, AI orchestrator and CEO.</p>
          </div>
          <nav aria-labelledby="footer-explore">
            <p class="footer-title" id="footer-explore">Explore</p>
            <ul>
              <li><a href="/work/">{ic("globe")}Live projects</a></li>
              <li><a href="/blog/">{ic("pen")}Blog</a></li>
              <li><a href="/tools/">{ic("sparkles")}Tools</a></li>
              <li><a href="/consulting/">{ic("compass")}Consulting</a></li>
              <li><a href="/ielts-band-calculator/">{ic("cap")}IELTS band calculator</a></li>
              <li><a href="/about/">{ic("user")}About</a></li>
            </ul>
          </nav>
          <div>
            <p class="footer-title">Follow</p>
            <ul>
              <li><a href="https://www.linkedin.com/in/zunair-bin-zubair-9059421a3/" rel="me">{ic("linkedin")}LinkedIn</a></li>
              <li><a href="https://github.com/khzunair" rel="me">{ic("github")}GitHub</a></li>
            </ul>
          </div>
          <div class="footer-contact">
            <p class="footer-title">Contact</p>
            <ul>
              <li><a href="{MEET}">{ic("calendar")}Book a meeting</a></li>
              <li><a href="{WA}">{ic("whatsapp", "icon-fill")}WhatsApp</a></li>
              <li><a href="mailto:zunairkhawajaa@gmail.com">{ic("mail")}zunairkhawajaa@gmail.com</a></li>
              <li><a href="tel:+923324543705">{ic("tel")}+92 332 4543705</a></li>
            </ul>
          </div>
        </div>
        <div class="footer-legal">
          <p>© 2026 Zunair Bin Zubair</p>
          <p>Downloading, screenshots and screen recording are not permitted.</p>
        </div>
      </div>
    </footer>'''


# The contact form. Web3Forms emails each message; its access key is public by design (it can only send to
# its owner). Without a key the live site shows email and WhatsApp instead, and only --preview shows the form.
# In the Web3Forms dashboard, hCaptcha must be switched on for the form, or robots can skip it.
FORM_KEY = "c9cad707-c641-4153-86a1-9d8fc8255426"


def form():
    if not (FORM_KEY or PREVIEW):
        return f'''
        <div class="actions"><a class="btn btn-primary" href="{WA}">{ic("whatsapp", "icon-fill")}WhatsApp</a><a class="btn" href="mailto:zunairkhawajaa@gmail.com">{ic("mail")}Email</a></div>
'''
    return f'''
        <form class="message-form" action="https://api.web3forms.com/submit" method="post">
          <input type="hidden" name="access_key" value="{FORM_KEY}" />
          <input type="hidden" name="subject" value="New enquiry from your website" />
          <input type="checkbox" name="botcheck" class="trap" tabindex="-1" autocomplete="off" aria-hidden="true" />
          <label>Your name<input name="name" autocomplete="name" maxlength="80" required /></label>
          <p class="muted" id="reach">An email address or a phone number is enough. Both are welcome.</p>
          <div class="pair">
            <label>Email<input name="email" type="email" autocomplete="email" maxlength="120" aria-describedby="reach" /></label>
            <label>Phone or WhatsApp<input name="phone" type="tel" autocomplete="tel" maxlength="24" pattern="[0-9+\\(\\) \\-]{{7,24}}" title="Digits, spaces, brackets, + and - only" placeholder="+92 300 1234567" aria-describedby="reach" /></label>
          </div>
          <label>What would you like to solve?<textarea name="message" rows="6" minlength="10" maxlength="3000" required></textarea></label>
          <div class="h-captcha" data-sitekey="50b2fe65-b00b-4b9e-ad62-3ba471098be2"></div>
          <button class="btn btn-primary" type="submit">{ic("mail")}Send message</button>
          <p class="form-status" role="status"></p>
          <p class="muted">Your message reaches my inbox through Web3Forms, which keeps a copy. hCaptcha checks for robots. I use your details only to reply.</p>
          <noscript><p>The form needs JavaScript. Please <a href="mailto:zunairkhawajaa@gmail.com">send an email</a> instead.</p></noscript>
        </form>
'''


def cta(h, p):
    return f'''<div class="cta-box">
          <h2>{h}</h2>
          <p class="muted">{p}</p>
          <div class="actions">
            <a class="btn btn-primary" href="{MEET}">{ic("calendar")}Book a meeting</a>
            <a class="btn" href="{WA}">{ic("whatsapp", "icon-fill")}WhatsApp</a>
            <a class="btn" href="mailto:zunairkhawajaa@gmail.com">{ic("mail")}Email</a>
          </div>
        </div>'''


# ─── Gallery ───
def img(src, alt, w, h):
    return f'<img src="/assets/img/{src}" alt="{alt}" width="{w}" height="{h}" loading="lazy" decoding="async" />'


def video(slug, label, w, h):
    return f'''<video data-preview muted loop playsinline preload="none" poster="/assets/img/{slug}-app.webp" width="{w}" height="{h}" aria-label="{label}"><source src="/assets/video/{slug}-preview.mp4" type="video/mp4" /></video>'''


def visit(url, name):
    return f'<a class="btn btn-solid" href="{url}" aria-label="Visit site: {name}">Visit site{ic("out")}</a>'


def demo(slug, name, length):
    return f'<a class="btn btn-solid" href="/work/{slug}/#demo-video" data-video="/assets/video/{slug}-demo.mp4" data-title="{name} demo">{ic("play")}Watch the demo, {length}</a>'


def yt(vid, name):
    return f'<a class="btn btn-solid" href="https://youtu.be/{vid}" data-demo="{vid}" data-title="{name} demo">{ic("play")}Watch the demo</a>'


TAMEER = '<span class="brand-shot">' + img("brands/tameer-ai-logo.svg", "Tameer.ai logo", 164, 40) + img("tameer-ai-marketplace-banner.webp", "Tameer.ai marketplace banner with construction products", 1200, 400) + "</span>"
# css class, size, media, icon, name, case-study slug, role, text, main button
PROJECTS = [
    ("c-dawn", "lg", img("dawn-prowear-home.webp", "Dawn Prowear home page: Custom team uniforms, built to perform", 1200, 539), "crown", "Dawn Prowear", "dawn-prowear", "Founder and CEO", "Custom team uniforms, made in Sialkot and shipped worldwide. I run the company and developed the tech part myself, with my bare hands.", visit("https://dawnprowear.com/", "dawnprowear.com")),
    ("c-tameer", "lg", TAMEER, "building", "Tameer.ai", "tameer-ai", "Core software engineer", "A construction marketplace. Worked as a core software engineer in the team, and contributed to the system, performance, development, AI and mobile app.", visit("https://tameer.ai/", "tameer.ai")),
    ("c-ielts", "lg", video("ielts-mastery", "Preview of IELTS Mastery: an essay is written against the clock, then marked with an estimated band of 6.5", 1000, 716), "cap", "IELTS Mastery", "ielts-mastery", "Concept and direction", "An AI study app that sets IELTS practice, estimates your band and brings your mistakes back until you fix them.", demo("ielts-mastery", "IELTS Mastery", "1:12")),
    ("c-innovo", "lg", video("innovo-trader", "Preview of Innovo Trader: a practice trade plays out on a gold price chart with the dates hidden", 1000, 508), "candles", "Innovo Trader", "innovo-trader", "Creator", "Most trading tools tell you when to trade. This one also tells you when not to. For research, not financial advice.", demo("innovo-trader", "Innovo Trader", "1:00")),
    ("c-hostel", "", img("hostel-buddy-home.webp", "Hostel Buddy home page: Find a roommate you can actually live with", 1200, 750), "house", "Hostel Buddy", "hostel-buddy", "Founder", "Roommate matching and hostel listings for Pakistan, live and free of charge.", visit("https://hostel-buddy.zunairkwj.workers.dev/", "Hostel Buddy")),
    ("c-mededport", "", img("mededport.webp", "MedEdPort sign-in screen", 1000, 490), "video", "MedEdPort", "mededport", "Full-stack developer", "A US video platform for medical professionals, where access is earned and then verified.", visit("https://www.mededport.com/", "mededport.com")),
    ("c-planteria", "", img("planteria.webp", "Planteria title screen: Smart solutions for greener growth", 1000, 563), "leaf", "Planteria", "", "React Native app", "Diagnoses plant disease from a single photograph, with a marketplace attached.", yt("uYJc3JNPHp4", "Planteria")),
    ("c-hireflow", "", img("hireflow.webp", "HireFlow home page: Our AI matches your job with the perfect resume", 1000, 490), "search", "HireFlow", "", "Hackathon team of three", "Scores résumés against a job description. Built in twenty-four hours.", yt("RRopdNR0Mxg", "HireFlow")),
    ("c-career", "", img("career-navigator.webp", "Career Navigator home page: Unlock your tech potential", 878, 648), "split", "Career Navigator", "", "AI product", "Generates a career roadmap and is candid about the skills still missing.", ""),
]


PROJECT = {r[4]: r for r in PROJECTS}
# Where the project card links to the website, the panel inside an article plays the demo.
DEMO = {"Dawn Prowear": f'<a class="btn btn-solid" href="/work/dawn-prowear/#gallery">{ic("search")}See the screens</a>', "Tameer.ai": yt("4qYKpLCsPv0", "Tameer.ai"), "MedEdPort": yt("jPUgrTiLmxM", "MedEdPort")}


def panel(p, url):
    """Product panel inside an article: the demo first, then three ways to reach me."""
    head, text, offer = p["panel"].split(" | ")
    cls, _, media, _, name, slug, *_, btn = PROJECT[p["project"]]
    hello = f"I read your article “{p['title']}” and I am interested in {name}. Could you please tell me how you could build something similar for me?"
    wa = urllib.parse.quote(f"Hi Zunair, I hope you are well. {hello}\n\n{SITE}{url}", safe="")
    mail = urllib.parse.quote(f"Hi Zunair,\n\nI hope you are well. {hello}\n\nPage: {SITE}{url}\n\nKind regards,\n", safe="")
    more = f'<a class="btn" href="/work/{slug}/">{ic("file")}How it works</a>' if slug else f'<a class="btn" href="/work/">{ic("briefcase")}All projects</a>'
    return f'''<section class="promo {cls}" aria-labelledby="promo-title">
<div class="promo-media">{media}</div>
<div class="promo-text">
<h2 id="promo-title">{head}</h2>
<p>{text}</p>
<div class="actions">{DEMO.get(name, btn)}{more}</div>
<p class="promo-offer">{offer}</p>
<div class="actions"><a class="btn" href="{MEET}">{ic("calendar")}Book a meeting</a><a class="btn" data-own href="https://wa.me/923324543705?text={wa}">{ic("whatsapp", "icon-fill")}WhatsApp</a><a class="btn" href="mailto:zunairkhawajaa@gmail.com?subject={urllib.parse.quote(name + ": something similar for me")}&amp;body={mail}">{ic("mail")}Email</a></div>
</div>
</section>

'''


def gallery():
    out = ""
    for cls, size, media, icon, name, slug, role, text, btn in PROJECTS:
        title = f'<a href="/work/{slug}/">{name}</a>' if slug else name
        case = f'<a class="btn" href="/work/{slug}/">{ic("file")}Case study</a>' if slug else ""
        acts = f'\n                <div class="actions">{btn}{case}</div>' if btn or case else ""
        out += f'''
            <article class="card {cls}{" card-lg" if size else ""}"{"" if slug else f' id="{name.lower().replace(" ", "-")}"'}>
              <div class="card-media">{media}</div>
              <div class="card-text">
                <p class="card-role">{ic(icon)}{role}</p>
                <h3>{title}</h3>
                <p>{text}</p>{acts}
              </div>
            </article>'''
    return out + f'''
            <aside class="card c-vacant">
              <div class="card-text">
                {ic("rocket", "icon-lg")}
                <h3>This space is deliberately vacant.</h3>
                <p>It is reserved for something worth building.</p>
                <div class="actions"><a class="btn btn-solid" href="{MEET}">{ic("calendar")}Make your case</a></div>
              </div>
            </aside>
'''


# ─── Blog ───
def load(path):
    head, cover, body = read(path).split("\n---\n", 2)
    p = dict(l.split(": ", 1) for l in head.strip().splitlines())
    words = len(re.sub(r"<[^>]+>", " ", body).split())
    p |= {"slug": os.path.basename(path)[:-5], "cover": cover.strip(), "body": body.strip(), "mins": max(2, round(words / 220)), "words": words}
    p["later"] = p["date"] > TODAY
    share = f'blog/{p["slug"]}.png'
    p["og"] = share if os.path.exists("assets/img/" + share) else "og-image.png"
    return p


ALL = sorted(map(load, glob.glob("_src/posts/*.html") + (glob.glob("_src/drafts/*.html") if PREVIEW else [])), key=lambda p: (p["date"], p.get("order", "0")), reverse=True)
POSTS = [p for p in ALL if PREVIEW or not p["later"]]
LIVE = [p for p in ALL if not p["later"]]


def cover(p):
    return f'<svg class="cover" viewBox="0 0 400 210" role="img" aria-label="{p["cover_alt"]}">{p["cover"]}</svg>'


def when(p):
    return f'<time datetime="{p["date"]}">{"Scheduled for " if p["later"] else ""}{nice(p["date"])}</time>'


def post_card(p, lead=False):
    return f'''
            <article class="post-card p-{p["colour"]}{" post-lead" if lead else ""}">
              {cover(p)}
              <div>
                <p class="post-meta"><span>{p["topic"]}</span>{when(p)}<span>{p["mins"]} min read</span></p>
                <h3><a href="/blog/{p["slug"]}/">{p["title"]}</a></h3>
                <p class="muted">{p["teaser"]}</p>
              </div>
            </article>'''


def page(url, title, desc, main, graph, og="og-image.png", noindex=False, kind="website"):
    t, d = html.escape(title), html.escape(desc)
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=2)
    robots = "noindex" if noindex else "index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1"
    font = "https://fonts.googleapis.com/css2?family=Schibsted+Grotesk:wght@400..700&display=swap"
    return f'''<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>{t}</title>
    <meta name="description" content="{d}" />
    <link rel="canonical" href="{SITE}{url}" />
    <meta name="robots" content="{robots}" />
    <meta name="author" content="Zunair Bin Zubair" />
    <meta name="theme-color" content="#ffffff" />
    <meta property="og:type" content="{kind}" />
    <meta property="og:site_name" content="Zunair Bin Zubair" />
    <meta property="og:url" content="{SITE}{url}" />
    <meta property="og:title" content="{t}" />
    <meta property="og:description" content="{d}" />
    <meta property="og:image" content="{SITE}/assets/img/{og}" />
    <meta property="og:image:width" content="1200" />
    <meta property="og:image:height" content="630" />
    <meta name="twitter:card" content="summary_large_image" />
    <link rel="alternate" type="application/rss+xml" title="Zunair Bin Zubair: Blog" href="/feed.xml" />
    <link rel="icon" type="image/svg+xml" href="/assets/favicon.svg" />
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link rel="stylesheet" href="{font}" media="print" onload="this.media='all'" />
    <noscript><link rel="stylesheet" href="{font}" /></noscript>
    <link rel="stylesheet" href="/styles.css" />
    <script src="/script.js" defer></script>
    <script type="application/ld+json">
{ld}
    </script>
  </head>
  <body>
    <a class="skip-link" href="#main">Skip to content</a>

    <header class="site-header"></header>

    {main}

    <footer class="site-footer"></footer>

    <a class="wa-float meet-float" href="{MEET}" aria-label="Book a meeting" title="Book a meeting">{ic("calendar")}</a>
    <a class="wa-float" href="{WA}" aria-label="Chat with Zunair on WhatsApp">
      {ic("whatsapp", "icon-fill")}
      <span>WhatsApp</span>
    </a>
  </body>
</html>
'''


DIALOG = '''
    <dialog class="demo-dialog" id="demo-dialog" aria-labelledby="demo-title">
      <div class="demo-head">
        <h2 id="demo-title">Project demo</h2>
        <div class="actions">
          <a class="btn btn-light" href="https://calendly.com/zunairkhawajaa"><svg class="icon" aria-hidden="true"><use href="#i-calendar" /></svg>Book a meeting</a>
          <button class="btn" type="button" data-close>Close</button>
        </div>
      </div>
      <div class="demo-frame"></div>
    </dialog>
'''


def crumbs(*items):
    li = "".join(f'<li><a href="{u}">{n}</a></li>' if u else f'<li><span aria-current="page">{n}</span></li>' for n, u in items)
    return f'<nav class="breadcrumbs" aria-label="Breadcrumb"><ol>{li}</ol></nav>'


def crumbs_ld(*items):
    return {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate(items)]}


def build_post(p):
    url = f'/blog/{p["slug"]}/'
    others = [q for q in POSTS if q is not p]
    near = sorted(others, key=lambda q: q["topic"] != p["topic"])[:2]
    # The panel goes before the third heading, unless the post says otherwise.
    at = [m.start() for m in re.finditer("<h2", p["body"])][int(p.get("panel_at", 3)) - 1]
    body = p["body"][:at] + panel(p, url) + p["body"][at:]
    main = f'''<main id="main" class="article post p-{p["colour"]}">
      <div class="container narrow">
        {crumbs(("Home", "/"), ("Blog", "/blog/"), (p["topic"], ""))}
        <h1>{p["title"]}</h1>
        <p class="post-meta">By <a href="/about/" rel="author">Zunair Bin Zubair</a>{when(p)}<span>{p["mins"]} min read</span></p>
        {cover(p)}
        {body}
        <h2>{ic("pen")}Read next</h2>
        <div class="posts posts-2">{"".join(map(post_card, near))}
        </div>
        {cta(*p["cta"].split(" | "))}
      </div>
    </main>'''
    ld = [crumbs_ld(("Home", "/"), ("Blog", "/blog/"), (p["title"], url)),
          {"@type": "BlogPosting", "@id": SITE + url + "#post", "mainEntityOfPage": SITE + url, "headline": p["title"], "description": p["desc"], "datePublished": p["date"], "dateModified": p.get("updated", p["date"]), "author": AUTHOR, "publisher": AUTHOR, "image": f'{SITE}/assets/img/{p["og"]}', "articleSection": p["topic"], "wordCount": p["words"], "inLanguage": "en", "citation": re.findall(r'href="(https://[^"]+)"', p["body"])}]
    write(f'blog/{p["slug"]}/index.html', page(url, p.get("seo", p["title"]) + " | Zunair Bin Zubair", p["desc"], main, ld, p["og"], p["later"], "article"))


def build_blog():
    keep = {p["slug"] for p in POSTS}
    known = {p["slug"] for p in ALL}
    for d in glob.glob("blog/*/"):
        s = os.path.basename(os.path.normpath(d))
        if s in known and s not in keep:
            shutil.rmtree(d)
    for p in POSTS:
        build_post(p)
    main = f'''<main id="main" class="article">
      <div class="container">
        <h1>Considered opinions, properly sourced</h1>
        <p class="lede">Markets, software, artificial intelligence and the business of making things. I name my sources, so you may argue with them directly.</p>
        <div class="posts">{"".join(post_card(p, i == 0) for i, p in enumerate(POSTS))}
        </div>
        <p><a class="icon-link" href="https://www.linkedin.com/in/zunair-bin-zubair-9059421a3/">{ic("linkedin")}Follow on LinkedIn</a></p>
      </div>
    </main>'''
    write("blog/index.html", page("/blog/", "Blog on Markets, AI and Software | Zunair Bin Zubair", "Sourced articles by Zunair Bin Zubair on gold and trading, AI, computer science careers, IELTS, construction, agriculture and cyber security.", main,
          [crumbs_ld(("Home", "/"), ("Blog", "/blog/")), {"@type": "Blog", "@id": SITE + "/blog/#blog", "name": "Zunair Bin Zubair: Blog", "url": SITE + "/blog/", "author": AUTHOR, "blogPost": [{"@id": f'{SITE}/blog/{p["slug"]}/#post', "@type": "BlogPosting", "headline": p["title"], "url": f'{SITE}/blog/{p["slug"]}/', "datePublished": p["date"], "author": AUTHOR} for p in LIVE]}]))
    items = "".join(f'''
    <item><title>{html.escape(p["title"])}</title><link>{SITE}/blog/{p["slug"]}/</link><guid>{SITE}/blog/{p["slug"]}/</guid><pubDate>{datetime.date.fromisoformat(p["date"]):%a, %d %b %Y} 00:00:00 +0500</pubDate><description>{html.escape(p["desc"])}</description></item>''' for p in LIVE)
    write("feed.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0">\n  <channel>\n    <title>Zunair Bin Zubair: Blog</title>\n    <link>{SITE}/blog/</link>\n    <description>Markets, software, artificial intelligence and business.</description>\n    <language>en</language>{items}\n  </channel>\n</rss>\n')


def hub():
    nodes = [(70, 52, "phone-app", "Apps"), (200, 38, "candles", "Data"), (330, 52, "palette", "Design"), (70, 232, "layers", "Records"), (200, 246, "search", "Search"), (330, 232, "mail", "Office")]
    lines = "".join(f"M200 142L{x} {y}" for x, y, _, _ in nodes)
    dots = "".join(f'<g class="box"><circle cx="{x}" cy="{y}" r="30" /></g><use href="#i-{i}" x="{x - 13}" y="{y - 13}" width="26" height="26" />{f'<text x="{x + 38}" y="{y + 5}">{t}</text>' if x == 200 else f'<text x="{x}" y="{y + 50}" text-anchor="middle">{t}</text>'}' for x, y, i, t in nodes)
    return f'''
        <svg class="hub" viewBox="0 0 400 304" role="img" aria-label="Diagram: Claude at the centre, connected to apps, data, design, records, search and office tools">
          <path class="draw" pathLength="1" d="{lines}" />{dots}
          <rect class="solid" x="128" y="112" width="144" height="60" rx="30" /><g class="inv"><use href="#i-sparkles" x="146" y="129" width="26" height="26" /></g><text class="inv" x="182" y="149" style="font-size: 20px">Claude</text>
        </svg>
'''


def build_pages():
    for f in glob.glob("_src/pages/*.html"):
        head, main = read(f).split("\n---\n", 1)
        p = dict(l.split(": ", 1) for l in head.splitlines())
        url = f"/{os.path.basename(f)[:-5]}/"
        faq = [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}} for q, a in re.findall(r"<summary>(.*?)</summary>\s*<p>(.*?)</p>", main, re.S)]
        more = [json.loads(p["ld"])] if "ld" in p else []
        if faq:
            more.append({"@type": "FAQPage", "mainEntity": faq})
        ld = more + [crumbs_ld(("Home", "/"), (p["name"], url)), {"@type": p.get("type", "CollectionPage"), "@id": SITE + url, "url": SITE + url, "name": p["title"], "description": p["desc"], "author": AUTHOR, "inLanguage": "en"}]
        main = f'''<main id="main" class="article">
      <div class="container">
{main.strip()}
        {cta(*p.get("cta", "Impressed, or merely curious? | Either is a respectable reason to talk.").split(" | "))}
      </div>
    </main>'''
        write(url[1:] + "index.html", page(url, p["title"], p["desc"], main, ld, p.get("og", "og-image.png")))


def related(url):
    ps = [p for p in POSTS if f'"{url}"' in p["body"] or PROJECT[p["project"]][5] == url.split("/")[-2]]
    if not ps:
        return "\n"
    return f'''
        <h2>{ic("pen")}From the blog</h2>
        <div class="posts posts-2">{"".join(map(post_card, ps[:4]))}
        </div>
'''


def region(s, name, new):
    return re.sub(rf"(<!-- {name} -->).*?(<!-- /{name} -->)", lambda m: m[1] + new + "          " + m[2], s, flags=re.S)


def whatsapp(url, s):
    """WhatsApp link with a polite opening message that names the page it was sent from."""
    if url in ("/", "/404.html"):
        url, seen = "/", "I visited your website"
    else:
        h1 = html.unescape(re.sub(r"<[^>]+>", "", re.search(r"<h1[^>]*>(.*?)</h1>", s, re.S)[1])).strip()
        seen = f"I am on your website, on the page “{h1}”"
    text = f"Hi Zunair, I hope you are well. {seen}, and I would like to discuss how you could help me.\n\n{SITE}{url}"
    return "https://wa.me/923324543705?text=" + urllib.parse.quote(text, safe="")


def finish(path):
    """Shared header, footer, icons and generated regions for one page."""
    s = read(path)
    url = "/" + path.replace("\\", "/").removesuffix("index.html")
    s = re.sub(r"\n *<!-- Icon shapes.*?</svg>(?=\n)", "", s, count=1, flags=re.S)
    s = re.sub(r'<header class="site-header">.*?</header>', lambda m: header(url), s, flags=re.S)
    s = re.sub(r'<footer class="site-footer">.*?</footer>', lambda m: FOOTER, s, flags=re.S)
    s = region(s, "gallery", gallery())
    s = region(s, "hub", hub())
    s = region(s, "form", form())
    if url.startswith("/work/") and url != "/work/":
        s = region(s, "related", related(url))
    s = region(s, "posts", "".join(map(post_card, POSTS[:3])) + "\n")
    hidden = {p["slug"] for p in ALL} - {p["slug"] for p in POSTS}
    s = re.sub(r'<a href="/blog/([^"/]+)/">(.*?)</a>', lambda m: m[2] if m[1] in hidden else m[0], s)
    s = re.sub(r'<a [^>]*href="https://wa\.me/[^>]*>', lambda m: m[0] if "data-own" in m[0] else re.sub(r'https://wa\.me/[^"]*', whatsapp(url, s), m[0]), s)
    s = re.sub(r'\s*<dialog class="demo-dialog".*?</dialog>\n?', "\n", s, flags=re.S)
    if re.search(r"\sdata-(demo=|video=|shot\b)", s):
        s = s.replace("</footer>\n", "</footer>\n" + DIALOG, 1)
    used = set(re.findall(r'href="#i-([a-z-]+)"', s))
    if "<video" in s:
        used |= {"play", "sound", "muted"}
    sprite = "".join(f'\n      <symbol id="i-{k}" viewBox="0 0 24 24">{SYMBOLS[k]}</symbol>' for k in sorted(used))
    s = s.replace("<body>", f'<body>\n    <!-- Icon shapes based on Lucide (lucide.dev), ISC licence -->\n    <svg width="0" height="0" style="position: absolute" aria-hidden="true">{sprite}\n    </svg>', 1)
    write(path, s)


def check(pages):
    bad = []
    for f in pages:
        s = read(f)
        for h in re.findall(r'(?:href|src|poster)="(/[^"]*|#[^"]*)"', s):
            p, _, a = h.partition("#")
            t = p.lstrip("/") if p else f
            t = t + "index.html" if t == "" or t.endswith("/") else t
            if not os.path.isfile(t) or (a and t.endswith(".html") and f'id="{a}"' not in read(t)):
                bad.append(f"{f}: {h}")
        for j in re.findall(r'ld\+json">(.*?)</script>', s, re.S):
            json.loads(j)
    assert not bad, "Broken links:\n" + "\n".join(bad)


build_blog()
build_pages()
pages = [p for p in glob.glob("**/*.html", recursive=True) if not p.startswith(("_src", "google"))]
for p in pages:
    finish(p)
check(pages)
lines = "".join(f'- [{p["title"]}]({SITE}/blog/{p["slug"]}/) ({p["date"]}): {p["desc"]}\n' for p in LIVE)
write("llms.txt", re.sub(r"(## Articles\n\n).*?(\n## )", lambda m: m[1] + lines + m[2], read("llms.txt"), flags=re.S))
later = {f"/blog/{p['slug']}/" for p in ALL if p["later"]}
dates = {f"/blog/{p['slug']}/": p.get("updated", p["date"]) for p in LIVE}
old = dict(re.findall(r"<loc>" + SITE + r"([^<]*)</loc><lastmod>([^<]*)", read("sitemap.xml")))
urls = ["/" + p.replace("\\", "/").removesuffix("index.html") for p in pages if not p.startswith("404")]
rows = "".join(f"  <url><loc>{SITE}{u}</loc><lastmod>{dates.get(u) or old.get(u, TODAY)}</lastmod></url>\n" for u in sorted(urls) if u not in later)
write("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{rows}</urlset>\n')
print(f"{len(pages)} pages, {len(LIVE)} posts live, {len(ALL) - len(LIVE)} scheduled{' (shown in this preview)' if PREVIEW and later else ''}. Links checked.")
for p in reversed(ALL):
    print(f"  {p['date']}  {'scheduled' if p['later'] else 'live     '}  {p['title']}")
if PREVIEW:
    print("\nOpen http://localhost:8124 (Ctrl+C to stop)", flush=True)
    http.server.ThreadingHTTPServer.request_queue_size = 64  # the default of 5 refuses some images
    http.server.ThreadingHTTPServer(("127.0.0.1", 8124), functools.partial(http.server.SimpleHTTPRequestHandler, directory=os.getcwd())).serve_forever()

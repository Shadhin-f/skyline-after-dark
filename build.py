# python build.py   writes index.html from versions.py. Needs nothing but Python 3.
import html, os, re, struct, sys
from versions import ERAS, VERSIONS

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = "https://shadhin-f.github.io/skyline-after-dark/"
ITCH = "https://shadhin-f.itch.io/skyline-after-dark"
e = lambda s: html.escape(s, quote=True)
BY = {v["id"]: v for v in VERSIONS}
ERA = {x[0]: x for x in ERAS}
SHORT = {"unreal": "Unreal", "unity": "Unity", "browser": "Browser"}
assert len(BY) == len(VERSIONS), "two versions share an id"


def size(name):
    """Width and height of a webp file, so the page does not jump while pictures load."""
    b = open(os.path.join(HERE, "img", name + ".webp"), "rb").read(40)
    if b[12:16] == b"VP8 ":
        w, h = struct.unpack("<HH", b[26:30]); return w & 0x3FFF, h & 0x3FFF
    if b[12:16] == b"VP8L":
        n = struct.unpack("<I", b[21:25])[0]; return (n & 0x3FFF) + 1, ((n >> 14) & 0x3FFF) + 1
    return 1 + int.from_bytes(b[24:27], "little"), 1 + int.from_bytes(b[27:30], "little")


def picture(p, sizes, cls, eager=False):
    name, alt, cap = p
    w, h = size(name); sw, _ = size(name + "-s")
    return (f'<figure class="{cls}"><a href="img/{name}.webp" data-zoom><img src="img/{name}.webp" srcset="img/{name}-s.webp {sw}w, img/{name}.webp {w}w" '
            f'sizes="{sizes}" width="{w}" height="{h}" alt="{e(alt)}"{"" if eager else " loading=lazy"} decoding="async"></a><figcaption>{e(cap)}</figcaption></figure>')


def full(v):
    return f'{SHORT[v["era"]]} {v["v"]}'


def bugs(v):
    rows, done = [], 0
    for text, st in v["bugs"]:
        if st in ("open", "left"): cls, lab = "open", "Open" if st == "open" else "Never fixed"
        elif st in ("untested", "never"): cls, lab = "untested", "Not tested yet" if st == "untested" else "Never tested"
        elif st == "before": cls, lab, done = "fixed", "Fixed before release", done + 1
        elif st == v["id"]: cls, lab, done = "fixed", "Fixed in a later " + v["v"] + " build", done + 1
        else: cls, lab, done = "fixed", f'Fixed in <a href="#{st}">{e(BY[st]["v"])}</a>', done + 1
        rows.append(f'<li class="{cls}"><p>{e(text)}</p><span class="state">{lab}</span></li>')
    n = len(v["bugs"]); left = sum(s in ("open", "left") for _, s in v["bugs"]); unt = sum(s in ("untested", "never") for _, s in v["bugs"])
    tally = ", ".join(x for x in (f"{done} fixed" if done else "", f"{left} open" if left else "", f"{unt} not tested" if unt else "") if x)
    return (f'<aside class="paper" id="{v["id"]}-bugs" aria-labelledby="{v["id"]}-b"><h3 id="{v["id"]}-b">Bugs in this build</h3><p class="tally">{tally}</p><ul>{"".join(rows)}</ul></aside>')


def repairs(v):
    out = []
    for o in VERSIONS:
        k = sum(s == v["id"] for _, s in o["bugs"])
        if k and o is not v: out.append(f'<a href="#{o["id"]}-bugs">{k} from {e(o["v"] if o["v"][0].isdigit() else "the first builds")}</a>')
    if not out: return ""
    return f'<p class="repairs">Bugs repaired here: {", ".join(out)}.</p>'


def floor(v, first):
    new = "".join(f"<li><h4>{e(a)}</h4><p>{e(b)}</p></li>" for a, b in v["new"])
    also = f'<h3>Also in this build</h3><ul class="also">{"".join(f"<li>{e(x)}</li>" for x in v["also"])}</ul>' if v["also"] else ""
    pic = picture(v["pic"], "(min-width: 1000px) 1040px, 100vw", "wide") if v["pic"] else ""
    shots = v.get("shots") or []
    shots = f'<div class="shots n{len(shots)}">{"".join(picture(s, "(min-width: 1000px) 340px, 100vw", "shot") for s in shots)}</div>' if shots else ""
    film = ""
    if v.get("video"):
        f, poster, title, note = v["video"]
        film = (f'<figure class="film"><video controls preload="none" playsinline poster="img/{poster}.webp" width="1280" height="720" aria-label="{e(title)}"><source src="media/{f}.mp4" type="video/mp4"></video>'
                f'<figcaption><strong>{e(title)}</strong> {e(note)}</figcaption></figure>')
    tag = f'<span class="tag">{e(v["tag"])}</span>' if v.get("tag") else ""
    word = "" if v["v"][0].isdigit() else " word"
    return f'''
<section class="floor{'' if v["pic"] else ' bare'}" id="{v["id"]}" data-led="{v["led"]}" data-era="{SHORT[v["era"]]}" aria-labelledby="{v["id"]}-h">
<header><h2 id="{v["id"]}-h"><span class="num{word}">{e(v["v"])}</span><span class="name">{e(v["name"])}</span></h2>
<p class="meta"><span>{e(ERA[v["era"]][1] if v["era"] != "browser" else "Three.js")}</span> <span>{e(v["date"])}</span> <span>{e(v["on"])}</span> {tag}</p></header>
{pic}
<div class="cols"><div class="news"><p class="lead">{e(v["lead"])}</p><h3>New in this build</h3><ul class="new">{new}</ul>{also}{repairs(v)}</div>
{bugs(v)}</div>
{shots}{film}
</section>'''


body, nav = [], []
for k, name, when, text in ERAS:
    vs = [v for v in VERSIONS if v["era"] == k]
    body.append(f'<div class="era" id="{k}"><h2>{e(name)}</h2><p class="when">{e(when)}</p><p>{e(text)}</p></div>')
    body += [floor(v, v is VERSIONS[0]) for v in vs]
    nav.append(f'<div class="bank"><p>{SHORT[k]}</p><ul>' + "".join(
        f'<li><a href="#{v["id"]}" aria-label="{e(full(v))}: {e(v["name"])}">{e(v["btn"])}</a></li>' for v in vs) + "</ul></div>")

now = VERSIONS[0]
n_open = sum(s == "open" for _, s in now["bugs"])
all_bugs = sum(len(v["bugs"]) for v in VERSIONS)
page = open(os.path.join(HERE, "template.html"), encoding="utf8").read()
for a, b in {"{{FLOORS}}": "\n".join(body), "{{NAV}}": "".join(nav), "{{SITE}}": SITE, "{{ITCH}}": ITCH, "{{VERSION}}": e(now["v"]), "{{DATE}}": e(now["date"]), "{{FIRST}}": now["id"],
             "{{BUILDS}}": str(len(VERSIONS)), "{{OPEN}}": f'{n_open} open bug{"" if n_open == 1 else "s"}'}.items():
    page = page.replace(a, b)
assert "{{" not in page, re.findall(r"{{\w+}}", page)
for f in set(re.findall(r'(?:src|href|poster)="((?:img|media|fonts)/[^"]+)"', page)):
    assert os.path.exists(os.path.join(HERE, f)), "missing file: " + f
for a in set(re.findall(r'href="#([^"]+)"', page)):
    assert f'id="{a}"' in page, "link to nothing: #" + a
open(os.path.join(HERE, "index.html"), "w", encoding="utf8", newline="\n").write(page)
print(f"index.html written: {len(VERSIONS)} versions, {all_bugs} bugs, {len(page) // 1024} KB")

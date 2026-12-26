#!/usr/bin/env python3
import argparse, json, math, os, random, re, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone
from PIL import Image, ImageDraw

W, H, SCALE, FRAMES = 200, 100, 4, 72
BUG_RE = re.compile(r"\b(fix(es|ed)?|bugs?|bugfix|hotfix|баг\w*|фикс\w*|исправ\w*)\b", re.I)
GOOD_DAY = 5
OUT, BODY, SPOT, BELLY = (24, 40, 24), (92, 170, 70), (214, 190, 70), (190, 225, 130)

def api(url, token, payload=None):
    req = urllib.request.Request(url, json.dumps(payload).encode() if payload else None,
        {"Authorization": f"Bearer {token}", "User-Agent": "githon"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data:
        raise SystemExit(f"GitHub: {data['errors']}")
    return data

def gql(token, query, **variables):
    return api("https://api.github.com/graphql", token, {"query": query, "variables": variables})["data"]

def search(token, kind, query):
    url = f"https://api.github.com/search/{kind}?per_page=100&q=" + urllib.parse.quote(query)
    return api(url, token)

def collect(user, token, tz_hours):
    tz = timezone(timedelta(hours=tz_hours))
    now = datetime.now(tz)
    day = (now - timedelta(days=1)).date()
    start = datetime(day.year, day.month, day.day, tzinfo=tz)
    span = f"{start.isoformat()}..{(start + timedelta(days=1, seconds=-1)).isoformat()}"

    info = gql(token, "query($u:String!){user(login:$u){createdAt}}", u=user)["user"]
    if not info:
        raise SystemExit(f"User {user} not found")
    q = """query($u:String!,$a:DateTime!,$b:DateTime!){user(login:$u){contributionsCollection(from:$a,to:$b){
        contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"""
    total, yesterday = 0, 0
    for year in range(int(info["createdAt"][:4]), day.year + 1):
        end = f"{day}T23:59:59Z" if year == day.year else f"{year}-12-31T23:59:59Z"
        cal = gql(token, q, u=user, a=f"{year}-01-01T00:00:00Z", b=end)
        cal = cal["user"]["contributionsCollection"]["contributionCalendar"]
        total += cal["totalContributions"]
        yesterday += sum(d["contributionCount"] for w in cal["weeks"]
                         for d in w["contributionDays"] if d["date"] == str(day))

    commits = search(token, "commits", f"author:{user} author-date:{span} is:public")["items"]
    merged = search(token, "issues", f"author:{user} is:pr is:merged is:public merged:{span}")["total_count"]
    hours = [datetime.fromisoformat(c["commit"]["author"]["date"].replace("Z", "+00:00"))
             .astimezone(tz).hour for c in commits]
    return dict(total=total, yesterday=yesterday, merged=merged, hours=hours,
                messages=[c["commit"]["message"] for c in commits])

def growth(total):
    return min(1.0, math.log2(1 + total / 50) / math.log2(1 + 100_000 / 50))

def menu(d):
    bugs = min(3, sum(bool(BUG_RE.search(m)) for m in d["messages"]))
    food = ["bug"] * bugs
    if d["merged"]:
        food.append("mouse")          # PR
    if d["yesterday"] >= GOOD_DAY:
        food.append("square")         # good day
    return food

def time_of_day(hours):
    if not hours:
        return "night"
    names = ["night" if h >= 22 or h < 6 else "morning" if h < 11 else
             "day" if h < 18 else "evening" for h in hours]
    return max(sorted(set(names)), key=names.count)

def draw_ground(g, kind, ground):
    rnd = random.Random(11)
    delta = 18 if kind in ("night", "evening") else -18
    shades = [tuple(c + d for c in ground) for d in (delta, delta * 2 // 3)]
    stone = {"night": (52, 68, 70), "morning": (118, 138, 112),
             "day": (136, 156, 120), "evening": (104, 102, 90)}[kind]

    def spot():
        while True:
            x, y = rnd.randrange(2, W - 3), rnd.randrange(48, H - 2)
            if not (73 <= x <= 132 and 60 <= y <= 91):
                return x, y

    for _ in range(rnd.randint(12, 16)):
        x, y = spot()
        color = rnd.choice(shades)
        g.line([(x, y), (x, y - rnd.randint(1, 2))], color)
        g.point([(x - 1, y - 1), (x + 1, y - rnd.randint(0, 1))], color)
    for _ in range(rnd.randint(4, 6)):
        x, y = spot()
        w, h = rnd.choice([(2, 1), (3, 2)])
        g.rectangle([x, y, x + w - 1, y + h - 1], stone)

def background(kind, f):
    top, low, ground = {
        "night":   ((12, 14, 40), (30, 34, 72), (22, 48, 40)),
        "morning": ((120, 170, 220), (250, 196, 160), (70, 130, 70)),
        "day":     ((90, 170, 240), (180, 225, 250), (96, 160, 70)),
        "evening": ((70, 40, 100), (240, 130, 80), (60, 80, 50)),
    }[kind]
    im = Image.new("RGB", (W, H))
    g = ImageDraw.Draw(im)
    for y in range(H):
        k = (y // 6 * 6) / H
        g.line([(0, y), (W, y)], tuple(int(a + (b - a) * k) for a, b in zip(top, low)))
    if kind == "night":
        rnd = random.Random(7)
        for i in range(40):
            x, y = rnd.randrange(W), rnd.randrange(42)
            if (f // 6 + i) % 7:
                g.point((x, y), (255, 255, 220))
        g.ellipse([168, 8, 182, 22], (240, 240, 210))
        g.ellipse([164, 5, 177, 18], top)
    else:
        y = {"morning": 30, "day": 8, "evening": 34}[kind]
        g.ellipse([168, y, 184, y + 16], (255, 220, 90))
    g.rectangle([0, 44, W, H], ground)
    draw_ground(g, kind, ground)
    return im

def draw_food(g, kind, x, y, f):
    if kind == "bug":
        for dx in (-3, 0, 3):
            leg = (f // 3 + dx) % 2
            g.line([(x + dx, y - 3 - leg), (x + dx, y + 3 + leg)], OUT)
        g.ellipse([x - 3, y - 2, x + 3, y + 2], (200, 50, 50), OUT)
    elif kind == "mouse":
        g.line([(x - 4, y), (x - 9, y - 2)], (230, 150, 160))
        g.ellipse([x - 4, y - 3, x + 4, y + 2], (170, 170, 180), OUT)
        g.ellipse([x + 1, y - 5, x + 4, y - 2], (230, 150, 160))
        g.point((x + 3, y - 1), OUT)
    else:
        g.rectangle([x - 3, y - 3, x + 3, y + 3], (57, 211, 83), OUT)

def draw_snake(g, pts, radii, heading, f, asleep=False):
    n = len(pts)
    lag = int(max(radii)) + 3

    def circle(i, extra, color):
        (x, y), r = pts[i], radii[i] + extra
        g.ellipse([x - r, y - r, x + r, y + r], color)

    def spot(i):
        if 6 <= i < n - 4 and (i - 6) % 9 == 0:
            (x, y), r = pts[i], max(1, radii[i] * 0.5)
            g.ellipse([x - r, y - r, x + r, y + r], SPOT)

    for i in range(n - 1, -1, -1):
        circle(i, 1, OUT)
        for j in range(min(n, i + lag) - 1, i - 1, -1):
            circle(j, 0, BODY)
        if i + 2 * lag < n:
            spot(i + 2 * lag)
    for i in range(min(n, 2 * lag) - 1, -1, -1):
        spot(i)
    x, y = pts[0]
    r = radii[0] + 1
    hx, hy = math.cos(heading), math.sin(heading)
    if not asleep and f % 12 < 4:
        tip = (x + hx * (r + 6), y + hy * (r + 6))
        g.line([(x, y), tip], (230, 60, 90))
        for s in (-1, 1):
            g.line([tip, (tip[0] + hx * 2 - hy * 2 * s, tip[1] + hy * 2 + hx * 2 * s)], (230, 60, 90))
    g.ellipse([x - r - 1, y - r - 1, x + r + 1, y + r + 1], OUT)
    g.ellipse([x - r, y - r, x + r, y + r], BODY)
    g.ellipse([x - r + 2, y, x + r - 2, y + r - 1], BELLY)
    for s in (-1, 1):
        ex, ey = x + s * 2.5, y - 2
        if asleep:
            g.line([(ex - 1, ey), (ex + 1, ey)], OUT)
        else:
            g.rectangle([ex - 1, ey - 1, ex + 1, ey + 1], OUT)
            g.point((ex, ey - 1), (255, 255, 255))

PATH = [(100 + 76 * math.cos(a), 72 + 17 * math.sin(a) + 3 * math.sin(9 * a))
        for a in (2 * math.pi * i / 720 for i in range(721))]
DIST = [0.0]
for a, b in zip(PATH, PATH[1:]):
    DIST.append(DIST[-1] + math.dist(a, b))
LOOP = DIST[-1]

def at(s):
    s %= LOOP
    i = next(i for i, d in enumerate(DIST) if d >= s)
    return PATH[i]

def render(d, out):
    length = 35 + 220 * growth(d["total"])
    girth = 3 + 3 * growth(d["total"])
    sky, food, asleep = time_of_day(d["hours"]), menu(d), d["yesterday"] == 0
    spots = [(0.25 + 0.7 * i / max(1, len(food)), k) for i, k in enumerate(food)]
    frames = []
    for f in range(FRAMES):
        t = f / FRAMES
        im = background(sky, f)
        g = ImageDraw.Draw(im)
        if asleep:
            n = max(65, int(length / 2))
            breath = 0.25 * math.sin(2 * math.pi * t)
            gap = 2.8 * girth
            rad, angle, pts = math.sqrt(2 * n * gap / math.pi + 36), 0.25, []
            for i in range(n):
                pts.append((100 + rad * math.cos(angle), 72 + rad * 0.65 * math.sin(angle)))
                da = 2 / rad
                angle += da
                rad = max(4, rad - gap * da / (2 * math.pi))
            radii = [max(1, (girth + breath) * min(1, (n - i) / (n * 0.3))) for i in range(n)]
            draw_snake(g, pts, radii, 0, f, asleep=True)
            hx, hy = pts[0]
            for j in range(3):
                p = (t + j / 3) % 1
                x, y, z = hx + 8 + 12 * p, hy - 6 - 28 * p, 2 + 3 * p
                g.line([(x, y), (x + z, y), (x, y + z), (x + z, y + z)], (255, 255, 255))
        else:
            head = t * LOOP
            eaten = sum(t >= u for u, _ in spots)
            for u, kind in spots:
                if u - 0.25 <= t < u:
                    x, y = at(u * LOOP)
                    draw_food(g, kind, x, y, f)
            n = int(length / 2)
            pts = [at(head - 2 * i) for i in range(n)]
            radii = []
            for i in range(n):
                r = (girth + 0.4 * eaten) * min(1, (n - i) / (n * 0.35))
                for u, _ in spots:
                    back = ((t - u) % 1) * LOOP * 1.3
                    if back < length * 0.8:
                        r += max(0, 3 - abs(back - 2 * i) / 3)
                radii.append(max(1, r))
            (ax, ay), (bx, by) = at(head - 3), at(head + 3)
            draw_snake(g, pts, radii, math.atan2(by - ay, bx - ax), f)
        frames.append(im.resize((W * SCALE, H * SCALE), Image.NEAREST))
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=90, loop=0)

def main():
    p = argparse.ArgumentParser(description="Pixel python that grows from your GitHub activity.")
    p.add_argument("--user")
    p.add_argument("--out", default="githon.gif")
    p.add_argument("--tz", type=float, default=0, help="offset from UTC in hours")
    p.add_argument("--demo", choices=["bugs", "lucky", "sleep"])
    p.add_argument("--total", type=int, default=1500, help="only for --demo")
    a = p.parse_args()
    if a.demo:
        d = dict(total=a.total, yesterday=0 if a.demo == "sleep" else 8,
                 merged=int(a.demo == "lucky"), hours=[] if a.demo == "sleep" else
                 [23] if a.demo == "bugs" else [14],
                 messages=["fix: typo", "bug in parser", "hotfix"] if a.demo == "bugs" else [])
    else:
        token = os.environ.get("GITHUB_TOKEN")
        if not (a.user and token):
            raise SystemExit("Needed --user and variable GITHUB_TOKEN (or --demo)")
        d = collect(a.user, token, a.tz)
    render(d, a.out)
    print(f"{a.out}: total {d['total']}, yesterday {d['yesterday']}, food {menu(d)}, {time_of_day(d['hours'])}")

if __name__ == "__main__":
    main()
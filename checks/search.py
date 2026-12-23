"""Search and AI wording check for the Briefly site. Run: python3 checks/search.py   (exits 1 on any failure)
Added 12/22 with the search sweep: the site had no test, so a reworded page could bring old claims back unseen."""
import glob, json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
LINE = "Briefly is AI software that automates the day-to-day work independent (RIA) wealth advisors do to serve clients and win new ones."
SITE = "https://connorflorczyk.com"
fail = []
pages = sorted(glob.glob("*.html") + glob.glob("blog/**/*.html", recursive=True))
read = {p: open(p, encoding="utf-8").read() for p in pages + ["llms.txt", "llms-full.txt"]}

for p, s in read.items():
    if re.search(r"\$1(\.0)?\+?[\s-]*(B\b|bn\b|billion)", s, re.I): fail.append(f"{p}: says $1B, the ruled size is $2B+")

def walk(x):
    if isinstance(x, dict):
        yield x
        for v in x.values(): yield from walk(v)
    elif isinstance(x, list):
        for v in x: yield from walk(v)

ids = {}
for p in pages:
    for raw in re.findall(r'<script type="application/ld\+json">(.*?)</script>', read[p], re.S):
        try: data = json.loads(raw)
        except ValueError as err: fail.append(f"{p}: a label does not parse ({err})"); continue
        for n in walk(data):
            t = n.get("@type"); d = n.get("description", "")
            if t in ("Organization", "SoftwareApplication", "WebSite") and n.get("name") == "Briefly" and d and LINE.removeprefix("Briefly is ") not in d:
                fail.append(f"{p}: the {t} label describes Briefly another way: {d[:70]!r}")
            if t == "Person" and n.get("name") == "Connor Florczyk" and len(n) > 2 and SITE not in json.dumps(n):
                fail.append(f"{p}: a founder label does not link {SITE}")
            if t == "SoftwareApplication" and n.get("@id"): ids.setdefault(n["@id"], set()).add(n.get("name"))
for i, names in ids.items():
    if len(names - {None}) > 1: fail.append(f"two products share the label id {i}: {sorted(names)}")

for tag in ('name="description"', 'property="og:description"', 'name="twitter:description"'):
    m = re.search(r'<meta %s\s+content="([^"]*)"' % re.escape(tag), read["index.html"])
    if not m or LINE not in m.group(1): fail.append(f"index.html: the {tag} tag lost the one-line description")
if LINE not in next((l for l in read["llms.txt"].splitlines() if l.startswith(">")), ""): fail.append("llms.txt: the summary lost the one-line description")
for p in pages:   # 12/22 (Connor): the closing line on every page matches the one-line description
    if "<p>Briefly gives each advisor their own analyst" in read[p]: fail.append(f"{p}: the closing line is the old one")
if read["download.html"].count("No. Briefly is a web app you sign into from your browser.") != 2:
    fail.append("download.html: the Claude question must say Claude is not needed, on the page and in its label")
rules = open("_redirects").read()
if not re.search(r"^/checks/\*\s+/\s+301!", rules, re.M): fail.append("_redirects: the checks folder is public")
if not re.search(r"^/DESIGN\.md\s+/\s+301!", rules, re.M): fail.append("_redirects: /DESIGN.md is public again")

for f in fail: print("FAIL", f)
print(f"search check: {len(pages)} pages, {len(fail)} problems")
sys.exit(1 if fail else 0)

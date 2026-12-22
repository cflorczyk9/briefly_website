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
    if re.search(r"\$1\s?(B\b|billion)", s): fail.append(f"{p}: says $1B, the ruled size is $2B+")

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

for p in ("index.html", "llms.txt"):
    if LINE not in read[p]: fail.append(f"{p}: lost the one-line description")
if not re.search(r"^/DESIGN\.md\s+/\s+301!", open("_redirects").read(), re.M): fail.append("_redirects: /DESIGN.md is public again")

for f in fail: print("FAIL", f)
print(f"search check: {len(pages)} pages, {len(fail)} problems")
sys.exit(1 if fail else 0)

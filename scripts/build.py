# Build data/*.csv from the BEA workbook in archive/.
#   python3 scripts/build.py        (needs openpyxl)
# Deterministic: same archive in, same CSVs out.
#
# Source: BEA NIPA Table 2.4.5U, Personal Consumption Expenditures by Type of
# Product (millions of current dollars), annual and monthly, and Table 2.4.6U
# (millions of chained 2017 dollars), from Section2All_xls.xlsx (archive/PROVENANCE.md).
# Licence: public domain (US federal government; bea.gov/help/faq/145).
#
# BEA shows the table's hierarchy by indenting each label two spaces per level.
# Each line's parent is the nearest line above it that is one level up. The build
# checks that every parent equals the sum of its parts, within rounding, for every
# year (lines labelled "Less:" are subtracted), so a misread indent fails the build.

import csv, os, re, sys
from collections import defaultdict

import openpyxl

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
os.chdir(ROOT)

wb = openpyxl.load_workbook("archive/Section2All_xls.xlsx", read_only=True)


# Series that stop before the last period: tenant-occupied stationary homes and
# tenant landlord durables, replaced from 2002 by one combined line (see check_sums).
DISCONTINUED = {"DTSPRC", "DTLDRC"}


def next_period(first, i):
    if "M" in first:
        y, m = int(first[:4]), int(first[5:]) - 1 + i
        return f"{y + m // 12}M{m % 12 + 1:02d}"
    return str(int(first) + i)


def read_sheet(name, title, unit):
    rows = list(wb[name].iter_rows(values_only=True))
    if rows[0][0] != title:
        sys.exit(f"{name}: unexpected title {rows[0][0]!r}")
    if rows[1][0] != unit:
        sys.exit(f"{name}: unexpected unit {rows[1][0]!r}")
    published = rows[4][0]
    header = rows[7]
    if header[:3] != ("Line", None, None):
        sys.exit(f"{name}: header changed: {header[:4]}")
    periods = [str(p) for p in header[3:]]
    lines, section = [], "main"
    for r in rows[8:]:
        if r[0] is None and r[1] == "Additional aggregates:":
            section = "addenda"
            continue
        if r[0] is None or not str(r[0]).isdigit():
            continue
        values = {}
        for p, v in zip(periods, r[3:]):
            if isinstance(v, (int, float)):
                values[p] = v
            elif v not in ("....", ".....", "---", None):
                sys.exit(f"{name} line {r[0]} {p}: unexpected value {v!r}")
        lines.append({"line": int(r[0]), "raw": r[1], "code": r[2], "section": section, "values": values})
    if [l["line"] for l in lines] != list(range(1, len(lines) + 1)):
        sys.exit(f"{name}: line numbers not 1..n")
    # Periods run without gaps, and each series has no holes: once a line starts it
    # has a value every period to the end, except the series BEA discontinued.
    if periods != [next_period(periods[0], i) for i in range(len(periods))]:
        sys.exit(f"{name}: periods are not consecutive")
    for l in lines:
        have = [p in l["values"] for p in periods]
        if not any(have):
            continue
        start = have.index(True)
        end = len(have) - 1 - have[::-1].index(True)
        if not all(have[start:end + 1]):
            sys.exit(f"{name} line {l['line']}: gap in the series")
        if end != len(have) - 1 and l["code"] not in DISCONTINUED:
            sys.exit(f"{name} line {l['line']}: series stops at {periods[end]}")
    return lines, periods, published


TITLE = "Table 2.4.5U. Personal Consumption Expenditures by Type of Product"
annual, years, published = read_sheet("U20405-A", TITLE, "[Millions of dollars; quarters and months are seasonally adjusted at annual rates]")
monthly, months, published_m = read_sheet("U20405-M", TITLE, "[Millions of dollars; quarters and months are seasonally adjusted at annual rates]")
real, real_years, published_r = read_sheet("U20406-A", "Table 2.4.6U. Real Personal Consumption Expenditures by Type of Product, Chained Dollars",
                                           "[Millions of chained (2017) dollars; quarters and months are seasonally adjusted at annual rates]")
if not (published == published_m == published_r):
    sys.exit(f"sheets from different releases: {published}, {published_m}, {published_r}")
if len(annual) != 402:
    sys.exit(f"expected 402 lines, got {len(annual)}")

# Footnote references at the end of a label: "(55)", "(part of 33)", "(81, 94, and part of 92)", "\1\".
FOOTNOTE = re.compile(r"\s*(\((?:\d+|parts? of|and|,|\s)+\)|\\\d+\\)$")


def clean(label):
    label = label.strip()
    while True:
        new = FOOTNOTE.sub("", label)
        if new == label:
            return label
        label = new


# Hierarchy. Line 1 (total PCE) is the root; BEA prints it with extra indent and
# its parts (Goods, Services) at indent 0. Addenda lines are alternative totals
# (PCE excluding food and energy, market-based PCE), not parts, so they get no parent.
stack = {}
for l in annual:
    l["category"] = clean(l["raw"])
    indent = len(l["raw"]) - len(l["raw"].lstrip(" "))
    if indent % 2:
        sys.exit(f"line {l['line']}: odd indent {indent}")
    if l["section"] == "addenda":
        l["level"], l["parent"] = None, None
    elif l["line"] == 1:
        l["level"], l["parent"] = 0, None
    else:
        l["level"] = indent // 2 + 1
        parent = stack.get(l["level"] - 1)
        if parent is None:
            sys.exit(f"line {l['line']}: no parent at level {l['level'] - 1}")
        l["parent"] = parent
    if l["level"] is not None:
        stack[l["level"]] = l["line"]
        for k in [k for k in stack if k > l["level"]]:
            del stack[k]

by_line = {l["line"]: l for l in annual}
for other, what in [(monthly, "monthly"), (real, "chained-dollar")]:
    if len(other) != len(annual):
        sys.exit(f"{what}: {len(other)} lines, annual has {len(annual)}")
    for a, b in zip(annual, other):
        if a["raw"] != b["raw"] and clean(a["raw"]) != clean(b["raw"]):
            sys.exit(f"{what} line {a['line']} label differs: {b['raw']!r}")
        if what == "monthly" and a["code"] != b["code"]:
            sys.exit(f"monthly line {a['line']}: series {b['code']} != {a['code']}")

children = defaultdict(list)
for l in annual:
    if l["parent"] is not None:
        children[l["parent"]].append(l["line"])


def sign(line):
    return -1 if by_line[line]["category"].startswith("Less:") else 1


# Parts add up to their parent, within rounding (BEA rounds each line separately).
# Some parts start later than their parent or replace each other (line 156 is
# split into lines 157 and 158 to 2001 and given as line 159 from 2002), so the
# check uses the parts that have a value that period; every parent must be checked.
def check_sums(sheet_lines, periods, what):
    vals = {l["line"]: l["values"] for l in sheet_lines}
    worst = (0, "")
    for p, all_kids in children.items():
        checked = False
        for period in periods:
            kids = [k for k in all_kids if period in vals[k]]
            if period not in vals[p] or not kids:
                continue
            checked = True
            gap = abs(sum(sign(k) * vals[k][period] for k in kids) - vals[p][period])
            if gap > len(kids) + 1:
                sys.exit(f"{what} {period}: line {p} = {vals[p][period]} but its parts {kids} differ by {gap}")
            worst = max(worst, (gap, f"line {p} {period}"))
        if not checked:
            sys.exit(f"{what}: line {p} never checked against its parts")
    return worst


worst_a = check_sums(annual, years, "annual")
worst_m = check_sums(monthly, months, "monthly")

# Each line's first year, so readers can see where series start.
for l in annual:
    l["first_year"] = min(l["values"]) if l["values"] else None

# Chained-dollar lines are matched by line number; their labels were checked above.
real_by_line = {l["line"]: l for l in real}


# Annual totals should be the average of the monthly annual rates, within rounding.
mvals = {l["line"]: l["values"] for l in monthly}
worst_am = 0
for l in annual:
    for y, v in l["values"].items():
        ms = [mvals[l["line"]].get(f"{y}M{i:02d}") for i in range(1, 13)]
        if None in ms:
            sys.exit(f"line {l['line']} {y}: annual value but monthly values missing")
        gap = abs(sum(ms) / 12 - v)
        worst_am = max(worst_am, gap)
        if gap > 2:
            sys.exit(f"line {l['line']} {y}: annual {v} but monthly average {sum(ms) / 12:.1f}")

def num(v):
    return str(int(v)) if float(v).is_integer() else repr(v)


def write(path, header, rows):
    with open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)
    print(f"wrote {path}: {len(rows)} rows")


def blank(v):
    return "" if v is None else v


write("data/lines.csv", ["line", "category", "parent_line", "level", "section", "series_code", "first_year"],
      [[l["line"], l["category"], blank(l["parent"]), blank(l["level"]), l["section"], l["code"], blank(l["first_year"])] for l in annual])

rows = []
for y in years:
    for l in annual:
        if y not in l["values"]:
            continue
        rv = real_by_line[l["line"]]["values"].get(y)
        rows.append([y, l["line"], l["category"], blank(l["parent"]), blank(l["level"]), l["section"], l["code"],
                     num(l["values"][y]), "" if rv is None else num(rv)])
write("data/us-consumer-spending.csv",
      ["year", "line", "category", "parent_line", "level", "section", "series_code", "million_usd", "chained_2017_million_usd"], rows)

rows = []
for m in months:
    if not re.fullmatch(r"\d{4}M\d{2}", m):
        sys.exit(f"unexpected month {m}")
    for l in monthly:
        if m in l["values"]:
            rows.append([f"{m[:4]}-{m[5:]}", l["line"], num(l["values"][m])])
write("data/us-consumer-spending-monthly.csv", ["month", "line", "million_usd_annual_rate"], rows)

last = years[-1]
if last < "2025":
    sys.exit(f"expected data to 2025 or later, got {last}")
val = lambda line, y=last: by_line[line]["values"].get(y)
bn = lambda v: f"{v / 1000:.1f}"

# Chart 1: leisure and vices in 2025, billions, largest first, gambling in black.
# Fixed at 2025 so the chart matches its description; move it on by hand each year.
LEISURE = [
    (99, "Alcohol bought in shops"), (226, "Gambling (net of winnings)"), (245, "Alcohol in bars and restaurants"),
    (127, "Games, toys and hobbies"), (141, "Tobacco"), (212, "Amusement parks and campgrounds"),
    (211, "Gyms, clubs and sports centres"), (219, "Cable and satellite TV"), (231, "Vet and other pet services"),
    (224, "Video streaming and rental"), (215, "Concerts, theatre and other live shows"), (216, "Spectator sports"),
    (60, "Books (recreational)"), (217, "Museums and libraries"), (225, "Audio streaming and radio"), (214, "Cinema"),
]
rows = sorted(([name, line, bn(val(line, "2025")), f"${val(line, '2025') / 1000:.0f}bn",
                "#111827" if line == 226 else "#8b929d"] for line, name in LEISURE), key=lambda r: -float(r[2]))
write("data/leisure-spending-2025.csv", ["category", "line", "billion_usd", "label", "colour"], rows)

# Chart 2: video streaming against cinema tickets, from the first year of streaming.
first = by_line[224]["first_year"]
rows = [[y, bn(val(224, y)), bn(val(214, y)), bn(val(215, y))] for y in years if y >= first]
write("data/streaming-vs-cinema.csv", ["year", "video_streaming_billion_usd", "cinema_billion_usd", "live_shows_billion_usd"], rows)

# Chart 3: goods and services as shares of all consumer spending.
rows = [[y, f"{100 * val(2, y) / val(1, y):.2f}", f"{100 * val(150, y) / val(1, y):.2f}"] for y in years]
write("data/goods-vs-services.csv", ["year", "goods_pct", "services_pct"], rows)

print(f"{published}; annual {years[0]}-{last}, monthly {months[0]}-{months[-1]}, chained dollars {real_years[0]}-{real_years[-1]}")
print(f"largest parts-vs-parent gap: annual {worst_a[0]} ({worst_a[1]}), monthly {worst_m[0]} ({worst_m[1]}); annual vs monthly average {worst_am:.2f}")

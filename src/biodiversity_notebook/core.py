"""Core of ARA 2086: sensor / eDNA notebook aggregation (stdlib only)."""
import math
from collections import Counter, defaultdict

SENSORS = {"acoustic", "camera", "edna", "weather", "trap", "drone"}
DEMO = [
    {
        "site": "Canopy Ridge",
        "sensor": "acoustic",
        "species": "harpy eagle",
        "count": 4,
        "battery": 82,
        "uptime": 96,
        "edna_samples": 6,
        "edna_positive": 5,
        "threat": 7
    },
    {
        "site": "Canopy Ridge",
        "sensor": "camera",
        "species": "jaguar",
        "count": 3,
        "battery": 64,
        "uptime": 91,
        "edna_samples": 4,
        "edna_positive": 3,
        "threat": 7
    },
    {
        "site": "River Bend",
        "sensor": "edna",
        "species": "giant otter",
        "count": 9,
        "battery": 45,
        "uptime": 88,
        "edna_samples": 12,
        "edna_positive": 10,
        "threat": 6
    },
    {
        "site": "River Bend",
        "sensor": "acoustic",
        "species": "howler monkey",
        "count": 14,
        "battery": 19,
        "uptime": 73,
        "edna_samples": 5,
        "edna_positive": 4,
        "threat": 6
    },
    {
        "site": "Old Growth Plot",
        "sensor": "camera",
        "species": "ocelot",
        "count": 5,
        "battery": 77,
        "uptime": 94,
        "edna_samples": 3,
        "edna_positive": 2,
        "threat": 4
    },
    {
        "site": "Old Growth Plot",
        "sensor": "weather",
        "species": "blue morpho",
        "count": 11,
        "battery": 88,
        "uptime": 99,
        "edna_samples": 2,
        "edna_positive": 2,
        "threat": 4
    },
    {
        "site": "Edge Clearing",
        "sensor": "acoustic",
        "species": "toucan",
        "count": 8,
        "battery": 33,
        "uptime": 81,
        "edna_samples": 7,
        "edna_positive": 4,
        "threat": 9
    },
    {
        "site": "Edge Clearing",
        "sensor": "edna",
        "species": "poison frog",
        "count": 6,
        "battery": 58,
        "uptime": 90,
        "edna_samples": 9,
        "edna_positive": 7,
        "threat": 9
    }
]

def _num(r, key, lo, hi):
    v = r.get(key)
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not (lo <= v <= hi):
        raise ValueError(f"{key} must be a number in [{lo}, {hi}]")
    return float(v)

def validate(records):
    if not isinstance(records, list) or not records:
        raise ValueError("records must be a non-empty list")
    out = []
    for r in records:
        if not isinstance(r, dict):
            raise ValueError("each record must be an object")
        site, sensor, species = r.get("site"), r.get("sensor"), r.get("species")
        if not all(isinstance(x, str) and x.strip() for x in (site, sensor, species)):
            raise ValueError("site, sensor and species must be non-empty strings")
        if sensor not in SENSORS:
            raise ValueError(f"unknown sensor: {sensor}")
        count = _num(r, "count", 0, 100000)
        samples = _num(r, "edna_samples", 0, 100000)
        positive = _num(r, "edna_positive", 0, 100000)
        if positive > samples:
            raise ValueError("edna_positive cannot exceed edna_samples")
        out.append(dict(site=site.strip(), sensor=sensor, species=species.strip(),
                        count=int(count), battery=_num(r, "battery", 0, 100),
                        uptime=_num(r, "uptime", 0, 100), edna_samples=int(samples),
                        edna_positive=int(positive), threat=_num(r, "threat", 0, 10)))
    return out

def shannon(counts):
    total = sum(counts)
    if total <= 0:
        return 0.0
    return round(-sum((c/total) * math.log(c/total) for c in counts if c > 0), 3)

def analyze(records):
    recs = validate(records)
    by_site = defaultdict(list)
    for r in recs:
        by_site[r["site"]].append(r)
    species_counts = Counter()
    for r in recs:
        species_counts[r["species"]] += r["count"]
    detections = sum(r["count"] for r in recs)
    samples = sum(r["edna_samples"] for r in recs)
    positive = sum(r["edna_positive"] for r in recs)
    sites = []
    for site, rs in by_site.items():
        det = sum(r["count"] for r in rs)
        richness = len({r["species"] for r in rs})
        threat = max(r["threat"] for r in rs)
        alerts = sum(1 for r in rs if r["battery"] < 25)
        # Priority: threat dominates, then richness, then low-battery urgency.
        priority = round(min(100.0, threat * 6 + richness * 8 + alerts * 10 + min(det, 30) * 0.5), 1)
        sites.append(dict(name=site, detections=det, richness=richness, threat=threat,
                          alerts=alerts, sensors=sorted({r["sensor"] for r in rs}),
                          priority=priority))
    sites.sort(key=lambda s: (-s["priority"], s["name"]))
    result = dict(
        count=len(sites), records=len(recs), detections=detections,
        richness=len(species_counts), shannon=shannon(list(species_counts.values())),
        edna_samples=samples, edna_positive=positive,
        edna_success_pct=round(100 * positive / samples, 1) if samples else 0.0,
        alerts=sum(1 for r in recs if r["battery"] < 25),
        avg_uptime=round(sum(r["uptime"] for r in recs) / len(recs), 1),
        avg_battery=round(sum(r["battery"] for r in recs) / len(recs), 1),
        top_species=species_counts.most_common(1)[0][0] if species_counts else "",
        sites=sites)
    result["k1"] = str(result["count"]); result["k2"] = str(detections)
    result["k3"] = str(result["richness"]); result["k4"] = f"{result['shannon']:.3f}"
    result["items"] = [dict(name=s["name"], meta=", ".join(s["sensors"]),
                            detail=f"{s['detections']} · {s['richness']}",
                            score=s["priority"]) for s in sites]
    return result

def chart_svg(records=None):
    data = analyze(records or DEMO)
    sites = data["sites"]; mx = max((s["detections"] for s in sites), default=1) or 1
    rows = []
    for i, s in enumerate(sites):
        y = 70 + i * 52; w = int(560 * s["detections"] / mx)
        rows.append(f'<text x="30" y="{y+22}" font-family="system-ui" font-size="17" fill="#e2e8f0">{s["name"]}</text>'
                    f'<rect x="250" y="{y}" width="{w}" height="30" rx="9" fill="#f87171"/>'
                    f'<text x="{262+w}" y="{y+22}" font-family="system-ui" font-size="17" fill="#f8fafc">{s["detections"]}</text>')
    h = 110 + len(sites) * 52
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 ' + str(h) + '">'
            f'<rect width="900" height="{h}" rx="24" fill="#070b14"/>'
            '<text x="30" y="42" font-family="system-ui" font-size="24" font-weight="700" fill="#f8fafc">ARA 2086 — detections per site</text>'
            + "".join(rows) + "</svg>\n")

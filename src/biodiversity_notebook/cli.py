"""CLI for ARA 2086."""
import json, sys
from . import __version__
from .core import DEMO, analyze, chart_svg
from .server import PORT, serve

HEAD = {"en": "ARA 2086 — Biodiversity Tech Notebook", "pt": "ARA 2086 — Caderno de Tecnologia da Biodiversidade",
        "es": "ARA 2086 — Cuaderno de Tecnología de la Biodiversidad"}

def report(data, lang="en", demo=False):
    lines = [HEAD[lang] + (" (demo, 2026-12-18)" if demo else "")]
    for s in data["sites"]:
        lines.append(f"- {s['name']:<18} det {s['detections']:>3}  richness {s['richness']}  "
                     f"threat {s['threat']:.0f}/10  alerts {s['alerts']}  priority {s['priority']:.1f}")
    lines.append(f"{data['count']} sites · {data['detections']} detections · richness {data['richness']} · "
                 f"Shannon {data['shannon']:.3f} · eDNA {data['edna_success_pct']:.1f}% · alerts {data['alerts']}")
    return "\n".join(lines)

def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    lang = "en"
    if "--lang" in args:
        i = args.index("--lang"); lang = args[i+1] if i+1 < len(args) else "en"
        del args[i:i+2]
        if lang not in HEAD:
            print("usage: --lang en|pt|es", file=sys.stderr); return 2
    if not args or args[0] in ("-h", "--help"):
        print(f"usage: ara2086 demo|notebook <file.json>|grafico [out.svg]|serve [--lang en|pt|es]"); return 0
    cmd = args[0]
    try:
        if cmd == "--version":
            print(f"ara2086 {__version__}")
        elif cmd == "demo":
            print(report(analyze(DEMO), lang, demo=True))
        elif cmd == "notebook":
            with open(args[1], encoding="utf-8") as fh:
                print(report(analyze(json.load(fh)["records"]), lang))
        elif cmd == "grafico":
            out = args[1] if len(args) > 1 else "assets/grafico.svg"
            with open(out, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(chart_svg())
            print(out)
        elif cmd == "serve":
            serve(PORT)
        else:
            print(f"unknown command: {cmd}", file=sys.stderr); return 2
    except (OSError, ValueError, KeyError, IndexError) as exc:
        print(f"error: {exc}", file=sys.stderr); return 1
    return 0

import argparse

from . import cache, journal
from .export import export_csv, export_json
from .report import render
from .scan import scan


def main(argv=None):
    ap = argparse.ArgumentParser(prog="inventory")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("scan")
    s.add_argument("root")
    r = sub.add_parser("report")
    r.add_argument("root")
    r.add_argument("--top", type=int, default=5)
    e = sub.add_parser("export")
    e.add_argument("root")
    e.add_argument("--format", choices=["csv", "json"], default="csv")
    e.add_argument("--out", required=True)
    args = ap.parse_args(argv)

    if args.cmd == "scan":
        files = scan(args.root)
        cache.save_cache(args.root, files)
        journal.record_scan(args.root, len(files))
        print(f"{len(files)} files")
    elif args.cmd == "report":
        print(render(args.root, args.top))
    else:
        files = scan(args.root)
        (export_csv if args.format == "csv" else export_json)(files, args.out)
        print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

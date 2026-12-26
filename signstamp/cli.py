import argparse, json, sys
from .extract import extract_signature
from .stamp import stamp_pdf
from .demo import run_demo


def main(argv=None):
    ap = argparse.ArgumentParser(prog="signstamp",
        description="Paper signature photo -> transparent stamp -> signed PDF")
    sub = ap.add_subparsers(dest="cmd", required=True)

    e = sub.add_parser("extract", help="extract signature from photo")
    e.add_argument("photo"); e.add_argument("-o", "--out", default="sign.png")
    e.add_argument("--threshold", type=int, default=20)
    e.add_argument("--rotate", type=int, default=0)

    s = sub.add_parser("stamp", help="stamp signature above name in PDF")
    s.add_argument("pdf"); s.add_argument("-o", "--out", default="signed.pdf")
    s.add_argument("--sign", action="append", required=True,
                   help="signature PNG (repeat for multiple signatories)")
    s.add_argument("--name", action="append", required=True,
                   help="name as printed in PDF (repeat, paired with --sign)")
    s.add_argument("--page", type=int, default=None, help="1-based page only")
    s.add_argument("--at", default=None, help="manual placement x,y,width")
    s.add_argument("--dry-run", action="store_true",
                   help="list signature spots, change nothing")

    d = sub.add_parser("demo", help="synthetic end-to-end demo")
    d.add_argument("--outdir", default="signstamp-demo")

    args = ap.parse_args(argv)
    if args.cmd == "extract":
        dst, size = extract_signature(args.photo, args.out,
                                      threshold=args.threshold,
                                      rotate=args.rotate)
        print(f"Saved {dst} ({size[0]}x{size[1]})")
    elif args.cmd == "stamp":
        if len(args.sign) != len(args.name):
            ap.error("--sign and --name must be paired (same count)")
        at = tuple(float(v) for v in args.at.split(",")) if args.at else None
        page = args.page - 1 if args.page else None
        report = stamp_pdf(args.pdf, args.out, list(zip(args.sign, args.name)),
                           page=page, at=at, dry_run=args.dry_run)
        print(json.dumps(report, indent=2))
        if not args.dry_run:
            print(f"Saved {args.out}")
    elif args.cmd == "demo":
        result = run_demo(args.outdir)
        print(json.dumps(result, indent=2, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())

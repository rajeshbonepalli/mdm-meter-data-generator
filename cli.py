import argparse
from pathlib import Path
from typing import List

from .generator import MeterDataGenerator, MeterReading
from .exporters import export_csv, export_json, export_oracle_imd_xml


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate synthetic AMI meter data with VEE edge cases for MDM/C2M/CCS."
    )
    parser.add_argument("--sp-id", default="SP-8849201", help="Base Service Point ID")
    parser.add_argument("--sp-count", type=int, default=1, help="Number of Service Points to simulate")
    parser.add_argument("--days", type=int, default=2, help="Number of days to generate")
    parser.add_argument("--interval", type=int, default=15, choices=[5, 15, 60], help="Interval minutes")
    parser.add_argument("--uom", default="KWH", help="Unit of measure (KWH, KW, CCF, THERMS)")
    parser.add_argument("--format", default="csv", choices=["csv", "json", "xml", "all"], help="Output format")
    parser.add_argument("--outdir", default="./output", help="Output directory")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")

    args = parser.parse_args()
    outdir = Path(args.outdir)

    all_readings: List[MeterReading] = []

    for idx in range(args.sp_count):
        current_sp = args.sp_id if args.sp_count == 1 else f"{args.sp_id}-{idx + 1:04d}"
        gen = MeterDataGenerator(
            sp_id=current_sp,
            interval_minutes=args.interval,
            uom=args.uom,
            seed=args.seed + idx,
            meter_prefix=1000 + (idx * 10),
        )
        all_readings.extend(gen.generate(days=args.days))

    sp_label = args.sp_id if args.sp_count == 1 else f"{args.sp_id}_batch_{args.sp_count}sp"
    base_name = f"{sp_label}_{args.days}d_{args.interval}m"

    if args.format in ("csv", "all"):
        path = outdir / f"{base_name}.csv"
        export_csv(all_readings, path)
        print(f"[OK] Wrote CSV:  {path}")

    if args.format in ("json", "all"):
        path = outdir / f"{base_name}.json"
        export_json(all_readings, path)
        print(f"[OK] Wrote JSON: {path}")

    if args.format in ("xml", "all"):
        path = outdir / f"{base_name}_imd.xml"
        export_oracle_imd_xml(all_readings, path)
        print(f"[OK] Wrote XML:  {path}")

    print(f"Total records generated across {args.sp_count} SP(s): {len(all_readings)}")


if __name__ == "__main__":
    main()

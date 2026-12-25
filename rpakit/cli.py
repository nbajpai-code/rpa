"""Command-line interface for rpakit (RPA ROI calculator & bot queue auditor)."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Sequence

from rpakit import __version__
from rpakit.queue_audit import audit_bot_queues, sample_bot_queues
from rpakit.roi import ProcessMetrics, calculate_rpa_roi


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="rpakit-cli", description="RPA ROI Calculator & Unattended Bot Queue Auditor")
    parser.add_argument("--version", action="version", version=f"rpakit-cli {__version__}")
    sub = parser.add_subparsers(dest="command")
    roi_p = sub.add_parser("roi", help="Calculate RPA/IDP automation ROI & payback")
    roi_p.add_argument("--monthly-tx", type=int, default=12_000)
    roi_p.add_argument("--stp-pct", type=float, default=88.0)
    sub.add_parser("audit-queues", help="Audit sample unattended RPA bot queues")

    args = parser.parse_args(argv)
    if args.command == "roi":
        result = calculate_rpa_roi(ProcessMetrics(monthly_transactions=args.monthly_tx, stp_rate_pct=args.stp_pct))
    elif args.command == "audit-queues":
        result = audit_bot_queues(sample_bot_queues())
    else:
        parser.print_help()
        return 0
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())

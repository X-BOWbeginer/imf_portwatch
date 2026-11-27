"""Export IMF PortWatch daily activity through OpenBB."""

import argparse
import asyncio
import csv
import re
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

from openbb_core.app.model.abstract.error import OpenBBError
from openbb_imf.utils.port_watch_helpers import (
    get_daily_chokepoint_data,
    get_daily_port_activity_data,
)

FETCHERS = {
    "ports": get_daily_port_activity_data,
    "chokepoints": get_daily_chokepoint_data,
}
LOCATION_COLUMNS = ("date", "year", "month", "day", "portid", "portname")
VESSEL_TYPES = ("container", "dry_bulk", "general_cargo", "roro", "tanker", "cargo")
CSV_COLUMNS = {
    "ports": (
        *LOCATION_COLUMNS,
        "country",
        "ISO3",
        *(f"portcalls_{vessel}" for vessel in VESSEL_TYPES),
        "portcalls",
        *(f"import_{vessel}" for vessel in VESSEL_TYPES),
        "import",
        *(f"export_{vessel}" for vessel in VESSEL_TYPES),
        "export",
    ),
    "chokepoints": (
        *LOCATION_COLUMNS,
        *(f"n_{vessel}" for vessel in VESSEL_TYPES),
        "n_total",
        *(f"capacity_{vessel}" for vessel in VESSEL_TYPES),
        "capacity",
    ),
}


def fetch_daily_data(
    dataset: str, location_id: str, start_date: date, end_date: date
) -> tuple[list[str], list[dict[str, Any]]]:
    """Return source column names and parsed rows for an inclusive date range."""
    if not re.fullmatch(r"[A-Za-z0-9_-]+", location_id):
        raise ValueError("Location ID must contain only letters, digits, '_' or '-'.")
    if start_date > end_date:
        raise ValueError("Start date must be on or before end date.")

    fetch = FETCHERS[dataset]
    try:
        records = asyncio.run(
            fetch(location_id, start_date.isoformat(), end_date.isoformat())
        )
    except KeyError as error:
        raise RuntimeError(f"OpenBB PortWatch response omitted {error}.") from error

    rows = []
    for record in records:
        observation_date = date.fromisoformat(record["date"])
        rows.append(
            {
                **record,
                "date": observation_date,
                "year": observation_date.year,
                "month": observation_date.month,
                "day": observation_date.day,
            }
        )
    return list(CSV_COLUMNS[dataset]), rows


def write_csv(output: Path, columns: list[str], rows: list[dict[str, Any]]) -> None:
    """Replace the destination with a complete UTF-8 CSV after writing it."""
    with TemporaryDirectory(dir=output.parent) as temporary_dir:
        temporary_path = Path(temporary_dir) / "portwatch.csv"
        with temporary_path.open("w", encoding="utf-8", newline="") as csv_file:
            writer = csv.DictWriter(csv_file, fieldnames=columns)
            writer.writeheader()
            writer.writerows(rows)
        temporary_path.replace(output)


def main() -> None:
    """Parse command-line arguments, fetch matching rows, and export them."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", choices=FETCHERS)
    parser.add_argument("--location-id", required=True, help="PortWatch portid value")
    parser.add_argument(
        "--start", required=True, type=date.fromisoformat, metavar="YYYY-MM-DD"
    )
    parser.add_argument(
        "--end", required=True, type=date.fromisoformat, metavar="YYYY-MM-DD"
    )
    parser.add_argument("--output", required=True, type=Path, metavar="CSV_PATH")
    args = parser.parse_args()

    try:
        columns, rows = fetch_daily_data(
            args.dataset, args.location_id, args.start, args.end
        )
        write_csv(args.output, columns, rows)
    except (OpenBBError, OSError, RuntimeError, ValueError) as error:
        parser.exit(1, f"Error: {error}\n")

    print(f"Saved {len(rows)} rows to {args.output}")


if __name__ == "__main__":
    main()

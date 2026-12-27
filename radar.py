"""Compare verified wearable observations. Python 3.10+, standard library only."""
import argparse
import json
import re
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

# A claim has its own source and lifecycle. One product may ship in only one market.
Key = tuple[str, str, str]
Snapshot = dict[Key, dict[str, str]]
IDENTITY = ("product", "market", "feature")
FIELDS = {*IDENTITY, "status", "value", "source", "observed"}
STATES = {"announced", "beta", "shipping", "withdrawn"}


def index(rows: list) -> Snapshot:
    """Reject ambiguous records before comparing anything."""
    if not isinstance(rows, list):
        raise ValueError("expected a JSON array")
    result = {}
    for number, row in enumerate(rows, 1):
        if not isinstance(row, dict) or set(row) != FIELDS:
            raise ValueError(f"row {number}: expected {sorted(FIELDS)}")
        for field, value in row.items():
            if not isinstance(value, str) or not value.strip() or not value.isprintable():
                raise ValueError(f"row {number}: invalid {field}")
            if value != value.strip():
                raise ValueError(f"row {number}: trim {field}")
        key = (row["product"], row["market"], row["feature"])
        if key in result:
            raise ValueError(f"duplicate observation for {key}")
        if row["status"] not in STATES:
            raise ValueError(f"{key}: unsupported status")
        url = urlsplit(row["source"])
        if url.scheme != "https" or not url.hostname or url.username is not None:
            raise ValueError(f"{key}: expected a public HTTPS source")
        if re.search(r'[\s<>\\]', row["source"]):
            raise ValueError(f"{key}: invalid source URL")
        if date.fromisoformat(row["observed"]).isoformat() != row["observed"]:
            raise ValueError(f"{key}: expected YYYY-MM-DD")
        result[key] = row
    return result


def escape(value: str) -> str:
    return re.sub(r"([\\`*_{}\[\]<>|~])", r"\\\1", value)


def describe(row: dict[str, str]) -> str:
    label = f"{row['status']} · {escape(row['value'])}"
    return f"{label} [({row['observed']})](<{row['source']}>)"


def report(before: Snapshot, after: Snapshot) -> str:
    """A missing observation is a coverage gap, never evidence of withdrawal."""
    changes, gaps = [], []
    for key in sorted(before.keys() | after.keys()):
        old, new = before.get(key), after.get(key)
        title = " / ".join(map(escape, key))
        if new is None:
            gaps.append(f"- **{title}** · last seen {describe(before[key])}")
            continue
        if old is None:
            changes.append(f"- **{title}** · first observed {describe(new)}")
            continue
        if new["observed"] < old["observed"]:
            raise ValueError(f"{key}: observation predates baseline")
        if any(old[f] != new[f] for f in ("status", "value")):
            changes.append(f"- **{title}** · {describe(old)} → {describe(new)}")
    sections = ["## Product changes", "\n".join(changes) or "No material changes."]
    if gaps:
        sections.extend(["## Coverage gaps", "\n".join(gaps)])
    return "\n\n".join(sections)


def read(path: Path) -> Snapshot:
    return index(json.loads(path.read_text(encoding="utf-8")))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("current", type=Path)
    args = parser.parse_args()
    try:
        print(report(read(args.baseline), read(args.current)))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()

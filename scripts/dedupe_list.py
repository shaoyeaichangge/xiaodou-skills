#!/usr/bin/env python3
"""Deduplicate a plain-text or CSV item list for personal-assistant task outputs.

Usage:
    python3 dedupe_list.py input.txt [--output output.txt] [--csv]

Plain text: one item per line, blank lines ignored, duplicates removed by
normalized exact match. CSV: first column treated as the item key; header kept.
"""
import argparse
import csv
import sys


def normalize(line: str) -> str:
    return " ".join(line.strip().split())


def dedupe_text(lines: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for raw in lines:
        key = normalize(raw)
        if not key or key in seen:
            continue
        seen.add(key)
        out.append(raw.rstrip())
    return out


def dedupe_csv(rows: list[list[str]]) -> list[list[str]]:
    if not rows:
        return rows
    header, body = rows[0], rows[1:]
    seen: set[str] = set()
    out: list[list[str]] = [header]
    for row in body:
        key = normalize(row[0]) if row else ""
        if not key or key in seen:
            continue
        seen.add(key)
        out.append(row)
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="Deduplicate item list.")
    parser.add_argument("input", help="Input file path")
    parser.add_argument("--output", help="Output file path (default: stdout)")
    parser.add_argument("--csv", action="store_true", help="Treat input as CSV")
    args = parser.parse_args()

    with open(args.input, encoding="utf-8") as fh:
        if args.csv:
            rows = list(csv.reader(fh))
            result = dedupe_csv(rows)
            text_lines = []
            writer = csv.writer(sys.stdout if not args.output else None)
            if args.output:
                with open(args.output, "w", encoding="utf-8", newline="") as out:
                    csv.writer(out).writerows(result)
            else:
                csv.writer(sys.stdout).writerows(result)
            return 0
        lines = fh.read().splitlines()
        result = dedupe_text(lines)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as out:
            out.write("\n".join(result) + ("\n" if result else ""))
    else:
        sys.stdout.write("\n".join(result) + ("\n" if result else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

import argparse
import csv
from pathlib import Path


def parse_dedupe_cols(spec: str) -> tuple[int, ...] | None:
    cleaned = spec.strip().lower()
    if cleaned in {"all", "*"}:
        return None
    cols = tuple(int(part.strip()) for part in cleaned.split(",") if part.strip())
    if not cols or any(idx < 0 for idx in cols):
        raise ValueError(
            f"--dedupe-cols は '0,1' のような0以上の整数または 'all' で指定してください: {spec}"
        )
    return cols


def read_csv_auto(csv_path: Path) -> tuple[str, list[str], list[list[str]]]:
    for enc in ("utf-8-sig", "utf-8", "cp932"):
        try:
            with csv_path.open("r", encoding=enc, newline="") as fh:
                rows = [r for r in csv.reader(fh) if any(cell.strip() for cell in r)]
            if not rows:
                return enc, [], []
            return enc, rows[0], rows[1:]
        except UnicodeDecodeError:
            continue
    raise ValueError(f"文字コードを判定できませんでした: {csv_path.name}")


def merge_csv_folder(
    input_dir: Path,
    output_csv: Path,
    *,
    dedupe_cols: tuple[int, ...] | None = (0, 1),
    dry_run: bool = True,
) -> dict[str, object]:
    files = sorted(
        p for p in input_dir.glob("*.csv") if p.resolve() != output_csv.resolve()
    )
    if not files:
        raise FileNotFoundError(f"CSVが見つかりません: {input_dir}")

    expected_header: list[str] | None = None
    seen_keys: set[tuple[str, ...]] = set()
    merged_rows: list[list[str]] = []
    file_details: list[dict[str, object]] = []
    total_rows = 0
    skipped_dups = 0

    for csv_file in files:
        enc, header, data_rows = read_csv_auto(csv_file)
        if not header:
            continue
        if expected_header is None:
            expected_header = header
        elif header != expected_header:
            raise ValueError(
                f"列名が一致しません ({csv_file.name}): {header} != {expected_header}"
            )

        total_rows += len(data_rows)
        kept = 0
        for row in data_rows:
            if dedupe_cols is None:
                key = tuple(row)
            else:
                key = tuple(row[i] if i < len(row) else "" for i in dedupe_cols)
            if key in seen_keys:
                skipped_dups += 1
                continue
            seen_keys.add(key)
            merged_rows.append(row)
            kept += 1
        file_details.append(
            {"file": csv_file.name, "encoding": enc, "rows": len(data_rows), "kept": kept}
        )

    if not dry_run and expected_header is not None:
        output_csv.parent.mkdir(parents=True, exist_ok=True)
        with output_csv.open("w", encoding="utf-8-sig", newline="") as fh:
            writer = csv.writer(fh)
            writer.writerow(expected_header)
            writer.writerows(merged_rows)

    return {
        "dry_run": dry_run,
        "files": file_details,
        "total_rows": total_rows,
        "duplicates_removed": skipped_dups,
        "output_rows": len(merged_rows),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="複数CSV安全結合ツール")
    parser.add_argument("--input-dir", type=Path, default=Path("./csv_in"))
    parser.add_argument("--output", type=Path, default=Path("./merged_master.csv"))
    parser.add_argument(
        "--dedupe-cols",
        default="0,1",
        help="重複判定に使う列番号(0始まり・カンマ区切り、全列一致は all)",
    )
    parser.add_argument("--execute", action="store_true", help="指定時のみ書き出し")
    args = parser.parse_args()
    cols = parse_dedupe_cols(args.dedupe_cols)
    result = merge_csv_folder(
        args.input_dir, args.output, dedupe_cols=cols, dry_run=not args.execute
    )
    print(result)

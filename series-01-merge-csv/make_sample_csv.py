from pathlib import Path

out_dir = Path("./csv_in")
out_dir.mkdir(parents=True, exist_ok=True)

samples = [
    (
        "01_tokyo_utf8.csv",
        "utf-8",
        "伝票番号,売上日,取引先,金額\n"
        "00010001,2026-11-25,さくら商事,12000\n"
        "00010002,2026-11-25,星野製作所,8500\n"
        "00010003,2026-11-26,みどり物産,15000\n",
    ),
    (
        "02_osaka_bom.csv",
        "utf-8-sig",
        "伝票番号,売上日,取引先,金額\n"
        "00010003,2026-11-26,みどり物産,15000\n"
        "00010004,2026-11-26,東雲ロジスティクス,22000\n"
        "00010005,2026-11-27,大和システム,9800\n",
    ),
    (
        "03_nagoya_sjis.csv",
        "cp932",
        "伝票番号,売上日,取引先,金額\n"
        "00010005,2026-11-27,大和システム,9800\n"
        "00010006,2026-11-27,若葉テック,31000\n"
        "00010007,2026-11-27,富士デザイン,6400\n",
    ),
]
for filename, enc, body in samples:
    (out_dir / filename).write_text(body, encoding=enc)

print("作成完了:", sorted(p.name for p in out_dir.glob("*.csv")))

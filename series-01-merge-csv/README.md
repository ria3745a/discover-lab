# 連載第1回：複数CSV安全結合＆重複削除ツール

文字コード（UTF-8 / BOM付UTF-8 / Shift-JIS `cp932`）が混在した複数のCSVファイルを1つに合算し、重複行を除外して Excel で文字化けしない BOM付UTF-8（`utf-8-sig`）で出力するツールです。

- 動作要件：**Python 3.x 標準ライブラリのみ**（`pip install` 不要）

## 収録ファイル

- `merge_csv.py` : 複数CSV安全結合スクリプト本体
- `make_sample_csv.py` : テスト用CSV（UTF-8 / BOM付 / Shift-JIS 混在の3ファイル）を `./csv_in` へ生成するスクリプト
- `csv_in/` : テスト用サンプルCSV3本（`01_tokyo_utf8.csv`, `02_osaka_bom.csv`, `03_nagoya_sjis.csv`）
- `series-01-sample-csv.zip` : 上記 `csv_in/` 一式をまとめた1クリックダウンロード用ZIP

## 動作確認手順

ZIPを展開（または `make_sample_csv.py` を実行）したフォルダで以下を実行してください。

```bash
# 1. 事前確認のみ（ファイルは書き換わらず、検出文字コードと件数だけ表示）
python merge_csv.py --input-dir ./csv_in --output ./merged_master.csv

# 2. 本番書出し（既定では1列目+2列目で重複除外）
python merge_csv.py --input-dir ./csv_in --output ./merged_master.csv --execute

# ※全列が完全に一致する行だけ除外したい場合
python merge_csv.py --input-dir ./csv_in --output ./merged_master.csv --dedupe-cols all --execute
```

- 列数は3列でも20列でも任意で動作しますが、結合する全ファイルで「1行目の列名と列の並び順」が一致している必要があります。

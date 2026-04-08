#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
月次売上レポート自動生成スクリプト
==================================
【このスクリプトで出来ること】
  CSV形式の売上データを読み込み、指定した年月の売上を集計して
  テキスト形式のレポートファイルを自動生成します。

【使い方（プログラミング未経験の方向け）】
  1. このスクリプトと同じフォルダに「sales_data.csv」を置いてください。
  2. CSVファイルは以下の列を持つ必要があります（1行目がヘッダー）:
        日付, ワイン名, 種類, 数量, 単価
     例:
        日付,ワイン名,種類,数量,単価
        2026-03-01,シャトー・マルゴー,赤,2,45000
        2026-03-02,シャブリ,白,3,8000
  3. ターミナルで次のコマンドを実行してください:
        python monthly_sales_report.py 2026 3
     （2026年3月分のレポートを作成する例）
  4. 同じフォルダに「sales_report_YYYY_MM.txt」が作成されます。
"""

import csv
import os
import sys
from collections import defaultdict
from datetime import datetime

# --- 定数（設定値） ---
INPUT_CSV = "sales_data.csv"      # 入力CSVファイル名
OUTPUT_PREFIX = "sales_report"    # 出力ファイル名の接頭辞
REQUIRED_COLUMNS = ["日付", "ワイン名", "種類", "数量", "単価"]  # 必須列


def parse_arguments():
    """コマンドライン引数（年・月）を取り出して整数に変換する。"""
    if len(sys.argv) != 3:
        print("使い方: python monthly_sales_report.py <年> <月>")
        print("例   : python monthly_sales_report.py 2026 3")
        sys.exit(1)
    try:
        year = int(sys.argv[1])
        month = int(sys.argv[2])
    except ValueError:
        print("エラー: 年と月は数字で指定してください。")
        sys.exit(1)
    # 月は 1 から 12 の範囲でなければならない
    if not (1 <= month <= 12):
        print("エラー: 月は 1 から 12 の間で指定してください。")
        sys.exit(1)
    return year, month


def load_sales_data(file_path):
    """CSVファイルを読み込んで売上データ（辞書のリスト）を返す。"""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"売上データファイルが見つかりません: {file_path}")

    rows = []
    # encoding は日本語を含むCSV用に utf-8-sig を指定（BOM対策）
    with open(file_path, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            raise ValueError("CSVファイルが空です。")
        # 必須列がそろっているか確認する
        missing = [c for c in REQUIRED_COLUMNS if c not in reader.fieldnames]
        if missing:
            raise ValueError("CSVに次の列が不足しています: " + ", ".join(missing))

        # 1行ずつ読み込み、型変換しながらリストに追加する
        for line_no, row in enumerate(reader, start=2):
            try:
                row["日付"] = datetime.strptime(row["日付"].strip(), "%Y-%m-%d")
                row["数量"] = int(row["数量"])
                row["単価"] = int(row["単価"])
            except (ValueError, AttributeError) as e:
                # 変換に失敗した行はスキップして警告を表示する
                print(f"警告: {line_no}行目のデータを読み飛ばしました ({e})")
                continue
            rows.append(row)
    return rows


def filter_by_month(rows, year, month):
    """指定された年月のデータだけを抽出する。"""
    return [r for r in rows if r["日付"].year == year and r["日付"].month == month]


def aggregate(rows):
    """売上データを集計して結果を辞書で返す。"""
    total_amount = 0       # 売上合計金額
    total_quantity = 0     # 販売本数合計
    by_category = defaultdict(lambda: {"本数": 0, "金額": 0})  # 種類別集計
    by_wine = defaultdict(lambda: {"本数": 0, "金額": 0})      # ワイン別集計

    for r in rows:
        amount = r["数量"] * r["単価"]
        total_amount += amount
        total_quantity += r["数量"]
        by_category[r["種類"]]["本数"] += r["数量"]
        by_category[r["種類"]]["金額"] += amount
        by_wine[r["ワイン名"]]["本数"] += r["数量"]
        by_wine[r["ワイン名"]]["金額"] += amount

    return {
        "合計金額": total_amount,
        "合計本数": total_quantity,
        "種類別": dict(by_category),
        "ワイン別": dict(by_wine),
    }


def format_report(year, month, summary):
    """集計結果を人間が読みやすいテキスト形式に整形する。"""
    lines = []
    lines.append("=" * 50)
    lines.append(f"   {year}年 {month}月 月次売上レポート")
    lines.append("=" * 50)
    lines.append(f"作成日時: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append("")

    # 総合サマリー
    lines.append("■ 総合サマリー")
    lines.append(f"  売上合計金額 : {summary['合計金額']:>12,} 円")
    lines.append(f"  販売本数合計 : {summary['合計本数']:>12,} 本")
    # ゼロ除算を避けつつ平均単価を計算する
    if summary["合計本数"] > 0:
        avg_price = summary["合計金額"] // summary["合計本数"]
        lines.append(f"  平均単価     : {avg_price:>12,} 円")
    lines.append("")

    # 種類別集計（赤・白・泡など）
    lines.append("■ 種類別売上")
    for name, data in sorted(summary["種類別"].items(),
                             key=lambda x: x[1]["金額"], reverse=True):
        lines.append(f"  {name:<6} : {data['本数']:>4} 本 / {data['金額']:>10,} 円")
    lines.append("")

    # 売上上位5本のワイン
    lines.append("■ 売上上位ワイン（TOP5）")
    top = sorted(summary["ワイン別"].items(),
                 key=lambda x: x[1]["金額"], reverse=True)[:5]
    for i, (name, data) in enumerate(top, start=1):
        lines.append(f"  {i}. {name}  ({data['本数']}本 / {data['金額']:,}円)")
    lines.append("")
    lines.append("=" * 50)
    return "\n".join(lines)


def save_report(text, year, month):
    """レポートをファイルに書き出し、保存先のパスを返す。"""
    filename = f"{OUTPUT_PREFIX}_{year}_{month:02d}.txt"
    with open(filename, "w", encoding="utf-8") as f:
        f.write(text)
    return filename


def main():
    """処理全体の流れを制御するメイン関数。"""
    try:
        year, month = parse_arguments()
        print(f"売上データを読み込んでいます... ({INPUT_CSV})")
        rows = load_sales_data(INPUT_CSV)

        target_rows = filter_by_month(rows, year, month)
        if not target_rows:
            print(f"{year}年{month}月の売上データが見つかりませんでした。")
            sys.exit(0)

        summary = aggregate(target_rows)
        report_text = format_report(year, month, summary)
        output_path = save_report(report_text, year, month)

        print("レポートを作成しました: " + output_path)
        print("")
        print(report_text)

    except FileNotFoundError as e:
        print(f"エラー: {e}")
        sys.exit(1)
    except ValueError as e:
        print(f"エラー: CSVの内容に問題があります - {e}")
        sys.exit(1)
    except Exception as e:
        # 想定外のエラーもここで捕捉して、スクリプトが落ちないようにする
        print(f"想定外のエラーが発生しました: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

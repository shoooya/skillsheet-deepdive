#!/usr/bin/env python3
"""SkillDBから出力したスキルシート(.xlsx)の読み書き。

使い方:
  python sheet_io.py check <input.xlsx>                       # SkillDB形式か判定（形式なら終了コード0）
  python sheet_io.py dump  <input.xlsx>                       # 内容をJSONで標準出力
  python sheet_io.py apply <input.xlsx> <updates.json> <out.xlsx>  # 更新を反映した新ファイルを作る

SkillDB形式以外から作るときは、入力に空のテンプレート（../assets/skillsheet-template.xlsx）を渡し、
全案件を "no": "new" で、氏名を "name" で渡す。

元ファイルは書き換えない。書式（罫線・フォント・結合）は元ファイルのものをそのまま使い、値だけを入れ替える。
SkillDBが自動計算する欄（経験スキル年数 D11、役割年数 D12、サマリシート全体）には触れない。
"""
import json
import math
import re
import sys
from datetime import date

import openpyxl

SHEET = "main"
FIRST_ROW = 16          # 案件1件目の行
PHASE_COLS = {          # 工程列（見出し行15の文字列と一致させる）
    "K": "提案・営業支援", "L": "要件定義", "M": "基本設計", "N": "詳細設計",
    "O": "実装・改修・構築", "P": "テスト実施", "Q": "テスト設計",
    "R": "保守・運用", "S": "ヘルプデスク",
}
FIELD_COLS = {"role": "E", "team": "F", "os": "G", "db": "H", "lang": "I", "other": "J"}
OVERVIEW_HEAD = "案件概要 "
DUTIES_HEAD = "責任・業務内容 "


def clean(v):
    if v is None:
        return ""
    s = str(v).replace("_x000D_\n", "\n").replace("_x000D_", "\n").replace("\r\n", "\n")
    return s


def parse_period(text):
    t = clean(text)
    m = re.match(r"\s*(\d{4}/\d{2})\s*\n?〜\s*\n?\s*(\d{4}/\d{2}|現在)", t)
    if not m:
        return None, None
    return m.group(1), m.group(2)


def split_summary(text):
    t = clean(text)
    if DUTIES_HEAD.strip() in t:
        a, b = t.split(DUTIES_HEAD.strip(), 1)
        overview = a.replace(OVERVIEW_HEAD.strip(), "", 1).strip()
        return overview, b.strip()
    return "", t.strip()


class NotSkillDB(Exception):
    pass


def check_format(wb):
    """SkillDB形式（mainシートの15行目に案件表の見出し）かを確かめる。"""
    if SHEET not in wb.sheetnames:
        raise NotSkillDB(f"'{SHEET}' シートがありません")
    ws = wb[SHEET]
    head = clean(ws["D15"].value).strip()
    phases = [clean(ws[f"{c}15"].value).strip() for c in PHASE_COLS]
    if head != "業務概要" or phases != list(PHASE_COLS.values()):
        raise NotSkillDB("15行目の見出しがSkillDB形式と一致しません")


def read(path):
    try:
        wb = openpyxl.load_workbook(path)
    except Exception as e:  # .xlsx として開けない
        raise NotSkillDB(f".xlsx として開けません: {e}")
    check_format(wb)
    ws = wb[SHEET]
    projects = []
    r = FIRST_ROW
    while ws[f"B{r}"].value not in (None, ""):
        start, end = parse_period(ws[f"C{r}"].value)
        overview, duties = split_summary(ws[f"D{r}"].value)
        p = {"no": int(str(ws[f"B{r}"].value).strip()), "row": r, "start": start, "end": end,
             "period_text": clean(ws[f"C{r}"].value), "overview": overview, "duties": duties}
        for k, col in FIELD_COLS.items():
            p[k] = clean(ws[f"{col}{r}"].value).strip()
        p["phases"] = [name for col, name in PHASE_COLS.items()
                       if clean(ws[f"{col}{r}"].value).strip() in ("◯", "○", "〇")]
        projects.append(p)
        r += 1
    return wb, {
        "date": clean(ws["E2"].value),
        "name": clean(ws["D8"].value),
        "qualifications": clean(ws["D9"].value),
        "skills_years": clean(ws["D11"].value),
        "roles_years": clean(ws["D12"].value),
        "remarks": clean(ws["D13"].value),
        "projects": projects,
    }


def months_between(start, end, today):
    sy, sm = map(int, start.split("/"))
    if end == "現在":
        ey, em = today.year, today.month
    else:
        ey, em = map(int, end.split("/"))
    return (ey - sy) * 12 + (em - sm) + 1


def period_text(start, end, today):
    n = months_between(start, end, today)
    dur = f"{n}ヶ月" if n < 12 else f"{n // 12}年{n % 12}ヶ月"
    return f"{start}\n〜\n{end}\n\n{dur}"


def summary_text(overview, duties):
    return f"{OVERVIEW_HEAD}\n{overview.strip()}\n\n{DUTIES_HEAD}\n{duties.strip()}"


def row_height(text):
    # D列幅(約39)に12ptの全角でおよそ19文字/行として概算。Excelの上限409。
    lines = 0
    for line in text.split("\n"):
        w = sum(2 if ord(ch) > 0x2E80 else 1 for ch in line)
        lines += max(1, math.ceil(w / 38))
    return min(409, max(60, lines * 16))


def apply(src, updates_path, out):
    wb, data = read(src)
    ws = wb[SHEET]
    with open(updates_path, encoding="utf-8") as f:
        up = json.load(f)
    today = date.today()
    if up.get("date"):
        y, m, d = map(int, up["date"].split("/"))
        today = date(y, m, d)
    changes = []

    def setv(cell, new, label):
        old = clean(ws[cell].value)
        if old.strip() != str(new).strip():
            ws[cell].value = new
            changes.append(f"{label}: 更新")

    setv("E2", today.strftime("%Y/%m/%d"), "作成日")
    if "name" in up:
        setv("D8", up["name"], "氏名")
    if "qualifications" in up:
        setv("D9", up["qualifications"], "資格")
    if "remarks" in up:
        setv("D13", up["remarks"], "備考（自己PR）")

    projects = {p["no"]: p for p in data["projects"]}
    order = [p["no"] for p in data["projects"]]
    added = False
    for i, u in enumerate(up.get("projects", [])):
        no = u.get("no")
        if no in projects:
            projects[no].update({k: v for k, v in u.items() if k != "no"})
            projects[no]["_touched"] = True
        else:
            key = f"new{i}"
            missing = [k for k in ("start", "end", "overview", "duties", "role", "team") if not u.get(k)]
            if missing:
                sys.exit(f"新規案件に必須項目がありません: {missing}")
            projects[key] = dict(u, no=key, _touched=True, _new=True)
            order.append(key)
            added = True

    plist = [projects[k] for k in order]
    if added:  # 開始年月の新しい順（同じなら元の順）に並べ直す
        plist.sort(key=lambda p: p["start"], reverse=True)

    # 既存の案件行をクリアしてから書き直す（書式は残る）
    last = FIRST_ROW + max(len(data["projects"]), len(plist)) - 1
    cols = ["B", "C", "D", *FIELD_COLS.values(), *PHASE_COLS.keys()]
    for r in range(FIRST_ROW, last + 1):
        for c in cols:
            ws[f"{c}{r}"].value = None

    for idx, p in enumerate(plist):
        r = FIRST_ROW + idx
        ws[f"B{r}"].value = str(idx + 1)
        ws[f"C{r}"].value = period_text(p["start"], p["end"], today) if p.get("start") else p.get("period_text")
        body = summary_text(p.get("overview", ""), p.get("duties", ""))
        ws[f"D{r}"].value = body
        for k, col in FIELD_COLS.items():
            ws[f"{col}{r}"].value = p.get(k) or None
        for col, name in PHASE_COLS.items():
            ws[f"{col}{r}"].value = "◯" if name in p.get("phases", []) else None
        for col in ("T", "U", "V", "W"):
            ws[f"{col}{r}"].value = "-"
        if p.get("_touched"):
            ws.row_dimensions[r].height = row_height(body)
            tag = "新規追加" if p.get("_new") else f"旧項番{p['no']}"
            changes.append(f"項番{idx + 1}（{tag} {p.get('start')}〜{p.get('end')}）: 更新")

    wb.save(out)
    print("\n".join(changes) if changes else "変更なし")


if __name__ == "__main__":
    try:
        if len(sys.argv) == 3 and sys.argv[1] == "check":
            read(sys.argv[2])
            print("SkillDB形式です")
            sys.exit(0)
    except NotSkillDB as e:
        print(f"SkillDB形式ではありません: {e}")
        sys.exit(2)
    if len(sys.argv) >= 3 and sys.argv[1] == "dump":
        _, d = read(sys.argv[2])
        print(json.dumps(d, ensure_ascii=False, indent=1))
    elif len(sys.argv) == 5 and sys.argv[1] == "apply":
        apply(sys.argv[2], sys.argv[3], sys.argv[4])
    else:
        sys.exit(__doc__)

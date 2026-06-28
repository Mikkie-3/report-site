import csv
import html
import json
import os
from pathlib import Path


BASE = Path("/Users/mikkie/Downloads/D区经营驾驶舱/114+116数据")
OUT = Path("/Users/mikkie/Downloads/D区经营驾驶舱/outputs/index.html")


def read_csv(name):
    with (BASE / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.reader(f))


def clean(v):
    if v is None:
        return ""
    return str(v).strip()


def to_num(v):
    s = clean(v).replace(",", "").replace("%", "")
    if not s:
        return None
    try:
        return float(s)
    except ValueError:
        return None


def to_pct(v):
    n = to_num(v)
    return n


def fmt_raw(v):
    return clean(v) or "-"


def cell(row, idx):
    return row[idx] if idx < len(row) else ""


def parse_period(rows, period):
    header = rows[1]
    people = []
    teams = []
    total = None
    for r in rows[2:]:
        if len(r) < 2:
            continue
        rank = clean(r[0])
        name = clean(r[1])
        if not rank and not name:
            continue
        item = {
            "period": period,
            "rank": rank,
            "name": name,
            "raw": r,
        }
        if rank.startswith("D") and rank.endswith("总"):
            teams.append(item)
            if rank == "D区总":
                total = item
        elif rank.isdigit() and name:
            people.append(item)
    return {"period": period, "header": header, "people": people, "teams": teams, "total": total}


def metric114(row):
    r = row["raw"]
    return {
        "name": row["name"],
        "examples": to_num(cell(r, 2)),
        "revisitRate": to_pct(cell(r, 3)),
        "revisitCount": to_num(cell(r, 4)),
        "groupCount": to_num(cell(r, 5)),
        "groupRate": to_pct(cell(r, 6)),
        "directD2": to_num(cell(r, 7)),
        "directD2Rate": to_pct(cell(r, 8)),
        "directD3": to_num(cell(r, 9)),
        "directD3Rate": to_pct(cell(r, 10)),
        "chase": to_num(cell(r, 11)),
        "chaseRate": to_pct(cell(r, 12)),
        "refund": to_num(cell(r, 13)),
        "orders": to_num(cell(r, 14)),
        "rate": to_pct(cell(r, 15)),
        "gmv": to_num(cell(r, 16)),
        "reservationRates": [to_pct(cell(r, 18)), to_pct(cell(r, 22)), to_pct(cell(r, 26))],
        "arrivalRates": [to_pct(cell(r, 20)), to_pct(cell(r, 24)), to_pct(cell(r, 28))],
        "gap45": to_num(cell(r, 30)),
        "gap50": to_num(cell(r, 31)),
    }


def metric116(row):
    r = row["raw"]
    return {
        "name": row["name"],
        "preCases": to_num(cell(r, 2)),
        "examples": to_num(cell(r, 3)),
        "revisitRate": to_pct(cell(r, 4)),
        "revisitCount": to_num(cell(r, 5)),
        "groupCount": to_num(cell(r, 6)),
        "groupRate": to_pct(cell(r, 7)),
        "preOrders": to_num(cell(r, 8)),
        "preRate": to_pct(cell(r, 9)),
        "directD2": to_num(cell(r, 10)),
        "directD2Rate": to_pct(cell(r, 11)),
        "directD3": to_num(cell(r, 12)),
        "directD3Rate": to_pct(cell(r, 13)),
        "chase": to_num(cell(r, 14)),
        "chaseRate": to_pct(cell(r, 15)),
        "refund": to_num(cell(r, 16)),
        "orders": to_num(cell(r, 17)),
        "rate": to_pct(cell(r, 18)),
        "gmv": to_num(cell(r, 19)),
        "reservationRates": [to_pct(cell(r, 21)), to_pct(cell(r, 25)), to_pct(cell(r, 29))],
        "arrivalRates": [to_pct(cell(r, 23)), to_pct(cell(r, 27)), to_pct(cell(r, 31))],
        "gap45": to_num(cell(r, 33)),
        "gap50": to_num(cell(r, 34)),
    }


def parse_group(rows):
    summary = {}
    for r in rows[:13]:
        if clean(r[0]):
            summary[clean(r[0])] = clean(r[1])

    people = []
    team_summary = []
    current_team = "D1"
    next_team = {"D1总": "D2", "D2总": "D3", "D3总": "D4"}
    for r in rows[16:]:
        label = clean(r[0])
        if not label:
            continue
        if label.startswith("D") and label.endswith("总"):
            team_summary.append({
                "team": label.replace("总", ""),
                "examples": to_num(r[2]),
                "orders": to_num(r[3]),
                "gmv": to_num(r[4]),
                "rate": to_pct(r[5]),
                "gap45": to_num(r[6]),
                "gap50": to_num(r[7]),
                "gap55": to_num(r[8]),
            })
            current_team = next_team.get(label, current_team)
            continue
        if label.isdigit():
            people.append({
                "team": current_team,
                "rank": label,
                "name": clean(r[1]),
                "examples": to_num(r[2]),
                "orders": to_num(r[3]),
                "gmv": to_num(r[4]),
                "rate": to_pct(r[5]),
                "gap45": to_num(r[6]),
                "gap50": to_num(r[7]),
                "gap55": to_num(r[8]),
                "gmvGap": to_num(r[9]),
                "note": clean(r[10]),
            })
    return {"summary": summary, "people": people, "teams": team_summary}


period114 = parse_period(read_csv("【数据】单词王10%攻坚  - 114期（6）.csv"), "114期")
period116 = parse_period(read_csv("【数据】单词王10%攻坚  - 116期.csv"), "116期")
group = parse_group(read_csv("【数据】单词王10%攻坚  - 小组数据.csv"))

data = {
    "generatedAt": "2026-06-26",
    "targets": {"rate": 5, "risk": 4.5, "revisit": 50, "reservation": 80, "group": 100},
    "periods": {
        "114": {
            "total": metric114(period114["total"]),
            "people": [metric114(p) for p in period114["people"]],
            "teams": [{"label": t["rank"], **metric114(t)} for t in period114["teams"]],
        },
        "116": {
            "total": metric116(period116["total"]),
            "people": [metric116(p) for p in period116["people"]],
            "teams": [{"label": t["rank"], **metric116(t)} for t in period116["teams"]],
        },
    },
    "month": group,
}

latest_month_people = [
    {"team": "D1", "name": "戴紫闽", "examples": 451, "orders": 34, "gmv": 101320, "rate": 7.54, "gap45": -13.7, "gap50": -11.5, "gap55": -9.2},
    {"team": "D1", "name": "曹伊璇", "examples": 448, "orders": 14, "gmv": 41720, "rate": 3.13, "gap45": 6.2, "gap50": 8.4, "gap55": 10.6},
    {"team": "D1", "name": "郑丽婷", "examples": 438, "orders": 15, "gmv": 44700, "rate": 3.42, "gap45": 4.7, "gap50": 6.9, "gap55": 9.1},
    {"team": "D1", "name": "李雅婧", "examples": 424, "orders": 13, "gmv": 38740, "rate": 3.07, "gap45": 6.1, "gap50": 8.2, "gap55": 10.3},
    {"team": "D1", "name": "曾秀文", "examples": 438, "orders": 11, "gmv": 32780, "rate": 2.51, "gap45": 8.7, "gap50": 10.9, "gap55": 13.1},
    {"team": "D1", "name": "林紫露", "examples": 424, "orders": 23, "gmv": 68540, "rate": 5.42, "gap45": -3.9, "gap50": -1.8, "gap55": 0.3},
    {"team": "D2", "name": "陈杜", "examples": 444, "orders": 16.7, "gmv": 49766, "rate": 3.76, "gap45": 3.3, "gap50": 5.5, "gap55": 7.7},
    {"team": "D2", "name": "唐娇", "examples": 426, "orders": 14, "gmv": 41720, "rate": 3.29, "gap45": 5.2, "gap50": 7.3, "gap55": 9.4},
    {"team": "D2", "name": "王冰清", "examples": 450, "orders": 22, "gmv": 65560, "rate": 4.89, "gap45": -1.8, "gap50": 0.5, "gap55": 2.8},
    {"team": "D2", "name": "杨帆", "examples": 445, "orders": 8, "gmv": 23840, "rate": 1.80, "gap45": 12.0, "gap50": 14.3, "gap55": 16.5},
    {"team": "D2", "name": "杨佳雯", "examples": 440, "orders": 15, "gmv": 44700, "rate": 3.41, "gap45": 4.8, "gap50": 7.0, "gap55": 9.2},
    {"team": "D2", "name": "宋玉蝶", "examples": 438, "orders": 20.1, "gmv": 59898, "rate": 4.59, "gap45": -0.4, "gap50": 1.8, "gap55": 4.0},
    {"team": "D2", "name": "廖嘉燕", "examples": 435, "orders": 9, "gmv": 26820, "rate": 2.07, "gap45": 10.6, "gap50": 12.8, "gap55": 14.9},
    {"team": "D3", "name": "陈丽旋", "examples": 456, "orders": 18.7, "gmv": 55726, "rate": 4.10, "gap45": 1.8, "gap50": 4.1, "gap55": 6.4},
    {"team": "D3", "name": "徐露洁", "examples": 446, "orders": 14, "gmv": 41720, "rate": 3.14, "gap45": 6.1, "gap50": 8.3, "gap55": 10.5},
    {"team": "D3", "name": "周倩", "examples": 438, "orders": 14.7, "gmv": 43806, "rate": 3.36, "gap45": 5.0, "gap50": 7.2, "gap55": 9.4},
    {"team": "D3", "name": "曹畅", "examples": 446, "orders": 21.1, "gmv": 62878, "rate": 4.73, "gap45": -1.0, "gap50": 1.2, "gap55": 3.4},
    {"team": "D3", "name": "张凌", "examples": 441, "orders": 13, "gmv": 38740, "rate": 2.95, "gap45": 6.8, "gap50": 9.1, "gap55": 11.3},
    {"team": "D3", "name": "何佳霖", "examples": 434, "orders": 22, "gmv": 65560, "rate": 5.07, "gap45": -2.5, "gap50": -0.3, "gap55": 1.9},
    {"team": "D3", "name": "李双", "examples": 447, "orders": 18, "gmv": 53640, "rate": 4.03, "gap45": 2.1, "gap50": 4.4, "gap55": 6.6},
    {"team": "D4", "name": "尹誉静", "examples": 432, "orders": 21, "gmv": 62580, "rate": 4.86, "gap45": -1.6, "gap50": 0.6, "gap55": 2.8},
    {"team": "D4", "name": "胡胤", "examples": 444, "orders": 24, "gmv": 71520, "rate": 5.41, "gap45": -4.0, "gap50": -1.8, "gap55": 0.4},
    {"team": "D4", "name": "阳祎睿", "examples": 417, "orders": 18.1, "gmv": 53938, "rate": 4.34, "gap45": 0.7, "gap50": 2.8, "gap55": 4.8},
    {"team": "D4", "name": "刘贝", "examples": 303, "orders": 10, "gmv": 29800, "rate": 3.30, "gap45": 3.6, "gap50": 5.2, "gap55": 6.7},
    {"team": "D4", "name": "喻燕姿", "examples": 301, "orders": 10, "gmv": 29800, "rate": 3.32, "gap45": 3.5, "gap50": 5.1, "gap55": 6.6},
    {"team": "D4", "name": "刘丽娜", "examples": 439, "orders": 23, "gmv": 68540, "rate": 5.24, "gap45": -3.2, "gap50": -1.1, "gap55": 1.1},
]

latest_month_teams = [
    {"team": "D1", "examples": 2623, "orders": 111, "gmv": 330780, "rate": 4.23, "gap45": 7.0, "gap50": 20.2, "gap55": 33.3},
    {"team": "D2", "examples": 3078, "orders": 104.8, "gmv": 312304, "rate": 3.40, "gap45": 33.7, "gap50": 49.1, "gap55": 64.5},
    {"team": "D3", "examples": 3108, "orders": 121.5, "gmv": 362070, "rate": 3.91, "gap45": 18.4, "gap50": 33.9, "gap55": 49.4},
    {"team": "D4", "examples": 2336, "orders": 106.1, "gmv": 316178, "rate": 4.54, "gap45": -1.0, "gap50": 10.7, "gap55": 22.4},
    {"team": "D区", "examples": 11145, "orders": 443.4, "gmv": 1321332, "rate": 3.98, "gap45": 58.1, "gap50": 113.9, "gap55": 169.6},
]

acceptance118 = {
    "people": [
        {"team": "D1", "name": "戴紫闽", "inflow": 284, "reserveRate": 64.79, "reserveCount": 184},
        {"team": "D1", "name": "曹伊璇", "inflow": 282, "reserveRate": 52.13, "reserveCount": 147},
        {"team": "D1", "name": "郑丽婷", "inflow": 297, "reserveRate": 66.67, "reserveCount": 198},
        {"team": "D1", "name": "李雅婧", "inflow": 288, "reserveRate": 59.72, "reserveCount": 172},
        {"team": "D1", "name": "曾秀文", "inflow": 285, "reserveRate": 54.39, "reserveCount": 155},
        {"team": "D1", "name": "林紫露", "inflow": 283, "reserveRate": 54.06, "reserveCount": 153},
        {"team": "D2", "name": "陈杜", "inflow": 288, "reserveRate": 56.94, "reserveCount": 164},
        {"team": "D2", "name": "唐娇", "inflow": 280, "reserveRate": 61.79, "reserveCount": 173},
        {"team": "D2", "name": "王冰清", "inflow": 306, "reserveRate": 45.10, "reserveCount": 138},
        {"team": "D2", "name": "杨帆", "inflow": 289, "reserveRate": 50.52, "reserveCount": 146},
        {"team": "D2", "name": "杨佳雯", "inflow": 279, "reserveRate": 67.03, "reserveCount": 187},
        {"team": "D2", "name": "宋玉蝶", "inflow": 304, "reserveRate": 50.99, "reserveCount": 155},
        {"team": "D2", "name": "廖嘉燕", "inflow": 286, "reserveRate": 42.31, "reserveCount": 121},
        {"team": "D3", "name": "陈丽旋", "inflow": 315, "reserveRate": 60.32, "reserveCount": 190},
        {"team": "D3", "name": "徐露洁", "inflow": 283, "reserveRate": 65.02, "reserveCount": 184},
        {"team": "D3", "name": "周倩", "inflow": 299, "reserveRate": 66.22, "reserveCount": 198},
        {"team": "D3", "name": "曹畅", "inflow": 301, "reserveRate": 50.83, "reserveCount": 153},
        {"team": "D3", "name": "张凌", "inflow": 293, "reserveRate": 58.36, "reserveCount": 171},
        {"team": "D3", "name": "李双", "inflow": 303, "reserveRate": 65.68, "reserveCount": 199},
        {"team": "D4", "name": "尹誉静", "inflow": 293, "reserveRate": 50.85, "reserveCount": 149},
        {"team": "D4", "name": "胡胤", "inflow": 302, "reserveRate": 42.05, "reserveCount": 127},
        {"team": "D4", "name": "刘丽娜", "inflow": 291, "reserveRate": 54.98, "reserveCount": 160},
        {"team": "D4", "name": "阳祎睿", "inflow": 287, "reserveRate": 51.92, "reserveCount": 149},
        {"team": "D4", "name": "刘贝", "inflow": 284, "reserveRate": 62.68, "reserveCount": 178},
        {"team": "D4", "name": "喻燕姿", "inflow": 282, "reserveRate": 58.87, "reserveCount": 166},
        {"team": "D4", "name": "代丹蕾", "inflow": 287, "reserveRate": 64.81, "reserveCount": 186},
    ],
    "teams": [
        {"team": "D1", "inflow": 1719, "reserveRate": 58.70, "reserveCount": 1009},
        {"team": "D2", "inflow": 2032, "reserveRate": 53.35, "reserveCount": 1084},
        {"team": "D3", "inflow": 1794, "reserveRate": 61.04, "reserveCount": 1095},
        {"team": "D4", "inflow": 1739, "reserveRate": 53.42, "reserveCount": 929},
        {"team": "总", "inflow": 7571, "reserveRate": 56.84, "reserveCount": 4303},
    ],
}

data["month"] = {"summary": {}, "people": latest_month_people, "teams": latest_month_teams}
data["acceptance118"] = acceptance118
data["periods"]["116"]["total"].update({"examples": 11145, "orders": 443.4, "gmv": 1321332, "rate": 3.98, "gap45": 58.1, "gap50": 113.9})


css = r"""
:root {
  --bg: #eef4fb;
  --panel: #ffffff;
  --panel-soft: #f7faff;
  --ink: #14213d;
  --muted: #64748b;
  --line: #dbe6f3;
  --blue: #1f6feb;
  --blue-2: #0b4db8;
  --cyan: #0ea5e9;
  --green: #16a34a;
  --amber: #f59e0b;
  --red: #dc2626;
  --red-soft: #fff1f2;
  --shadow: 0 16px 36px rgba(15, 23, 42, 0.09);
}
* { box-sizing: border-box; }
body {
  margin: 0;
  min-width: 1280px;
  background: linear-gradient(180deg, #eaf2fb 0%, #f8fbff 52%, #eef4fb 100%);
  color: var(--ink);
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", Arial, sans-serif;
  letter-spacing: 0;
}
.dashboard {
  width: 1440px;
  margin: 0 auto;
  padding: 28px;
}
.hero {
  display: grid;
  grid-template-columns: 3fr 1fr;
  gap: 18px;
  align-items: start;
  margin-bottom: 18px;
}
.hero-main {
  padding: 24px 28px;
  border: 1px solid #c9daf1;
  border-radius: 8px;
  background:
    linear-gradient(120deg, rgba(31, 111, 235, 0.12), rgba(14, 165, 233, 0.06)),
    #fff;
  box-shadow: var(--shadow);
}
.eyebrow {
  color: var(--blue-2);
  font-size: 14px;
  font-weight: 700;
}
h1 {
  margin: 8px 0 12px;
  font-size: 34px;
  line-height: 1.15;
}
.core-conclusion {
  margin: 12px 0 14px;
  padding: 18px 20px;
  border: 1px solid rgba(31, 111, 235, 0.28);
  border-left: 6px solid var(--blue);
  border-radius: 8px;
  background: #eef6ff;
  color: #1e3a8a;
  font-size: 16px;
  line-height: 1.7;
  box-shadow: 0 12px 28px rgba(31, 111, 235, 0.12);
}
.core-conclusion .title {
  margin-bottom: 8px;
  color: var(--blue-2);
  font-size: 15px;
  font-weight: 900;
}
.core-conclusion p {
  margin: 0 0 8px;
}
.core-conclusion p:last-child {
  margin-bottom: 0;
}
.core-conclusion strong {
  color: #0f2f63;
  font-weight: 950;
}
.hero-row {
  display: flex;
  gap: 10px;
  align-items: center;
  flex-wrap: wrap;
}
.month-status {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 10px;
  margin: 16px 0 14px;
}
.status-cell {
  min-height: 68px;
  padding: 12px 14px;
  border: 1px solid var(--line);
  border-radius: 8px;
  background: #f8fbff;
}
.status-cell .k {
  color: var(--muted);
  font-size: 12px;
  font-weight: 800;
}
.status-cell .v {
  margin-top: 6px;
  color: var(--ink);
  font-size: 24px;
  line-height: 1;
  font-weight: 850;
}
.status-cell.focus-cell {
  border-color: rgba(31, 111, 235, 0.35);
  background: #eef6ff;
}
.tag {
  display: inline-flex;
  align-items: center;
  height: 28px;
  padding: 0 10px;
  border: 1px solid var(--line);
  border-radius: 6px;
  color: #334155;
  background: #fff;
  font-size: 13px;
  font-weight: 700;
}
.focus {
  border-color: rgba(31, 111, 235, 0.28);
  color: #fff;
  background: var(--blue);
}
.hero-side {
  padding: 30px 34px;
  min-height: 360px;
  border-radius: 8px;
  border: 1px solid #c9daf1;
  background: #0f2f63;
  color: #fff;
  box-shadow: var(--shadow);
}
.hero-side .label { color: #bfdbfe; font-size: 40px; line-height: 1.1; font-weight: 850; }
.hero-side .big { font-size: 45px; line-height: 1; font-weight: 950; margin: 22px 0 22px; }
.hero-side .sub { color: #dbeafe; font-size: 14px; line-height: 1.6; }
.hero-divider {
  height: 1px;
  margin: 18px 0;
  background: rgba(191, 219, 254, 0.36);
}
.deadline-box {
  margin-top: 0;
  padding: 22px 22px;
  border: 1px solid rgba(191, 219, 254, 0.45);
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.1);
}
.deadline-box .k {
  color: #bfdbfe;
  font-size: 40px;
  line-height: 1.1;
  font-weight: 850;
}
.deadline-box .v {
  margin-top: 16px;
  color: #fff;
  font-size: 38px;
  line-height: 1;
  font-weight: 950;
}
.conclusion {
  margin-top: 14px;
  padding: 14px 16px;
  border: 1px solid #c9daf1;
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.72);
  color: #334155;
  font-size: 14px;
  line-height: 1.65;
}
.conclusion strong {
  color: var(--blue-2);
}
.gap-summary {
  margin-top: 12px;
  padding: 12px 14px;
  border-radius: 8px;
  border: 1px solid #bfdbfe;
  background: #eff6ff;
  color: #1e3a8a;
  font-size: 14px;
  line-height: 1.55;
  font-weight: 750;
}
.grid {
  display: grid;
  gap: 16px;
}
.overview { grid-template-columns: repeat(5, 1fr); margin-bottom: 16px; }
.traffic-grid { grid-template-columns: repeat(4, 1fr); margin-bottom: 16px; }
.gap-grid { grid-template-columns: repeat(3, 1fr); margin-bottom: 16px; }
.forecast-grid { grid-template-columns: repeat(3, 1fr); }
.two-col { grid-template-columns: 1.2fr 0.8fr; margin-bottom: 16px; }
.plan-col {
  grid-template-columns: 1fr 1fr;
  gap: 24px;
  margin-bottom: 16px;
}
.even-col { grid-template-columns: repeat(2, 1fr); margin-bottom: 16px; }
.three-col { grid-template-columns: 0.95fr 1.15fr 0.9fr; margin-bottom: 16px; }
.card {
  background: var(--panel);
  border: 1px solid var(--line);
  border-radius: 8px;
  box-shadow: var(--shadow);
}
.sprint-card {
  margin-bottom: 16px;
}
.traffic-section {
  margin-bottom: 16px;
}
.metric {
  padding: 18px;
  min-height: 128px;
  position: relative;
  overflow: hidden;
}
.metric::before {
  content: "";
  position: absolute;
  inset: 0 0 auto;
  height: 4px;
  background: var(--blue);
}
.metric.warn::before { background: var(--amber); }
.metric.good::before { background: var(--green); }
.metric.risk::before { background: var(--red); }
.metric.monthly-focus {
  border-color: #fcd34d;
  background: #fffbeb;
}
.metric.monthly-focus::before { background: var(--amber); }
.metric.monthly-focus .value {
  color: #92400e;
  font-size: 38px;
}
.metric.monthly-focus .hint {
  color: #78350f;
  font-weight: 800;
  line-height: 1.55;
}
.metric .name {
  color: var(--muted);
  font-size: 13px;
  font-weight: 700;
}
.metric .value {
  margin-top: 10px;
  font-size: 32px;
  font-weight: 800;
  line-height: 1;
}
.metric .hint {
  margin-top: 12px;
  color: var(--muted);
  font-size: 13px;
  line-height: 1.4;
}
.section {
  padding: 18px;
}
.section-title {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  margin-bottom: 14px;
}
h2 {
  margin: 0;
  font-size: 18px;
  line-height: 1.2;
}
.note {
  color: var(--muted);
  font-size: 13px;
}
table {
  width: 100%;
  border-collapse: collapse;
  table-layout: fixed;
  font-size: 13px;
}
table.compact {
  font-size: 12px;
}
th, td {
  padding: 10px 9px;
  border-bottom: 1px solid var(--line);
  text-align: left;
  vertical-align: middle;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
table.compact th, table.compact td {
  padding: 9px 6px;
}
table.compact td.num, table.compact th.num {
  font-variant-numeric: tabular-nums;
}
table.action-table td:last-child,
table.action-table th:last-child {
  white-space: normal;
  overflow: visible;
  text-overflow: clip;
}
th {
  background: #f1f6fd;
  color: #475569;
  font-weight: 800;
}
td.num, th.num { text-align: right; }
tr.highlight td {
  background: #eef6ff;
  font-weight: 800;
}
tr.danger td {
  background: var(--red-soft);
  color: #991b1b;
  font-weight: 800;
}
.delta-up { color: var(--green); font-weight: 800; }
.delta-down { color: var(--red); font-weight: 800; }
.progress-list {
  display: grid;
  gap: 12px;
}
.progress-item {
  display: grid;
  grid-template-columns: 92px 1fr 54px;
  gap: 10px;
  align-items: center;
  min-height: 36px;
}
.bar {
  height: 12px;
  border-radius: 999px;
  overflow: hidden;
  background: #e2e8f0;
}
.bar span {
  display: block;
  height: 100%;
  border-radius: inherit;
  background: var(--blue);
}
.bar.danger span { background: var(--red); }
.bar.good span { background: var(--green); }
.bar.warn span { background: var(--amber); }
.pill-row {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 10px;
}
.pill-box {
  border: 1px solid var(--line);
  background: var(--panel-soft);
  border-radius: 8px;
  padding: 12px;
}
.pill-box .k { color: var(--muted); font-size: 12px; font-weight: 700; }
.pill-box .v { margin-top: 8px; font-size: 24px; font-weight: 800; }
.pill-box.risk { background: var(--red-soft); border-color: #fecdd3; }
.matter-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 12px;
}
.matter-card {
  display: grid;
  grid-template-columns: 44px 1fr;
  gap: 14px;
  min-height: 96px;
  padding: 14px 16px;
  border: 1px solid var(--line);
  border-radius: 8px;
  background: #f8fbff;
  align-items: start;
}
.matter-icon {
  display: grid;
  place-items: center;
  width: 38px;
  height: 38px;
  border-radius: 8px;
  background: #eef6ff;
  color: var(--blue-2);
  font-size: 20px;
}
.matter-card h3 {
  margin: 0 0 6px;
  color: #0f172a;
  font-size: 16px;
}
.matter-text {
  margin: 0;
  color: #475569;
  font-size: 14px;
  line-height: 1.65;
}
.empty-state {
  min-height: 212px;
  display: grid;
  place-items: center;
  border: 1px dashed #cbd5e1;
  border-radius: 8px;
  background: #f8fbff;
  text-align: center;
}
.empty-state h3 {
  margin: 0 0 12px;
  color: var(--blue-2);
  font-size: 20px;
}
.empty-state p {
  margin: 0 0 8px;
  color: #475569;
  font-size: 14px;
}
.empty-state ul {
  display: inline-grid;
  grid-template-columns: repeat(4, auto);
  gap: 10px;
  margin: 10px 0 0;
  padding: 0;
  list-style: none;
  color: #334155;
  font-size: 13px;
  font-weight: 800;
}
.acceptance-summary {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 10px;
  margin-bottom: 12px;
}
.acceptance-kpi {
  padding: 12px;
  border: 1px solid #bfdbfe;
  border-radius: 8px;
  background: #eff6ff;
}
.acceptance-kpi .k {
  color: var(--blue-2);
  font-size: 12px;
  font-weight: 850;
}
.acceptance-kpi .v {
  margin-top: 6px;
  color: #0f2f63;
  font-size: 24px;
  line-height: 1;
  font-weight: 950;
}
.acceptance-table-wrap {
  max-height: 330px;
  overflow: auto;
  border: 1px solid var(--line);
  border-radius: 8px;
}
.acceptance-table-wrap table {
  border: 0;
}
.acceptance-team td {
  background: #fef9c3;
  color: #0f172a;
  font-weight: 900;
}
.acceptance-total td {
  background: #dcfce7;
  color: #14532d;
  font-weight: 950;
}
.traffic-card {
  padding: 15px;
  min-height: 104px;
  border-radius: 8px;
  border: 1px solid var(--line);
  background: #fff;
  box-shadow: var(--shadow);
}
.traffic-card.green { border-top: 4px solid var(--green); background: #f0fdf4; }
.traffic-card.yellow { border-top: 4px solid var(--amber); background: #fffbeb; }
.traffic-card.red { border-top: 4px solid var(--red); background: #fff1f2; }
.traffic-title {
  margin-bottom: 8px;
  color: #0f172a;
  font-size: 14px;
  font-weight: 850;
}
.traffic-text {
  color: #475569;
  font-size: 13px;
  line-height: 1.5;
}
.gap-card {
  position: relative;
  min-height: 194px;
  padding: 18px;
  border-radius: 8px;
  border: 1px solid var(--line);
  background: #fff;
  box-shadow: var(--shadow);
  overflow: hidden;
}
.gap-card::before {
  content: "";
  position: absolute;
  inset: 0 0 auto;
  height: 5px;
  background: var(--blue);
}
.gap-card.blue::before { background: var(--blue); }
.gap-card.orange::before { background: var(--amber); }
.gap-card.red::before { background: var(--red); }
.gap-card .target {
  color: var(--muted);
  font-size: 13px;
  font-weight: 800;
}
.gap-card .gap-value {
  margin: 10px 0 12px;
  color: var(--ink);
  font-size: 34px;
  line-height: 1;
  font-weight: 900;
}
.gap-card .judge,
.gap-card .move {
  display: grid;
  grid-template-columns: 48px 1fr;
  gap: 8px;
  color: #475569;
  font-size: 13px;
  line-height: 1.5;
}
.gap-card .judge { margin-bottom: 8px; }
.gap-card b {
  color: #0f172a;
}
.forecast-card {
  padding: 14px 16px;
  border-radius: 8px;
  border: 1px solid var(--line);
  background: #fff;
}
.forecast-card.green { border-top: 4px solid var(--green); background: #f0fdf4; }
.forecast-card.yellow { border-top: 4px solid var(--amber); background: #fffbeb; }
.forecast-card.red { border-top: 4px solid var(--red); background: #fff1f2; }
.forecast-card .goal {
  color: #0f172a;
  font-size: 15px;
  font-weight: 900;
}
.forecast-card .status {
  margin-top: 8px;
  font-size: 14px;
  font-weight: 900;
}
.forecast-card .forecast-judge {
  margin-top: 8px;
  color: #475569;
  font-size: 13px;
  line-height: 1.55;
}
.action-tag {
  display: inline-flex;
  align-items: center;
  min-height: 24px;
  padding: 3px 8px;
  border-radius: 999px;
  background: #eef6ff;
  color: var(--blue-2);
  font-size: 12px;
  font-weight: 850;
  white-space: normal;
}
.risk-low td {
  background: #fff1f2;
  color: #991b1b;
  font-weight: 800;
}
.risk-mid td {
  background: #fff7ed;
  color: #9a3412;
  font-weight: 800;
}
.risk-safe td {
  background: #f0fdf4;
  color: #166534;
  font-weight: 800;
}
.gap-num {
  font-weight: 950;
}
.priority-badge {
  display: inline-flex;
  justify-content: center;
  align-items: center;
  min-width: 34px;
  height: 24px;
  border-radius: 999px;
  color: #fff;
  font-size: 12px;
  font-weight: 950;
}
.priority-badge.p1 { background: var(--red); }
.priority-badge.p2 { background: var(--amber); color: #422006; }
.priority-badge.p3 { background: #facc15; color: #422006; }
.chase-list {
  display: grid;
  gap: 12px;
}
.chase-row {
  display: grid;
  grid-template-columns: 58px 1fr 58px;
  align-items: center;
  gap: 10px;
}
.chase-day {
  font-weight: 800;
  color: #334155;
}
.chase-bar {
  height: 18px;
  border-radius: 999px;
  background: #e2e8f0;
  overflow: hidden;
}
.chase-bar span {
  display: block;
  height: 100%;
  border-radius: inherit;
  background: var(--blue);
}
.chase-row.peak .chase-bar span {
  background: linear-gradient(90deg, var(--blue), var(--cyan));
}
.chase-row.peak .chase-day,
.chase-row.peak .chase-count {
  color: var(--blue-2);
}
.chase-count {
  text-align: right;
  font-weight: 850;
}
.chase-total {
  margin-top: 14px;
  padding: 12px 14px;
  border-radius: 8px;
  background: #eef6ff;
  color: var(--blue-2);
  font-weight: 850;
}
.chase-kpi {
  margin-bottom: 14px;
  padding: 14px;
  border: 1px solid #bfdbfe;
  border-radius: 8px;
  background: #eff6ff;
}
.chase-kpi .k {
  color: var(--blue-2);
  font-size: 13px;
  font-weight: 900;
}
.chase-kpi .v {
  margin-top: 6px;
  color: #0f2f63;
  font-size: 32px;
  line-height: 1;
  font-weight: 950;
}
.chase-kpi .sub {
  margin-top: 8px;
  color: #475569;
  font-size: 13px;
}
.management-section h2 {
  font-size: 27px;
  font-weight: 900;
}
.management-shell {
  margin-bottom: 16px;
}
.management-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  grid-auto-rows: 1fr;
  gap: 24px;
}
.management-card {
  min-height: 178px;
  height: 100%;
  display: flex;
  flex-direction: column;
  padding: 20px 24px 18px;
  border: 1px solid var(--line);
  border-left: 4px solid var(--blue);
  border-radius: 8px;
  background: linear-gradient(180deg, #f8fafc 0%, #eef6ff 100%);
  transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease;
}
.management-card:hover {
  transform: translateY(-3px);
  border-color: #bfdbfe;
  box-shadow: 0 18px 34px rgba(15, 23, 42, 0.12);
}
.management-head {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}
.management-icon {
  display: grid;
  place-items: center;
  flex: 0 0 auto;
  width: 48px;
  height: 48px;
  border-radius: 999px;
  background: var(--blue);
  color: #fff;
  font-size: 22px;
  box-shadow: 0 10px 22px rgba(31, 111, 235, 0.22);
}
.management-card h3 {
  margin: 0;
  color: #0f172a;
  font-size: 19px;
  line-height: 1.25;
  font-weight: 700;
}
.management-list {
  display: grid;
  gap: 7px;
  margin: 0;
  padding: 0;
  color: #4B5563;
  font-size: 15px;
  line-height: 1.36;
  list-style: none;
}
.management-card:first-child .management-list {
  grid-template-columns: repeat(2, minmax(0, 1fr));
  column-gap: 18px;
}
.management-list li {
  display: grid;
  grid-template-columns: 10px 1fr;
  gap: 8px;
  align-items: start;
}
.management-list li::before {
  content: "";
  width: 6px;
  height: 6px;
  margin-top: 0.62em;
  border-radius: 999px;
  background: var(--blue);
}
.management-tag {
  align-self: flex-start;
  margin-top: auto;
  padding: 5px 9px;
  border-radius: 999px;
  background: #dbeafe;
  color: var(--blue-2);
  font-size: 12px;
  font-weight: 850;
}
.manager-note {
  margin-top: 12px;
  color: #475569;
  font-size: 13px;
  line-height: 1.65;
}
.action-map {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 14px;
}
.plan-section .action-map {
  grid-template-columns: 1fr;
  gap: 12px;
}
.plan-section .action {
  min-height: 94px;
  padding: 14px 16px;
}
.plan-section .action h3 {
  font-size: 16px;
}
.plan-section .action p {
  font-size: 14px;
  line-height: 1.6;
}
.action {
  border-left: 4px solid var(--blue);
  background: #f8fbff;
  padding: 14px;
  min-height: 118px;
  border-radius: 8px;
}
.action h3 {
  margin: 0 0 10px;
  font-size: 15px;
}
.action p {
  margin: 0;
  color: #475569;
  font-size: 13px;
  line-height: 1.55;
}
.judgment {
  margin-top: 16px;
}
.judgment-body {
  display: grid;
  gap: 12px;
  color: #334155;
  font-size: 14px;
  line-height: 1.75;
}
.judgment-body p {
  margin: 0;
  padding: 14px 16px;
  border-left: 4px solid var(--blue);
  border-radius: 8px;
  background: #f8fbff;
}
.judgment-body p.analysis-116 { background: #eff6ff; border-left-color: var(--blue); }
.judgment-body p.analysis-goal { background: #fff7ed; border-left-color: var(--amber); }
.judgment-body p.analysis-118 { background: #f0fdf4; border-left-color: var(--green); }
.judgment-body .lead {
  display: block;
  margin-bottom: 6px;
  color: #0f172a;
  font-weight: 900;
}
.judgment-body strong {
  color: var(--blue-2);
}
.footer {
  margin-top: 14px;
  color: #64748b;
  font-size: 12px;
  text-align: right;
}
"""


js = r"""
const DATA = __DATA__;

const fmtNum = (v, digits = 0) => Number.isFinite(v) ? v.toLocaleString('zh-CN', { maximumFractionDigits: digits, minimumFractionDigits: digits }) : '-';
const fmtPct = (v, digits = 2) => Number.isFinite(v) ? `${v.toFixed(digits)}%` : '-';
const fmtMoney = (v) => Number.isFinite(v) ? `¥${Math.round(v).toLocaleString('zh-CN')}` : '-';
const delta = (a, b, suffix = '') => {
  if (!Number.isFinite(a) || !Number.isFinite(b)) return '-';
  const d = a - b;
  const text = `${d > 0 ? '+' : ''}${d.toFixed(Math.abs(d) < 10 ? 2 : 0)}${suffix}`;
  return `<span class="${d >= 0 ? 'delta-up' : 'delta-down'}">${text}</span>`;
};
const clamp = (v) => Math.max(0, Math.min(100, Number.isFinite(v) ? v : 0));
const avg = (arr) => {
  const vals = arr.filter(Number.isFinite);
  return vals.length ? vals.reduce((a, b) => a + b, 0) / vals.length : null;
};

function metricClass(value, target, reverse = false) {
  if (!Number.isFinite(value)) return '';
  const ok = reverse ? value <= target : value >= target;
  if (ok) return 'good';
  if (!reverse && value < target * 0.9) return 'risk';
  return 'warn';
}

function renderOverview() {
  const cards = [
    ['116期总转率', '3.37%', '相比W1D7提升0.51%', '', ''],
    ['116期GMV', '¥782,250', '总单数 262.5单', 'good', ''],
    ['116期追单', '147.5单', '追单率 1.89%', 'warn', ''],
    ['月度综合率', '🟡 3.98%', '相比上周提升0.41%', 'warn', 'monthly-focus'],
    ['风险池尾部', '8位', '按综合率升序，关注跳档', 'risk', ''],
  ];
  document.querySelector('#overview').innerHTML = cards.map(([name, value, hint, cls, extra]) => `
    <div class="card metric ${cls} ${extra}">
      <div class="name">${name}</div>
      <div class="value">${value}</div>
      <div class="hint">${hint}</div>
    </div>`).join('');
}

function renderComparison() {
  const a = DATA.periods["114"].total;
  const b = DATA.periods["116"].total;
  const rows = [
    ['总例子/触达', fmtNum(a.examples), fmtNum(b.examples), delta(b.examples, a.examples)],
    ['总单数', fmtNum(a.orders, 1), fmtNum(b.orders, 1), delta(b.orders, a.orders)],
    ['总转率', fmtPct(a.rate), fmtPct(b.rate), delta(b.rate, a.rate, 'pct')],
    ['总GMV', fmtMoney(a.gmv), fmtMoney(b.gmv), delta(b.gmv, a.gmv)],
  ];
  document.querySelector('#comparison').innerHTML = rows.map(r => `
    <tr${r[0] === '总转率' ? ' class="highlight"' : ''}>
      <td>${r[0]}</td><td class="num">${r[1]}</td><td class="num">${r[2]}</td><td class="num">${r[3]}</td>
    </tr>`).join('');
}

function renderTop() {
  const people = [...DATA.month.people];
  const rateTop = people.filter(p => Number.isFinite(p.rate)).sort((a, b) => b.rate - a.rate).slice(0, 8);
  const maxOrders = Math.max(...people.map(p => Number.isFinite(p.orders) ? p.orders : 0));
  const maxGmv = Math.max(...people.map(p => Number.isFinite(p.gmv) ? p.gmv : 0));
  const getExperienceTags = (p) => {
    const tags = [];
    if (Number.isFinite(p.rate) && p.rate >= 4.8 && Number.isFinite(p.orders) && p.orders >= 18) tags.push('高追单');
    if (Number.isFinite(p.gmv) && p.gmv >= maxGmv * 0.9) tags.push('高GMV');
    if (Number.isFinite(p.rate) && p.rate >= 5) tags.push('稳定达标');
    if (Number.isFinite(p.orders) && p.orders >= Math.max(20, maxOrders * 0.9)) tags.push('高产出');
    if (Number.isFinite(p.rate) && p.rate >= 5.2) tags.push('高回访');
    return tags.length ? [...new Set(tags)].slice(0, 2).join(' / ') : '稳定推进';
  };
  document.querySelector('#top-rate').innerHTML = rateTop.map((p, i) => `
    <tr>
      <td>${i + 1}</td><td>${p.name}</td><td>${p.team}</td>
      <td class="num">${fmtPct(p.rate)}</td><td class="num">${fmtNum(p.orders, 1)}</td><td class="num">${fmtMoney(p.gmv)}</td>
      <td><span class="action-tag">${getExperienceTags(p)}</span></td>
    </tr>`).join('');

  const teams = [...DATA.month.teams].filter(t => t.team !== 'D区').sort((a, b) => b.rate - a.rate);
  document.querySelector('#team-rank').innerHTML = teams.map((t, i) => `
    <tr${t.rate < DATA.targets.risk ? ' class="danger"' : ''}>
      <td>${i + 1}</td><td>${t.team}</td><td class="num">${fmtPct(t.rate)}</td>
      <td class="num">${fmtNum(t.orders, 1)}</td><td class="num">${fmtMoney(t.gmv)}</td><td class="num">${fmtNum(t.gap50, 1)}</td>
    </tr>`).join('');
}

function renderRisk() {
  const risks = DATA.month.people
    .filter(p => Number.isFinite(p.rate))
    .sort((a, b) => a.rate - b.rate)
    .slice(0, 8);
  const riskAction = (rate) => {
    if (!Number.isFinite(rate)) return '稳定推进';
    if (rate < 3) return '电话专项追单 + 组长盯防';
    if (rate < 4.5) return '高意向二次触达 + 尾部补齐';
    return '保持追单节奏 + 复制方法';
  };
  const riskClass = (rate) => {
    if (!Number.isFinite(rate)) return '';
    if (rate < 3) return 'risk-low';
    if (rate < 4.5) return 'risk-mid';
    return 'risk-safe';
  };
  const priority = (rate) => {
    if (!Number.isFinite(rate)) return ['P2', 'p2'];
    if (rate < 3) return ['P1', 'p1'];
    return ['P2', 'p2'];
  };
  document.querySelector('#risk').innerHTML = risks.map(p => `
    <tr class="${riskClass(p.rate)}">
      <td>${p.name}</td><td>${p.team}</td><td><span class="priority-badge ${priority(p.rate)[1]}">${priority(p.rate)[0]}</span></td><td class="num">${fmtPct(p.rate)}</td>
      <td class="num gap-num">${fmtNum(p.gap45, 1)}</td><td class="num gap-num">${fmtNum(p.gap50, 1)}</td>
      <td><span class="action-tag">${riskAction(p.rate)}</span></td>
    </tr>`).join('') || `<tr><td colspan="7">暂无风险池人员</td></tr>`;
}

function renderAcceptance118() {
  const data = DATA.acceptance118;
  const total = data.teams.find(t => t.team === '总');
  document.querySelector('#acceptance-summary').innerHTML = [
    ['总进量', `${fmtNum(total.inflow)}例`],
    ['预约人数', `${fmtNum(total.reserveCount)}人`],
    ['预约率', fmtPct(total.reserveRate)],
  ].map(([k, v]) => `
    <div class="acceptance-kpi">
      <div class="k">${k}</div>
      <div class="v">${v}</div>
    </div>`).join('');

  const teamRows = new Map(data.teams.map(t => [t.team, t]));
  const orderedTeams = ['D1', 'D2', 'D3', 'D4'];
  const rows = [];
  orderedTeams.forEach(team => {
    let rank = 1;
    data.people.filter(p => p.team === team && p.name !== '代丹蕾').forEach(p => rows.push({type: 'person', rank: rank++, ...p}));
    const t = teamRows.get(team);
    if (t) rows.push({type: 'team', name: `${team}总`, ...t});
  });
  const extra = data.people.find(p => p.name === '代丹蕾');
  if (extra) rows.push({type: 'person', ...extra});
  rows.push({type: 'total', name: '总', ...total});
  document.querySelector('#acceptance-body').innerHTML = rows.map(r => `
    <tr class="${r.type === 'team' ? 'acceptance-team' : r.type === 'total' ? 'acceptance-total' : ''}">
      <td>${r.type === 'person' ? r.rank || '' : ''}</td>
      <td>${r.name}</td>
      <td>${r.type === 'person' ? r.team : r.team || ''}</td>
      <td class="num">${fmtNum(r.inflow)}</td>
      <td class="num">${fmtPct(r.reserveRate)}</td>
      <td class="num">${fmtNum(r.reserveCount)}</td>
    </tr>`).join('');
}

function renderChaseProgress() {
  const rows = [
    ['周一', 12],
    ['周二', 14],
    ['周三', 4],
    ['周四', 7],
    ['周五', 8],
    ['周六', 6],
  ];
  const max = Math.max(...rows.map(r => r[1]));
  const total = rows.reduce((sum, row) => sum + row[1], 0);
  const mainShare = '52.0';
  document.querySelector('#chase-progress').innerHTML = `
    <div class="chase-kpi">
      <div class="k">本周累计追单</div>
      <div class="v">51单</div>
      <div class="sub">截止周六追单核心成果</div>
    </div>` + rows.map(([day, count]) => `
    <div class="chase-row ${count === max ? 'peak' : ''}">
      <div class="chase-day">${day}</div>
      <div class="chase-bar"><span style="width:${clamp(count / max * 100)}%"></span></div>
      <div class="chase-count">${count}单</div>
    </div>`).join('') + `
    <div class="chase-total">累计：51单｜周一、周二占本周总单量：${mainShare}%</div>`;
}

function renderWeeklyActions() {
  const actions = [
    {
      icon: '🎯',
      title: '追单部分',
      tag: '结果导向',
      items: [
        '迁移电话专项推进',
        '高意向用户二次追单',
        '封班倒计时运营',
        '每晚电话专项固定呼出',
        '追单阶段：每日40通+ / 通时60min+',
        '承接阶段：每日15通+ / 通时30min+',
      ],
    },
    {
      icon: '📥',
      title: '承接部分',
      tag: '承接切换',
      items: [
        '完成118期承接切换',
        '承接回复时效监控',
        '承接质量抽查评分',
        '预约率每日监控提醒',
      ],
    },
    {
      icon: '👥',
      title: '团队赋能',
      tag: '团队赋能',
      items: [
        '每日两轮数据回收',
        '跳档激励与优秀案例同步',
        '物料图支持业务产出',
        '风险人员持续辅导',
      ],
    },
    {
      icon: '📊',
      title: '过程管理',
      tag: '过程管控',
      items: [
        '每日16:00数据回收',
        '每日21:00数据回收',
        '回复质量抽查提醒',
        '预约率日监控优化',
        '低率值人员调整动作',
      ],
    },
  ];
  document.querySelector('#weekly-actions').innerHTML = actions.map(group => `
    <div class="management-card">
      <div class="management-head">
        <div class="management-icon">${group.icon}</div>
        <h3>${group.title}</h3>
      </div>
      <ul class="management-list">
        ${group.items.map(item => `<li>${item}</li>`).join('')}
      </ul>
      <div class="management-tag">${group.tag}</div>
    </div>`).join('');
}

function renderTrafficLights() {
  const rows = [
    ['green', '116期追单', '已累计51单，周末节奏有所恢复'],
    ['green', '118期承接', '周四已启动，承接节奏已拉齐'],
    ['yellow', '月度综合率', '当前3.98%，距离4%即将达成'],
    ['red', '风险池尾部', '仍有8位尾部老师，需要专项盯防'],
  ];
  document.querySelector('#traffic-lights').innerHTML = rows.map(([cls, title, text]) => `
    <div class="traffic-card ${cls}">
      <div class="traffic-title">${title}</div>
      <div class="traffic-text">${text}</div>
    </div>`).join('');
}

function renderSprintGap() {
  const rows = [
    ['blue', '4%目标', '3单', '短期可冲，需优先确保本周追单不断档', '优先从高意向、已到课、已进优惠群未转化用户中补齐'],
    ['orange', '4.5%目标', '58单', '月度核心目标，需要尾部老师同步补齐', '组内重心转移于单期绩效，绩效结算前全员保持电话呼出频率'],
    ['red', '5%目标', '114单', '达成难度较高，需要尾部老师补齐差值', '继续压实电话执行、群发效果外化、618倒计时促单'],
  ];
  document.querySelector('#sprint-gap').innerHTML = rows.map(([cls, target, gap, judge, move]) => `
    <div class="gap-card ${cls}">
      <div class="target">${target}</div>
      <div class="gap-value">还差${gap}</div>
      <div class="judge"><b>判断</b><span>${judge}</span></div>
      <div class="move"><b>动作</b><span>${move}</span></div>
    </div>`).join('');
}

function renderForecast() {
  const rows = [
    ['green', '4%目标', '🟢 可达成', '仅差3单，优先补齐高意向用户'],
    ['yellow', '4.5%目标', '🟡 重点推进', '仍差58单，需要尾部老师同步补齐'],
    ['red', '5%目标', '🔴 高难挑战', '仍差114单，需要116追单+118承接双线爆发'],
  ];
  document.querySelector('#forecast').innerHTML = rows.map(([cls, goal, status, judge]) => `
    <div class="forecast-card ${cls}">
      <div class="goal">${goal}</div>
      <div class="status">${status}</div>
      <div class="forecast-judge">${judge}</div>
    </div>`).join('');
}

function renderBattleMap() {
  document.querySelector('#battle-map').innerHTML = [
    ['动作1｜118期承接', '目标：提升首轮回访效率<br>重点：快速触达、直播预约、直播提醒'],
    ['动作2｜风险池收缩', '目标：减少尾部老师数量<br>重点：组长盯防、电话专项组'],
    ['动作3｜116期尾部补齐', '目标：缩小综合率差距<br>重点：高意向用户二次触达'],
    ['动作4｜月末冲刺', '目标：冲击4%，争取4.5%<br>重点：116追单、118承接、高意向转化'],
  ].map(([title, body]) => `<div class="action"><h3>${title}</h3><p>${body}</p></div>`).join('');
}

renderOverview();
renderSprintGap();
renderForecast();
renderChaseProgress();
renderWeeklyActions();
renderTop();
renderRisk();
renderAcceptance118();
renderBattleMap();
"""


html_doc = f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>教辅线D区6.22周周报</title>
  <style>{css}</style>
</head>
<body>
  <main class="dashboard">
    <section class="hero">
      <div class="hero-main">
        <div class="eyebrow">114期、116期追单+118期承接启动</div>
        <h1>教辅线D区6.22周周报</h1>
        <div class="core-conclusion">
          <div class="title">本周核心结论</div>
          <p>本周累计追单<strong>51单</strong>（截止6.27 24点），118期承接已于周四正式启动。</p>
          <p>当前月度综合率<strong>3.98%</strong>，距离4%目标即将达成；6月总例子<strong>11145例</strong>，总单数<strong>443.4单</strong>，总GMV<strong>1,321,332</strong>，后续重点转向118期承接效率和尾部补齐。</p>
        </div>
        <div class="month-status">
          <div class="status-cell"><div class="k">本月目标</div><div class="v">5%</div></div>
          <div class="status-cell focus-cell"><div class="k">本月达成</div><div class="v">3.98%</div></div>
          <div class="status-cell"><div class="k">目标完成率</div><div class="v">79.6%</div></div>
          <div class="status-cell"><div class="k">时间进度</div><div class="v">86.7%</div></div>
        </div>
        <div class="conclusion">
          <strong>本周核心围绕116期追单推进</strong>，周一至周六累计追单51单，其中周一12单、周二14单、周三4单、周四7单、周五8单、周六6单；同时<strong>118期承接</strong>从周四开始启动。当前重点为：116期尾部继续补齐、118期接量后快速回访、618活动倒计时配合转化。
        </div>
        <div class="gap-summary">当前月度综合率3.98%，距离4%目标即将达成；下周重点关注小组档位、个人排名和118期承接转化。</div>
        <div class="hero-row">
          <span class="tag focus">本周重点：116期追单 + 118期承接启动</span>
          <span class="tag">114期数据｜人均：140</span>
          <span class="tag">116期数据｜人均：300</span>
          <span class="tag">目标综合率 5%</span>
          <span class="tag">风险线 4.5%</span>
        </div>
      </div>
      <aside class="hero-side">
        <div class="label">本周追单数</div>
        <div class="big" id="hero-rate">51单</div>
        <div class="hero-divider"></div>
        <div class="deadline-box">
          <div class="k">绩效结算</div>
          <div class="v">剩余2天</div>
        </div>
      </aside>
    </section>

    <section id="overview" class="grid overview"></section>

    <section class="card section sprint-card">
      <div class="section-title"><h2>6月冲刺缺口看板</h2><span class="note">4%必达 · 4.5%防线 · 5%冲刺</span></div>
      <div id="sprint-gap" class="grid gap-grid"></div>
      <div class="section-title"><h2>月度目标预测</h2><span class="note">目标优先级判断</span></div>
      <div id="forecast" class="grid forecast-grid"></div>
    </section>

    <section class="grid two-col">
      <div class="card section">
        <div class="section-title">
          <h2>118期承接数据</h2>
          <span class="note">P2/P3进量 · 预约转化</span>
        </div>
        <div id="acceptance-summary" class="acceptance-summary"></div>
        <div class="acceptance-table-wrap">
          <table class="compact">
            <colgroup>
              <col style="width:34px"><col style="width:64px"><col style="width:42px">
              <col style="width:68px"><col style="width:72px"><col style="width:72px">
            </colgroup>
            <thead><tr><th>#</th><th>姓名</th><th>组</th><th class="num">进量</th><th class="num">预约率</th><th class="num">预约人数</th></tr></thead>
            <tbody id="acceptance-body"></tbody>
          </table>
        </div>
      </div>
      <div class="card section">
        <div class="section-title"><h2>本周追单进度</h2><span class="note">周二为峰值</span></div>
        <div id="chase-progress" class="chase-list"></div>
        <div class="manager-note">周一、周二累计26单；周五、周六累计14单，追单节奏在周末有所恢复。</div>
      </div>
    </section>

    <section class="management-shell">
      <div class="card section management-section">
        <div class="section-title"><h2>本周重点管理动作</h2><span class="note">追单冲刺 × 承接切换 × 团队运营</span></div>
        <div id="weekly-actions" class="management-grid"></div>
      </div>
    </section>

    <section class="grid three-col">
      <div class="card section">
        <div class="section-title"><h2>团队TOP榜</h2><span class="note">按6月综合率排序</span></div>
        <table class="compact action-table">
          <colgroup>
            <col style="width:34px"><col style="width:72px"><col style="width:44px">
            <col style="width:68px"><col style="width:52px"><col style="width:82px"><col style="width:96px">
          </colgroup>
          <thead><tr><th style="width:42px">#</th><th>姓名</th><th>组</th><th class="num">综合率</th><th class="num">单数</th><th class="num">GMV</th><th>经验标签</th></tr></thead>
          <tbody id="top-rate"></tbody>
        </table>
      </div>
      <div class="card section">
        <div class="section-title"><h2>风险池行动方案（尾部8位）</h2><span class="note">尾部老师 · 动作到人</span></div>
        <table class="compact action-table">
          <colgroup>
            <col style="width:54px"><col style="width:34px"><col style="width:46px"><col style="width:64px">
            <col style="width:58px"><col style="width:58px"><col style="width:124px">
          </colgroup>
          <thead><tr><th>姓名</th><th>小组</th><th>优先级</th><th class="num">当前综合率</th><th class="num">距4.5%</th><th class="num">距5%</th><th>下步动作</th></tr></thead>
          <tbody id="risk"></tbody>
        </table>
      </div>
      <div class="card section">
        <div class="section-title"><h2>小组排名</h2><span class="note">D区内部看板</span></div>
        <table class="compact">
          <colgroup>
            <col style="width:30px"><col style="width:46px"><col style="width:64px">
            <col style="width:52px"><col style="width:86px"><col style="width:52px">
          </colgroup>
          <thead><tr><th style="width:42px">#</th><th>小组</th><th class="num">综合率</th><th class="num">单数</th><th class="num">GMV</th><th class="num">距5%</th></tr></thead>
          <tbody id="team-rank"></tbody>
        </table>
      </div>
    </section>

    <section class="grid plan-col">
      <div class="card section">
        <div class="section-title"><h2>本周其他事项</h2><span class="note">质检规则 · 区域协作</span></div>
        <div class="matter-grid">
          <div class="matter-card">
            <div class="matter-icon">📋</div>
            <div>
              <h3>质检新规解读</h3>
              <p class="matter-text">8:00-21:00进量消息需15分钟内回复；午休及晚饭时间不纳入质检。</p>
            </div>
          </div>
          <div class="matter-card">
            <div class="matter-icon">🤝</div>
            <div>
              <h3>A区协作沟通</h3>
              <p class="matter-text">已沟通118期承接时间；周末执行匀量承接；保障承接节奏稳定。</p>
            </div>
          </div>
          <div class="matter-card">
            <div class="matter-icon">👤</div>
            <div>
              <h3>人员离职沟通</h3>
              <p class="matter-text">已完成离职沟通；双方协商118期销转结束后完成工作交接。</p>
            </div>
          </div>
          <div class="matter-card">
            <div class="matter-icon">🕘</div>
            <div>
              <h3>周末加班承接追单</h3>
              <p class="matter-text">周末保持承接节奏，配合116期尾部追单与118期新量回访。</p>
            </div>
          </div>
        </div>
      </div>
      <div class="card section plan-section">
        <div class="section-title"><h2>🎯 下周重点计划</h2><span class="note">目标导向 · 动作收敛</span></div>
        <div id="battle-map" class="action-map"></div>
      </div>
    </section>

    <section class="card section judgment">
      <div class="section-title"><h2>📈 本周关键发现</h2><span class="note">两条核心经营发现</span></div>
      <div class="judgment-body">
        <p class="analysis-116"><span class="lead">116期追单分析</span>本周116期累计追单<strong>51单</strong>（截止周六），其中周一、周二累计<strong>26单</strong>，周五、周六累计<strong>14单</strong>，追单节奏在周末有所恢复。周三追单产出出现回落，主要原因是前期高意向用户已集中转化、团队开始切换118期承接、追单资源逐步消耗。后续重点应从广撒网转向<strong>高意向用户二次触达</strong>与电话追单。</p>
        <p class="analysis-118"><span class="lead">118期承接分析</span>118期截止周六P2/P3累计进量达到<strong>7571例</strong>，预约人数<strong>4303人</strong>，整体预约率<strong>56.84%</strong>。当前团队核心压力已经从“追单转化”转向“承接效率提升”。下阶段优先保障接量后首轮回访、直播预约、直播提醒，减少高意向用户流失。</p>
      </div>
    </section>

    <div class="footer">数据源：114期、116期、小组数据 CSV · 生成日期：2026-06-27 · 空值/异常值显示为“-”</div>
  </main>
  <script>{js.replace("__DATA__", json.dumps(data, ensure_ascii=False))}</script>
</body>
</html>
"""


OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(html_doc, encoding="utf-8")
print(OUT)

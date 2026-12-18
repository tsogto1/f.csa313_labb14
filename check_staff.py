#!/usr/bin/env python3
"""
Лаб 14, Ажил 5: өгөгдлийн чанарын дүрэмд суурилсан шалгалт.

Ажиллуулах:  python3 check_staff.py staff.csv units.csv
Спецификаци: DATA_DICTIONARY.md

Функц бүр [(мөрийн_дугаар, шалтгаан), ...] жагсаалт буцаана.
Шалтгаан нь богино дүрмийн код байна (жишээ: "U1" эсвэл "U1 яг ижил мөр").
Нэг мөр нэг хэмжүүрт хэд хэдэн шалтгаантай байж болно. ДҮГНЭЛТ хэсэгт мөрийг
нэг л удаа тоолно.

Зөвхөн Python стандарт сан хэрэглэхэд хангалттай (csv, re, datetime, collections).
"""
import csv
import re
import sys
from collections import Counter
from datetime import date

AS_OF = date(2026, 9, 1)


def load(path):
    """CSV-г [(мөрийн_дугаар, dict), ...] болгоно. Толгой = 1-р мөр."""
    with open(path, encoding="utf-8", newline="") as f:
        return [(n, r) for n, r in enumerate(csv.DictReader(f), start=2)]


# ------------------------------------------------------------------ Uniqueness
def check_uniqueness(rows):
    """Жишээ болгож U1-ийг бичиж өгсөн. U2-ийг (staff_id зөрчил) ТА нэм."""
    found = []
    seen = set()
    owner = {}  # staff_id -> (анх гарсан мөр, овог, нэр)
    for n, r in rows:
        key = tuple(r.values())
        sid = r["staff_id"]
        person = (r["lastname"], r["firstname"])
        if key in seen:
            found.append((n, "U1 яг ижил мөр"))
        elif sid in owner and owner[sid][1:] != person:
            # U2: нэг staff_id өөр овог/нэртэй хүнд олгогдсон -> доод мөр нь зөрчил
            found.append((n, f"U2 {sid} өөр хүнд давхар (анх мөр {owner[sid][0]})"))
        seen.add(key)
        owner.setdefault(sid, (n,) + person)
    return found


# ------------------------------------------------------------------ Completeness
REQUIRED = ["staff_id", "lastname", "firstname", "unit_id", "unit_name", "job_title",
            "education", "email", "hire_date", "updated_at"]
OPTIONAL = ["ext_phone", "room"]


def is_placeholder(raw):
    """C1/C2: хоосон, зөвхөн зай, '-', '0', 'мэдээлэл байхгүй' (латин v -> ү)."""
    v = raw.strip().lower().replace("v", "ү")
    return v in ("", "-", "0", "мэдээлэл байхгүй")


def skip(r, col):
    """V0/S0/A0/T0: Completeness-д орсон эсвэл сонголттой талбарын жинхэнэ хоосон утга."""
    return (col in OPTIONAL and r[col] == "") or is_placeholder(r[col])


def check_completeness(rows):
    found = []
    for n, r in rows:
        for col in REQUIRED:
            if r[col].strip() == "":
                found.append((n, f"C1 {col} хоосон"))
            elif is_placeholder(r[col]):
                found.append((n, f"C2 {col} орлуулагч утга {r[col]!r}"))
        for col in OPTIONAL:
            if r[col] != "" and is_placeholder(r[col]):
                found.append((n, f"C2 {col} орлуулагч утга {r[col]!r}"))
    return found


# ------------------------------------------------------------------ Validity
RE_ID = re.compile(r"^S\d{5}$")
RE_EMAIL = re.compile(r"^[^@\s,;]+@[^@\s,;.]+(\.[^@\s,;.]+)+$")
RE_PHONE = re.compile(r"^\d{4}$")
RE_ROOM = re.compile(r"^\d{3}[а-яёөү]?$")
RE_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def parse_date(v):
    """Зөв бол date, буруу бол None."""
    if not RE_DATE.match(v):
        return None
    try:
        return date.fromisoformat(v)
    except ValueError:
        return None


def check_validity(rows):
    found = []
    for n, r in rows:
        if not skip(r, "staff_id") and not RE_ID.match(r["staff_id"].strip()):
            found.append((n, "V1 staff_id формат"))
        for col in ("lastname", "firstname"):
            # V2: кирилл, "-", латин (S1), зай (S2)-аас бусад тэмдэгт -> тоо, цэг г.м.
            if not skip(r, col) and re.search(r"[^А-Яа-яЁёӨөҮүA-Za-z\s-]", r[col]):
                found.append((n, f"V2 {col} зөвшөөрөгдөөгүй тэмдэгт {r[col]!r}"))
        if not skip(r, "email"):
            v = r["email"].strip()
            parts = [x for x in re.split(r"[,;\s]+", v) if x]
            if len(parts) > 1 and sum("@" in x for x in parts) > 1:
                found.append((n, "V3 нэг нүдэнд олон email"))
            elif not RE_EMAIL.match(v):
                found.append((n, "V3 email формат"))
        if not skip(r, "ext_phone") and not RE_PHONE.match(r["ext_phone"].strip()):
            found.append((n, "V4 ext_phone 4 орон биш"))
        if not skip(r, "room") and not RE_ROOM.match(r["room"].strip()):
            found.append((n, "V5 room формат"))
        if not skip(r, "hire_date"):
            d = parse_date(r["hire_date"].strip())
            if d is None:
                found.append((n, "V6 hire_date формат/календарь"))
            elif d > AS_OF:
                found.append((n, "V6 hire_date as-of-оос хойш"))
        if not skip(r, "updated_at") and parse_date(r["updated_at"].strip()) is None:
            found.append((n, "V7 updated_at формат/календарь"))
    return found


# ------------------------------------------------------------------ Consistency
EDUCATION = {"Бакалавр", "Магистр", "Доктор"}
JOB_TITLES = {"Профессор", "Дэд профессор", "Ахлах багш", "Багш", "Туслах багш", "Мэргэжилтэн",
              "Ахлах мэргэжилтэн", "Нягтлан бодогч", "Номын санч", "Инженер", "Менежер"}


def check_consistency(rows):
    found = []
    for n, r in rows:
        for col in ("lastname", "firstname"):
            if not skip(r, col) and re.search(r"[A-Za-z]", r[col]):
                found.append((n, f"S1 {col} латин үсэг {r[col]!r}"))
        for col in r:
            if skip(r, col):
                continue
            v = r[col]
            inner = " " in v.strip() if col in ("lastname", "firstname") else "  " in v
            if v != v.strip() or inner:
                found.append((n, f"S2 {col} илүү зай {v!r}"))
        if not skip(r, "education") and r["education"] not in EDUCATION:
            found.append((n, f"S3 education {r['education']!r}"))
        if not skip(r, "job_title") and r["job_title"] not in JOB_TITLES:
            found.append((n, f"S4 job_title {r['job_title']!r}"))
    return found


# ------------------------------------------------------------------ Accuracy
def check_accuracy(rows, units):
    found = []
    for n, r in rows:
        if skip(r, "unit_id"):
            continue
        uid = r["unit_id"].strip()
        if uid not in units:
            found.append((n, f"A1 {uid} лавлахад байхгүй"))
        elif not skip(r, "unit_name") and r["unit_name"].strip() != units[uid]:
            found.append((n, f"A2 {uid} нэр зөрүүтэй {r['unit_name']!r}"))
    return found


# ------------------------------------------------------------------ Timeliness
STALE_BEFORE = date(2024, 9, 1)


def check_timeliness(rows):
    found = []
    for n, r in rows:
        if skip(r, "updated_at"):
            continue
        d = parse_date(r["updated_at"].strip())
        if d is not None and d < STALE_BEFORE:
            found.append((n, f"T1 хуучирсан {d}"))
    return found


# ------------------------------------------------------------------ De-identification
def k_anonymity(rows, qi=("unit_id", "job_title", "education")):
    """Хагас таниулагч (qi) хослол нь ГАНЦХАН мөрт таарч буй (k=1) мөрийн дугаарууд."""
    combo = {n: tuple(r[c] for c in qi) for n, r in rows}   # 1. мөр бүрийн хослол
    counts = Counter(combo.values())                        # 2. хослол бүрийн давтамж
    return [n for n, key in combo.items() if counts[key] == 1]   # 3-4. k=1 мөрүүд


# ======================================================== өөрчлөх шаардлагагүй
DIMENSIONS = [
    ("Uniqueness", check_uniqueness), ("Completeness", check_completeness),
    ("Validity", check_validity), ("Consistency", check_consistency),
    ("Accuracy", check_accuracy), ("Timeliness", check_timeliness),
]


def run(staff_path, units_path):
    rows = load(staff_path)
    units = {r["unit_id"]: r["unit_name"] for _, r in load(units_path)}
    total, summary = len(rows), {}
    for dim, fn in DIMENSIONS:
        found = fn(rows, units) if dim == "Accuracy" else fn(rows)
        print(f"\n== {dim} ==")
        for n, why in found:
            print(f"  Мөр {n}: {why}")
        summary[dim] = len({n for n, _ in found})
    print(f"\nДҮГНЭЛТ (нийт {total} мөр)")
    print(f"{'Хэмжүүр':<14}{'Зөрчилтэй мөр':>15}{'Оноо':>9}")
    for dim, _ in DIMENSIONS:
        b = summary[dim]
        print(f"{dim:<14}{b:>15}{100 * (total - b) / total:>8.1f}%")
    print(f"\nk-anonymity (unit_id, job_title, education): ганц таарах (k=1) мөр — {len(k_anonymity(rows))}")
    return summary


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Хэрэглээ: python3 check_staff.py staff.csv units.csv")
    run(sys.argv[1], sys.argv[2])
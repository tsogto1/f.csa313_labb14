import csv
import sys
import re

filename = sys.argv[1]

with open(filename, encoding="utf-8-sig", newline="") as file:
    reader = csv.DictReader(file)
    rows = list(reader)

print("Нийт мөр:", len(rows))

# 1. Мөрийн тоо шалгах
if len(rows) != 20:
    print(f"Алдаа: 20 мөр байх ёстой, {len(rows)} мөр байна.")

# 2. Хоосон талбар шалгах
for line_number, row in enumerate(rows, start=2):
    for field in ["name", "email", "age", "country", "role"]:
        if not (row.get(field) or "").strip():
            print(f"Мөр {line_number}: {field} талбар хоосон")

# 3. И-мэйлийн давхардал шалгах
seen_emails = {}

for line_number, row in enumerate(rows, start=2):
    email = (row.get("email") or "").strip()

    if email:
        if email in seen_emails:
            print(f"Мөр {seen_emails[email]}, {line_number}: {email} давхардсан")
        else:
            seen_emails[email] = line_number

    # 4. И-мэйлийн формат шалгах
    if email and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        print(f"Мөр {line_number}: {email} и-мэйлийн формат буруу")

    # 5. Насны муж шалгах
    age = (row.get("age") or "").strip()

    if age:
        try:
            age = int(age)

            if not 0 < age < 120:
                print(f"Мөр {line_number}: age={age} — мужаас гадуур")

        except ValueError:
            print(f"Мөр {line_number}: age={age} — бүхэл тоо биш")
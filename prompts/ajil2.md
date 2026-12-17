# Ажил 2. AI ашиглан нэгжийн тест үүсгэх

## 1. AI-ийн мэдээлэл

- AI туслах: ChatGPT
- Загвар: 6.2 Sol
- Огноо: 2026-12-18

## 2. AI-д өгсөн prompt

Чи туршлагатай QA инженер.

Доорх validators.py файлын docstring-д тодорхойлсон
бизнесийн шаардлагад үндэслэн pytest нэгжийн тест бич.

Шаардлага:
- is_valid_email() болон password_strength() функцүүдийг хамруулах.
- Эерэг, сөрөг болон хилийн утгын тестүүд бичих.
- pytest.mark.parametrize ашиглах.
- Код спецификациас зөрвөл тестийг СПЕЦИФИКАЦИЙН дагуу бичих.
- Одоогийн кодын алдаатай ажиллагааг зөв гэж үзэхгүй байх.
- Тодорхойгүй шаардлагыг тусад нь тэмдэглэх.
- validators.py файлыг засахгүй байх.
- Тестүүдийг tests_ai/test_validators.py файлд шууд
  ашиглах боломжтой байдлаар гаргах.

## 3. validators.py файлын анхны код

```python
"""
Лаб 14, Ажил 2-ын бай модуль.

СПЕЦИФИКАЦИ (бизнесийн шаардлага):
  is_valid_email(email):
    1. '@' тэмдэгт яг НЭГ байх ёстой.
    2. '@'-ийн ДАРААХ хэсэгт дор хаяж нэг '.' байх ёстой (домэйн: b.co г.м).
    3. '@'-ийн өмнөх хэсэг хоосон биш байх ёстой.
    4. test.com домэйныг (дотоод тестийн домэйн тул) хүлээж авахгүй.
    Бүгд биелвэл True, эс бөгөөс False.

  password_strength(pw):
    'weak'   — урт < 8
    'medium' — урт >= 8, гэхдээ тоо ЭСВЭЛ үсэг дутуу
    'strong' — урт >= 8, дор хаяж нэг тоо БА нэг үсэгтэй

АНХААР: Хэрэгжүүлэлт спецификациас зөрсөн байж болно —
AI-гаар тест бичүүлээд аль нь буруугаа олох нь таны ажил.
"""


def is_valid_email(email):
    if "@" not in email:
        return False
    if email.endswith("@test.com"):
        return False
    return True


def password_strength(pw):
    if len(pw) < 8:
        return "weak"
    has_digit = any(c.isdigit() for c in pw)
    has_alpha = any(c.isalpha() for c in pw)
    if has_digit and has_alpha:
        return "strong"
    return "medium"
```

## 4. AI-ийн үүсгэсэн pytest код

```python
import pytest
from validators import is_valid_email, password_strength


@pytest.mark.parametrize(
    "email, expected",
    [
        # Эерэг тестүүд
        ("user@gmail.com", True),
        ("user.name@example.com", True),
        ("user@sub.example.com", True),

        # Сөрөг тестүүд
        ("usergmail.com", False),
        ("user@@gmail.com", False),
        ("user@gmail@com", False),
        ("user@gmailcom", False),
        ("user.name@gmailcom", False),
        ("@gmail.com", False),
        ("user@test.com", False),

        # Хилийн утгын тестүүд
        ("a@b.co", True),
        ("", False),
        ("@", False),
        ("a@", False),
        ("a@b", False),
    ],
)
def test_is_valid_email(email, expected):
    assert is_valid_email(email) == expected


@pytest.mark.parametrize(
    "password, expected",
    [
        # Эерэг тестүүд
        ("password123", "strong"),
        ("12345678", "medium"),
        ("abcdefgh", "medium"),
        ("!@#$%^&*", "medium"),
        ("abc123!@", "strong"),

        # Сөрөг тестүүд
        ("abc1", "weak"),
        ("abcdefg", "weak"),
        ("1234567", "weak"),

        # Хилийн утгын тестүүд
        ("", "weak"),
        ("a", "weak"),
        ("abc1234", "weak"),       # 7 тэмдэгт
        ("abc12345", "strong"),    # 8 тэмдэгт
        ("abc123456", "strong"),   # 9 тэмдэгт
        ("abcdefg1", "strong"),    # Яг нэг тоотой
        ("1234567a", "strong"),    # Яг нэг үсэгтэй
    ],
)
def test_password_strength(password, expected):
    assert password_strength(password) == expected
```

## 5. AI-ийн тодорхойлсон тодорхойгүй шаардлагууд

Дараах нөхцөлүүдийг спецификацид нарийвчлан тодорхойлоогүй тул
AI тестэд зориуд оруулаагүй.

- `user@TEST.COM` — Домэйн том, жижиг үсэг ялгах уу?
- `user@sub.test.com` — test.com-ийн дэд домэйныг хориглох уу?
- `user name@gmail.com` — И-мэйл хаягт хоосон зай зөвшөөрөх үү?
- `user@.` — Домэйны бүтцийг нэмэлтээр шалгах уу?
- `None`, `12345` — String биш оролтыг хэрхэн боловсруулах вэ?
- `абвгдеж1` — Нууц үгэнд Unicode үсэг зөвшөөрөх үү?
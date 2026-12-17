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
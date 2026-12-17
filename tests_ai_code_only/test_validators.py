import pytest

from tests_ai_code_only.original_validators import (
    is_valid_email,
    password_strength,
)


@pytest.mark.parametrize(
    "email, expected",
    [
        ("user@gmail.com", True),
        ("admin@example.org", True),
        ("user+123@mail.com", True),
        ("usergmail.com", False),
        ("user@test.com", False),
        ("", False),
        ("@", True),
        ("user@", True),
        ("@gmail.com", True),
        ("user@@gmail.com", True),
        ("user@gmail", True),
        ("@test.com", False),
    ],
)
def test_is_valid_email(email, expected):
    assert is_valid_email(email) == expected


@pytest.mark.parametrize(
    "pw, expected",
    [
        ("Password123", "strong"),
        ("abcdefg1", "strong"),
        ("1234567a", "strong"),
        ("abcdefgh", "medium"),
        ("12345678", "medium"),
        ("!@#$%^&*", "medium"),
        ("abcdefg!", "medium"),
        ("1234567!", "medium"),
        ("abc1234", "weak"),
        ("abc123", "weak"),
        ("a", "weak"),
        ("", "weak"),
        ("abcdefghi", "medium"),
        ("abcdefg12", "strong"),
        ("Abc123!@", "strong"),
    ],
)
def test_password_strength(pw, expected):
    assert password_strength(pw) == expected
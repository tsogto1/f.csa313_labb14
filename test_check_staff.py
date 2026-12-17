"""
Дүрэм бол КОД — тиймээс дүрмийг ч тестлэнэ (Лекц 8).
Хэмжүүр бүрд дор хаяж: нэг "зөрчил олох ёстой" тест, нэг "цэвэр мөрийг
зөрчил гэж тоолохгүй" тест бич (false positive-оос сэргийлнэ).

Ажиллуулах:  pytest -v
"""
import pytest

from check_staff import (check_uniqueness, check_completeness, check_validity,
                         check_consistency, check_accuracy, check_timeliness)


def row(**kw):
    """Толины бүх дүрмийг хангасан ЦЭВЭР мөр. Шаардлагатай талбараа kw-ээр дар."""
    base = {
        "staff_id": "S10001", "lastname": "Бат", "firstname": "Болд",
        "unit_id": "U01", "unit_name": "Компьютерийн ухааны тэнхим",
        "job_title": "Багш", "education": "Магистр",
        "email": "bold.b@example.edu", "ext_phone": "1234", "room": "304",
        "hire_date": "2015-09-01", "updated_at": "2026-03-01",
    }
    base.update(kw)
    return base


def rows_of(*dicts):
    return [(n, d) for n, d in enumerate(dicts, start=2)]


def test_u1_exact_duplicate_is_found():
    rows = rows_of(row(), row())
    assert [n for n, _ in check_uniqueness(rows)] == [3]


def test_u1_clean_rows_have_no_duplicates():
    rows = rows_of(row(), row(staff_id="S10002", firstname="Сүх", email="sukh.b@example.edu"))
    assert check_uniqueness(rows) == []

# TODO: U2 болон бусад 5 хэмжүүрийн тестүүд


def test_u2_same_id_different_person_is_found():
    # Ижил staff_id, өөр нэр -> доод (3-р) мөр U2 зөрчил
    rows = rows_of(row(), row(firstname="Сүх"))
    found = check_uniqueness(rows)
    assert [n for n, _ in found] == [3]
    assert found[0][1].startswith("U2")


def test_u2_same_id_same_person_is_not_violation():
    # Ижил staff_id, ижил хүн, зөвхөн email өөр -> U2 биш (толинд заагаагүй)
    rows = rows_of(row(), row(email="bold.b2@example.edu"))
    assert check_uniqueness(rows) == []


# ------------------------------------------------------------------ Completeness
def test_c1_required_email_empty_is_found():
    rows = rows_of(row(email=""))
    found = check_completeness(rows)
    assert [n for n, _ in found] == [2]
    assert found[0][1].startswith("C1")


def test_c2_ext_phone_placeholder_is_found():
    rows = rows_of(row(ext_phone="0"))
    found = check_completeness(rows)
    assert [n for n, _ in found] == [2]
    assert found[0][1].startswith("C2")


def test_c2_room_misspelled_placeholder_is_found():
    # кирилл "ү"-гийн оронд латин "v"
    rows = rows_of(row(room="мэдээлэл байхгvй"))
    found = check_completeness(rows)
    assert [n for n, _ in found] == [2]
    assert found[0][1].startswith("C2")


def test_c_clean_row_has_no_violation():
    assert check_completeness(rows_of(row())) == []


def test_c_optional_fields_truly_empty_are_allowed():
    # ext_phone, room заавал биш -> жинхэнэ хоосон утга зөрчил биш
    assert check_completeness(rows_of(row(ext_phone="", room=""))) == []


# ------------------------------------------------------------------ Validity
@pytest.mark.parametrize("field, value, code", [
    ("staff_id", "S1001", "V1"),                                  # 4 орон
    ("email", "bold.b.example.edu", "V3"),                        # @ байхгүй
    ("email", "bold.b@example.edu; info@example.edu", "V3"),      # нэг нүдэнд олон
    ("ext_phone", "123", "V4"),                                   # 3 орон
    ("room", "304a", "V5"),                                       # латин a
    ("hire_date", "2025-02-30", "V6"),                            # календарт байхгүй
    ("hire_date", "2026-09-02", "V6"),                            # as-of-оос 1 өдрийн дараа
    ("updated_at", "2026/03/01", "V7"),                           # формат буруу
])
def test_v_invalid_value_is_found(field, value, code):
    found = check_validity(rows_of(row(**{field: value})))
    assert [n for n, _ in found] == [2]
    assert found[0][1].startswith(code)


@pytest.mark.parametrize("field, value", [
    ("firstname", "Бат1"),       # тоо
    ("firstname", "Бат."),       # цэг
    ("lastname", "Бат_Болд"),    # доогуур зураас
])
def test_v2_name_with_disallowed_character_is_found(field, value):
    found = check_validity(rows_of(row(**{field: value})))
    assert [n for n, _ in found] == [2]
    assert found[0][1].startswith("V2")


@pytest.mark.parametrize("field, value", [
    ("firstname", "Бат-Болд"),   # зураас зөвшөөрнө
    ("firstname", "Жaргал"),     # латин -> S1, Validity-д давхар биш
    ("lastname", " Сүх"),        # зай -> S2, Validity-д давхар биш
])
def test_v2_allowed_or_other_dimension_is_not_found(field, value):
    assert check_validity(rows_of(row(**{field: value}))) == []


def test_v6_hire_date_on_as_of_is_valid():
    # Хилийн утга: as-of өдөр өөрөө зөвшөөрөгдөнө
    assert check_validity(rows_of(row(hire_date="2026-09-01"))) == []


def test_v0_placeholders_are_not_double_counted():
    # Completeness-д тоологдсон утгыг Validity дахин тоолохгүй
    rows = rows_of(row(email="", ext_phone="0", room="мэдээлэл байхгvй"))
    assert check_validity(rows) == []


def test_v_clean_row_has_no_violation():
    assert check_validity(rows_of(row())) == []


# ------------------------------------------------------------------ Consistency
@pytest.mark.parametrize("field, value, code", [
    ("firstname", "Жaргал", "S1"),          # кирилл "а"-гийн оронд латин "a"
    ("lastname", " Сүх", "S2"),             # эхэнд зай
    ("firstname", "Бат ", "S2"),            # төгсгөлд зай
    ("education", "Master", "S3"),
    ("education", "магистр", "S3"),
    ("job_title", "Жолооч", "S4"),          # жагсаалтад байхгүй
])
def test_s_inconsistent_value_is_found(field, value, code):
    found = check_consistency(rows_of(row(**{field: value})))
    assert [n for n, _ in found] == [2]
    assert found[0][1].startswith(code)


def test_s2_s3_one_cell_two_reasons_one_row():
    # "Магистр " -> S2 (зай) ба S3 (яг бичлэг биш), гэхдээ нэг л мөр
    found = check_consistency(rows_of(row(education="Магистр ")))
    assert sorted(why[:2] for _, why in found) == ["S2", "S3"]
    assert {n for n, _ in found} == {2}


def test_s0_placeholders_are_not_double_counted():
    # Completeness-д тоологдсон утгыг Consistency дахин тоолохгүй
    rows = rows_of(row(email="", room=" ", ext_phone="0"))
    assert check_consistency(rows) == []


def test_s_clean_row_has_no_violation():
    assert check_consistency(rows_of(row())) == []


# ------------------------------------------------------------------ Accuracy
UNITS = {
    "U01": "Компьютерийн ухааны тэнхим",
    "U02": "Программ хангамжийн тэнхим",
}


def test_a1_unknown_unit_id_is_found_without_a2():
    # Лавлахад байхгүй ID -> зөвхөн A1, нэрийг тулгах юм алга тул A2 давхар гарахгүй
    found = check_accuracy(rows_of(row(unit_id="U99", unit_name="Тодорхойгүй алба")), UNITS)
    assert [n for n, _ in found] == [2]
    assert found[0][1].startswith("A1")


def test_a2_unit_name_mismatch_is_found():
    # ID зөв, нэр нь өөр нэгжийнх
    found = check_accuracy(rows_of(row(unit_id="U01", unit_name="Программ хангамжийн тэнхим")), UNITS)
    assert [n for n, _ in found] == [2]
    assert found[0][1].startswith("A2")


@pytest.mark.parametrize("field, value", [
    ("unit_id", ""),                        # Completeness (C1)
    ("unit_name", "мэдээлэл байхгүй"),      # Completeness (C2)
])
def test_a0_placeholders_are_not_double_counted(field, value):
    assert check_accuracy(rows_of(row(**{field: value})), UNITS) == []


def test_a_clean_row_matches_reference():
    assert check_accuracy(rows_of(row()), UNITS) == []


# ------------------------------------------------------------------ Timeliness
def test_t1_one_day_before_boundary_is_stale():
    # 2024-08-31 < 2024-09-01 -> хуучирсан
    found = check_timeliness(rows_of(row(updated_at="2024-08-31")))
    assert [n for n, _ in found] == [2]
    assert found[0][1].startswith("T1")


@pytest.mark.parametrize("updated_at", ["2024-09-01", "2024-09-02"])
def test_t1_on_or_after_boundary_is_not_stale(updated_at):
    # Толинд "< 2024-09-01" гэж заасан тул хилийн өдөр өөрөө хуучираагүй
    assert check_timeliness(rows_of(row(updated_at=updated_at))) == []


@pytest.mark.parametrize("updated_at", [
    "",              # Completeness (C1)
    "2019/03/15",    # Validity (V7): формат буруу
    "2023-02-30",    # Validity (V7): календарт байхгүй
])
def test_t0_empty_or_invalid_date_is_skipped(updated_at):
    assert check_timeliness(rows_of(row(updated_at=updated_at))) == []


def test_t_clean_row_has_no_violation():
    assert check_timeliness(rows_of(row())) == []
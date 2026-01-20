import json
import re

INPUT_JSON = "clean_badges.json"
OUTPUT_JSON = "clean_badges_final.json"


def strip_garbage(text: str) -> str:
    if not text:
        return ""

    t = str(text)

    # email
    t = re.sub(r"\S+@\S+", "", t)

    # телефоны
    t = re.sub(r"\+?\d[\d\s\-\(\)]{7,}", "", t)

    # организации
    t = re.sub(
        r"(гбпоу|гбоу|ооо|ао|зао|ип|школа|колледж|мкаг|кас|№).*",
        "",
        t,
        flags=re.IGNORECASE,
    )

    return t


def split_people(text: str):
    """
    Разбивает строку на отдельных людей:
    '1. Иванов И.И.; 2. Петров П.П.' → ['Иванов И.И.', 'Петров П.П.']
    """
    if not text:
        return []

    t = strip_garbage(text)

    # заменить 1. 2. 3. на ;
    t = re.sub(r"\d+\.", ";", t)

    # разделить
    parts = re.split(r"[;]", t)

    cleaned = []
    for p in parts:
        p = re.sub(r"[^А-Яа-яЁё\s\-]", "", p)
        p = re.sub(r"\s+", " ", p).strip()
        if p:
            cleaned.append(p)

    return cleaned


def extract_fio(text: str):
    """
    Берёт первые 3 слова как ФИО
    """
    parts = text.split()
    parts = parts[:3] + ["", "", ""]
    return parts[0], parts[1], parts[2]


with open(INPUT_JSON, "r", encoding="utf-8") as f:
    data = json.load(f)

final = []

for rec in data:
    raw_fio = f"{rec['surname']} {rec['name']} {rec['patronymic']}"
    people = split_people(raw_fio)

    for person in people:
        surname, name, patronymic = extract_fio(person)

        if not surname:
            continue

        final.append({
            "surname": surname,
            "name": name,
            "patronymic": patronymic,
            "competence": rec["competence"],
            "role": rec["role"],
        })

with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
    json.dump(final, f, ensure_ascii=False, indent=2)

print(f"✅ Готово: {OUTPUT_JSON}")
print(f"👤 Всего бейджей: {len(final)}")

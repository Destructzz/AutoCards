import pandas as pd
import json
import re

INPUT_EXCEL = "./work/Бейджи РЧ 2026 ГБПОУ МКАГ.xlsx"
OUTPUT_JSON = "clean_badges.json"

# --- читаем excel ---
df = pd.read_excel(INPUT_EXCEL)

# --- нормализуем имена колонок ---
def norm(s):
    return re.sub(r"\s+", " ", str(s).lower().strip())

columns = {norm(c): c for c in df.columns}

def find_col(keywords):
    for k, orig in columns.items():
        if any(word in k for word in keywords):
            return orig
    return None

# --- обязательные колонки ---
COL_COMPETENCE = find_col(["наименование", "компет"])
COL_GE = find_col(["гэ"])
COL_TECH = find_col(["техничес"])
COL_IND = find_col(["индустри"])
COL_EVAL = find_col(["оценива"])

print("🧾 Найденные столбцы:")
print("COMPETENCE:", COL_COMPETENCE)
print("ГЭ:", COL_GE)
print("TECH:", COL_TECH)
print("IND:", COL_IND)
print("EVAL:", COL_EVAL)

if not COL_COMPETENCE:
    raise RuntimeError("❌ Не найден столбец с компетенцией")

ROLE_COLUMNS = {
    "ГЭ": COL_GE,
    "Технические эксперты МКАГ": COL_TECH,
    "Индустриальные эксперты": COL_IND,
    "Оценивающие КО": COL_EVAL,
}

def split_fio(fio: str):
    parts = fio.split()
    if len(parts) == 3:
        return parts
    if len(parts) == 2:
        return parts[0], parts[1], ""
    if len(parts) > 3:
        return parts[0], parts[1], " ".join(parts[2:])
    return "", "", ""

records = []

for _, row in df.iterrows():
    competence = str(row[COL_COMPETENCE]).strip()
    if not competence or competence.lower() == "nan":
        continue

    for role_name, col in ROLE_COLUMNS.items():
        if not col:
            continue

        fio_raw = str(row[col]).strip()
        if not fio_raw or fio_raw.lower() == "nan":
            continue

        surname, name, patronymic = split_fio(fio_raw)

        records.append({
            "surname": surname,
            "name": name,
            "patronymic": patronymic,
            "competence": competence,
            "role": role_name,
        })

# --- сохраняем ---
with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
    json.dump(records, f, ensure_ascii=False, indent=2)

print(f"\n✅ Готово: {OUTPUT_JSON}")
print(f"👤 Всего бейджей: {len(records)}")

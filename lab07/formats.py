import json


def _to_value(raw: str):
    """Приводит строковое значение YAML к типу: число, истина/ложь или строка."""
    v = raw.strip()
    if v.lower() in ("true", "yes"):
        return True
    if v.lower() in ("false", "no"):
        return False
    try:
        return int(v)
    except ValueError:
        pass
    try:
        return float(v)
    except ValueError:
        pass
    return v


def parse_settings(lines: list[str]) -> dict:
    """Разбирает учебный YAML: «ключ: значение», списки через «- », комментарии после #."""
    result: dict = {}
    current_list_key = None

    for line in lines:
        # отбрасываем всё после #
        hash_pos = line.find("#")
        if hash_pos != -1:
            line = line[:hash_pos]

        stripped = line.strip()
        if not stripped:
            continue

        # элемент списка под последним открытым ключом
        if stripped.startswith("- "):
            if current_list_key is not None:
                result[current_list_key].append(_to_value(stripped[2:]))
            continue

        if ":" not in stripped:
            continue

        key, _, rest = stripped.partition(":")
        key = key.strip()
        rest = rest.strip()

        if rest == "":
            # ключ без значения открывает список
            result[key] = []
            current_list_key = key
        else:
            result[key] = _to_value(rest)
            current_list_key = None

    return result
def csv_to_records(text: str) -> list[dict]:
    """CSV с заголовком -> список словарей; значения остаются строками."""
    rows = [row for row in text.splitlines() if row.strip() != ""]
    if not rows:
        return []
    headers = [h.strip() for h in rows[0].split(",")]
    records = []
    for row in rows[1:]:
        values = [v.strip() for v in row.split(",")]
        records.append(dict(zip(headers, values)))
    return records


def merge_by_key(rows: list[dict], extra: dict, key: str = "id") -> list[dict]:
    """Дополняет записи сведениями из справочника по ключу; поля записи приоритетнее."""
    merged = []
    for row in rows:
        record_id = row.get(key)
        extra_data = extra.get(record_id, {})
        # поля самой записи важнее: сначала справочник, потом запись
        new_row = {**extra_data, **row}
        merged.append(new_row)
    return merged


def records_to_json(records: list[dict]) -> str:
    """Список словарей -> JSON: ключи по алфавиту, отступ 2, кириллица как есть."""
    return json.dumps(records, ensure_ascii=False, indent=2, sort_keys=True)

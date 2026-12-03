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

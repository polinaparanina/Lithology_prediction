from __future__ import annotations

import numpy as np
import pandas as pd


def prepare_df(df: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    """Очищает датафрейм каротажа, кодирует целевую метку и возвращает стандартную схему."""
    cols = cfg["columns"]
    feats = list(cfg["features"])

    # Глубина должна быть числом; нечисловые значения → NaN
    df["DEPTH_MD"] = pd.to_numeric(df["DEPTH_MD"], errors="coerce")

    # Строки без скважины или глубины бесполезны — выбрасываем
    df = df.dropna(subset=["WELL", "DEPTH_MD"])

    # Стабильная сортировка: внутри скважины — по возрастанию глубины.
    # mergesort гарантирует детерминированный порядок при равных ключах.
    df = df.sort_values(["WELL", "DEPTH_MD"], kind="mergesort").reset_index(drop=True)

    # Все признаки приводим к числам (нечисловое → NaN)
    for f in feats:
        df[f] = pd.to_numeric(df[f], errors="coerce")
    # Бесконечности в каротаже обычно означают ошибки/деление на ~0 — заменяем на NaN
    df[feats] = df[feats].replace([np.inf, -np.inf], np.nan)

    # Кодируем целевую переменную (литологию) в целочисленные метки
    if cols["target"] in df.columns:
        # Код литологии округляем (в исходнике могут быть float-коды вроде 1.0)
        code = pd.to_numeric(df[cols["target"]], errors="coerce").round()
        # Строим словарь {код(float): класс(int)} из конфигурации
        lmap = {float(k): int(v) for k, v in cfg["lithology_map"].items()}
        # Неизвестные/пропущенные коды помечаем как -1 (аналог «нет метки»)
        df["y"] = code.map(lmap).fillna(-1).astype(int)
        df = df.drop(columns=[cols["target"]])
    else:
        # Если target нет (например, инференс на тесте) — все метки = -1
        df["y"] = -1

    # Стабильный идентификатор строки — удобно для join'ов после фильтраций
    df.insert(0, "ROW_ID", np.arange(len(df), dtype=np.int64))

    # Возвращаем строго заданный порядок колонок
    return df[["ROW_ID", "WELL", "DEPTH_MD", *feats, "y"]]

from pathlib import Path

import pandas as pd


# Столбцы, необходимые для дальнейшей работы
SELECTED_COLUMNS = [
    "WELL",
    "DEPTH_MD",
    "GR",
    "RHOB",
    "NPHI",
    "RDEP",
    "DTS",
    "DTC",
    "PEF",
    "FORCE_2020_LITHOFACIES_LITHOLOGY",
]

# Целевой столбец
TARGET_COLUMN = "FORCE_2020_LITHOFACIES_LITHOLOGY"


def get_project_root() -> Path:
    """
    Автоматически определяет корень проекта
    независимо от расположения ноутбука.
    """
    current = Path(__file__).resolve()

    for parent in current.parents:
        if (parent / "src").is_dir() and (parent / "data").is_dir():
            return parent

    raise FileNotFoundError(
        "Не удалось определить корень проекта. "
        "Ожидается структура с папками src и data."
    )


PROJECT_ROOT = get_project_root()


def load_data(
    file_path: str | Path,
    output_path: str | Path | None = None,
    selected_columns: list[str] | None = None,
    require_target: bool = True,
) -> pd.DataFrame:
    """
    Загружает данные FORCE2020, проверяет столбцы,
    оставляет выбранные признаки и при необходимости
    сохраняет результат в Parquet.

    Parameters
    ----------
    file_path : str | Path
        Путь к исходному CSV. Относительный путь
        считается от корня проекта.

    output_path : str | Path | None
        Путь для сохранения Parquet.
        Если None, результат не сохраняется.

    selected_columns : list[str] | None
        Список необходимых столбцов.
        По умолчанию используется SELECTED_COLUMNS.

    require_target : bool
        Нужно ли требовать наличия целевого столбца.
        Для hidden_test следует установить False.

    Returns
    -------
    pd.DataFrame
        Загруженный и очищенный от лишних колонок DataFrame.
    """

    # Определяем необходимые столбцы
    if selected_columns is None:
        selected_columns = SELECTED_COLUMNS.copy()

    # Если целевой столбец не обязателен,
    # исключаем его из списка требуемых
    if not require_target:
        selected_columns = [
            col for col in selected_columns
            if col != TARGET_COLUMN
        ]

    # Определяем путь к исходному файлу
    file_path = Path(file_path)

    if not file_path.is_absolute():
        file_path = PROJECT_ROOT / file_path

    if not file_path.exists():
        raise FileNotFoundError(
            f"Файл не найден: {file_path}"
        )

    # Загружаем FORCE2020
    df = pd.read_csv(file_path, sep=";")

    # Проверяем наличие необходимых столбцов
    missing_columns = [
        col for col in selected_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"В файле {file_path.name} отсутствуют столбцы: "
            f"{missing_columns}"
        )

    # Оставляем только необходимые признаки
    df = df[selected_columns].copy()

    # Сохраняем в Parquet, если указан путь
    if output_path is not None:
        output_path = Path(output_path)

        if not output_path.is_absolute():
            output_path = PROJECT_ROOT / output_path

        output_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        df.to_parquet(
            output_path,
            index=False,
            engine="pyarrow",
        )

    return df

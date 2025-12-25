"""
Модуль для загрузки и предобработки данных.

Предоставляет функции для загрузки данных из различных источников
и их предварительной обработки перед анализом.
"""

from pathlib import Path
from typing import Any, Dict, List, Optional, Union

import numpy as np
import pandas as pd


class DataLoader:
    """
    Универсальный загрузчик данных.

    Поддерживает загрузку из:
    - CSV файлов
    - JSON файлов
    - Словарей Python

    Example:
        >>> loader = DataLoader()
        >>> df = loader.load("data.csv")
        >>> df = loader.preprocess(df, normalize=True)
    """

    SUPPORTED_FORMATS = {".csv", ".json"}

    def __init__(self, encoding: str = "utf-8"):
        """
        Инициализация загрузчика.

        Args:
            encoding: Кодировка для чтения файлов
        """
        self.encoding = encoding
        self._last_loaded_path: Optional[Path] = None

    def load(self, source: Union[str, Path, Dict, List]) -> pd.DataFrame:
        """
        Загрузка данных из различных источников.

        Args:
            source: Путь к файлу, словарь или список данных

        Returns:
            DataFrame с загруженными данными
        """
        if isinstance(source, (str, Path)):
            return self._load_from_file(Path(source))
        elif isinstance(source, dict):
            return pd.DataFrame([source])
        elif isinstance(source, list):
            return pd.DataFrame(source)
        else:
            raise ValueError(f"Неподдерживаемый тип источника: {type(source)}")

    def _load_from_file(self, filepath: Path) -> pd.DataFrame:
        """Загрузка из файла."""
        if not filepath.exists():
            raise FileNotFoundError(f"Файл не найден: {filepath}")

        suffix = filepath.suffix.lower()

        if suffix not in self.SUPPORTED_FORMATS:
            raise ValueError(
                f"Неподдерживаемый формат: {suffix}. "
                f"Поддерживаемые: {self.SUPPORTED_FORMATS}"
            )

        self._last_loaded_path = filepath

        if suffix == ".csv":
            return pd.read_csv(filepath, encoding=self.encoding)
        elif suffix == ".json":
            return pd.read_json(filepath, encoding=self.encoding)

        raise ValueError(f"Неизвестный формат: {suffix}")

    def preprocess(
        self,
        df: pd.DataFrame,
        drop_duplicates: bool = True,
        fill_missing: bool = True,
        fill_strategy: str = "mean",
        normalize: bool = False,
        columns_to_drop: Optional[List[str]] = None,
    ) -> pd.DataFrame:
        """
        Предобработка DataFrame.

        Args:
            df: Исходный DataFrame
            drop_duplicates: Удалять ли дубликаты
            fill_missing: Заполнять ли пропущенные значения
            fill_strategy: Стратегия заполнения ('mean', 'median', 'zero')
            normalize: Нормализовать ли числовые колонки
            columns_to_drop: Список колонок для удаления

        Returns:
            Обработанный DataFrame
        """
        result = df.copy()

        if columns_to_drop:
            result = result.drop(columns=columns_to_drop, errors="ignore")

        if drop_duplicates:
            result = result.drop_duplicates()

        if fill_missing:
            result = self._fill_missing_values(result, fill_strategy)

        if normalize:
            result = self._normalize_numeric(result)

        return result

    def _fill_missing_values(
        self,
        df: pd.DataFrame,
        strategy: str,
    ) -> pd.DataFrame:
        """Заполнение пропущенных значений."""
        result = df.copy()

        numeric_cols = result.select_dtypes(include=[np.number]).columns
        categorical_cols = result.select_dtypes(
            include=["object", "category"]
        ).columns

        if strategy == "mean":
            result[numeric_cols] = result[numeric_cols].fillna(
                result[numeric_cols].mean()
            )
        elif strategy == "median":
            result[numeric_cols] = result[numeric_cols].fillna(
                result[numeric_cols].median()
            )
        elif strategy == "zero":
            result[numeric_cols] = result[numeric_cols].fillna(0)

        for col in categorical_cols:
            mode_val = result[col].mode()
            if len(mode_val) > 0:
                result[col] = result[col].fillna(mode_val.iloc[0])
            else:
                result[col] = result[col].fillna("Unknown")

        return result

    def _normalize_numeric(self, df: pd.DataFrame) -> pd.DataFrame:
        """Нормализация числовых колонок (min-max scaling)."""
        result = df.copy()
        numeric_cols = result.select_dtypes(include=[np.number]).columns

        for col in numeric_cols:
            min_val = result[col].min()
            max_val = result[col].max()

            if max_val > min_val:
                result[col] = (result[col] - min_val) / (max_val - min_val)

        return result

    def validate(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Валидация DataFrame.

        Args:
            df: DataFrame для валидации

        Returns:
            Словарь с результатами валидации
        """
        total_cells = df.size
        missing_cells = int(df.isnull().sum().sum())
        missing_pct = missing_cells / total_cells * 100 if total_cells > 0 else 0.0

        return {
            "is_valid": True,
            "row_count": len(df),
            "column_count": len(df.columns),
            "columns": list(df.columns),
            "missing_values": missing_cells,
            "missing_percentage": float(missing_pct),
            "duplicate_rows": int(df.duplicated().sum()),
            "memory_usage_mb": float(df.memory_usage(deep=True).sum() / 1024 / 1024),
        }

    def generate_sample_data(
        self,
        n_students: int = 100,
        n_subjects: int = 5,
    ) -> pd.DataFrame:
        """
        Генерация тестовых данных.

        Args:
            n_students: Количество студентов
            n_subjects: Количество предметов

        Returns:
            DataFrame с тестовыми данными
        """
        np.random.seed(42)

        data: Dict[str, Any] = {
            "student_id": [f"STU{i:04d}" for i in range(1, n_students + 1)],
            "name": [f"Student {i}" for i in range(1, n_students + 1)],
        }

        subjects = ["Math", "Physics", "Chemistry", "Biology", "Literature"]
        subjects = subjects[:n_subjects]

        for subject in subjects:
            grades = np.random.normal(70, 15, n_students)
            grades = np.clip(grades, 0, 100).astype(int)
            data[f"{subject.lower()}_grade"] = grades

        data["attendance"] = np.random.uniform(0.6, 1.0, n_students).round(2)
        data["assignments_completed"] = np.random.randint(5, 20, n_students)

        return pd.DataFrame(data)


def create_sample_csv(filepath: str, n_students: int = 50) -> str:
    """
    Создание примера CSV файла с данными.

    Args:
        filepath: Путь для сохранения файла
        n_students: Количество студентов

    Returns:
        Путь к созданному файлу
    """
    loader = DataLoader()
    df = loader.generate_sample_data(n_students=n_students)
    df.to_csv(filepath, index=False)
    return filepath

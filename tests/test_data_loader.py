"""
Тесты для модуля data_loader.
"""

import os

import numpy as np
import pandas as pd
import pytest

from data_loader import DataLoader, create_sample_csv


class TestDataLoader:
    """Тесты для класса DataLoader."""

    def test_load_csv(self, sample_csv):
        """Тест загрузки CSV файла."""
        loader = DataLoader()
        df = loader.load(sample_csv)

        assert isinstance(df, pd.DataFrame)
        assert len(df) == 20
        assert "student_id" in df.columns

    def test_load_dict(self):
        """Тест загрузки из словаря."""
        loader = DataLoader()
        data = {"student_id": "STU001", "grade": 85}
        df = loader.load(data)

        assert isinstance(df, pd.DataFrame)
        assert len(df) == 1
        assert df.loc[0, "grade"] == 85

    def test_load_list(self):
        """Тест загрузки из списка."""
        loader = DataLoader()
        data = [
            {"student_id": "STU001", "grade": 85},
            {"student_id": "STU002", "grade": 90},
        ]
        df = loader.load(data)

        assert isinstance(df, pd.DataFrame)
        assert len(df) == 2

    def test_load_nonexistent_file(self):
        """Тест ошибки при отсутствии файла."""
        loader = DataLoader()

        with pytest.raises(FileNotFoundError):
            loader.load("nonexistent_file.csv")

    def test_load_unsupported_format(self, tmp_path):
        """Тест ошибки при неподдерживаемом формате."""
        loader = DataLoader()
        filepath = tmp_path / "test.txt"
        filepath.write_text("test data")

        with pytest.raises(ValueError) as exc_info:
            loader.load(str(filepath))

        assert "Неподдерживаемый формат" in str(exc_info.value)

    def test_preprocess_drop_duplicates(self):
        """Тест удаления дубликатов."""
        loader = DataLoader()
        df = pd.DataFrame(
            {
                "student_id": ["STU001", "STU001", "STU002"],
                "grade": [85, 85, 90],
            }
        )

        result = loader.preprocess(df, drop_duplicates=True)

        assert len(result) == 2

    def test_preprocess_fill_missing(self):
        """Тест заполнения пропущенных значений."""
        loader = DataLoader()
        df = pd.DataFrame(
            {
                "student_id": ["STU001", "STU002", "STU003"],
                "grade": [85, np.nan, 78],
            }
        )

        result = loader.preprocess(
            df,
            fill_missing=True,
            fill_strategy="mean",
        )

        assert not result["grade"].isnull().any()
        assert result.loc[1, "grade"] == pytest.approx(81.5, rel=0.01)

    def test_preprocess_normalize(self):
        """Тест нормализации данных."""
        loader = DataLoader()
        df = pd.DataFrame(
            {
                "student_id": ["STU001", "STU002", "STU003"],
                "grade": [0, 50, 100],
            }
        )

        result = loader.preprocess(df, normalize=True, fill_missing=False)

        assert result["grade"].min() == 0
        assert result["grade"].max() == 1
        assert result.loc[1, "grade"] == 0.5

    def test_validate(self):
        """Тест валидации данных."""
        loader = DataLoader()
        df = pd.DataFrame(
            {
                "student_id": ["STU001", "STU002"],
                "grade": [85, np.nan],
            }
        )

        validation = loader.validate(df)

        assert validation["is_valid"]
        assert validation["row_count"] == 2
        assert validation["missing_values"] == 1

    def test_generate_sample_data(self):
        """Тест генерации тестовых данных."""
        loader = DataLoader()
        df = loader.generate_sample_data(n_students=50, n_subjects=3)

        assert len(df) == 50
        assert "student_id" in df.columns
        assert "math_grade" in df.columns
        assert "physics_grade" in df.columns


class TestCreateSampleCSV:
    """Тесты для функции create_sample_csv."""

    def test_create_sample_csv(self, tmp_path):
        """Тест создания примера CSV."""
        filepath = str(tmp_path / "sample.csv")
        result_path = create_sample_csv(filepath, n_students=25)

        assert os.path.exists(result_path)

        df = pd.read_csv(result_path)
        assert len(df) == 25
        assert "student_id" in df.columns

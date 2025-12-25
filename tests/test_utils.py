"""
Тесты для модуля utils.
"""

import numpy as np
import pandas as pd
import pytest

from utils import (
    calculate_statistics,
    format_report,
    merge_dicts,
    sanitize_filename,
    validate_data,
)


class TestCalculateStatistics:
    """Тесты для функции calculate_statistics."""

    def test_list_input(self):
        """Тест с входным списком."""
        data = [85, 90, 78, 92, 88]
        stats = calculate_statistics(data)

        assert stats["count"] == 5
        assert stats["mean"] == pytest.approx(86.6, rel=0.01)
        assert stats["min"] == 78
        assert stats["max"] == 92

    def test_numpy_array_input(self):
        """Тест с numpy массивом."""
        data = np.array([10, 20, 30, 40, 50])
        stats = calculate_statistics(data)

        assert stats["mean"] == 30
        assert stats["median"] == 30

    def test_series_input(self):
        """Тест с pandas Series."""
        data = pd.Series([100, 90, 80, 70, 60])
        stats = calculate_statistics(data)

        assert stats["mean"] == 80
        assert stats["std"] == pytest.approx(14.14, rel=0.01)

    def test_dataframe_input(self):
        """Тест с DataFrame и указанием колонки."""
        df = pd.DataFrame(
            {
                "grades": [85, 90, 78],
                "attendance": [0.9, 0.85, 0.95],
            }
        )
        stats = calculate_statistics(df, column="grades")

        assert stats["count"] == 3
        assert stats["mean"] == pytest.approx(84.33, rel=0.01)

    def test_dataframe_without_column_raises_error(self):
        """Тест ошибки без указания колонки."""
        df = pd.DataFrame({"a": [1, 2, 3]})

        with pytest.raises(ValueError):
            calculate_statistics(df)

    def test_empty_list(self):
        """Тест с пустым списком."""
        stats = calculate_statistics([])

        assert stats["count"] == 0
        assert stats["mean"] == 0

    def test_with_nan_values(self):
        """Тест с NaN значениями."""
        data = [85, np.nan, 90, 78]
        stats = calculate_statistics(data)

        assert stats["count"] == 3


class TestValidateData:
    """Тесты для функции validate_data."""

    def test_valid_data(self):
        """Тест валидных данных."""
        df = pd.DataFrame(
            {
                "student_id": ["STU001", "STU002"],
                "grade": [85, 90],
            }
        )

        result = validate_data(df, required_columns=["student_id", "grade"])

        assert result["is_valid"]
        assert len(result["errors"]) == 0

    def test_missing_required_columns(self):
        """Тест отсутствия обязательных колонок."""
        df = pd.DataFrame({"grade": [85, 90]})

        result = validate_data(df, required_columns=["student_id", "grade"])

        assert not result["is_valid"]
        assert "student_id" in str(result["errors"])

    def test_insufficient_rows(self):
        """Тест недостаточного количества строк."""
        df = pd.DataFrame({"student_id": ["STU001"]})

        result = validate_data(df, min_rows=5)

        assert not result["is_valid"]
        assert any("строк" in err for err in result["errors"])

    def test_high_missing_ratio(self):
        """Тест высокой доли пропущенных значений."""
        df = pd.DataFrame(
            {
                "student_id": ["STU001", "STU002", "STU003"],
                "grade": [85, np.nan, np.nan],
            }
        )

        result = validate_data(df, max_missing_ratio=0.3)

        assert not result["is_valid"]

    def test_duplicates_warning(self):
        """Тест предупреждения о дубликатах."""
        df = pd.DataFrame(
            {
                "student_id": ["STU001", "STU001"],
                "grade": [85, 85],
            }
        )

        result = validate_data(df)

        assert result["is_valid"]
        assert any("дублирующ" in w for w in result["warnings"])


class TestFormatReport:
    """Тесты для функции format_report."""

    @pytest.fixture
    def sample_data(self):
        """Пример данных для отчета."""
        return {
            "statistics": {"mean": 85.5, "std": 10.2},
            "recommendations": ["Рекомендация 1", "Рекомендация 2"],
        }

    def test_text_format(self, sample_data):
        """Тест текстового формата."""
        report = format_report(sample_data, format_type="text", title="Тест")

        assert "Тест" in report
        assert "85.50" in report or "85.5" in report
        assert "Рекомендация 1" in report

    def test_markdown_format(self, sample_data):
        """Тест Markdown формата."""
        report = format_report(sample_data, format_type="markdown", title="Тест")

        assert "# Тест" in report
        assert "|" in report
        assert "- Рекомендация 1" in report

    def test_html_format(self, sample_data):
        """Тест HTML формата."""
        report = format_report(sample_data, format_type="html", title="Тест")

        assert "<html" in report
        assert "<title>Тест</title>" in report
        assert "<table>" in report

    def test_unsupported_format(self, sample_data):
        """Тест неподдерживаемого формата."""
        with pytest.raises(ValueError):
            format_report(sample_data, format_type="pdf")


class TestSanitizeFilename:
    """Тесты для функции sanitize_filename."""

    def test_normal_filename(self):
        """Тест нормального имени файла."""
        assert sanitize_filename("report.pdf") == "report.pdf"

    def test_special_characters(self):
        """Тест специальных символов."""
        result = sanitize_filename('report<>:"/\\|?*.pdf')

        assert "<" not in result
        assert ">" not in result
        assert ":" not in result

    def test_long_filename(self):
        """Тест длинного имени файла."""
        long_name = "a" * 300 + ".pdf"
        result = sanitize_filename(long_name)

        assert len(result) <= 200


class TestMergeDicts:
    """Тесты для функции merge_dicts."""

    def test_simple_merge(self):
        """Тест простого слияния."""
        base = {"a": 1, "b": 2}
        update = {"c": 3}

        result = merge_dicts(base, update)

        assert result == {"a": 1, "b": 2, "c": 3}

    def test_deep_merge(self):
        """Тест глубокого слияния."""
        base = {"a": {"x": 1, "y": 2}}
        update = {"a": {"y": 3, "z": 4}}

        result = merge_dicts(base, update, deep=True)

        assert result == {"a": {"x": 1, "y": 3, "z": 4}}

    def test_shallow_merge(self):
        """Тест поверхностного слияния."""
        base = {"a": {"x": 1, "y": 2}}
        update = {"a": {"z": 4}}

        result = merge_dicts(base, update, deep=False)

        assert result == {"a": {"z": 4}}

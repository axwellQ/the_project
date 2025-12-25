"""
Тесты для модуля analyzer.
"""

import numpy as np
import pandas as pd
import pytest

from analyzer import AnalysisResult, EducationalAnalyzer


class TestAnalysisResult:
    """Тесты для класса AnalysisResult."""

    def test_to_dict(self):
        """Тест конвертации в словарь."""
        result = AnalysisResult(
            summary={"total": 10},
            statistics={"mean": 85.5},
            clusters={"high": ["STU001"]},
            recommendations=["Рекомендация 1"],
            risk_students=["STU002"],
            timestamp="2024-01-01T12:00:00",
        )

        data = result.to_dict()

        assert data["summary"] == {"total": 10}
        assert data["statistics"] == {"mean": 85.5}
        assert "STU001" in data["clusters"]["high"]

    def test_to_json(self):
        """Тест конвертации в JSON."""
        result = AnalysisResult(
            summary={"total": 10},
            statistics={"mean": 85.5},
            clusters=None,
            recommendations=[],
            risk_students=[],
            timestamp="2024-01-01T12:00:00",
        )

        json_str = result.to_json()

        assert '"total": 10' in json_str
        assert '"mean": 85.5' in json_str


class TestEducationalAnalyzer:
    """Тесты для класса EducationalAnalyzer."""

    def test_init(self):
        """Тест инициализации анализатора."""
        analyzer = EducationalAnalyzer(n_clusters=5, random_state=123)

        assert analyzer.n_clusters == 5
        assert analyzer.random_state == 123
        assert analyzer.data is None
        assert analyzer.is_fitted is False

    def test_load_dataframe(self, sample_dataframe):
        """Тест загрузки DataFrame."""
        analyzer = EducationalAnalyzer()
        result = analyzer.load_dataframe(sample_dataframe)

        assert result is analyzer
        assert analyzer.data is not None
        assert len(analyzer.data) == 20

    def test_load_dataframe_missing_student_id(self):
        """Тест ошибки при отсутствии student_id."""
        analyzer = EducationalAnalyzer()
        df = pd.DataFrame({"grade": [85, 90, 78]})

        with pytest.raises(ValueError) as exc_info:
            analyzer.load_dataframe(df)

        assert "student_id" in str(exc_info.value)

    def test_calculate_statistics(self, sample_dataframe):
        """Тест расчета статистики."""
        analyzer = EducationalAnalyzer()
        analyzer.load_dataframe(sample_dataframe)
        stats = analyzer.calculate_statistics()

        assert "total_students" in stats
        assert stats["total_students"] == 20
        assert "mean_grade" in stats
        assert 0 <= stats["mean_grade"] <= 100

    def test_cluster_students(self, sample_dataframe):
        """Тест кластеризации студентов."""
        analyzer = EducationalAnalyzer()
        analyzer.load_dataframe(sample_dataframe)
        clusters = analyzer.cluster_students()

        assert isinstance(clusters, dict)
        assert len(clusters) > 0

        all_students = []
        for students in clusters.values():
            all_students.extend(students)

        assert len(all_students) == 20

    def test_identify_risk_students(self, risk_dataframe):
        """Тест выявления студентов группы риска."""
        analyzer = EducationalAnalyzer()
        analyzer.load_dataframe(risk_dataframe)
        risk_students = analyzer.identify_risk_students(threshold=0.3)

        assert isinstance(risk_students, list)
        assert "STU001" in risk_students
        assert "STU003" in risk_students

    def test_generate_recommendations(self, sample_dataframe):
        """Тест генерации рекомендаций."""
        analyzer = EducationalAnalyzer()
        analyzer.load_dataframe(sample_dataframe)
        recommendations = analyzer.generate_recommendations()

        assert isinstance(recommendations, list)
        assert len(recommendations) > 0

    def test_analyze(self, sample_dataframe):
        """Тест полного анализа."""
        analyzer = EducationalAnalyzer()
        analyzer.load_dataframe(sample_dataframe)
        result = analyzer.analyze()

        assert isinstance(result, AnalysisResult)
        assert result.summary["total_students"] == 20
        assert "mean_grade" in result.statistics
        assert result.clusters is not None
        assert isinstance(result.recommendations, list)
        assert result.timestamp is not None

    def test_analyze_without_data(self):
        """Тест ошибки анализа без данных."""
        analyzer = EducationalAnalyzer()

        with pytest.raises(ValueError) as exc_info:
            analyzer.analyze()

        assert "Данные не загружены" in str(exc_info.value)

    def test_empty_dataframe(self):
        """Тест с пустым DataFrame."""
        analyzer = EducationalAnalyzer()
        df = pd.DataFrame({"student_id": []})

        with pytest.raises(ValueError) as exc_info:
            analyzer.load_dataframe(df)

        assert "пуст" in str(exc_info.value).lower()


class TestEdgeCases:
    """Тесты граничных случаев."""

    def test_single_student(self):
        """Тест с одним студентом."""
        df = pd.DataFrame(
            {
                "student_id": ["STU001"],
                "grade": [85],
            }
        )

        analyzer = EducationalAnalyzer(n_clusters=1)
        analyzer.load_dataframe(df)
        result = analyzer.analyze()

        assert result.summary["total_students"] == 1

    def test_all_same_grades(self):
        """Тест с одинаковыми оценками у всех."""
        df = pd.DataFrame(
            {
                "student_id": [f"STU{i:03d}" for i in range(1, 11)],
                "math_grade": [75] * 10,
            }
        )

        analyzer = EducationalAnalyzer()
        analyzer.load_dataframe(df)
        stats = analyzer.calculate_statistics()

        assert stats["std_grade"] == 0
        assert stats["mean_grade"] == 75

    def test_all_failing_grades(self):
        """Тест когда все студенты не сдают."""
        df = pd.DataFrame(
            {
                "student_id": [f"STU{i:03d}" for i in range(1, 11)],
                "math_grade": [30, 25, 40, 35, 45, 20, 38, 42, 28, 33],
            }
        )

        analyzer = EducationalAnalyzer()
        analyzer.load_dataframe(df)

        risk_students = analyzer.identify_risk_students()
        recommendations = analyzer.generate_recommendations()

        assert len(risk_students) >= 5
        assert any("60" in rec or "70" in rec for rec in recommendations)

    def test_load_from_csv(self, sample_csv):
        """Тест загрузки из CSV файла."""
        analyzer = EducationalAnalyzer()
        analyzer.load_data(sample_csv)

        assert analyzer.data is not None
        assert len(analyzer.data) == 20

    def test_data_quality_assessment(self, sample_dataframe):
        """Тест оценки качества данных."""
        df = sample_dataframe.copy()
        df.loc[0, "math_grade"] = np.nan
        df.loc[1, "physics_grade"] = np.nan

        analyzer = EducationalAnalyzer()
        analyzer.load_dataframe(df)
        quality = analyzer._assess_data_quality()

        assert "completeness" in quality
        assert 0 < quality["completeness"] < 1
        assert quality["missing_values"] == 2

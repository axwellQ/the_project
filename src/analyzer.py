"""
Основной модуль анализатора образовательных данных.

Содержит класс EducationalAnalyzer для анализа успеваемости студентов,
выявления паттернов обучения и генерации рекомендаций.
"""

import json
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler


@dataclass
class AnalysisResult:
    """Результат анализа образовательных данных."""

    summary: Dict[str, Any]
    statistics: Dict[str, float]
    clusters: Optional[Dict[str, List[str]]]
    recommendations: List[str]
    risk_students: List[str]
    timestamp: str

    def to_dict(self) -> Dict[str, Any]:
        """Конвертация результата в словарь."""
        return {
            "summary": self.summary,
            "statistics": self.statistics,
            "clusters": self.clusters,
            "recommendations": self.recommendations,
            "risk_students": self.risk_students,
            "timestamp": self.timestamp,
        }

    def to_json(self) -> str:
        """Конвертация результата в JSON."""
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=2)


class EducationalAnalyzer:
    """
    Анализатор образовательных данных.

    Предоставляет методы для:
    - Статистического анализа успеваемости
    - Кластеризации студентов по паттернам обучения
    - Выявления студентов группы риска
    - Генерации персонализированных рекомендаций

    Example:
        >>> analyzer = EducationalAnalyzer()
        >>> analyzer.load_data("students.csv")
        >>> result = analyzer.analyze()
        >>> print(result.recommendations)
    """

    def __init__(self, n_clusters: int = 3, random_state: int = 42):
        """
        Инициализация анализатора.

        Args:
            n_clusters: Количество кластеров для группировки студентов
            random_state: Seed для воспроизводимости результатов
        """
        self.n_clusters = n_clusters
        self.random_state = random_state
        self.data: Optional[pd.DataFrame] = None
        self.scaler = StandardScaler()
        self.kmeans: Optional[KMeans] = None
        self.is_fitted = False

    def load_data(self, filepath: str) -> "EducationalAnalyzer":
        """
        Загрузка данных из CSV файла.

        Args:
            filepath: Путь к CSV файлу с данными

        Returns:
            self: Возвращает себя для цепочки вызовов
        """
        try:
            self.data = pd.read_csv(filepath)
            self._validate_data()
            return self
        except FileNotFoundError:
            raise FileNotFoundError(f"Файл не найден: {filepath}")
        except pd.errors.EmptyDataError:
            raise ValueError(f"Файл пуст: {filepath}")

    def load_dataframe(self, df: pd.DataFrame) -> "EducationalAnalyzer":
        """
        Загрузка данных из DataFrame.

        Args:
            df: DataFrame с данными студентов

        Returns:
            self: Возвращает себя для цепочки вызовов
        """
        self.data = df.copy()
        self._validate_data()
        return self

    def _validate_data(self) -> None:
        """Валидация загруженных данных."""
        if self.data is None or self.data.empty:
            raise ValueError("Данные отсутствуют или пусты")

        required_columns = ["student_id"]
        missing = [col for col in required_columns
                   if col not in self.data.columns]

        if missing:
            raise ValueError(f"Отсутствуют обязательные колонки: {missing}")

    def calculate_statistics(self) -> Dict[str, float]:
        """
        Расчет базовой статистики по данным.

        Returns:
            Словарь со статистическими показателями
        """
        if self.data is None:
            raise ValueError("Данные не загружены. Используйте load_data().")

        numeric_cols = self.data.select_dtypes(include=[np.number]).columns
        grade_cols = [
            col
            for col in numeric_cols
            if "grade" in col.lower() or "score" in col.lower()
        ]

        stats: Dict[str, float] = {
            "total_students": float(len(self.data)),
            "total_columns": float(len(self.data.columns)),
        }

        if grade_cols:
            all_grades = self.data[grade_cols].values.flatten()
            all_grades = all_grades[~np.isnan(all_grades)]

            if len(all_grades) > 0:
                stats.update(
                    {
                        "mean_grade": float(np.mean(all_grades)),
                        "median_grade": float(np.median(all_grades)),
                        "std_grade": float(np.std(all_grades)),
                        "min_grade": float(np.min(all_grades)),
                        "max_grade": float(np.max(all_grades)),
                        "passing_rate": float(np.mean(all_grades >= 60) * 100),
                    }
                )

        return stats

    def cluster_students(self) -> Dict[str, List[str]]:
        """
        Кластеризация студентов по паттернам обучения.

        Returns:
            Словарь с названиями кластеров и списками student_id
        """
        if self.data is None:
            raise ValueError("Данные не загружены.")

        numeric_cols = self.data.select_dtypes(include=[np.number]).columns
        feature_cols = [col for col in numeric_cols if col != "student_id"]

        if not feature_cols:
            return {"all_students": self.data["student_id"].tolist()}

        features = (self.data[feature_cols].fillna
                    (self.data[feature_cols].mean()))
        features_scaled = self.scaler.fit_transform(features)

        actual_clusters = min(self.n_clusters, len(self.data))
        self.kmeans = KMeans(
            n_clusters=actual_clusters,
            random_state=self.random_state,
            n_init=10,
        )
        clusters = self.kmeans.fit_predict(features_scaled)

        cluster_names = self._generate_cluster_names(features, clusters, actual_clusters)
        result: Dict[str, List[str]] = {}

        for cluster_id, name in cluster_names.items():
            mask = clusters == cluster_id
            student_ids = self.data.loc[mask, "student_id"].tolist()
            result[name] = student_ids

        self.is_fitted = True
        return result

    def _generate_cluster_names(
        self,
        features: pd.DataFrame,
        clusters: np.ndarray,
        n_clusters: int,
    ) -> Dict[int, str]:
        """Генерация осмысленных названий для кластеров."""
        cluster_means: Dict[int, float] = {}

        for cluster_id in range(n_clusters):
            mask = clusters == cluster_id
            if mask.sum() > 0:
                cluster_means[cluster_id] = float(features[mask].mean().mean())

        sorted_clusters = sorted(
            cluster_means.items(),
            key=lambda x: x[1],
            reverse=True,
        )

        names: Dict[int, str] = {}

        if len(sorted_clusters) >= 1:
            names[sorted_clusters[0][0]] = "Высокая успеваемость"

        if len(sorted_clusters) >= 2:
            names[sorted_clusters[-1][0]] = "Требуют внимания"

        for cluster_id, _ in sorted_clusters[1:-1]:
            names[cluster_id] = "Средняя успеваемость"

        for cluster_id in range(n_clusters):
            if cluster_id not in names:
                names[cluster_id] = f"Кластер {cluster_id}"

        return names

    def identify_risk_students(self, threshold: float = 0.3) -> List[str]:
        """
        Выявление студентов группы риска.

        Args:
            threshold: Порог для определения риска (0-1)

        Returns:
            Список student_id студентов группы риска
        """
        if self.data is None:
            raise ValueError("Данные не загружены.")

        risk_students: List[str] = []

        numeric_cols = self.data.select_dtypes(include=[np.number]).columns
        grade_cols = [
            col
            for col in numeric_cols
            if "grade" in col.lower() or "score" in col.lower()
        ]

        if not grade_cols:
            return risk_students

        for _, row in self.data.iterrows():
            grades = row[grade_cols].dropna().values
            if len(grades) > 0:
                avg_grade = float(np.mean(grades))
                failing_ratio = float(np.mean(grades < 60))

                if avg_grade < 50 or failing_ratio > threshold:
                    risk_students.append(str(row["student_id"]))

        return risk_students

    def generate_recommendations(self) -> List[str]:
        """
        Генерация рекомендаций на основе анализа данных.

        Returns:
            Список рекомендаций
        """
        if self.data is None:
            raise ValueError("Данные не загружены.")

        recommendations: List[str] = []
        stats = self.calculate_statistics()

        if stats.get("mean_grade", 100) < 60:
            recommendations.append(
                "📉 Средняя успеваемость ниже 60%. "
                "Рекомендуется провести дополнительные консультации."
            )

        if stats.get("passing_rate", 100) < 70:
            recommendations.append(
                "⚠️ Менее 70% студентов имеют проходной балл. "
                "Рассмотрите возможность пересмотра методики преподавания."
            )

        if stats.get("std_grade", 0) > 20:
            recommendations.append(
                "📊 Высокий разброс оценок указывает на неоднородность группы. "
                "Рекомендуется дифференцированный подход."
            )

        risk_students = self.identify_risk_students()
        total = len(self.data) if len(self.data) > 0 else 1
        risk_ratio = len(risk_students) / total

        if risk_ratio > 0.2:
            recommendations.append(
                f"🚨 {len(risk_students)} студентов ({risk_ratio:.1%}) "
                "в группе риска. Требуется индивидуальная работа."
            )

        if not recommendations:
            recommendations.append(
                "✅ Показатели группы в норме. "
                "Продолжайте текущую стратегию обучения."
            )

        return recommendations

    def analyze(self) -> AnalysisResult:
        """
        Полный анализ образовательных данных.

        Returns:
            AnalysisResult с результатами анализа
        """
        if self.data is None:
            raise ValueError("Данные не загружены.")

        return AnalysisResult(
            summary={
                "total_students": len(self.data),
                "columns": list(self.data.columns),
                "data_quality": self._assess_data_quality(),
            },
            statistics=self.calculate_statistics(),
            clusters=self.cluster_students(),
            recommendations=self.generate_recommendations(),
            risk_students=self.identify_risk_students(),
            timestamp=datetime.now().isoformat(),
        )

    def _assess_data_quality(self) -> Dict[str, Any]:
        """Оценка качества данных."""
        if self.data is None:
            return {}

        total_cells = self.data.size
        missing_cells = int(self.data.isnull()
                            .sum().sum())

        completeness = 1 - missing_cells / total_cells \
            if total_cells > 0 else 0.0

        return {
            "completeness": float(completeness),
            "missing_values": missing_cells,
            "duplicate_rows": int(self.data.duplicated().sum()),
        }


def main() -> None:
    """Точка входа для CLI."""
    import sys

    if len(sys.argv) < 2:
        print("Использование: python -m src.analyzer <путь_к_файлу.csv>")
        sys.exit(1)

    filepath = sys.argv[1]

    try:
        analyzer = EducationalAnalyzer()
        analyzer.load_data(filepath)
        result = analyzer.analyze()

        print(result.to_json())
    except Exception as e:
        print(f"Ошибка: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

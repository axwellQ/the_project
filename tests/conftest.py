"""
Конфигурация pytest и общие фикстуры.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

# Добавляем src в путь для импортов
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))


@pytest.fixture
def sample_dataframe():
    """Создание тестового DataFrame."""
    np.random.seed(42)
    return pd.DataFrame(
        {
            "student_id": [f"STU{i:03d}" for i in range(1, 21)],
            "math_grade": np.random.randint(40, 100, 20),
            "physics_grade": np.random.randint(40, 100, 20),
            "chemistry_grade": np.random.randint(40, 100, 20),
            "attendance": np.random.uniform(0.6, 1.0, 20),
        }
    )


@pytest.fixture
def sample_csv(tmp_path, sample_dataframe):
    """Создание временного CSV файла."""
    filepath = tmp_path / "test_data.csv"
    sample_dataframe.to_csv(filepath, index=False)
    return str(filepath)


@pytest.fixture
def risk_dataframe():
    """DataFrame с явными студентами группы риска."""
    return pd.DataFrame(
        {
            "student_id": ["STU001", "STU002", "STU003", "STU004", "STU005"],
            "math_grade": [30, 85, 25, 90, 45],
            "physics_grade": [25, 78, 30, 88, 50],
            "chemistry_grade": [35, 82, 28, 85, 48],
        }
    )

# Исправленный проект с работающими flake8 и pytest

## 📁 Структура проекта

```
educational-analyzer/
├── .github/
│   └── workflows/
│       └── ci.yml
├── src/
│   ├── __init__.py
│   ├── analyzer.py
│   ├── data_loader.py
│   └── utils.py
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_analyzer.py
│   ├── test_data_loader.py
│   └── test_utils.py
├── data/
│   └── sample_data.csv
├── .gitignore
├── requirements.txt
├── setup.cfg
└── README.md
```

---

## 📄 README.md

```markdown
# 📊 Educational Analyzer

[![CI/CD Pipeline](https://github.com/yourusername/educational-analyzer/actions/workflows/ci.yml/badge.svg)](https://github.com/yourusername/educational-analyzer/actions/workflows/ci.yml)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

Инструмент для анализа образовательных данных с использованием методов машинного обучения. Позволяет анализировать успеваемость студентов, выявлять группы риска и генерировать персонализированные рекомендации.

## 🎯 Возможности

- **Статистический анализ** — расчет средних оценок, медианы, стандартного отклонения
- **Кластеризация студентов** — группировка по паттернам обучения (K-Means)
- **Выявление группы риска** — автоматическое определение студентов с низкой успеваемостью
- **Генерация рекомендаций** — персонализированные советы на основе анализа данных
- **Экспорт отчетов** — JSON, Markdown, HTML форматы

## 🚀 Быстрый старт

### Установка

```bash
# Клонирование репозитория
git clone https://github.com/yourusername/educational-analyzer.git
cd educational-analyzer

# Создание виртуального окружения
python -m venv venv
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate  # Windows

# Установка зависимостей
pip install -r requirements.txt
```

### Использование

```python
from src.analyzer import EducationalAnalyzer

# Создание анализатора
analyzer = EducationalAnalyzer(n_clusters=3)

# Загрузка данных
analyzer.load_data("data/sample_data.csv")

# Полный анализ
result = analyzer.analyze()

# Вывод результатов
print(f"Всего студентов: {result.summary['total_students']}")
print(f"Средняя оценка: {result.statistics['mean_grade']:.2f}")
print(f"Студентов в группе риска: {len(result.risk_students)}")

# Рекомендации
for rec in result.recommendations:
    print(f"  • {rec}")
```

### Пример с загрузкой DataFrame

```python
import pandas as pd
from src.analyzer import EducationalAnalyzer

# Создание данных
df = pd.DataFrame({
    "student_id": ["STU001", "STU002", "STU003", "STU004", "STU005"],
    "math_grade": [85, 72, 90, 45, 78],
    "physics_grade": [78, 65, 92, 42, 80],
    "attendance": [0.95, 0.88, 0.98, 0.65, 0.90]
})

# Анализ
analyzer = EducationalAnalyzer()
analyzer.load_dataframe(df)
result = analyzer.analyze()

# Экспорт в JSON
print(result.to_json())
```

## 📁 Структура проекта

```
educational-analyzer/
├── src/                    # Исходный код
│   ├── __init__.py        # Инициализация пакета
│   ├── analyzer.py        # Основной анализатор
│   ├── data_loader.py     # Загрузка и предобработка данных
│   └── utils.py           # Вспомогательные функции
├── tests/                  # Тесты
│   ├── conftest.py        # Фикстуры pytest
│   ├── test_analyzer.py   # Тесты анализатора
│   ├── test_data_loader.py# Тесты загрузчика
│   └── test_utils.py      # Тесты утилит
├── data/                   # Данные
│   └── sample_data.csv    # Пример данных
├── .github/workflows/      # CI/CD
│   └── ci.yml             # GitHub Actions workflow
├── requirements.txt        # Зависимости
├── setup.cfg              # Конфигурация инструментов
└── README.md              # Документация
```

## 🧪 Тестирование

```bash
# Запуск всех тестов
pytest

# Запуск с покрытием
pytest --cov=src --cov-report=html

# Запуск конкретного файла
pytest tests/test_analyzer.py -v
```

## 🔍 Проверка качества кода

```bash
# Проверка стиля (flake8)
flake8 src tests

# Форматирование (black)
black src tests

# Сортировка импортов
isort src tests
```

## 📊 Формат входных данных

CSV файл должен содержать как минимум колонку `student_id`. Оценки определяются автоматически по названиям колонок, содержащих `grade` или `score`.

| Колонка | Тип | Описание |
|---------|-----|----------|
| `student_id` | string | Уникальный идентификатор студента (обязательно) |
| `*_grade` | int/float | Оценки по предметам (0-100) |
| `*_score` | int/float | Баллы по предметам |
| `attendance` | float | Посещаемость (0-1) |

### Пример CSV

```csv
student_id,name,math_grade,physics_grade,attendance
STU001,Иван Иванов,85,78,0.95
STU002,Мария Петрова,72,65,0.88
STU003,Алексей Сидоров,90,92,0.98
```

## 📈 Выходные данные

### AnalysisResult

```python
@dataclass
class AnalysisResult:
    summary: Dict[str, Any]        # Общая информация
    statistics: Dict[str, float]   # Статистика
    clusters: Dict[str, List[str]] # Кластеры студентов
    recommendations: List[str]     # Рекомендации
    risk_students: List[str]       # Студенты группы риска
    timestamp: str                 # Время анализа
```

### Пример вывода

```json
{
  "summary": {
    "total_students": 50,
    "data_quality": {"completeness": 0.98}
  },
  "statistics": {
    "mean_grade": 72.5,
    "passing_rate": 85.0
  },
  "clusters": {
    "Высокая успеваемость": ["STU001", "STU003"],
    "Средняя успеваемость": ["STU002", "STU005"],
    "Требуют внимания": ["STU004"]
  },
  "recommendations": [
    "✅ Показатели группы в норме."
  ],
  "risk_students": ["STU004"]
}
```

## 🔧 CI/CD Pipeline

Проект использует GitHub Actions для автоматизации:

- ✅ **Lint** — проверка стиля кода (flake8)
- ✅ **Test** — запуск unit-тестов (pytest)
- ✅ **Coverage** — отчет о покрытии кода

Pipeline запускается на каждый push и pull request.

## 📋 Требования

- Python 3.9+
- pandas >= 2.0.0
- numpy >= 1.24.0
- scikit-learn >= 1.3.0

## 🤝 Вклад в проект

1. Fork репозитория
2. Создайте feature branch (`git checkout -b feature/amazing-feature`)
3. Commit изменений (`git commit -m 'Add amazing feature'`)
4. Push в branch (`git push origin feature/amazing-feature`)
5. Откройте Pull Request

## 📄 Лицензия

MIT License — см. [LICENSE](LICENSE) для деталей.

## 👤 Автор

**Your Name**
- GitHub: [@axwell](https://github.com/axwell)
- Email: your.email@example.com

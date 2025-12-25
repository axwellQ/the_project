"""
Утилиты для работы с данными и генерации отчетов.

Содержит вспомогательные функции для статистического анализа,
валидации данных и форматирования отчетов.
"""

import re
from datetime import datetime
from typing import Any, Dict, List, Optional, Union

import numpy as np
import pandas as pd


def calculate_statistics(
    data: Union[pd.DataFrame, pd.Series, List, np.ndarray],
    column: Optional[str] = None,
) -> Dict[str, float]:
    """
    Расчет статистических показателей.

    Args:
        data: Данные для анализа
        column: Имя колонки (если data — DataFrame)

    Returns:
        Словарь со статистическими показателями

    Example:
        >>> stats = calculate_statistics([85, 90, 78, 92, 88])
        >>> print(f"Среднее: {stats['mean']:.2f}")
        Среднее: 86.60
    """
    if isinstance(data, pd.DataFrame):
        if column is None:
            raise ValueError("Для DataFrame необходимо указать column")
        values = data[column].dropna().values
    elif isinstance(data, pd.Series):
        values = data.dropna().values
    elif isinstance(data, list):
        clean_values = []
        for x in data:
            if x is not None:
                try:
                    if not np.isnan(x):
                        clean_values.append(x)
                except (TypeError, ValueError):
                    clean_values.append(x)
        values = np.array(clean_values, dtype=float)
    else:
        values = np.array(data)
        values = values[~np.isnan(values)]

    if len(values) == 0:
        return {
            "count": 0,
            "mean": 0.0,
            "std": 0.0,
            "min": 0.0,
            "max": 0.0,
            "median": 0.0,
            "q1": 0.0,
            "q3": 0.0,
        }

    return {
        "count": int(len(values)),
        "mean": float(np.mean(values)),
        "std": float(np.std(values)),
        "min": float(np.min(values)),
        "max": float(np.max(values)),
        "median": float(np.median(values)),
        "q1": float(np.percentile(values, 25)),
        "q3": float(np.percentile(values, 75)),
    }


def validate_data(
    df: pd.DataFrame,
    required_columns: Optional[List[str]] = None,
    min_rows: int = 1,
    max_missing_ratio: float = 0.5,
) -> Dict[str, Any]:
    """
    Валидация DataFrame на соответствие требованиям.

    Args:
        df: DataFrame для валидации
        required_columns: Список обязательных колонок
        min_rows: Минимальное количество строк
        max_missing_ratio: Максимальная доля пропущенных значений

    Returns:
        Словарь с результатами валидации
    """
    errors: List[str] = []
    warnings: List[str] = []

    if df is None or df.empty:
        return {
            "is_valid": False,
            "errors": ["DataFrame пуст или отсутствует"],
            "warnings": [],
        }

    if len(df) < min_rows:
        errors.append(f"Недостаточно строк: {len(df)} < {min_rows}")

    if required_columns:
        missing_cols = [col for col in required_columns if col not in df.columns]
        if missing_cols:
            errors.append(f"Отсутствуют колонки: {missing_cols}")

    total_cells = df.size
    missing_cells = int(df.isnull().sum().sum())
    missing_ratio = missing_cells / total_cells if total_cells > 0 else 0

    if missing_ratio > max_missing_ratio:
        errors.append(
            f"Слишком много пропущенных значений: "
            f"{missing_ratio:.1%} > {max_missing_ratio:.1%}"
        )
    elif missing_ratio > 0.1:
        warnings.append(f"Высокая доля пропущенных значений: {missing_ratio:.1%}")

    duplicate_count = int(df.duplicated().sum())
    if duplicate_count > 0:
        warnings.append(f"Обнаружено {duplicate_count} дублирующихся строк")

    return {
        "is_valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "stats": {
            "row_count": len(df),
            "column_count": len(df.columns),
            "missing_ratio": round(missing_ratio, 4),
            "duplicate_count": duplicate_count,
        },
    }


def format_report(
    data: Dict[str, Any],
    format_type: str = "text",
    title: str = "Отчет",
) -> str:
    """
    Форматирование данных в читаемый отчет.

    Args:
        data: Словарь с данными для отчета
        format_type: Тип форматирования ('text', 'markdown', 'html')
        title: Заголовок отчета

    Returns:
        Отформатированный отчет
    """
    if format_type == "text":
        return _format_text_report(data, title)
    elif format_type == "markdown":
        return _format_markdown_report(data, title)
    elif format_type == "html":
        return _format_html_report(data, title)
    else:
        raise ValueError(f"Неподдерживаемый формат: {format_type}")


def _format_value(value: Any) -> str:
    """Форматирование значения для отображения."""
    if isinstance(value, float):
        return f"{value:.2f}"
    elif isinstance(value, list):
        return f"[{len(value)} элементов]"
    elif isinstance(value, dict):
        return f"{{{len(value)} ключей}}"
    else:
        return str(value)


def _format_text_report(data: Dict[str, Any], title: str) -> str:
    """Форматирование в текстовый отчет."""
    lines = [
        "=" * 50,
        title.center(50),
        "=" * 50,
        f"Дата: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "-" * 50,
    ]

    for key, value in data.items():
        if isinstance(value, dict):
            lines.append(f"\n{key}:")
            for k, v in value.items():
                lines.append(f"  {k}: {_format_value(v)}")
        elif isinstance(value, list):
            lines.append(f"\n{key}:")
            for item in value[:10]:
                lines.append(f"  - {item}")
            if len(value) > 10:
                lines.append(f"  ... и ещё {len(value) - 10}")
        else:
            lines.append(f"{key}: {_format_value(value)}")

    lines.append("=" * 50)
    return "\n".join(lines)


def _format_markdown_report(data: Dict[str, Any], title: str) -> str:
    """Форматирование в Markdown."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = [
        f"# {title}",
        f"\n*Сгенерировано: {timestamp}*\n",
    ]

    for key, value in data.items():
        if isinstance(value, dict):
            lines.append(f"\n## {key}\n")
            lines.append("| Параметр | Значение |")
            lines.append("|----------|----------|")
            for k, v in value.items():
                lines.append(f"| {k} | {_format_value(v)} |")
        elif isinstance(value, list):
            lines.append(f"\n## {key}\n")
            for item in value[:10]:
                lines.append(f"- {item}")
            if len(value) > 10:
                lines.append(f"- *... и ещё {len(value) - 10}*")
        else:
            lines.append(f"**{key}**: {_format_value(value)}")

    return "\n".join(lines)


def _format_html_report(data: Dict[str, Any], title: str) -> str:
    """Форматирование в HTML."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    html_parts = [
        "<!DOCTYPE html>",
        "<html lang='ru'>",
        "<head>",
        "<meta charset='UTF-8'>",
        f"<title>{title}</title>",
        "<style>",
        "body { font-family: Arial, sans-serif; margin: 20px; }",
        "table { border-collapse: collapse; width: 100%; }",
        "th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }",
        "th { background-color: #4CAF50; color: white; }",
        "</style>",
        "</head>",
        "<body>",
        f"<h1>{title}</h1>",
        f"<p><em>Сгенерировано: {timestamp}</em></p>",
    ]

    for key, value in data.items():
        if isinstance(value, dict):
            html_parts.append(f"<h2>{key}</h2>")
            html_parts.append("<table>")
            html_parts.append("<tr><th>Параметр</th><th>Значение</th></tr>")
            for k, v in value.items():
                formatted = _format_value(v)
                html_parts.append(f"<tr><td>{k}</td><td>{formatted}</td></tr>")
            html_parts.append("</table>")
        elif isinstance(value, list):
            html_parts.append(f"<h2>{key}</h2>")
            html_parts.append("<ul>")
            for item in value[:10]:
                html_parts.append(f"<li>{item}</li>")
            if len(value) > 10:
                html_parts.append(f"<li><em>... и ещё {len(value) - 10}</em></li>")
            html_parts.append("</ul>")
        else:
            formatted = _format_value(value)
            html_parts.append(f"<p><strong>{key}:</strong> {formatted}</p>")

    html_parts.extend(["</body>", "</html>"])
    return "\n".join(html_parts)


def sanitize_filename(filename: str) -> str:
    """
    Очистка имени файла от недопустимых символов.

    Args:
        filename: Исходное имя файла

    Returns:
        Очищенное имя файла
    """
    sanitized = re.sub(r'[<>:"/\\|?*]', "_", filename)
    sanitized = sanitized[:200]
    return sanitized


def merge_dicts(
    base: Dict[str, Any],
    update: Dict[str, Any],
    deep: bool = True,
) -> Dict[str, Any]:
    """
    Объединение словарей с глубоким слиянием.

    Args:
        base: Базовый словарь
        update: Словарь с обновлениями
        deep: Глубокое слияние вложенных словарей

    Returns:
        Объединенный словарь
    """
    result = base.copy()

    for key, value in update.items():
        if (
            deep
            and key in result
            and isinstance(result[key], dict)
            and isinstance(value, dict)
        ):
            result[key] = merge_dicts(result[key], value, deep=True)
        else:
            result[key] = value

    return result

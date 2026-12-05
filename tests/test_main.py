import runpy
from unittest.mock import patch

import pytest

from src.main import (colored_input, get_operations, get_rub_operations, get_search_operations, get_sorted_operations,
                      get_status, main, print_operations)


# тест функции оформления текста вопросов
def test_colored_input() -> None:
    with patch("builtins.input", return_value="да") as mock_input:
        result = colored_input("Хотите продолжить?")

    assert result == "да"
    mock_input.assert_called_once_with("\033[1;96mХотите продолжить?\033[0m")


# тест основной функции, если список операций пуст
@patch("src.main.get_operations", return_value=[])
def test_main_empty_operations(mock_get_operations: None, capsys: pytest.CaptureFixture[str]) -> None:
    main()

    captured = capsys.readouterr()

    assert "Привет!" in captured.out
    assert "В выбранном источнике нет операций." in captured.out


# тест основной функции, если после фильтрации не осталось операций
@patch("src.main.filter_by_state", return_value=[])
@patch(
    "src.main.get_operations",
    return_value=[{"id": 1, "state": "EXECUTED"}],
)
@patch("builtins.input", side_effect=["EXECUTED", "нет", "нет", "нет"])
def test_main_no_matching_operations(
    mock_input: None,
    mock_get_operations: None,
    mock_filter_by_state: None,
    capsys: pytest.CaptureFixture[str],
) -> None:
    main()

    captured = capsys.readouterr()

    assert "Нет операций, подходящих под ваш запрос." in captured.out


# тест основной функции при успешном получении данных и выводе операций
@patch("builtins.input", side_effect=["EXECUTED", "нет", "нет", "нет", "нет"])
@patch(
    "src.main.get_operations",
    return_value=[
        {
            "id": 1,
            "state": "EXECUTED",
            "date": "2019-07-03T18:35:29.512364",
            "operationAmount": {
                "amount": "1000",
                "currency": {"name": "руб.", "code": "RUB"},
            },
            "from": "Maestro 1596837868705199",
            "to": "Счет 64686473678894779589",
            "description": "Перевод организации",
        }
    ],
)
def test_main_success(
    mock_get_operations: None,
    mock_input: None,
    capsys: pytest.CaptureFixture[str],
) -> None:
    main()

    captured = capsys.readouterr()

    assert "Перевод организации" in captured.out
    assert "1000 руб. (RUB)" in captured.out
    assert "Всего операций: 1" in captured.out


# тест выбора источника JSON
@patch("src.main.get_operations_from_json", return_value=[{"id": 1}])
@patch("builtins.input", return_value="1")
def test_get_operations_json(
    mock_input: None,
    mock_get_operations_from_json: None,
    capsys: pytest.CaptureFixture[str],
) -> None:
    result = get_operations()

    captured = capsys.readouterr()

    assert result == [{"id": 1}]
    assert "Выбран источник: JSON" in captured.out


# тест выбора источника CSV
@patch("src.main.read_csv_file", return_value=[{"id": 2}])
@patch("builtins.input", return_value="2")
def test_get_operations_csv(
    mock_input: None,
    mock_read_csv_file: None,
    capsys: pytest.CaptureFixture[str],
) -> None:
    result = get_operations()

    captured = capsys.readouterr()

    assert result == [{"id": 2}]
    assert "Выбран источник: CSV" in captured.out


# тест выбора источника XLSX
@patch("src.main.read_excel_file", return_value=[{"id": 3}])
@patch("builtins.input", return_value="3")
def test_get_operations_xlsx(
    mock_input: None,
    mock_read_excel_file: None,
    capsys: pytest.CaptureFixture[str],
) -> None:
    result = get_operations()

    captured = capsys.readouterr()

    assert result == [{"id": 3}]
    assert "Выбран источник: XLSX" in captured.out


# тест повторного ввода источника при некорректном вводе
@patch("src.main.get_operations_from_json", return_value=[{"id": 1}])
@patch("builtins.input", side_effect=["5", "1"])
def test_get_operations_invalid_choice(
    mock_input: None,
    mock_get_operations_from_json: None,
    capsys: pytest.CaptureFixture[str],
) -> None:
    result = get_operations()

    captured = capsys.readouterr()

    assert result == [{"id": 1}]
    assert "Некорректный выбор источника данных." in captured.out
    assert "Выбран источник: JSON" in captured.out


# тест повторного ввода статуса операции
@patch("builtins.input", side_effect=["NONE", "EXECUTED"])
def test_get_status_invalid(
    mock_input: None,
    capsys: pytest.CaptureFixture[str],
) -> None:
    result = get_status()

    captured = capsys.readouterr()

    assert result == "EXECUTED"
    assert "Некорректный статус. Попробуйте еще раз." in captured.out


# тест обработки некорректного выбора сортировки
@patch("builtins.input", side_effect=["не знаю", "нет"])
def test_get_sorted_operations_invalid_choice(
    mock_input: None,
    capsys: pytest.CaptureFixture[str],
) -> None:
    operations = [{"id": 1, "date": "2020-01-01"}]

    result = get_sorted_operations(operations)

    captured = capsys.readouterr()

    assert result == operations
    assert "Некорректный ввод. Введите 'да' или 'нет'." in captured.out


# тест сортировки операций по возрастанию
@patch("builtins.input", side_effect=["да", "по возрастанию"])
def test_get_sorted_operations_ascending(mock_input: None) -> None:
    operations = [
        {"id": 1, "date": "2020-02-01"},
        {"id": 2, "date": "2020-01-01"},
    ]

    result = get_sorted_operations(operations)

    assert result[0]["id"] == 2
    assert result[1]["id"] == 1


# тест обработки некорректного выбора порядка сортировки
@patch("builtins.input", side_effect=["да", "не знаю", "по убыванию"])
def test_get_sorted_operations_invalid_order(
    mock_input: None,
    capsys: pytest.CaptureFixture[str],
) -> None:
    operations = [
        {"id": 1, "date": "2020-01-01"},
        {"id": 2, "date": "2020-02-01"},
    ]

    result = get_sorted_operations(operations)

    captured = capsys.readouterr()

    assert result[0]["id"] == 2
    assert result[1]["id"] == 1
    assert "Некорректный ввод" in captured.out


# тест фильтрации по валюте RUB
@patch("builtins.input", return_value="да")
def test_get_rub_operations(mock_input: None) -> None:
    operations = [
        {
            "id": 1,
            "currency_code": "RUB",
        },
        {
            "id": 2,
            "currency_code": "USD",
        },
    ]

    result = get_rub_operations(operations)

    assert len(result) == 1
    assert result[0]["id"] == 1


# тест обработки некорректного выбора фильтра по RUB
@patch("builtins.input", side_effect=["не знаю", "нет"])
def test_get_rub_operations_invalid_choice(
    mock_input: None,
    capsys: pytest.CaptureFixture[str],
) -> None:
    operations = [{"id": 1, "currency_code": "RUB"}]

    result = get_rub_operations(operations)

    captured = capsys.readouterr()

    assert result == operations
    assert "Некорректный ввод" in captured.out


# тест поиска операций по описанию
@patch("builtins.input", side_effect=["да", "перевод"])
def test_get_search_operations(mock_input: None) -> None:
    operations = [
        {"id": 1, "description": "Перевод организации"},
        {"id": 2, "description": "Оплата услуг"},
        {"id": 3, "description": "Перевод со счета на счет"},
    ]

    result = get_search_operations(operations)

    assert len(result) == 2
    assert result[0]["id"] == 1
    assert result[1]["id"] == 3


# тест обработки некорректного выбора поиска
@patch("builtins.input", side_effect=["не знаю", "нет"])
def test_get_search_operations_invalid_choice(
    mock_input: None,
    capsys: pytest.CaptureFixture[str],
) -> None:
    operations = [{"id": 1, "description": "Перевод организации"}]

    result = get_search_operations(operations)

    captured = capsys.readouterr()

    assert result == operations
    assert "Некорректный ввод" in captured.out


# тест вывода операции без отправителя и получателя
def test_print_operations_without_sender_and_recipient(
    capsys: pytest.CaptureFixture[str],
) -> None:
    operations = [
        {
            "id": 1,
            "date": "2019-07-03T18:35:29.512364",
            "amount": "1000",
            "currency_name": "руб.",
            "currency_code": "RUB",
            "description": "Открытие вклада",
        }
    ]

    print_operations(operations)

    captured = capsys.readouterr()

    assert "Отправитель не указан." in captured.out
    assert "Получатель не указан." in captured.out
    assert "Открытие вклада" in captured.out


# тест запуска программы как основного модуля
def test_main_run_as_script() -> None:
    with patch("src.utils.get_operations_from_json", return_value=[]):
        with patch("builtins.input", return_value="1"):
            runpy.run_path("src/main.py", run_name="__main__")


# тест вывода статистики по категориям
@patch("builtins.input", side_effect=["EXECUTED", "нет", "нет", "нет", "да"])
@patch(
    "src.main.get_operations",
    return_value=[
        {
            "id": 1,
            "state": "EXECUTED",
            "date": "2019-07-03T18:35:29.512364",
            "operationAmount": {
                "amount": "1000",
                "currency": {"name": "руб.", "code": "RUB"},
            },
            "from": "Maestro 1596837868705199",
            "to": "Счет 64686473678894779589",
            "description": "Перевод организации",
        },
        {
            "id": 2,
            "state": "EXECUTED",
            "date": "2019-07-04T18:35:29.512364",
            "operationAmount": {
                "amount": "500",
                "currency": {"name": "руб.", "code": "RUB"},
            },
            "from": "Maestro 1596837868705199",
            "to": "Счет 64686473678894779589",
            "description": "Перевод организации",
        },
    ],
)
def test_main_category_statistics(
    mock_get_operations: None,
    mock_input: None,
    capsys: pytest.CaptureFixture[str],
) -> None:
    main()

    captured = capsys.readouterr()

    assert "Статистика по категориям" in captured.out
    assert "Перевод организации: 2" in captured.out


# тест отказа от просмотра статистики по категориям
@patch("builtins.input", side_effect=["EXECUTED", "нет", "нет", "нет", "нет"])
@patch(
    "src.main.get_operations",
    return_value=[
        {
            "id": 1,
            "state": "EXECUTED",
            "date": "2019-07-03T18:35:29.512364",
            "operationAmount": {
                "amount": "1000",
                "currency": {"name": "руб.", "code": "RUB"},
            },
            "from": "Maestro 1596837868705199",
            "to": "Счет 64686473678894779589",
            "description": "Перевод организации",
        }
    ],
)
def test_main_skip_category_statistics(
    mock_get_operations: None,
    mock_input: None,
    capsys: pytest.CaptureFixture[str],
) -> None:
    main()

    captured = capsys.readouterr()

    assert "Статистика по категориям:" not in captured.out


# тест повторного ввода при некорректном ответе на вопрос о статистике
@patch("builtins.input", side_effect=["EXECUTED", "нет", "нет", "нет", "привет", "да"])
@patch(
    "src.main.get_operations",
    return_value=[
        {
            "id": 1,
            "state": "EXECUTED",
            "date": "2019-07-03T18:35:29.512364",
            "operationAmount": {
                "amount": "1000",
                "currency": {"name": "руб.", "code": "RUB"},
            },
            "from": "Maestro 1596837868705199",
            "to": "Счет 64686473678894779589",
            "description": "Перевод организации",
        }
    ],
)
def test_main_category_statistics_invalid_input(
    mock_get_operations: None,
    mock_input: None,
    capsys: pytest.CaptureFixture[str],
) -> None:
    main()

    captured = capsys.readouterr()

    assert "Некорректный ввод. Введите 'да' или 'нет'." in captured.out
    assert "Статистика по категориям:" in captured.out

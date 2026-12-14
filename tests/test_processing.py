import pytest

from src.processing import filter_by_state, process_bank_operations, process_bank_search, sort_by_date


@pytest.fixture
def bank_operations() -> list[dict]:
    return [
        {"id": 41428829, "state": "EXECUTED", "date": "2019-07-03T18:35:29.512364"},
        {"id": 939719570, "state": "EXECUTED", "date": "2018-06-30T02:08:58.425572"},
        {"id": 594226727, "state": "CANCELED", "date": "2018-09-12T21:27:25.241689"},
        {"id": 615064591, "state": "CANCELED", "date": "2018-10-14T08:21:33.419441"},
    ]


@pytest.fixture
def bank_operations_same_date() -> list[dict]:
    return [
        {"id": 41428829, "state": "EXECUTED", "date": "2019-07-03T18:35:29.512364"},
        {"id": 939719570, "state": "EXECUTED", "date": "2018-06-30T02:08:58.425572"},
        {"id": 594226727, "state": "CANCELED", "date": "2018-09-12T21:27:25.241689"},
        {"id": 615064591, "state": "CANCELED", "date": "2018-10-14T08:21:33.419441"},
        {"id": 726175602, "state": "EXECUTED", "date": "2018-10-14T08:21:33.419441"},
    ]


@pytest.fixture
def bank_operations_invalid_date() -> list[dict]:
    return [
        {"id": 41428829, "state": "EXECUTED", "date": "2019-07-03T18:35:29.512364"},
        {"id": 939719570, "state": "EXECUTED", "date": "2018-06-30T02:08:58.425572"},
        {"id": 594226727, "state": "CANCELED", "date": "2018-09-12T21:27:25.241689"},
        {"id": 615064591, "state": "CANCELED", "date": "2018.10.14"},
        {"id": 726175602, "state": "EXECUTED", "date": "2018-10-14T08:21:33.419441"},
    ]


@pytest.fixture
def bank_operations_for_search() -> list[dict]:
    return [
        {"id": 1, "description": "Перевод организации"},
        {"id": 2, "description": "Перевод со счета на счет"},
        {"id": 3, "description": "Открытие вклада"},
        {"id": 4, "description": "Оплата услуг"},
    ]


# тест функции, фильтрующей банковские операции их по статусу
@pytest.mark.parametrize(
    "state, expected",
    [
        (
            "EXECUTED",
            [
                {"id": 41428829, "state": "EXECUTED", "date": "2019-07-03T18:35:29.512364"},
                {"id": 939719570, "state": "EXECUTED", "date": "2018-06-30T02:08:58.425572"},
            ],
        ),
        (
            "CANCELED",
            [
                {"id": 594226727, "state": "CANCELED", "date": "2018-09-12T21:27:25.241689"},
                {"id": 615064591, "state": "CANCELED", "date": "2018-10-14T08:21:33.419441"},
            ],
        ),
    ],
)
def test_filter_by_state(bank_operations: list[dict], state: str, expected: list[dict]) -> None:
    result = filter_by_state(bank_operations, state)
    assert result == expected


# тест функции, фильтрующей банковские операции по статусу, при отсуствии статуса
def test_filter_by_state_no_state(bank_operations: list[dict]) -> None:
    result = filter_by_state(bank_operations, "IN PROCESS")
    assert result == []


# тест функции сортировки банковских операций по датам
@pytest.mark.parametrize(
    "reverse, expected",
    [
        (
            False,
            [
                {"id": 939719570, "state": "EXECUTED", "date": "2018-06-30T02:08:58.425572"},
                {"id": 594226727, "state": "CANCELED", "date": "2018-09-12T21:27:25.241689"},
                {"id": 615064591, "state": "CANCELED", "date": "2018-10-14T08:21:33.419441"},
                {"id": 41428829, "state": "EXECUTED", "date": "2019-07-03T18:35:29.512364"},
            ],
        ),
        (
            True,
            [
                {"id": 41428829, "state": "EXECUTED", "date": "2019-07-03T18:35:29.512364"},
                {"id": 615064591, "state": "CANCELED", "date": "2018-10-14T08:21:33.419441"},
                {"id": 594226727, "state": "CANCELED", "date": "2018-09-12T21:27:25.241689"},
                {"id": 939719570, "state": "EXECUTED", "date": "2018-06-30T02:08:58.425572"},
            ],
        ),
    ],
)
def test_sort_by_date(bank_operations: list[dict], reverse: bool, expected: list[dict]) -> None:
    result = sort_by_date(bank_operations, reverse)
    assert result == expected


# тест функции сортировки банковских операций по датам при одинаковых датах
def test_sort_by_date_same_date(bank_operations_same_date: list[dict]) -> None:
    result = sort_by_date(bank_operations_same_date, False)
    expected = [
        {"id": 939719570, "state": "EXECUTED", "date": "2018-06-30T02:08:58.425572"},
        {"id": 594226727, "state": "CANCELED", "date": "2018-09-12T21:27:25.241689"},
        {"id": 615064591, "state": "CANCELED", "date": "2018-10-14T08:21:33.419441"},
        {"id": 726175602, "state": "EXECUTED", "date": "2018-10-14T08:21:33.419441"},
        {"id": 41428829, "state": "EXECUTED", "date": "2019-07-03T18:35:29.512364"},
    ]
    assert result == expected


# тест функции сортировки банковских операци по датам при нестандартном формате даты
def test_sort_by_date_invalid_date(bank_operations_invalid_date: list[dict]) -> None:
    result = sort_by_date(bank_operations_invalid_date, False)
    expected = [
        {"id": 939719570, "state": "EXECUTED", "date": "2018-06-30T02:08:58.425572"},
        {"id": 594226727, "state": "CANCELED", "date": "2018-09-12T21:27:25.241689"},
        {"id": 726175602, "state": "EXECUTED", "date": "2018-10-14T08:21:33.419441"},
        {"id": 615064591, "state": "CANCELED", "date": "2018.10.14"},
        {"id": 41428829, "state": "EXECUTED", "date": "2019-07-03T18:35:29.512364"},
    ]
    assert result == expected


# тест функции поиска банковских операций по описанию без учета регистра
def test_process_bank_search(
    bank_operations_for_search: list[dict],
) -> None:
    result = process_bank_search(bank_operations_for_search, "ПЕРЕВОД")

    expected = [
        {"id": 1, "description": "Перевод организации"},
        {"id": 2, "description": "Перевод со счета на счет"},
    ]

    assert result == expected


# тест функции поиска банковских операций, если совпадений нет
def test_process_bank_search_no_match(
    bank_operations_for_search: list[dict],
) -> None:
    result = process_bank_search(bank_operations_for_search, "Покупка")

    assert result == []


# тест функции поиска банковских операций в пустом списке
def test_process_bank_search_empty_data() -> None:
    result = process_bank_search([], "Перевод")

    assert result == []


# тест функции для подсчета банковских операций по категориям
def test_process_bank_operations(
    bank_operations_for_search: list[dict],
) -> None:
    result = process_bank_operations(
        bank_operations_for_search,
        [
            "Перевод организации",
            "Перевод со счета на счет",
            "Открытие вклада",
            "Снятие наличных",
        ],
    )

    expected = {
        "Перевод организации": 1,
        "Перевод со счета на счет": 1,
        "Открытие вклада": 1,
        "Снятие наличных": 0,
    }

    assert result == expected

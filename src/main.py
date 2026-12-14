from pathlib import Path

from src.file_readers import read_csv_file, read_excel_file
from src.processing import filter_by_state, process_bank_operations, process_bank_search, sort_by_date
from src.utils import get_operations_from_json
from src.widget import get_date, mask_account_card

BASE_DIR = Path(__file__).resolve().parent.parent


def colored_input(prompt: str) -> str:
    """Функция, которая выводит вопросы голубым жирным цветом и получает ответ от пользователя"""
    return input(f"\033[1;96m{prompt}\033[0m")


def get_operations() -> list[dict]:
    """Функция, которая получает данные из выбранного источника"""
    while True:
        # Предлагаем выбрать источник данных
        print("Выберите источник данных:\n" "1. JSON\n" "2. CSV\n" "3. XLSX")
        user_choice = colored_input("Введите номер источника: ").strip()

        if user_choice == "1":
            operations = get_operations_from_json(str(BASE_DIR / "data" / "operations.json"))
            print("Выбран источник: JSON")
            return operations

        elif user_choice == "2":
            operations = read_csv_file(str(BASE_DIR / "transactions.csv"))
            print("Выбран источник: CSV")
            return operations

        elif user_choice == "3":
            operations = read_excel_file(str(BASE_DIR / "transactions_excel.xlsx"))
            print("Выбран источник: XLSX")
            return operations

        else:
            print("Некорректный выбор источника данных. Попробуйте еще раз.")


def get_status() -> str:
    """Функция, которая запрашивает и проверяет статус операции"""
    while True:
        status = colored_input("Введите статус операции (EXECUTED, CANCELED, PENDING): ").strip().upper()

        if status in ["EXECUTED", "CANCELED", "PENDING"]:
            return status

        print("Некорректный статус. Попробуйте еще раз.")


def get_sorted_operations(operations: list[dict]) -> list[dict]:
    """Функция, которая запрашивает сортировку по дате"""
    while True:
        sort_choice = colored_input("Хотите отсортировать операции по дате? Да/Нет: ").strip().lower()

        if sort_choice == "да":
            break
        elif sort_choice == "нет":
            return operations
        else:
            print("Некорректный ввод. Введите 'да' или 'нет'.")

    while True:
        order = colored_input("Хотите отсортировать по возрастанию или убыванию? ").strip().lower()

        if order == "по возрастанию":
            return sort_by_date(operations, reverse=False)
        elif order == "по убыванию":
            return sort_by_date(operations, reverse=True)
        else:
            print("Некорректный ввод. Введите 'по возрастанию' или 'по убыванию'.")


def get_rub_operations(operations: list[dict]) -> list[dict]:
    """Функция, которая запрашивает фильтрацию по валюте RUB"""
    while True:
        rub_choice = colored_input("Хотите вывести только операции с рублями? Да/Нет: ").strip().lower()

        if rub_choice == "да":
            break
        elif rub_choice == "нет":
            return operations
        else:
            print("Некорректный ввод. Введите 'да' или 'нет'.")

    return [
        operation
        for operation in operations
        if (
            operation["operationAmount"]["currency"]["code"]
            if "operationAmount" in operation
            else operation["currency_code"]
        )
        == "RUB"
    ]


def get_search_operations(operations: list[dict]) -> list[dict]:
    """Функция, которая запрашивает поиск операций по описанию"""
    while True:
        search_choice = colored_input("Хотите отфильтровать операции по описанию? Да/Нет: ").strip().lower()

        if search_choice == "да":
            break
        elif search_choice == "нет":
            return operations
        else:
            print("Некорректный ввод. Введите 'да' или 'нет'.")

    search = colored_input("Введите слово для поиска: ").strip()
    return process_bank_search(operations, search)


def print_operations(operations: list[dict]) -> None:
    """Функция вывода банковских операций"""
    for operation in operations:
        print()
        print(f"Дата: {get_date(operation['date'])}")
        print(f"Описание: {operation['description']}")

        if "operationAmount" in operation:
            amount = operation["operationAmount"]["amount"]
            currency_name = operation["operationAmount"]["currency"]["name"]
            currency_code = operation["operationAmount"]["currency"]["code"]
        else:
            amount = operation["amount"]
            currency_name = operation["currency_name"]
            currency_code = operation["currency_code"]

        sender = operation.get("from")

        if isinstance(sender, str) and sender.strip():
            sender = mask_account_card(sender)
        else:
            sender = "Отправитель не указан."

        print(f"Откуда: {sender}")

        recipient = operation.get("to")

        if isinstance(recipient, str) and recipient.strip():
            recipient = mask_account_card(recipient)
        else:
            recipient = "Получатель не указан."

        print(f"Куда: {recipient}")
        print(f"Сумма: {amount} {currency_name} ({currency_code})")

    print(f"\nВсего операций: {len(operations)}")


def main() -> None:
    """
    Основная функция программы - приветствие пользователя
    и выбор действий для отображения запрашиваемых банковских операций
    """
    # Приветствуем пользователя
    print("Привет! Добро пожаловать в программу работы с банковскими операциями.")

    # Получаем операции из выбранного источника
    operations = get_operations()

    # Проверяем, есть ли операции в выбранном источнике
    if not operations:
        print("В выбранном источнике нет операций.")
        return

    # Получаем выбранный статус и фильтруем операции
    status = get_status()
    operations = filter_by_state(operations, status)

    # Сортируем операции по дате, если пользователь выбрал это действие
    operations = get_sorted_operations(operations)

    # Фильтруем операции по валюте, если пользователь выбрал это действие
    operations = get_rub_operations(operations)

    # Ищем операции по заданному описанию
    operations = get_search_operations(operations)

    if not operations:
        print("Нет операций, подходящих под ваш запрос.")
        return

    # Выводим все найденные операции
    print_operations(operations)

    # Предлагаем вывести статистику по категориям
    while True:
        answer = colored_input("Хотите посмотреть статистику по категориям? Да/Нет: ").strip().lower()
        if answer in ("да", "нет"):
            break
        print("Некорректный ввод. Введите 'да' или 'нет'.")

    if answer == "да":
        # Получаем список уникальных категорий
        categories = list(dict.fromkeys(operation["description"] for operation in operations))

        category_count = process_bank_operations(operations, categories)

        print("\nСтатистика по категориям:")
        for category, count in category_count.items():
            print(f"{category}: {count}")


# Запускаем функцию main(), когда файл запускается напрямую
if __name__ == "__main__":
    main()

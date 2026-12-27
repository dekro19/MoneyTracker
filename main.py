import json
import os
from datetime import datetime

FILE_NAME = "transactions.json"

def load_transactions():
    if os.path.exists(FILE_NAME):
        with open(FILE_NAME, "r", encoding="utf-8") as file:
            return json.load(file)
    return []

def save_transactions(transactions):
    with open(FILE_NAME, "w", encoding="utf-8") as file:
        json.dump(transactions, file, ensure_ascii=False, indent=4)

def show_balance(transactions):
    income = sum(t["amount"] for t in transactions if t["type"] == "income")
    expenses = sum(t["amount"] for t in transactions if t["type"] == "expense")

    print("\n--- ФИНАНСОВЫЙ БАЛАНС ---")
    print(f"Доходы: {income:.2f} руб.")
    print(f"Расходы: {expenses:.2f} руб.")
    print(f"Баланс: {income - expenses:.2f} руб.")

def add_transaction(transactions, transaction_type):
    try:
        amount = float(input("Введите сумму: "))
        if amount <= 0:
            print("Сумма должна быть больше нуля.")
            return

        category = input("Введите категорию: ")
        description = input("Введите описание: ")

        transaction = {
            "type": transaction_type,
            "amount": amount,
            "category": category,
            "description": description,
            "date": datetime.now().strftime("%d.%m.%Y %H:%M")
        }

        transactions.append(transaction)
        save_transactions(transactions)
        print("Операция успешно добавлена!")

    except ValueError:
        print("Ошибка! Введите корректную сумму.")

def show_transactions(transactions):
    print("\n--- ИСТОРИЯ ОПЕРАЦИЙ ---")

    if not transactions:
        print("Операций пока нет.")
        return

    for number, transaction in enumerate(transactions, start=1):
        operation = "Доход" if transaction["type"] == "income" else "Расход"

        print(f"\n{number}. {operation}")
        print(f"Сумма: {transaction['amount']:.2f} руб.")
        print(f"Категория: {transaction['category']}")
        print(f"Описание: {transaction['description']}")
        print(f"Дата: {transaction['date']}")
def delete_transaction(transactions):
    if not transactions:
        print("Операций пока нет.")
        return

    show_transactions(transactions)

    try:
        number = int(input("Введите номер операции для удаления: "))

        if 1 <= number <= len(transactions):
            deleted = transactions.pop(number - 1)
            save_transactions(transactions)
            print("Операция успешно удалена!")
        else:
            print("Неверный номер операции.")

    except ValueError:
        print("Введите корректный номер.")
def edit_transaction(transactions):
    if not transactions:
        print("Операций пока нет.")
        return

    show_transactions(transactions)

    try:
        number = int(input("Введите номер операции для редактирования: "))

        if 1 <= number <= len(transactions):
            transaction = transactions[number - 1]

            print("Оставьте поле пустым, если не хотите его менять.")

            amount = input("Новая сумма: ")
            if amount:
                transaction["amount"] = float(amount.replace(",", "."))

            category = input("Новая категория: ")
            if category:
                transaction["category"] = category

            description = input("Новое описание: ")
            if description:
                transaction["description"] = description

            save_transactions(transactions)
            print("Операция успешно изменена!")

        else:
            print("Неверный номер операции.")

    except ValueError:
        print("Ошибка! Введите корректные данные.")
def show_category_statistics(transactions):
    expenses = {}

    for transaction in transactions:
        if transaction["type"] == "expense":
            category = transaction["category"]
            amount = transaction["amount"]

            if category in expenses:
                expenses[category] += amount
            else:
                expenses[category] = amount

    print("\n--- СТАТИСТИКА РАСХОДОВ ---")

    if not expenses:
        print("Расходов пока нет.")
        return

    for category, amount in expenses.items():
        print(f"{category}: {amount:.2f} руб.")

    total = sum(expenses.values())
    print(f"\nВсего расходов: {total:.2f} руб.")
def search_transactions(transactions):
    print("\n--- ПОИСК ОПЕРАЦИЙ ---")

    category = input("Введите категорию для поиска: ").strip().lower()

    found = False

    for number, transaction in enumerate(transactions, start=1):
        if category in transaction["category"].strip().lower():
            operation = "Доход" if transaction["type"] == "income" else "Расход"

            print(f"\nОперация №{number}")
            print(f"Тип: {operation}")
            print(f"Сумма: {transaction['amount']:.2f} руб.")
            print(f"Категория: {transaction['category']}")
            print(f"Описание: {transaction['description']}")
            print(f"Дата: {transaction['date']}")

            found = True

    if not found:
        print("Операции в этой категории не найдены.")
def show_charts(transactions):
    import matplotlib.pyplot as plt

    expenses = {}

    income = 0
    total_expenses = 0

    for transaction in transactions:
        if transaction["type"] == "income":
            income += transaction["amount"]
        elif transaction["type"] == "expense":
            category = transaction["category"]
            expenses[category] = expenses.get(category, 0) + transaction["amount"]
            total_expenses += transaction["amount"]

    if total_expenses == 0 and income == 0:
        print("Недостаточно данных для построения графиков.")
        return

    if expenses:
        plt.figure(figsize=(8, 6))
        plt.pie(
            expenses.values(),
            labels=expenses.keys(),
            autopct="%1.1f%%",
            startangle=90
        )
        plt.title("Расходы по категориям")
        plt.show()

    plt.figure(figsize=(7, 5))
    plt.bar(
        ["Доходы", "Расходы"],
        [income, total_expenses]
    )
    plt.title("Сравнение доходов и расходов")
    plt.ylabel("Сумма, руб.")
    plt.show()
def main():
    transactions = load_transactions()

    while True:
        print("\n===== MONEY TRACKER =====")
        print("1. Добавить доход")
        print("2. Добавить расход")
        print("3. Показать баланс")
        print("4. История операций")
        print("5. Удалить операцию")
        print("6. Редактировать операцию")
        print("7. Статистика расходов")
        print("8. Поиск операций по категории")
        print("9. Показать графики")
        print("10. Выход")

        choice = input("Выберите действие: ")

        if choice == "1":
            add_transaction(transactions, "income")
        elif choice == "2":
            add_transaction(transactions, "expense")
        elif choice == "3":
            show_balance(transactions)
        elif choice == "4":
            show_transactions(transactions)
        elif choice == "5":
            delete_transaction(transactions)
        elif choice == "6":
            edit_transaction(transactions)
        elif choice == "7":
            show_category_statistics(transactions)
        elif choice == "8":
            search_transactions(transactions)
        elif choice == "9":
            show_charts(transactions)
        elif choice == "10":
            print("Спасибо за использование Money Tracker!")
            break
        else:
            print("Неверный выбор. Попробуйте снова.")

if __name__ == "__main__":
    main()
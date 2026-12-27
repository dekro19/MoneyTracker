import streamlit as st
import json
import os
import pandas as pd
import matplotlib.pyplot as plt
from io import BytesIO
from datetime import datetime, timedelta
def parse_transaction_date(date_text):
    formats = [
        "%Y-%m-%d %H:%M",
        "%d.%m.%Y %H:%M"
    ]

    for date_format in formats:
        try:
            return datetime.strptime(date_text, date_format)
        except ValueError:
            continue

    return None
FILE_NAME = "transactions.json"

def load_transactions():
    if os.path.exists(FILE_NAME):
        with open(FILE_NAME, "r", encoding="utf-8") as file:
            return json.load(file)
    return []

def save_transactions(transactions):
    with open(FILE_NAME, "w", encoding="utf-8") as file:
        json.dump(transactions, file, ensure_ascii=False, indent=4)

st.set_page_config(
    page_title="MoneyTracker",
    page_icon="💰",
    layout="wide"
)

st.title("💰 MoneyTracker")
st.write("Система учёта личных финансов")

transactions = load_transactions()

# Подсчёт доходов и расходов
income = sum(
    t["amount"] for t in transactions
    if t["type"] == "income"
)

expenses = sum(
    t["amount"] for t in transactions
    if t["type"] == "expense"
)

balance = income - expenses

# Основные показатели
st.header("Финансовая сводка")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        label="💰 Общий баланс",
        value=f"{balance:,.2f} ₽"
    )

with col2:
    st.metric(
        label="📈 Все доходы",
        value=f"{income:,.2f} ₽"
    )

with col3:
    st.metric(
        label="📉 Все расходы",
        value=f"{expenses:,.2f} ₽"
    )

st.divider()

st.subheader("Краткий анализ")

if balance > 0:
    st.success("Доходы превышают расходы. Баланс положительный!")
elif balance < 0:
    st.warning("Расходы превышают доходы. Баланс отрицательный.")
else:
    st.info("Доходы равны расходам.")

st.divider()

# Добавление операции
st.header("Добавить операцию")

with st.form("transaction_form"):
    transaction_type = st.selectbox(
        "Тип операции",
        ["Доход", "Расход"]
    )

    amount = st.number_input(
        "Сумма",
        min_value=0.01,
        step=100.0
    )

    category = st.text_input("Категория")
    description = st.text_input("Описание")

    submitted = st.form_submit_button("Добавить")

    if submitted:
        if category.strip():
            new_transaction = {
                "type": "income" if transaction_type == "Доход" else "expense",
                "amount": amount,
                "category": category.strip(),
                "description": description.strip(),
                "date": __import__("datetime").datetime.now().strftime("%Y-%m-%d %H:%M")
            }

            transactions.append(new_transaction)
            save_transactions(transactions)

            st.success("Операция успешно добавлена!")
            st.rerun()
        else:
            st.error("Введите категорию операции.")

st.divider()

# История операций
st.header("История операций")
# Фильтры операций
col1, col2 = st.columns(2)

with col1:
    filter_type = st.selectbox(
        "Тип операции",
        ["Все", "Доход", "Расход"]
    )

with col2:
    filter_category = st.text_input(
        "Поиск по категории"
    )

filtered_transactions = transactions.copy()

if filter_type == "Доход":
    filtered_transactions = [
        t for t in filtered_transactions
        if t["type"] == "income"
    ]
elif filter_type == "Расход":
    filtered_transactions = [
        t for t in filtered_transactions
        if t["type"] == "expense"
    ]

if filter_category.strip():
    filtered_transactions = [
        t for t in filtered_transactions
        if filter_category.strip().lower()
        in t["category"].lower()
    ]
if transactions:
    # Фильтр по периоду
    period = st.selectbox(
        "Период операций",
        ["За всё время", "Сегодня", "Последние 7 дней", "Последние 30 дней"]
    )

    now = datetime.now()

    if period == "Сегодня":
        filtered_transactions = [
            t for t in filtered_transactions
            if parse_transaction_date(t["date"]).date() == now.date()
        ]

    elif period == "Последние 7 дней":
        start_date = now - timedelta(days=7)
        filtered_transactions = [
            t for t in filtered_transactions
            if parse_transaction_date(t["date"]) >= start_date
        ]

    elif period == "Последние 30 дней":
        start_date = now - timedelta(days=30)
        filtered_transactions = [
            t for t in filtered_transactions
            if parse_transaction_date(t["date"]) >= start_date
        ]
    df = pd.DataFrame(filtered_transactions)
    df = df.rename(columns={
        "type": "Тип",
        "amount": "Сумма",
        "category": "Категория",
        "description": "Описание",
        "date": "Дата"
    })

    df["Тип"] = df["Тип"].replace({
        "income": "Доход",
        "expense": "Расход"
    })

    st.dataframe(df, use_container_width=True)
    # Экспорт операций в Excel
    st.subheader("Экспорт операций")

    excel_buffer = BytesIO()

    df.to_excel(
        excel_buffer,
        index=False,
        engine="openpyxl"
    )

    st.download_button(
        label="Скачать историю в Excel",
        data=excel_buffer.getvalue(),
        file_name="MoneyTracker.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    # Удаление операции
    st.subheader("Удалить операцию")

    selected = st.selectbox(
        "Выберите операцию",
        range(len(transactions)),
        format_func=lambda i: (
            f"{i + 1}. {transactions[i]['category']} — "
            f"{transactions[i]['amount']} ₽"
        )
    )

    if st.button("Удалить выбранную операцию"):
        transactions.pop(selected)
        save_transactions(transactions)
        st.success("Операция удалена!")
        st.rerun()

# Редактирование операции
    st.subheader("Редактировать операцию")

    edit_index = st.selectbox(
        "Выберите операцию для редактирования",
        range(len(transactions)),
        format_func=lambda i: (
            f"{i + 1}. {transactions[i]['category']} — "
            f"{transactions[i]['amount']} ₽"
        ),
        key="edit_transaction"
    )

    current = transactions[edit_index]

    with st.form("edit_form"):
        new_amount = st.number_input(
            "Новая сумма",
            min_value=0.01,
            value=float(current["amount"]),
            step=100.0
        )

        new_category = st.text_input(
            "Новая категория",
            value=current["category"]
        )

        new_description = st.text_input(
            "Новое описание",
            value=current.get("description", "")
        )

        save_changes = st.form_submit_button("Сохранить изменения")

        if save_changes:
            if new_category.strip():
                transactions[edit_index]["amount"] = new_amount
                transactions[edit_index]["category"] = new_category.strip()
                transactions[edit_index]["description"] = new_description.strip()

                save_transactions(transactions)

                st.success("Операция успешно изменена!")
                st.rerun()
            else:
                st.error("Категория не может быть пустой.")
else:
    st.info("Операций пока нет.")

st.divider()

# Диаграмма расходов
st.header("Анализ расходов")

category_expenses = {}

for transaction in transactions:
    if transaction["type"] == "expense":
        category = transaction["category"]
        category_expenses[category] = (
            category_expenses.get(category, 0)
            + transaction["amount"]
        )

if category_expenses:
    fig, ax = plt.subplots()
    ax.pie(
        category_expenses.values(),
        labels=category_expenses.keys(),
        autopct="%1.1f%%"
    )
    ax.set_title("Расходы по категориям")
    st.pyplot(fig)
else:
    st.info("Пока нет расходов для построения диаграммы.")
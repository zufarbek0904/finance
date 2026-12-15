import streamlit as st
import json
import os
from datetime import datetime

FILE_NAME = "finance_data.json"

st.set_page_config(page_title="Учет личных финансов", page_icon="💳", layout="centered")

def load_data():
    if os.path.exists(FILE_NAME):
        with open(FILE_NAME, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_data(data):
    with open(FILE_NAME, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

transactions = load_data()

st.title("Учет личных финансов")

# Подсчет баланса
balance = sum(t["amount"] if t["type"] == "Доход" else -t["amount"] for t in transactions)

if balance >= 0:
    st.success(f"Текущий баланс: {balance:,.0f} сум")
else:
    st.error(f"Текущий баланс: {balance:,.0f} сум")

# Форма добавления
with st.form("add_form", clear_on_submit=True):
    col1, col2 = st.columns([2, 1])
    desc = col1.text_input("Описание", placeholder="Например: Продукты или Зарплата")
    amount = col2.number_input("Сумма", min_value=1.0, step=1000.0)
    t_type = st.radio("Тип операции", ["Расход", "Доход"], horizontal=True)
    submitted = st.form_submit_button("Добавить запись")

    if submitted:
        if desc.strip():
            transactions.append({
                "date": datetime.now().strftime("%d.%m.%Y %H:%M"),
                "desc": desc.strip(),
                "type": t_type,
                "amount": amount
            })
            save_data(transactions)
            st.rerun()
        else:
            st.warning("Введите описание!")

# Таблица истории и удаление
st.subheader("История операций")
if transactions:
    for i, t in enumerate(transactions):
        c1, c2, c3, c4, c5 = st.columns([2, 3, 2, 2, 1])
        c1.write(t["date"])
        c2.write(t["desc"])
        c3.write(t["type"])
        sign = "+" if t["type"] == "Доход" else "-"
        c4.write(f"{sign}{t['amount']:,.0f}")
        if c5.button("❌", key=f"del_{i}"):
            transactions.pop(i)
            save_data(transactions)
            st.rerun()
else:
    st.info("Записей пока нет.")

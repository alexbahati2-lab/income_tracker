import streamlit as st
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
from datetime import date

# =========================
# DATABASE
# =========================
conn = sqlite3.connect("finance.db", check_same_thread=False)
c = conn.cursor()

c.execute("""
CREATE TABLE IF NOT EXISTS records(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    type TEXT,
    amount REAL,
    category TEXT,
    note TEXT,
    date TEXT
)
""")
conn.commit()


# =========================
# FUNCTIONS
# =========================
def add_record(t, amount, cat, note, d):
    c.execute(
        "INSERT INTO records(type, amount, category, note, date) VALUES(?,?,?,?,?)",
        (t, amount, cat, note, d),
    )
    conn.commit()


def get_data():
    return pd.read_sql_query("SELECT * FROM records", conn)


# =========================
# UI
# =========================
st.title("💰 Personal Income & Expense Tracker")

st.sidebar.header("Add Record")

record_type = st.sidebar.selectbox("Type", ["Income", "Expense"])
amount = st.sidebar.number_input("Amount", min_value=0.0)
category = st.sidebar.text_input("Category")
note = st.sidebar.text_input("Note")
record_date = st.sidebar.date_input("Date", value=date.today())

if st.sidebar.button("Save"):
    add_record(record_type, amount, category, note, str(record_date))
    st.success("Saved successfully!")


# =========================
# DATA DISPLAY
# =========================
df = get_data()

if not df.empty:
    st.subheader("Transactions")
    st.dataframe(df)

    income_total = df[df["type"] == "Income"]["amount"].sum()
    expense_total = df[df["type"] == "Expense"]["amount"].sum()
    balance = income_total - expense_total

    col1, col2, col3 = st.columns(3)

    col1.metric("Income", f"KSh {income_total:.2f}")
    col2.metric("Expense", f"KSh {expense_total:.2f}")
    col3.metric("Balance", f"KSh {balance:.2f}")

    # Chart
    st.subheader("Expense by Category")

    exp_df = df[df["type"] == "Expense"]
    if not exp_df.empty:
        grouped = exp_df.groupby("category")["amount"].sum()

        fig, ax = plt.subplots()
        grouped.plot(kind="bar", ax=ax)
        st.pyplot(fig)
else:
    st.info("No records yet")

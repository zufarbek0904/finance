import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime

FILE_NAME = "finance_data.json"

class FinanceApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Учет личных финансов")
        self.root.geometry("520x580")
        self.root.configure(bg="#1e1e2e")
        self.root.resizable(False, False)

        self.transactions = self.load_data()
        self.setup_ui()
        self.update_table()

    def load_data(self):
        if os.path.exists(FILE_NAME):
            with open(FILE_NAME, "r", encoding="utf-8") as f:
                return json.load(f)
        return []

    def save_data(self):
        with open(FILE_NAME, "w", encoding="utf-8") as f:
            json.dump(self.transactions, f, ensure_ascii=False, indent=4)

    def setup_ui(self):
        # Заголовок и баланс
        self.balance_label = tk.Label(
            self.root, text="Баланс: 0 сум", font=("Arial", 20, "bold"),
            bg="#1e1e2e", fg="#a6e3a1"
        )
        self.balance_label.pack(pady=15)

        # Панель ввода
        input_frame = tk.Frame(self.root, bg="#1e1e2e")
        input_frame.pack(pady=5, padx=20, fill="x")

        tk.Label(input_frame, text="Описание:", bg="#1e1e2e", fg="#cdd6f4", font=("Arial", 11)).grid(row=0, column=0, sticky="w", pady=5)
        self.desc_entry = tk.Entry(input_frame, font=("Arial", 11), bg="#313244", fg="white", insertbackground="white", relief="flat")
        self.desc_entry.grid(row=0, column=1, sticky="ew", padx=10, pady=5, ipady=4)

        tk.Label(input_frame, text="Сумма:", bg="#1e1e2e", fg="#cdd6f4", font=("Arial", 11)).grid(row=1, column=0, sticky="w", pady=5)
        self.amount_entry = tk.Entry(input_frame, font=("Arial", 11), bg="#313244", fg="white", insertbackground="white", relief="flat")
        self.amount_entry.grid(row=1, column=1, sticky="ew", padx=10, pady=5, ipady=4)

        tk.Label(input_frame, text="Тип:", bg="#1e1e2e", fg="#cdd6f4", font=("Arial", 11)).grid(row=2, column=0, sticky="w", pady=5)
        self.type_var = tk.StringVar(value="Расход")
        type_frame = tk.Frame(input_frame, bg="#1e1e2e")
        type_frame.grid(row=2, column=1, sticky="w", padx=10)

        tk.Radiobutton(type_frame, text="Расход (-)", variable=self.type_var, value="Расход", bg="#1e1e2e", fg="#f38ba8", selectcolor="#313244", activebackground="#1e1e2e", font=("Arial", 10)).pack(side="left", padx=(0, 15))
        tk.Radiobutton(type_frame, text="Доход (+)", variable=self.type_var, value="Доход", bg="#1e1e2e", fg="#a6e3a1", selectcolor="#313244", activebackground="#1e1e2e", font=("Arial", 10)).pack(side="left")

        input_frame.columnconfigure(1, weight=1)

        # Кнопки
        btn_frame = tk.Frame(self.root, bg="#1e1e2e")
        btn_frame.pack(pady=15)

        add_btn = tk.Button(btn_frame, text="Добавить запись", command=self.add_transaction, bg="#89b4fa", fg="#11111b", font=("Arial", 11, "bold"), relief="flat", padx=15, pady=6, cursor="hand2")
        add_btn.pack(side="left", padx=10)

        del_btn = tk.Button(btn_frame, text="Удалить выбранное", command=self.delete_transaction, bg="#f38ba8", fg="#11111b", font=("Arial", 11, "bold"), relief="flat", padx=15, pady=6, cursor="hand2")
        del_btn.pack(side="left", padx=10)

        # Таблица истории
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background="#313244", foreground="white", fieldbackground="#313244", rowheight=28, font=("Arial", 10))
        style.configure("Treeview.Heading", background="#45475a", foreground="white", font=("Arial", 10, "bold"))

        columns = ("date", "desc", "type", "amount")
        self.tree = ttk.Treeview(self.root, columns=columns, show="headings", height=10)
        self.tree.heading("date", text="Дата")
        self.tree.heading("desc", text="Описание")
        self.tree.heading("type", text="Тип")
        self.tree.heading("amount", text="Сумма")

        self.tree.column("date", width=110, anchor="center")
        self.tree.column("desc", width=170)
        self.tree.column("type", width=80, anchor="center")
        self.tree.column("amount", width=110, anchor="e")
        self.tree.pack(padx=20, pady=5, fill="both", expand=True)

    def add_transaction(self):
        desc = self.desc_entry.get().strip()
        amount_str = self.amount_entry.get().strip()
        t_type = self.type_var.get()

        if not desc or not amount_str:
            messagebox.showwarning("Ошибка", "Заполните все поля!")
            return

        try:
            amount = float(amount_str)
            if amount <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Ошибка", "Введите корректную положительную сумму!")
            return

        record = {
            "date": datetime.now().strftime("%d.%m.%Y %H:%M"),
            "desc": desc,
            "type": t_type,
            "amount": amount
        }
        self.transactions.append(record)
        self.save_data()
        self.update_table()

        self.desc_entry.delete(0, tk.END)
        self.amount_entry.delete(0, tk.END)

    def delete_transaction(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Инфо", "Выберите запись в таблице для удаления.")
            return
        index = self.tree.index(selected[0])
        del self.transactions[index]
        self.save_data()
        self.update_table()

    def update_table(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        balance = 0
        for item in self.transactions:
            sign = "+" if item["type"] == "Доход" else "-"
            if item["type"] == "Доход":
                balance += item["amount"]
            else:
                balance -= item["amount"]

            self.tree.insert("", tk.END, values=(
                item["date"],
                item["desc"],
                item["type"],
                f"{sign}{item['amount']:,.0f}"
            ))

        color = "#a6e3a1" if balance >= 0 else "#f38ba8"
        self.balance_label.config(text=f"Баланс: {balance:,.0f} сум", fg=color)

if __name__ == "__main__":
    root = tk.Tk()
    app = FinanceApp(root)
    root.mainloop()

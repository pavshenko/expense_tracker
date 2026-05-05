import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime

class ExpenseTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Expense Tracker - Трекер расходов")
        self.root.geometry("900x700")
        
        # Хранилище расходов
        self.expenses = []
        self.current_filter = "all"
        self.filter_category_value = "Все"
        self.filter_date_from_value = ""
        self.filter_date_to_value = ""
        
        # Категории
        self.categories = ["Еда", "Транспорт", "Развлечения", "Коммунальные услуги", "Здоровье", "Одежда", "Другое"]
        
        # Создание интерфейса
        self.create_input_frame()
        self.create_list_frame()
        self.create_filter_frame()
        self.create_stats_frame()
        self.create_button_frame()
        
        # Загрузка данных при старте
        self.load_from_file()
        
    def create_input_frame(self):
        # Фрейм для ввода данных
        input_frame = ttk.LabelFrame(self.root, text="Добавить расход", padding=10)
        input_frame.pack(fill="x", padx=10, pady=5)
        
        # Поле Сумма
        ttk.Label(input_frame, text="Сумма (руб):").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.amount_entry = ttk.Entry(input_frame, width=15)
        self.amount_entry.grid(row=0, column=1, padx=5, pady=5)
        
        # Поле Категория
        ttk.Label(input_frame, text="Категория:").grid(row=0, column=2, sticky="w", padx=5, pady=5)
        self.category_var = tk.StringVar()
        self.category_combo = ttk.Combobox(input_frame, textvariable=self.category_var, values=self.categories, width=20)
        self.category_combo.grid(row=0, column=3, padx=5, pady=5)
        self.category_combo.set("Выберите категорию")
        
        # Поле Дата
        ttk.Label(input_frame, text="Дата (ГГГГ-ММ-ДД):").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.date_entry = ttk.Entry(input_frame, width=15)
        self.date_entry.grid(row=1, column=1, padx=5, pady=5)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        
        # Кнопка добавления
        ttk.Button(input_frame, text="Добавить расход", command=self.add_expense).grid(row=1, column=2, columnspan=2, pady=5)
        
    def create_filter_frame(self):
        # Фрейм для фильтрации
        filter_frame = ttk.LabelFrame(self.root, text="Фильтрация", padding=10)
        filter_frame.pack(fill="x", padx=10, pady=5)
        
        # Фильтр по категории
        ttk.Label(filter_frame, text="Фильтр по категории:").grid(row=0, column=0, padx=5, pady=5)
        self.filter_category = ttk.Combobox(filter_frame, values=["Все"] + self.categories, width=20)
        self.filter_category.grid(row=0, column=1, padx=5, pady=5)
        self.filter_category.set("Все")
        ttk.Button(filter_frame, text="Применить", command=self.filter_by_category).grid(row=0, column=2, padx=5)
        
        # Фильтр по дате
        ttk.Label(filter_frame, text="Фильтр по дате (от):").grid(row=1, column=0, padx=5, pady=5)
        self.filter_date_from = ttk.Entry(filter_frame, width=12)
        self.filter_date_from.grid(row=1, column=1, padx=5, pady=5)
        ttk.Label(filter_frame, text="до:").grid(row=1, column=2, padx=5, pady=5)
        self.filter_date_to = ttk.Entry(filter_frame, width=12)
        self.filter_date_to.grid(row=1, column=3, padx=5, pady=5)
        ttk.Button(filter_frame, text="Применить", command=self.filter_by_date_range).grid(row=1, column=4, padx=5)
        
        # Кнопка сброса
        ttk.Button(filter_frame, text="Сбросить фильтры", command=self.reset_filter).grid(row=2, column=0, columnspan=5, pady=5)
        
    def create_stats_frame(self):
        # Фрейм для статистики
        stats_frame = ttk.LabelFrame(self.root, text="Статистика", padding=10)
        stats_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(stats_frame, text="Общая сумма расходов:").grid(row=0, column=0, padx=5, pady=5)
        self.total_label = ttk.Label(stats_frame, text="0 руб", font=("Arial", 14, "bold"), foreground="red")
        self.total_label.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Button(stats_frame, text="Рассчитать сумму за период", command=self.calculate_period_sum).grid(row=0, column=2, padx=20, pady=5)
        
        # Поля для периода
        ttk.Label(stats_frame, text="Период от:").grid(row=0, column=3, padx=5, pady=5)
        self.period_from = ttk.Entry(stats_frame, width=12)
        self.period_from.grid(row=0, column=4, padx=5, pady=5)
        ttk.Label(stats_frame, text="до:").grid(row=0, column=5, padx=5, pady=5)
        self.period_to = ttk.Entry(stats_frame, width=12)
        self.period_to.grid(row=0, column=6, padx=5, pady=5)
        
    def create_list_frame(self):
        # Фрейм для отображения расходов
        list_frame = ttk.LabelFrame(self.root, text="Список расходов", padding=10)
        list_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Таблица для отображения
        columns = ("date", "category", "amount")
        self.tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=12)
        
        # Настройка заголовков
        self.tree.heading("date", text="Дата")
        self.tree.heading("category", text="Категория")
        self.tree.heading("amount", text="Сумма (руб)")
        
        # Настройка ширины колонок
        self.tree.column("date", width=120)
        self.tree.column("category", width=150)
        self.tree.column("amount", width=100)
        
        # Скроллбар
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
    def create_button_frame(self):
        # Фрейм с кнопками управления
        button_frame = ttk.Frame(self.root)
        button_frame.pack(fill="x", padx=10, pady=10)
        
        ttk.Button(button_frame, text="Сохранить в JSON", command=self.save_to_file).pack(side="left", padx=5)
        ttk.Button(button_frame, text="Загрузить из JSON", command=self.load_from_file).pack(side="left", padx=5)
        ttk.Button(button_frame, text="Удалить выбранное", command=self.delete_selected).pack(side="left", padx=5)
        ttk.Button(button_frame, text="Очистить всё", command=self.clear_all).pack(side="left", padx=5)
        
        # Статусная строка
        self.status_label = ttk.Label(button_frame, text="Готов", relief="sunken")
        self.status_label.pack(side="right", padx=5, fill="x", expand=True)
        
    def validate_date(self, date_str):
        # Проверка корректности даты
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
            return True
        except ValueError:
            return False
            
    def add_expense(self):
        # Добавление нового расхода
        amount = self.amount_entry.get().strip()
        category = self.category_var.get().strip()
        date = self.date_entry.get().strip()
        
        # Валидация
        if not amount:
            messagebox.showerror("Ошибка", "Введите сумму!")
            return
            
        try:
            amount_float = float(amount)
            if amount_float <= 0:
                messagebox.showerror("Ошибка", "Сумма должна быть положительным числом!")
                return
        except ValueError:
            messagebox.showerror("Ошибка", "Сумма должна быть числом!")
            return
            
        if not category or category == "Выберите категорию":
            messagebox.showerror("Ошибка", "Выберите категорию!")
            return
            
        if not self.validate_date(date):
            messagebox.showerror("Ошибка", "Неверный формат даты! Используйте ГГГГ-ММ-ДД")
            return
            
        # Добавление записи
        expense = {
            "date": date,
            "category": category,
            "amount": amount_float
        }
        
        self.expenses.append(expense)
        self.update_display()
        
        # Очистка полей
        self.amount_entry.delete(0, tk.END)
        self.category_combo.set("Выберите категорию")
        
        self.status_label.config(text=f"Добавлен расход: {amount_float} руб ({category})")
        
    def update_display(self):
        # Обновление отображения расходов
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        filtered_expenses = self.get_filtered_expenses()
        
        total = 0
        for expense in filtered_expenses:
            self.tree.insert("", "end", values=(
                expense["date"],
                expense["category"],
                f"{expense['amount']:.2f}"
            ))
            total += expense["amount"]
            
        self.total_label.config(text=f"{total:.2f} руб")
        self.status_label.config(text=f"Показано расходов: {len(filtered_expenses)} из {len(self.expenses)}")
        
    def get_filtered_expenses(self):
        # Получение отфильтрованных расходов
        result = self.expenses
        
        if self.current_filter == "by_category":
            result = [e for e in result if e["category"] == self.filter_category_value]
        elif self.current_filter == "by_date":
            result = [e for e in result if self.filter_date_from_value <= e["date"] <= self.filter_date_to_value]
        elif self.current_filter == "both":
            result = [e for e in result if e["category"] == self.filter_category_value]
            result = [e for e in result if self.filter_date_from_value <= e["date"] <= self.filter_date_to_value]
            
        return result
        
    def filter_by_category(self):
        # Фильтрация по категории
        category = self.filter_category.get()
        if category == "Все":
            self.reset_filter()
            return
            
        self.filter_category_value = category
        self.current_filter = "by_category"
        self.update_display()
        self.status_label.config(text=f"Фильтр по категории: {category}")
        
    def filter_by_date_range(self):
        # Фильтрация по диапазону дат
        date_from = self.filter_date_from.get().strip()
        date_to = self.filter_date_to.get().strip()
        
        if not date_from and not date_to:
            messagebox.showwarning("Предупреждение", "Введите хотя бы одну дату")
            return
            
        if date_from and not self.validate_date(date_from):
            messagebox.showerror("Ошибка", "Неверный формат начальной даты!")
            return
            
        if date_to and not self.validate_date(date_to):
            messagebox.showerror("Ошибка", "Неверный формат конечной даты!")
            return
            
        if not date_from:
            date_from = "1900-01-01"
        if not date_to:
            date_to = "2100-12-31"
            
        self.filter_date_from_value = date_from
        self.filter_date_to_value = date_to
        
        if self.current_filter == "by_category":
            self.current_filter = "both"
        else:
            self.current_filter = "by_date"
            
        self.update_display()
        self.status_label.config(text=f"Фильтр по дате: {date_from} - {date_to}")
        
    def reset_filter(self):
        # Сброс фильтрации
        self.current_filter = "all"
        self.filter_category.set("Все")
        self.filter_date_from.delete(0, tk.END)
        self.filter_date_to.delete(0, tk.END)
        self.filter_category_value = "Все"
        self.filter_date_from_value = ""
        self.filter_date_to_value = ""
        self.update_display()
        self.status_label.config(text="Фильтры сброшены")
        
    def calculate_period_sum(self):
        # Подсчёт суммы расходов за период
        date_from = self.period_from.get().strip()
        date_to = self.period_to.get().strip()
        
        if not date_from and not date_to:
            messagebox.showwarning("Предупреждение", "Введите начальную и конечную дату")
            return
            
        if date_from and not self.validate_date(date_from):
            messagebox.showerror("Ошибка", "Неверный формат начальной даты!")
            return
            
        if date_to and not self.validate_date(date_to):
            messagebox.showerror("Ошибка", "Неверный формат конечной даты!")
            return
            
        if not date_from:
            date_from = "1900-01-01"
        if not date_to:
            date_to = "2100-12-31"
            
        total = 0
        count = 0
        for expense in self.expenses:
            if date_from <= expense["date"] <= date_to:
                total += expense["amount"]
                count += 1
                
        messagebox.showinfo("Сумма за период", f"Период: {date_from} - {date_to}\nКоличество расходов: {count}\nОбщая сумма: {total:.2f} руб")
        self.status_label.config(text=f"Сумма за период: {total:.2f} руб")
        
    def delete_selected(self):
        # Удаление выбранной записи
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Выберите запись для удаления")
            return
            
        if messagebox.askyesno("Подтверждение", "Удалить выбранную запись?"):
            index = self.tree.index(selected[0])
            filtered = self.get_filtered_expenses()
            if filtered:
                expense_to_delete = filtered[index]
                for i, exp in enumerate(self.expenses):
                    if exp == expense_to_delete:
                        del self.expenses[i]
                        break
            self.update_display()
            self.status_label.config(text="Запись удалена")
            
    def save_to_file(self):
        # Сохранение в JSON файл
        filename = "expenses.json"
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(self.expenses, f, ensure_ascii=False, indent=2)
            self.status_label.config(text=f"Сохранено в {filename}")
            messagebox.showinfo("Успех", f"Данные сохранены в {filename}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить: {e}")
            
    def load_from_file(self):
        # Загрузка из JSON файла
        filename = "expenses.json"
        if not os.path.exists(filename):
            messagebox.showwarning("Предупреждение", f"Файл {filename} не найден")
            return
            
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                content = f.read().strip()
                if not content:
                    messagebox.showwarning("Предупреждение", "Файл пуст")
                    self.expenses = []
                else:
                    self.expenses = json.loads(content)
            self.reset_filter()
            self.status_label.config(text=f"Загружено из {filename}")
            messagebox.showinfo("Успех", f"Загружено {len(self.expenses)} расходов")
        except json.JSONDecodeError:
            messagebox.showerror("Ошибка", "Файл JSON повреждён!")
            self.expenses = []
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить: {e}")
            
    def clear_all(self):
        # Очистка всех записей
        if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите удалить ВСЕ расходы?"):
            self.expenses = []
            self.reset_filter()
            self.status_label.config(text="Все расходы удалены")

# Запуск приложения
if __name__ == "__main__":
    root = tk.Tk()
    app = ExpenseTracker(root)
    root.mainloop()

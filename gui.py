"""
Графический интерфейс для Currency Converter
Автор: Садриев Кирилл Сергеевич
"""

import tkinter as tk
from tkinter import ttk, messagebox
from currency_manager import CurrencyManager, CURRENCIES

class CurrencyConverterGUI:
    """Основной класс GUI приложения"""
    
    def __init__(self, root):
        self.root = root
        self.manager = CurrencyManager()
        
        # Настройка главного окна
        self.root.title("Currency Converter - Конвертер валют")
        self.root.geometry("900x650")
        self.root.configure(bg='#1a1a2e')
        
        # Стили
        self.setup_styles()
        
        # Создание интерфейса
        self.create_widgets()
        
        # Загрузка истории
        self.refresh_history()
    
    def setup_styles(self):
        """Настройка стилей"""
        self.bg_color = '#1a1a2e'
        self.fg_color = '#eeeeee'
        self.accent_color = '#0f3460'
        self.highlight_color = '#e94560'
        self.success_color = '#4CAF50'
        
        # Список валют для выпадающих списков
        self.currency_list = list(CURRENCIES.keys())
    
    def create_widgets(self):
        """Создание всех виджетов интерфейса"""
        
        # Основной контейнер
        main_frame = tk.Frame(self.root, bg=self.bg_color)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Заголовок
        title_label = tk.Label(main_frame, text="💱 Конвертер валют 💱", 
                               font=('Arial', 20, 'bold'), bg=self.bg_color, fg=self.fg_color)
        title_label.pack(pady=10)
        
        # Рамка конвертации
        convert_frame = tk.Frame(main_frame, bg=self.accent_color, relief=tk.RIDGE, bd=2)
        convert_frame.pack(fill=tk.X, pady=10, padx=10)
        
        inner_frame = tk.Frame(convert_frame, bg=self.accent_color)
        inner_frame.pack(padx=20, pady=20)
        
        # Выбор валюты "Из"
        tk.Label(inner_frame, text="Из валюты:", bg=self.accent_color, fg=self.fg_color,
                font=('Arial', 10, 'bold')).grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        self.from_currency_var = tk.StringVar(value="USD")
        self.from_combo = ttk.Combobox(inner_frame, textvariable=self.from_currency_var,
                                        values=self.currency_list, width=10, state='readonly')
        self.from_combo.grid(row=0, column=1, padx=5, pady=5)
        
        # Выбор валюты "В"
        tk.Label(inner_frame, text="В валюту:", bg=self.accent_color, fg=self.fg_color,
                font=('Arial', 10, 'bold')).grid(row=0, column=2, sticky=tk.W, padx=5, pady=5)
        self.to_currency_var = tk.StringVar(value="EUR")
        self.to_combo = ttk.Combobox(inner_frame, textvariable=self.to_currency_var,
                                      values=self.currency_list, width=10, state='readonly')
        self.to_combo.grid(row=0, column=3, padx=5, pady=5)
        
        # Поле ввода суммы
        tk.Label(inner_frame, text="Сумма:", bg=self.accent_color, fg=self.fg_color,
                font=('Arial', 10, 'bold')).grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        self.amount_entry = tk.Entry(inner_frame, width=15, font=('Arial', 12))
        self.amount_entry.grid(row=1, column=1, padx=5, pady=5)
        
        # Кнопка конвертации
        convert_btn = tk.Button(inner_frame, text="💱 Конвертировать", 
                               command=self.convert, bg=self.highlight_color, fg='white',
                               font=('Arial', 12, 'bold'), padx=20, pady=5)
        convert_btn.grid(row=1, column=2, columnspan=2, padx=10, pady=5)
        
        # Результат
        self.result_var = tk.StringVar()
        self.result_var.set("")
        result_label = tk.Label(inner_frame, textvariable=self.result_var, 
                                bg=self.accent_color, fg=self.success_color,
                                font=('Arial', 14, 'bold'))
        result_label.grid(row=2, column=0, columnspan=4, pady=15)
        
        # Рамка истории
        history_frame = tk.LabelFrame(main_frame, text="📜 История конвертаций", 
                                       font=('Arial', 12, 'bold'), bg=self.bg_color, 
                                       fg=self.fg_color, bd=2, relief=tk.GROOVE)
        history_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Контейнер для таблицы
        container = tk.Frame(history_frame, bg=self.bg_color)
        container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Создание таблицы
        columns = ('datetime', 'from_currency', 'amount', 'to_currency', 'result', 'rate')
        self.tree = ttk.Treeview(container, columns=columns, show='headings', height=10)
        
        # Настройка колонок
        self.tree.heading('datetime', text='📅 Дата и время')
        self.tree.heading('from_currency', text='Из')
        self.tree.heading('amount', text='Сумма')
        self.tree.heading('to_currency', text='В')
        self.tree.heading('result', text='Результат')
        self.tree.heading('rate', text='Курс')
        
        self.tree.column('datetime', width=150, anchor=tk.CENTER)
        self.tree.column('from_currency', width=70, anchor=tk.CENTER)
        self.tree.column('amount', width=100, anchor=tk.CENTER)
        self.tree.column('to_currency', width=70, anchor=tk.CENTER)
        self.tree.column('result', width=120, anchor=tk.CENTER)
        self.tree.column('rate', width=120, anchor=tk.CENTER)
        
        # Скроллбар
        scrollbar = ttk.Scrollbar(container, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Кнопки управления историей
        btn_frame = tk.Frame(history_frame, bg=self.bg_color)
        btn_frame.pack(pady=10)
        
        refresh_btn = tk.Button(btn_frame, text="🔄 Обновить историю", 
                               command=self.refresh_history, bg=self.accent_color, fg='white',
                               font=('Arial', 10), padx=10)
        refresh_btn.pack(side=tk.LEFT, padx=5)
        
        clear_btn = tk.Button(btn_frame, text="🗑️ Очистить историю", 
                             command=self.clear_history, bg=self.highlight_color, fg='white',
                             font=('Arial', 10), padx=10)
        clear_btn.pack(side=tk.LEFT, padx=5)
        
        # Статус бар
        self.status_var = tk.StringVar()
        self.status_var.set("✅ Готов к работе")
        status_bar = tk.Label(main_frame, textvariable=self.status_var, 
                              relief=tk.SUNKEN, anchor=tk.W, bg='#2d2d44', fg=self.fg_color)
        status_bar.pack(fill=tk.X, pady=(10, 0))
        
        # Информация о курсах
        info_label = tk.Label(main_frame, text="💡 Курсы обновляются в реальном времени через API",
                              bg=self.bg_color, fg='#888888', font=('Arial', 8))
        info_label.pack(pady=5)
    
    def validate_amount(self, amount_str: str) -> tuple:
        """
        Проверяет корректность введённой суммы
        
        Returns:
            tuple: (is_valid, value, error_message)
        """
        if not amount_str:
            return False, None, "Введите сумму для конвертации!"
        
        try:
            amount = float(amount_str)
            if amount <= 0:
                return False, None, "Сумма должна быть положительным числом!"
            return True, amount, ""
        except ValueError:
            return False, None, "Сумма должна быть числом (используйте точку для разделения)"
    
    def convert(self):
        """Выполняет конвертацию валют"""
        from_currency = self.from_currency_var.get()
        to_currency = self.to_currency_var.get()
        amount_str = self.amount_entry.get()
        
        # Валидация
        is_valid, amount, error_msg = self.validate_amount(amount_str)
        if not is_valid:
            messagebox.showerror("Ошибка ввода", error_msg)
            return
        
        # Конвертация
        success, result, message = self.manager.convert(from_currency, to_currency, amount)
        
        if success:
            self.result_var.set(f"{amount} {from_currency} = {result:.2f} {to_currency}")
            self.status_var.set(f"✅ {message}")
            self.refresh_history()
            self.amount_entry.delete(0, tk.END)
        else:
            messagebox.showerror("Ошибка конвертации", message)
            self.status_var.set(f"❌ {message}")
    
    def refresh_history(self):
        """Обновляет таблицу истории"""
        # Очищаем таблицу
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Получаем историю
        history = self.manager.get_history()
        
        # Отображаем записи
        for entry in history:
            self.tree.insert('', tk.END, values=(
                entry.converted_at,
                entry.from_currency,
                f"{entry.amount:.2f}",
                entry.to_currency,
                f"{entry.result:.2f}",
                f"{entry.rate:.4f}"
            ))
        
        self.status_var.set(f"📜 В истории {len(history)} записей")
    
    def clear_history(self):
        """Очищает историю"""
        if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите очистить всю историю?"):
            success, message = self.manager.clear_history()
            self.refresh_history()
            self.status_var.set(message)
"""
Currency Converter - приложение для конвертации валют
Автор: Садриев Кирилл Сергеевич
Версия: 1.0
"""

import tkinter as tk
from gui import CurrencyConverterGUI

def main():
    """Запуск приложения"""
    try:
        root = tk.Tk()
        app = CurrencyConverterGUI(root)
        root.mainloop()
    except Exception as e:
        print(f"Ошибка при запуске приложения: {e}")

if __name__ == "__main__":
    main()
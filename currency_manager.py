"""
Модуль для управления конвертацией валют
Содержит логику работы с API, историей и JSON
Автор: Садриев Кирилл Сергеевич
"""

import json
import os
import requests
from datetime import datetime
from typing import Dict, List, Tuple, Optional

# Популярные валюты для выбора
CURRENCIES = {
    "USD": "Доллар США",
    "EUR": "Евро",
    "RUB": "Российский рубль",
    "GBP": "Британский фунт",
    "JPY": "Японская иена",
    "CNY": "Китайский юань",
    "CHF": "Швейцарский франк",
    "CAD": "Канадский доллар",
    "AUD": "Австралийский доллар",
    "TRY": "Турецкая лира",
    "KZT": "Казахстанский тенге",
    "UZS": "Узбекский сум",
    "BYN": "Белорусский рубль",
    "UAH": "Украинская гривна",
    "PLN": "Польский злотый",
    "INR": "Индийская рупия",
    "BRL": "Бразильский реал",
    "KRW": "Южнокорейская вона",
    "SGD": "Сингапурский доллар",
    "NOK": "Норвежская крона",
    "SEK": "Шведская крона",
    "DKK": "Датская крона",
    "MXN": "Мексиканское песо",
    "ZAR": "Южноафриканский рэнд",
    "HKD": "Гонконгский доллар",
    "NZD": "Новозеландский доллар",
}

class HistoryEntry:
    """Класс для записи истории конвертации"""
    
    def __init__(self, from_currency: str, to_currency: str, amount: float, 
                 result: float, rate: float, converted_at: str = None):
        self.from_currency = from_currency
        self.to_currency = to_currency
        self.amount = amount
        self.result = result
        self.rate = rate
        self.converted_at = converted_at or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def to_dict(self) -> Dict:
        return {
            'from_currency': self.from_currency,
            'to_currency': self.to_currency,
            'amount': self.amount,
            'result': self.result,
            'rate': self.rate,
            'converted_at': self.converted_at
        }
    
    @classmethod
    def from_dict(cls, data: Dict):
        return cls(
            data['from_currency'],
            data['to_currency'],
            data['amount'],
            data['result'],
            data['rate'],
            data.get('converted_at', datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )
    
    def __str__(self):
        return f"[{self.converted_at}] {self.amount} {self.from_currency} = {self.result:.2f} {self.to_currency} (курс: {self.rate:.4f})"


class CurrencyManager:
    """Класс для управления конвертацией валют"""
    
    # БЕСПЛАТНЫЙ API (без API-ключа) - Open Exchange Rate API
    # Документация: https://www.exchangerate-api.com/docs/free
    FREE_API_URL = "https://api.exchangerate-api.com/v4/latest/{base}"
    
    # Альтернативный API (требуется ключ - бесплатный до 1500 запросов/месяц)
    # Получить ключ: https://www.exchangerate-api.com
    # API_KEY_URL = "https://v6.exchangerate-api.com/v6/{api_key}/latest/{base}"
    
    def __init__(self, history_file: str = "history.json"):
        self.history_file = history_file
        self.history: List[HistoryEntry] = []
        self.cached_rates: Dict[str, Dict] = {}
        self.load_history()
    
    def get_exchange_rate(self, from_currency: str, to_currency: str) -> Tuple[bool, Optional[float], str]:
        """
        Получает актуальный курс обмена валют через API
        
        Returns:
            Tuple[bool, Optional[float], str]: (успех, курс, сообщение)
        """
        if from_currency == to_currency:
            return True, 1.0, ""
        
        try:
            # Используем бесплатный API без ключа
            url = self.FREE_API_URL.format(base=from_currency)
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                if data.get('result') == 'success' or 'rates' in data:
                    rates = data.get('conversion_rates', data.get('rates', {}))
                    
                    if to_currency in rates:
                        rate = rates[to_currency]
                        return True, rate, ""
                    else:
                        return False, None, f"Валюта {to_currency} не найдена"
                else:
                    error = data.get('error', 'Неизвестная ошибка')
                    return False, None, f"Ошибка API: {error}"
            else:
                return False, None, f"HTTP ошибка: {response.status_code}"
                
        except requests.exceptions.Timeout:
            return False, None, "Превышено время ожидания ответа от API"
        except requests.exceptions.ConnectionError:
            return False, None, "Ошибка подключения к интернету"
        except Exception as e:
            return False, None, f"Ошибка при получении курса: {str(e)}"
    
    def convert(self, from_currency: str, to_currency: str, amount: float) -> Tuple[bool, Optional[float], str]:
        """
        Конвертирует сумму из одной валюты в другую
        
        Args:
            from_currency: Исходная валюта (код)
            to_currency: Целевая валюта (код)
            amount: Сумма для конвертации
            
        Returns:
            Tuple[bool, Optional[float], str]: (успех, результат, сообщение)
        """
        # Валидация суммы
        if amount <= 0:
            return False, None, "Сумма должна быть положительным числом!"
        
        # Получение курса
        success, rate, message = self.get_exchange_rate(from_currency, to_currency)
        
        if not success:
            return False, None, message
        
        result = amount * rate
        
        # Сохраняем в историю
        entry = HistoryEntry(from_currency, to_currency, amount, result, rate)
        self.history.insert(0, entry)  # Новые записи сверху
        
        # Ограничиваем историю 100 записями
        if len(self.history) > 100:
            self.history = self.history[:100]
        
        self.save_history()
        
        return True, result, f"Курс: 1 {from_currency} = {rate:.4f} {to_currency}"
    
    def add_manual_entry(self, from_currency: str, to_currency: str, amount: float, 
                         result: float, rate: float) -> bool:
        """Добавляет запись в историю вручную (для тестирования)"""
        entry = HistoryEntry(from_currency, to_currency, amount, result, rate)
        self.history.insert(0, entry)
        if len(self.history) > 100:
            self.history = self.history[:100]
        self.save_history()
        return True
    
    def get_history(self) -> List[HistoryEntry]:
        """Возвращает историю конвертаций"""
        return self.history.copy()
    
    def clear_history(self) -> Tuple[bool, str]:
        """Очищает историю"""
        self.history = []
        self.save_history()
        return True, "История очищена!"
    
    def save_history(self) -> bool:
        """Сохраняет историю в JSON файл"""
        try:
            data = [entry.to_dict() for entry in self.history]
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"Ошибка при сохранении истории: {e}")
            return False
    
    def load_history(self):
        """Загружает историю из JSON файла"""
        if not os.path.exists(self.history_file):
            self.history = []
            return
        
        try:
            with open(self.history_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            self.history = [HistoryEntry.from_dict(item) for item in data]
        except Exception as e:
            print(f"Ошибка при загрузке истории: {e}")
            self.history = []
    
    def get_history_count(self) -> int:
        """Возвращает количество записей в истории"""
        return len(self.history)
    
    @staticmethod
    def get_currencies() -> Dict[str, str]:
        """Возвращает словарь доступных валют"""
        return CURRENCIES
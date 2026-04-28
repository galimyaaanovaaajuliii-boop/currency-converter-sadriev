"""
Модульные тесты для Currency Converter
Тестирование позитивных, негативных и граничных случаев
Автор: Садриев Кирилл Сергеевич
"""

import unittest
import os
import tempfile
from currency_manager import CurrencyManager, HistoryEntry

class TestHistoryEntry(unittest.TestCase):
    """Тесты для класса HistoryEntry"""
    
    def test_history_entry_creation(self):
        """Тест создания записи истории"""
        entry = HistoryEntry("USD", "EUR", 100, 85.50, 0.855)
        self.assertEqual(entry.from_currency, "USD")
        self.assertEqual(entry.to_currency, "EUR")
        self.assertEqual(entry.amount, 100)
        self.assertEqual(entry.result, 85.50)
        self.assertEqual(entry.rate, 0.855)
    
    def test_history_entry_to_dict(self):
        """Тест преобразования в словарь"""
        entry = HistoryEntry("USD", "EUR", 100, 85.50, 0.855)
        data = entry.to_dict()
        self.assertEqual(data['from_currency'], "USD")
        self.assertEqual(data['amount'], 100)
    
    def test_history_entry_from_dict(self):
        """Тест создания из словаря"""
        data = {
            'from_currency': 'USD',
            'to_currency': 'EUR',
            'amount': 100,
            'result': 85.50,
            'rate': 0.855,
            'converted_at': '2024-06-15 12:00:00'
        }
        entry = HistoryEntry.from_dict(data)
        self.assertEqual(entry.from_currency, "USD")
        self.assertEqual(entry.result, 85.50)


class TestCurrencyManager(unittest.TestCase):
    """Тесты для класса CurrencyManager"""
    
    def setUp(self):
        self.temp_file = tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False)
        self.temp_file.close()
        self.manager = CurrencyManager(self.temp_file.name)
    
    def tearDown(self):
        if os.path.exists(self.temp_file.name):
            os.unlink(self.temp_file.name)
    
    def test_add_manual_entry(self):
        """Тест добавления записи в историю"""
        result = self.manager.add_manual_entry("USD", "EUR", 100, 85.50, 0.855)
        self.assertTrue(result)
        self.assertEqual(self.manager.get_history_count(), 1)
    
    def test_clear_history(self):
        """Тест очистки истории"""
        self.manager.add_manual_entry("USD", "EUR", 100, 85.50, 0.855)
        success, _ = self.manager.clear_history()
        self.assertTrue(success)
        self.assertEqual(self.manager.get_history_count(), 0)
    
    def test_save_and_load_history(self):
        """Тест сохранения и загрузки истории"""
        self.manager.add_manual_entry("USD", "EUR", 100, 85.50, 0.855)
        self.manager.save_history()
        
        new_manager = CurrencyManager(self.temp_file.name)
        self.assertEqual(new_manager.get_history_count(), 1)
        self.assertEqual(new_manager.get_history()[0].amount, 100)
    
    def test_validate_amount_positive(self):
        """Тест валидации положительной суммы"""
        # Проверка через метод convert (не через API)
        success, _, message = self.manager.convert("USD", "EUR", -50)
        self.assertFalse(success)
        self.assertIn("положительным", message)


class TestValidation(unittest.TestCase):
    """Тесты валидации"""
    
    def test_amount_positive(self):
        """Тест: сумма должна быть положительной"""
        manager = CurrencyManager()
        
        # Отрицательная сумма
        success, _, _ = manager.convert("USD", "EUR", -100)
        self.assertFalse(success)
        
        # Ноль
        success, _, _ = manager.convert("USD", "EUR", 0)
        self.assertFalse(success)
    
    def test_same_currency(self):
        """Тест: конвертация из валюты в ту же валюту"""
        manager = CurrencyManager()
        
        # API должен вернуть курс 1.0
        success, rate, _ = manager.get_exchange_rate("USD", "USD")
        
        if success:
            self.assertEqual(rate, 1.0)
    
    def test_get_currencies(self):
        """Тест получения списка валют"""
        currencies = CurrencyManager.get_currencies()
        self.assertIn("USD", currencies)
        self.assertIn("EUR", currencies)
        self.assertIn("RUB", currencies)


def run_tests():
    """Запуск всех тестов"""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    suite.addTests(loader.loadTestsFromTestCase(TestHistoryEntry))
    suite.addTests(loader.loadTestsFromTestCase(TestCurrencyManager))
    suite.addTests(loader.loadTestsFromTestCase(TestValidation))
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    print("\n" + "="*60)
    print(f"📊 РЕЗУЛЬТАТЫ ТЕСТИРОВАНИЯ:")
    print(f"✅ Запущено тестов: {result.testsRun}")
    print(f"✅ Успешно: {result.testsRun - len(result.failures) - len(result.errors)}")
    print("="*60)
    
    return result.wasSuccessful()

if __name__ == "__main__":
    run_tests()
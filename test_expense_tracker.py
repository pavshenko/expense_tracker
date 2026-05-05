import unittest
from datetime import datetime

class TestExpenseTracker(unittest.TestCase):
    
    def test_validate_date(self):
        """Проверка формата даты"""
        def validate_date(date_str):
            try:
                datetime.strptime(date_str, "%Y-%m-%d")
                return True
            except ValueError:
                return False
        
        self.assertTrue(validate_date("2026-05-05"))
        self.assertTrue(validate_date("2024-12-31"))
        self.assertTrue(validate_date("2025-01-01"))
        self.assertFalse(validate_date("05.05.2026"))
        self.assertFalse(validate_date("2026/05/05"))
        self.assertFalse(validate_date("2026-13-05"))
        self.assertFalse(validate_date("2026-05-32"))
        self.assertFalse(validate_date("invalid"))
        self.assertFalse(validate_date(""))
    
    def test_validate_amount_positive(self):
        """Проверка суммы (должна быть положительным числом)"""
        def validate_amount(amount_str):
            try:
                amount = float(amount_str)
                return amount > 0
            except ValueError:
                return False
        
        self.assertTrue(validate_amount("500"))
        self.assertTrue(validate_amount("10.50"))
        self.assertTrue(validate_amount("0.01"))
        self.assertTrue(validate_amount("1000"))
        self.assertFalse(validate_amount("0"))
        self.assertFalse(validate_amount("-5"))
        self.assertFalse(validate_amount("-10.5"))
        self.assertFalse(validate_amount("abc"))
        self.assertFalse(validate_amount(""))
        self.assertFalse(validate_amount("10.5.5"))
    
    def test_validate_category(self):
        """Проверка выбора категории"""
        categories = ["Еда", "Транспорт", "Развлечения", "Коммунальные услуги", "Здоровье", "Одежда", "Другое"]
        
        def is_valid_category(category):
            return category in categories
        
        self.assertTrue(is_valid_category("Еда"))
        self.assertTrue(is_valid_category("Транспорт"))
        self.assertTrue(is_valid_category("Развлечения"))
        self.assertTrue(is_valid_category("Другое"))
        self.assertFalse(is_valid_category(""))
        self.assertFalse(is_valid_category("Работа"))
        self.assertFalse(is_valid_category("Кафе"))
        self.assertFalse(is_valid_category(" "))
    
    def test_calculate_total_sum(self):
        """Проверка подсчёта общей суммы расходов"""
        expenses = [
            {"amount": 500},
            {"amount": 300},
            {"amount": 200},
            {"amount": 100},
        ]
        
        def calculate_total(expenses):
            return sum(e["amount"] for e in expenses)
        
        self.assertEqual(calculate_total(expenses), 1100)
        self.assertEqual(calculate_total([]), 0)
        self.assertEqual(calculate_total([{"amount": 0}]), 0)
        self.assertEqual(calculate_total([{"amount": 100}, {"amount": 200}]), 300)
    
    def test_filter_by_category(self):
        """Проверка фильтрации по категории"""
        expenses = [
            {"category": "Еда", "amount": 500},
            {"category": "Транспорт", "amount": 300},
            {"category": "Еда", "amount": 200},
            {"category": "Развлечения", "amount": 100},
        ]
        
        def filter_by_category(expenses, category):
            return [e for e in expenses if e["category"] == category]
        
        filtered = filter_by_category(expenses, "Еда")
        self.assertEqual(len(filtered), 2)
        self.assertEqual(filtered[0]["amount"], 500)
        self.assertEqual(filtered[1]["amount"], 200)
        
        filtered = filter_by_category(expenses, "Транспорт")
        self.assertEqual(len(filtered), 1)
        self.assertEqual(filtered[0]["amount"], 300)
        
        filtered = filter_by_category(expenses, "Здоровье")
        self.assertEqual(len(filtered), 0)
    
    def test_filter_by_date_range(self):
        """Проверка фильтрации по диапазону дат"""
        expenses = [
            {"date": "2026-05-01", "amount": 100},
            {"date": "2026-05-02", "amount": 200},
            {"date": "2026-05-03", "amount": 300},
            {"date": "2026-05-04", "amount": 400},
            {"date": "2026-05-05", "amount": 500},
        ]
        
        def filter_by_date_range(expenses, date_from, date_to):
            return [e for e in expenses if date_from <= e["date"] <= date_to]
        
        result = filter_by_date_range(expenses, "2026-05-02", "2026-05-04")
        self.assertEqual(len(result), 3)
        self.assertEqual(result[0]["amount"], 200)
        self.assertEqual(result[1]["amount"], 300)
        self.assertEqual(result[2]["amount"], 400)
        
        result = filter_by_date_range(expenses, "2026-05-01", "2026-05-01")
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["amount"], 100)
        
        result = filter_by_date_range(expenses, "2026-06-01", "2026-06-30")
        self.assertEqual(len(result), 0)
    
    def test_calculate_period_sum(self):
        """Проверка подсчёта суммы за период"""
        expenses = [
            {"date": "2026-05-01", "amount": 100},
            {"date": "2026-05-02", "amount": 200},
            {"date": "2026-05-03", "amount": 300},
            {"date": "2026-05-10", "amount": 500},
        ]
        
        def calculate_period_sum(expenses, date_from, date_to):
            total = 0
            for e in expenses:
                if date_from <= e["date"] <= date_to:
                    total += e["amount"]
            return total
        
        result = calculate_period_sum(expenses, "2026-05-01", "2026-05-03")
        self.assertEqual(result, 600)
        
        result = calculate_period_sum(expenses, "2026-05-01", "2026-05-10")
        self.assertEqual(result, 1100)
        
        result = calculate_period_sum(expenses, "2026-04-01", "2026-04-30")
        self.assertEqual(result, 0)
    
    def test_sort_by_date(self):
        """Проверка сортировки расходов по дате"""
        expenses = [
            {"date": "2026-05-03", "amount": 300},
            {"date": "2026-05-01", "amount": 100},
            {"date": "2026-05-04", "amount": 400},
            {"date": "2026-05-02", "amount": 200},
        ]
        
        def sort_by_date(expenses):
            return sorted(expenses, key=lambda x: x["date"])
        
        sorted_expenses = sort_by_date(expenses)
        self.assertEqual(sorted_expenses[0]["date"], "2026-05-01")
        self.assertEqual(sorted_expenses[1]["date"], "2026-05-02")
        self.assertEqual(sorted_expenses[2]["date"], "2026-05-03")
        self.assertEqual(sorted_expenses[3]["date"], "2026-05-04")
    
    def test_unique_categories(self):
        """Проверка получения уникальных категорий"""
        expenses = [
            {"category": "Еда"},
            {"category": "Транспорт"},
            {"category": "Еда"},
            {"category": "Развлечения"},
            {"category": "Транспорт"},
        ]
        
        def get_unique_categories(expenses):
            return list(set(e["category"] for e in expenses))
        
        categories = get_unique_categories(expenses)
        self.assertEqual(len(categories), 3)
        self.assertIn("Еда", categories)
        self.assertIn("Транспорт", categories)
        self.assertIn("Развлечения", categories)

if __name__ == "__main__":
    unittest.main()

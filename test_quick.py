"""
Быстрая проверка работоспособности тестов.
"""

from database import ArrayDatabase
from quicksort import quicksort

def test_quick():
    print("Быстрая проверка...")

    # Тест 1: Сохранение и загрузка массива
    db = ArrayDatabase("quick_test.db")
    test_array = [3, 1, 4, 1, 5]
    db.save_array("test_quick", test_array)

    loaded = db.load_array("test_quick")
    print(f"Оригинал: {test_array}")
    print(f"Загружено: {loaded}")
    print(f"Совпадает: {test_array == loaded}")

    # Тест 2: Сортировка
    sorted_array = quicksort(test_array)
    print(f"Отсортировано: {sorted_array}")

    # Тест 3: Статистика БД
    stats = db.get_array_stats()
    print(f"Статистика БД: {stats}")

    print("Проверка завершена!")

if __name__ == "__main__":
    test_quick()

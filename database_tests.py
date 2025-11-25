"""
Модуль для тестирования работы с базой данных массивов.
Реализует 5 программных тестов согласно требованиям.
"""

import time
import random
import os
from database import ArrayDatabase
from quicksort import quicksort


def generate_random_array(min_size=1, max_size=1000, min_value=-1000, max_value=1000):
    """
    Генерация случайного массива.

    Args:
        min_size (int): Минимальный размер массива
        max_size (int): Максимальный размер массива
        min_value (int): Минимальное значение элемента
        max_value (int): Максимальное значение элемента

    Returns:
        list: Случайный массив целых чисел
    """
    size = random.randint(min_size, max_size)
    return [random.randint(min_value, max_value) for _ in range(size)]


def test_add_arrays(count, db):
    """
    Тест добавления заданного количества массивов.

    Args:
        count (int): Количество добавляемых массивов
        db (ArrayDatabase): Экземпляр базы данных

    Returns:
        dict: Результаты теста - success (bool), execution_time (float)
    """
    start_time = time.time()

    success = True
    for i in range(count):
        try:
            # Генерируем случайный массив
            array = generate_random_array(min_size=5, max_size=200)

            # Сохраняем в базу данных
            result = db.save_array(f"test_array_{i:05d}", array)
            if not result:
                success = False
                break
        except Exception as e:
            print(f"Ошибка при добавлении массива {i}: {e}")
            success = False
            break

    execution_time = time.time() - start_time

    return {
        'success': success,
        'execution_time': execution_time
    }


def test_add_100_arrays(db):
    """
    Тест добавления 100 массивов.

    Args:
        db (ArrayDatabase): Экземпляр базы данных

    Returns:
        dict: Результаты теста
    """
    print("Запуск теста: Добавление 100 случайных массивов")
    result = test_add_arrays(100, db)
    print(f"Результат: Успех = {result['success']}, Время = {result['execution_time']:.4f} сек")
    return result


def test_add_1000_arrays(db):
    """
    Тест добавления 1000 массивов.

    Args:
        db (ArrayDatabase): Экземпляр базы данных

    Returns:
        dict: Результаты теста
    """
    print("Запуск теста: Добавление 1000 случайных массивов")
    result = test_add_arrays(1000, db)
    print(f"Результат: Успех = {result['success']}, Время = {result['execution_time']:.4f} сек")
    return result


def test_add_10000_arrays(db):
    """
    Тест добавления 10000 массивов.

    Args:
        db (ArrayDatabase): Экземпляр базы данных

    Returns:
        dict: Результаты теста
    """
    print("Запуск теста: Добавление 10000 случайных массивов")
    result = test_add_arrays(10000, db)
    print(f"Результат: Успех = {result['success']}, Время = {result['execution_time']:.4f} сек")
    return result


def setup_database_with_arrays(count, db_path):
    """
    Вспомогательная функция для подготовки базы данных с заданным количеством массивов.

    Args:
        count (int): Количество массивов для подготовки
        db_path (str): Путь к файлу базы данных

    Returns:
        bool: True если подготовка успешна
    """
    # Очистка базы данных
    if os.path.exists(db_path):
        os.remove(db_path)

    # Создание новой базы данных
    db = ArrayDatabase(db_path)

    # Добавление массивов
    for i in range(count):
        array = generate_random_array(min_size=10, max_size=500)
        result = db.save_array(f"setup_array_{i:05d}", array)
        if not result:
            return False

    return True


def test_load_and_sort_100_arrays(db, expected_count):
    """
    Тест выгрузки и сортировки 100 массивов из базы данных.

    Args:
        db (ArrayDatabase): Экземпляр базы данных
        expected_count (int): Ожидаемое количество записей в БД (для проверки)

    Returns:
        dict: Результаты теста - success (bool), total_time (float), average_time (float)
    """
    print(f"Запуск теста: Выгрузка и сортировка 100 массивов (БД с {expected_count} записями)")

    start_time = time.time()
    success = True
    sorting_times = []

    try:
        # Получаем список всех массивов
        all_arrays = db.get_all_arrays()

        if len(all_arrays) < expected_count:
            print(f"Ошибка: в базе данных меньше {expected_count} записей")
            return {
                'success': False,
                'total_time': time.time() - start_time,
                'average_time': 0
            }

        # Выбираем 100 случайных массивов
        selected_arrays = random.sample(all_arrays, min(100, len(all_arrays)))

        for array_info in selected_arrays:
            try:
                # Загружаем массив
                array = db.load_array(array_info['name'])
                if array is None:
                    success = False
                    break

                # Сортируем массив
                sort_start = time.time()
                sorted_array = quicksort(array)
                sort_time = time.time() - sort_start
                sorting_times.append(sort_time)

            except Exception as e:
                print(f"Ошибка при обработке массива {array_info['name']}: {e}")
                success = False
                break

    except Exception as e:
        print(f"Общая ошибка в тесте сортировки: {e}")
        success = False

    total_time = time.time() - start_time
    average_time = sum(sorting_times) / len(sorting_times) if sorting_times else 0

    print(f"Результат: Успех = {success}, Общее время = {total_time:.4f} сек, Среднее время на массив = {average_time:.6f} сек")

    return {
        'success': success,
        'total_time': total_time,
        'average_time': average_time
    }


def test_clear_database(db, expected_count):
    """
    Тест очистки базы данных.

    Args:
        db (ArrayDatabase): Экземпляр базы данных
        expected_count (int): Ожидаемое количество записей в БД перед очисткой

    Returns:
        dict: Результаты теста - success (bool), execution_time (float)
    """
    print(f"Запуск теста: Очистка базы данных ({expected_count} записей)")

    # Проверяем количество записей
    stats = db.get_array_stats()
    if stats['total_arrays'] < expected_count:
        print(f"Ошибка: в базе данных меньше {expected_count} записей")
        return {
            'success': False,
            'execution_time': 0
        }

    start_time = time.time()

    try:
        # Получаем все массивы
        all_arrays = db.get_all_arrays()

        # Удаляем все массивы
        success = True
        for array_info in all_arrays:
            result = db.delete_array(array_info['name'])
            if not result:
                success = False
                break

        # Проверяем, что база данных пуста
        final_stats = db.get_array_stats()
        if final_stats['total_arrays'] != 0:
            success = False

    except Exception as e:
        print(f"Ошибка при очистке базы данных: {e}")
        success = False

    execution_time = time.time() - start_time

    print(f"Результат: Успех = {success}, Время = {execution_time:.4f} сек")

    return {
        'success': success,
        'execution_time': execution_time
    }


def run_test_a(db_path="test_arrays.db"):
    """
    Запуск теста A: Добавление 100 массивов.
    """
    print("\n" + "="*60)
    print("TECT A: ДОБАВЛЕНИЕ 100 МАССИВОВ")
    print("="*60)

    db = ArrayDatabase(db_path)
    return test_add_100_arrays(db)


def run_test_b(db_path="test_arrays.db"):
    """
    Запуск теста B: Добавление 1000 массивов.
    """
    print("\n" + "="*60)
    print("TECT B: ДОБАВЛЕНИЕ 1000 МАССИВОВ")
    print("="*60)

    db = ArrayDatabase(db_path)
    return test_add_1000_arrays(db)


def run_test_c(db_path="test_arrays.db"):
    """
    Запуск теста C: Добавление 10000 массивов.
    """
    print("\n" + "="*60)
    print("TECT C: ДОБАВЛЕНИЕ 10000 МАССИВОВ")
    print("="*60)

    db = ArrayDatabase(db_path)
    return test_add_10000_arrays(db)


def run_test_d(db_path="test_arrays.db"):
    """
    Запуск теста D: Выгрузка и сортировка 100 массивов (3 раза для разных БД).
    """
    print("\n" + "="*60)
    print("TECT D: ВЫГРУЗКА И СОРТИРОВКА 100 МАССИВОВ")
    print("="*60)

    results = {}

    for count in [100, 1000, 10000]:
        print(f"\n--- Подготовка базы данных с {count} записями ---")

        # Подготавливаем базу данных
        setup_success = setup_database_with_arrays(count, db_path)
        if not setup_success:
            print(f"Ошибка подготовки БД с {count} записями")
            continue

        # Запускаем тест
        db = ArrayDatabase(db_path)
        result = test_load_and_sort_100_arrays(db, count)
        results[f'db_{count}_records'] = result

    return results


def run_test_e(db_path="test_arrays.db"):
    """
    Запуск теста E: Очистка базы данных (3 раза для разных БД).
    """
    print("\n" + "="*60)
    print("TECT E: ОЧИСТКА БАЗЫ ДАННЫХ")
    print("="*60)

    results = {}

    for count in [100, 1000, 10000]:
        print(f"\n--- Подготовка базы данных с {count} записями ---")

        # Подготавливаем базу данных
        setup_success = setup_database_with_arrays(count, db_path)
        if not setup_success:
            print(f"Ошибка подготовки БД с {count} записями")
            continue

        # Запускаем тест
        db = ArrayDatabase(db_path)
        result = test_clear_database(db, count)
        results[f'db_{count}_records'] = result

    return results


def run_all_tests(db_path="test_arrays.db"):
    """
    Запуск всех тестов последовательно.

    Args:
        db_path (str): Путь к файлу базы данных для тестов
    """
    print("НАЧАЛО ТЕСТИРОВАНИЯ РАБОТЫ С БАЗОЙ ДАННЫХ")
    print(f"Файл БД: {db_path}")
    print("="*80)

    results = {}

    # Тесты добавления массивов
    results['A'] = run_test_a(db_path)
    results['B'] = run_test_b(db_path)
    results['C'] = run_test_c(db_path)

    # Тесты для подготовленных баз данных
    results['D'] = run_test_d(db_path)
    results['E'] = run_test_e(db_path)

    print("\n" + "="*80)
    print("ТЕСТИРОВАНИЕ ЗАВЕРШЕНО")
    print("="*80)

    return results


if __name__ == "__main__":
    # Запуск всех тестов
    run_all_tests()

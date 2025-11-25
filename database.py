"""
Модуль для работы с базой данных SQLite.
Предоставляет функции для сохранения и загрузки массивов.
"""

import sqlite3
import json
from pathlib import Path


class ArrayDatabase:
    """
    Класс для работы с базой данных массивов.
    Использует SQLite для хранения отсортированных массивов.
    """

    def __init__(self, db_path="arrays.db"):
        """
        Инициализация базы данных.

        Args:
            db_path (str): Путь к файлу базы данных
        """
        self.db_path = db_path
        self._init_database()

    def _init_database(self):
        """
        Создание таблицы базы данных если она не существует.
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()

                # Создаем таблицу для хранения массивов
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS arrays (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL,
                        array_data TEXT NOT NULL,  -- JSON строка с массивом
                        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                        size INTEGER NOT NULL,     -- Размер массива
                        min_value INTEGER,         -- Минимальное значение
                        max_value INTEGER          -- Максимальное значение
                    )
                ''')

                # Создаем индекс для быстрого поиска по имени
                cursor.execute('''
                    CREATE INDEX IF NOT EXISTS idx_arrays_name
                    ON arrays (name)
                ''')

                conn.commit()

        except sqlite3.Error as e:
            print(f"Ошибка при инициализации базы данных: {e}")

    def save_array(self, name, array):
        """
        Сохранение массива в базу данных.

        Args:
            name (str): Название массива
            array (list): Массив целых чисел

        Returns:
            bool: True если сохранение успешно, False в противном случае
        """
        if not isinstance(array, list) or not all(isinstance(x, int) for x in array):
            print("Ошибка: массив должен содержать только целые числа")
            return False

        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()

                # Инициализируем базу данных (важно для in-memory баз данных)
                self._init_database()

                # Проверяем, существует ли уже массив с таким именем
                cursor.execute("SELECT id FROM arrays WHERE name = ?", (name,))
                existing = cursor.fetchone()

                # Преобразуем массив в JSON строку
                array_json = json.dumps(array)

                if existing:
                    # Обновляем существующий массив
                    cursor.execute('''
                        UPDATE arrays
                        SET array_data = ?, created_at = CURRENT_TIMESTAMP,
                            size = ?, min_value = ?, max_value = ?
                        WHERE name = ?
                    ''', (
                        array_json,
                        len(array),
                        min(array) if array else None,
                        max(array) if array else None,
                        name
                    ))
                else:
                    # Добавляем новый массив
                    cursor.execute('''
                        INSERT INTO arrays (name, array_data, size, min_value, max_value)
                        VALUES (?, ?, ?, ?, ?)
                    ''', (
                        name,
                        array_json,
                        len(array),
                        min(array) if array else None,
                        max(array) if array else None
                    ))

                conn.commit()
                return True

        except sqlite3.Error as e:
            print(f"Ошибка при сохранении массива: {e}")
            return False
        except Exception as e:
            print(f"Неожиданная ошибка: {e}")
            return False

    def load_array(self, name):
        """
        Загрузка массива из базы данных по имени.

        Args:
            name (str): Название массива

        Returns:
            list or None: Массив чисел или None если не найден
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()

                cursor.execute("SELECT array_data FROM arrays WHERE name = ?", (name,))
                result = cursor.fetchone()

                if result:
                    # Преобразуем JSON обратно в массив
                    return json.loads(result[0])
                else:
                    print(f"Массив с именем '{name}' не найден")
                    return None

        except sqlite3.Error as e:
            print(f"Ошибка при загрузке массива: {e}")
            return None
        except json.JSONDecodeError as e:
            print(f"Ошибка при декодировании JSON: {e}")
            return None

    def get_all_arrays(self):
        """
        Получение списка всех сохраненных массивов.

        Returns:
            list: Список словарей с информацией о массивах
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()

                cursor.execute('''
                    SELECT name, size, min_value, max_value, created_at
                    FROM arrays
                    ORDER BY created_at DESC
                ''')

                arrays = []
                for row in cursor.fetchall():
                    arrays.append({
                        'name': row[0],
                        'size': row[1],
                        'min_value': row[2],
                        'max_value': row[3],
                        'created_at': row[4]
                    })

                return arrays

        except sqlite3.Error as e:
            print(f"Ошибка при получении списка массивов: {e}")
            return []

    def delete_array(self, name):
        """
        Удаление массива из базы данных.

        Args:
            name (str): Название массива для удаления

        Returns:
            bool: True если удаление успешно, False в противном случае
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()

                cursor.execute("DELETE FROM arrays WHERE name = ?", (name,))
                conn.commit()

                # Проверяем, сколько строк было удалено
                return cursor.rowcount > 0

        except sqlite3.Error as e:
            print(f"Ошибка при удалении массива: {e}")
            return False

    def get_array_stats(self):
        """
        Получение статистики базы данных.

        Returns:
            dict: Статистика по массивам
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()

                # Общее количество массивов
                cursor.execute("SELECT COUNT(*) FROM arrays")
                total_arrays = cursor.fetchone()[0]

                # Суммарный размер всех массивов
                cursor.execute("SELECT SUM(size) FROM arrays")
                total_elements = cursor.fetchone()[0] or 0

                # Средний размер массива
                cursor.execute("SELECT AVG(size) FROM arrays")
                avg_size = cursor.fetchone()[0] or 0

                return {
                    'total_arrays': total_arrays,
                    'total_elements': total_elements,
                    'average_size': round(avg_size, 2)
                }

        except sqlite3.Error as e:
            print(f"Ошибка при получении статистики: {e}")
            return {
                'total_arrays': 0,
                'total_elements': 0,
                'average_size': 0
            }

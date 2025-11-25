"""
Модуль графического интерфейса.
Предоставляет GUI для работы с сортировкой массивов и тестированием базы данных.
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog, Menu
import csv
import random
import os
import time
from pathlib import Path
from quicksort import quicksort, quicksort_in_place
from database import ArrayDatabase


class ArraySorterGUI:
    """
    Главный класс графического интерфейса приложения.
    """

    def __init__(self, root):
        """
        Инициализация GUI приложения.

        Args:
            root (tk.Tk): Корневое окно tkinter
        """
        self.root = root
        self.db = ArrayDatabase()
        self.current_array = []
        self.sorted_array = []

        self.setup_window()
        self.create_menu()
        self.create_widgets()
        self.setup_layout()

    def setup_window(self):
        """Настройка главного окна приложения."""
        self.root.title("Сортировка Массивов")
        self.root.geometry("800x600")
        self.root.resizable(True, True)

    def create_menu(self):
        """Создание меню."""
        self.menubar = Menu(self.root)
        self.root.config(menu=self.menubar)

        # Меню Тесты
        tests_menu = Menu(self.menubar, tearoff=0)
        tests_menu.add_command(label="Запустить тесты БД", command=self.open_tests_window)
        tests_menu.add_separator()
        tests_menu.add_command(label="Тест A (100 массивов)", command=lambda: self.run_test('A'))
        tests_menu.add_command(label="Тест B (1000 массивов)", command=lambda: self.run_test('B'))
        tests_menu.add_command(label="Тест C (10000 массивов)", command=lambda: self.run_test('C'))
        tests_menu.add_command(label="Тест D (Выгрузка и сортировка)", command=lambda: self.run_test('D'))
        tests_menu.add_command(label="Тест E (Очистка БД)", command=lambda: self.run_test('E'))

        self.menubar.add_cascade(label="Тесты", menu=tests_menu)

    def create_widgets(self):
        """Создание всех виджетов интерфейса."""
        # Создаем основные фреймы
        self.create_input_frame()
        self.create_sort_frame()
        self.create_display_frame()
        self.create_save_load_frame()
        self.create_arrays_list_frame()

    def create_input_frame(self):
        """Создание фрейма для ввода массива."""
        self.input_frame = ttk.LabelFrame(self.root, text="Ввод массива", padding=10)

        ttk.Label(self.input_frame, text="Введите элементы массива (целые числа через пробел):").pack(anchor="w")

        self.input_entry = tk.Text(self.input_frame, height=3, width=50)
        self.input_entry.pack(fill="x", pady=(5, 0))
        self.input_entry.insert(tk.END, "7 3 1 9 5 2 8 4 6")  # Пример данных

        ttk.Button(self.input_frame, text="Загрузить массив", command=self.load_array_from_input).pack(pady=(10, 0))
        ttk.Button(self.input_frame, text="Загрузить из CSV", command=self.load_from_csv).pack(pady=(5, 0))
        ttk.Button(self.input_frame, text="Загрузить из TXT", command=self.load_from_txt).pack(pady=(5, 0))
        ttk.Button(self.input_frame, text="Генерировать 100 случайных", command=self.generate_random_arrays).pack(pady=(5, 0))

    def create_sort_frame(self):
        """Создание фрейма для сортировки."""
        self.sort_frame = ttk.LabelFrame(self.root, text="Сортировка", padding=10)

        ttk.Button(self.sort_frame, text="Отсортировать (quicksort)", command=self.perform_sort).pack(side="left", padx=(0, 5))
        ttk.Button(self.sort_frame, text="Отсортировать (in-place)", command=self.perform_sort_in_place).pack(side="left", padx=(0, 5))
        ttk.Button(self.sort_frame, text="Визуализировать сортировку", command=self.visualize_sort).pack(side="left")

    def create_display_frame(self):
        """Создание фрейма для отображения результатов."""
        self.display_frame = ttk.LabelFrame(self.root, text="Результаты", padding=10)

        ttk.Label(self.display_frame, text="Исходный массив:").pack(anchor="w")
        self.original_text = scrolledtext.ScrolledText(self.display_frame, height=4, width=60)
        self.original_text.pack(fill="x", pady=(0, 10))

        ttk.Label(self.display_frame, text="Отсортированный массив:").pack(anchor="w")
        self.sorted_text = scrolledtext.ScrolledText(self.display_frame, height=4, width=60)
        self.sorted_text.pack(fill="x")

        # Экспортные кнопки
        export_frame = ttk.Frame(self.display_frame)
        export_frame.pack(fill="x", pady=(10, 0))

        ttk.Button(export_frame, text="Экспорт исходного в CSV", command=self.export_original_to_csv).pack(side="left", padx=(0, 5))
        ttk.Button(export_frame, text="Экспорт исходного в TXT", command=self.export_original_to_txt).pack(side="left", padx=(0, 5))
        ttk.Button(export_frame, text="Экспорт отсортированного в CSV", command=self.export_sorted_to_csv).pack(side="left", padx=(0, 5))
        ttk.Button(export_frame, text="Экспорт отсортированного в TXT", command=self.export_sorted_to_txt).pack(side="left")

        # Делаем текстовые поля только для чтения
        self.original_text.config(state="disabled")
        self.sorted_text.config(state="disabled")

    def create_save_load_frame(self):
        """Создание фрейма для сохранения и загрузки."""
        self.save_load_frame = ttk.LabelFrame(self.root, text="Сохранение/Загрузка", padding=10)

        # Поле для имени массива
        ttk.Label(self.save_load_frame, text="Имя массива:").grid(row=0, column=0, sticky="w")
        self.array_name_entry = ttk.Entry(self.save_load_frame)
        self.array_name_entry.grid(row=0, column=1, sticky="ew", padx=(10, 0))

        # Кнопки сохранения
        ttk.Button(self.save_load_frame, text="Сохранить отсортированный", command=self.save_sorted_array).grid(row=1, column=0, pady=(10, 0))
        ttk.Button(self.save_load_frame, text="Сохранить исходный", command=self.save_original_array).grid(row=1, column=1, pady=(10, 0))

        # Кнопки загрузки
        ttk.Button(self.save_load_frame, text="Загрузить по имени", command=self.load_array_by_name).grid(row=2, column=0, pady=(10, 0))
        ttk.Button(self.save_load_frame, text="Удалить массив", command=self.delete_array_by_name).grid(row=2, column=1, pady=(10, 0))

        # Настраиваем растяжение колонок
        self.save_load_frame.columnconfigure(1, weight=1)

    def create_arrays_list_frame(self):
        """Создание фрейма для списка сохраненных массивов."""
        self.arrays_list_frame = ttk.LabelFrame(self.root, text="Сохраненные массивы", padding=10)

        # Создаем Treeview для списка массивов
        columns = ("name", "size", "min", "max", "created")
        self.arrays_tree = ttk.Treeview(self.arrays_list_frame, columns=columns, show="headings", height=8)

        # Заголовки колонок
        self.arrays_tree.heading("name", text="Имя")
        self.arrays_tree.heading("size", text="Размер")
        self.arrays_tree.heading("min", text="Мин")
        self.arrays_tree.heading("max", text="Макс")
        self.arrays_tree.heading("created", text="Создан")

        # Ширина колонок
        self.arrays_tree.column("name", width=150)
        self.arrays_tree.column("size", width=60)
        self.arrays_tree.column("min", width=60)
        self.arrays_tree.column("max", width=60)
        self.arrays_tree.column("created", width=120)

        # Добавляем скроллбар
        vsb = ttk.Scrollbar(self.arrays_list_frame, orient="vertical", command=self.arrays_tree.yview)
        self.arrays_tree.configure(yscrollcommand=vsb.set)

        # Размещаем Treeview и скроллбар
        self.arrays_tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        # Кнопки управления
        buttons_frame = ttk.Frame(self.arrays_list_frame)
        buttons_frame.pack(fill="x", pady=(5, 0))

        ttk.Button(buttons_frame, text="Обновить список", command=self.refresh_arrays_list).pack(side="left")
        ttk.Button(buttons_frame, text="Показать статистику", command=self.show_stats).pack(side="left", padx=(5, 0))
        ttk.Button(buttons_frame, text="Загрузить выбранный", command=self.load_selected_array).pack(side="left", padx=(5, 0))
        ttk.Button(buttons_frame, text="Генерировать 100 случайных", command=self.generate_random_arrays).pack(side="left", padx=(5, 0))

        # Заполняем список массивов
        self.refresh_arrays_list()

    def setup_layout(self):
        """Настройка расположения виджетов в окне."""
        # Располагаем фреймы в сетке
        self.input_frame.pack(fill="x", padx=10, pady=5)
        self.sort_frame.pack(fill="x", padx=10, pady=5)
        self.display_frame.pack(fill="both", expand=True, padx=10, pady=5)

        # Создаем нижний фрейм для правильного расположения
        bottom_frame = ttk.Frame(self.root)
        bottom_frame.pack(fill="both", expand=True, padx=10, pady=5)

        self.save_load_frame.pack(in_=bottom_frame, side="left", fill="both", expand=True, padx=(0, 5))
        self.arrays_list_frame.pack(in_=bottom_frame, side="right", fill="both", expand=True, padx=(5, 0))

    def load_array_from_input(self):
        """Загрузка массива из поля ввода."""
        try:
            text = self.input_entry.get("1.0", tk.END).strip()
            if not text:
                messagebox.showerror("Ошибка", "Введите элементы массива")
                return

            # Парсим числа из строки
            parts = text.split()
            array = []
            for part in parts:
                array.append(int(part))

            self.current_array = array
            self.display_original_array(array)
            self.sorted_array = []

            # Очищаем поле отсортированного массива
            self.sorted_text.config(state="normal")
            self.sorted_text.delete("1.0", tk.END)
            self.sorted_text.config(state="disabled")

            messagebox.showinfo("Успех", f"Массив загружен: {len(array)} элементов")

        except ValueError as e:
            messagebox.showerror("Ошибка", f"Некорректный ввод: {str(e)}\nВведите целые числа через пробел")

    def perform_sort(self):
        """Выполнение сортировки с использованием стандартного алгоритма."""
        if not self.validate_input_array():
            return

        self.sorted_array = quicksort(self.current_array.copy())
        self.display_sorted_array(self.sorted_array)

    def perform_sort_in_place(self):
        """Выполнение сортировки in-place."""
        if not self.validate_input_array():
            return

        array_copy = self.current_array.copy()
        quicksort_in_place(array_copy)
        self.sorted_array = array_copy
        self.display_sorted_array(self.sorted_array)

    def validate_input_array(self):
        """Проверка наличия массива для сортировки."""
        if not self.current_array:
            messagebox.showerror("Ошибка", "Сначала загрузите массив для сортировки")
            return False
        return True

    def display_original_array(self, array):
        """Отображение исходного массива."""
        self.original_text.config(state="normal")
        self.original_text.delete("1.0", tk.END)
        self.original_text.insert(tk.END, self.format_array(array))
        self.original_text.config(state="disabled")

    def display_sorted_array(self, array):
        """Отображение отсортированного массива."""
        self.sorted_text.config(state="normal")
        self.sorted_text.delete("1.0", tk.END)
        self.sorted_text.insert(tk.END, self.format_array(array))
        self.sorted_text.config(state="disabled")

    def format_array(self, array):
        """Форматирование массива для отображения."""
        if not array:
            return "Массив пуст"

        # Разбиваем на строки для лучшей читаемости
        line_length = 80
        result = ""
        current_line = ""

        for i, num in enumerate(array):
            num_str = str(num)
            if current_line and len(current_line + " " + num_str) > line_length:
                result += current_line + "\n"
                current_line = num_str
            else:
                if current_line:
                    current_line += " " + num_str
                else:
                    current_line = num_str

        if current_line:
            result += current_line

        return result

    def save_sorted_array(self):
        """Сохранение отсортированного массива."""
        if not self.validate_sorted_array():
            return

        name = self.array_name_entry.get().strip()
        if not name:
            messagebox.showerror("Ошибка", "Введите имя массива")
            return

        if self.db.save_array(name, self.sorted_array):
            messagebox.showinfo("Успех", f"Отсортированный массив '{name}' сохранен")
            self.refresh_arrays_list()
        else:
            messagebox.showerror("Ошибка", "Не удалось сохранить массив")

    def save_original_array(self):
        """Сохранение исходного массива."""
        if not self.current_array:
            messagebox.showerror("Ошибка", "Нет массива для сохранения")
            return

        name = self.array_name_entry.get().strip()
        if not name:
            messagebox.showerror("Ошибка", "Введите имя массива")
            return

        if self.db.save_array(name, self.current_array):
            messagebox.showinfo("Успех", f"Исходный массив '{name}' сохранен")
            self.refresh_arrays_list()
        else:
            messagebox.showerror("Ошибка", "Не удалось сохранить массив")

    def validate_sorted_array(self):
        """Проверка наличия отсортированного массива."""
        if not self.sorted_array:
            messagebox.showerror("Ошибка", "Сначала выполните сортировку массива")
            return False
        return True

    def load_array_by_name(self):
        """Загрузка массива по имени."""
        name = self.array_name_entry.get().strip()
        if not name:
            messagebox.showerror("Ошибка", "Введите имя массива для загрузки")
            return

        array = self.db.load_array(name)
        if array is not None:
            self.current_array = array
            self.display_original_array(array)
            self.sorted_array = []

            # Очищаем поле отсортированного массива
            self.sorted_text.config(state="normal")
            self.sorted_text.delete("1.0", tk.END)
            self.sorted_text.config(state="disabled")

            messagebox.showinfo("Успех", f"Массив '{name}' загружен: {len(array)} элементов")
        else:
            messagebox.showerror("Ошибка", f"Массив '{name}' не найден")

    def delete_array_by_name(self):
        """Удаление массива по имени."""
        name = self.array_name_entry.get().strip()
        if not name:
            messagebox.showerror("Ошибка", "Введите имя массива для удаления")
            return

        if messagebox.askyesno("Подтверждение", f"Удалить массив '{name}'?"):
            if self.db.delete_array(name):
                messagebox.showinfo("Успех", f"Массив '{name}' удален")
                self.refresh_arrays_list()
            else:
                messagebox.showerror("Ошибка", f"Не удалось удалить массив '{name}'")

    def refresh_arrays_list(self):
        """Обновление списка сохраненных массивов."""
        # Очищаем текущие элементы
        for item in self.arrays_tree.get_children():
            self.arrays_tree.delete(item)

        # Загружаем список массивов
        arrays = self.db.get_all_arrays()

        for array_info in arrays:
            self.arrays_tree.insert("", "end", values=(
                array_info['name'],
                array_info['size'],
                array_info.get('min_value', '-'),
                array_info.get('max_value', '-'),
                array_info['created_at']
            ))

    def load_selected_array(self):
        """Загрузка выбранного массива из списка."""
        selected_item = self.arrays_tree.selection()
        if not selected_item:
            messagebox.showwarning("Предупреждение", "Выберите массив из списка")
            return

        # Получаем имя выбранного массива
        values = self.arrays_tree.item(selected_item[0], "values")
        name = values[0]

        # Загружаем массив
        array = self.db.load_array(name)
        if array is not None:
            self.current_array = array
            self.display_original_array(array)
            self.sorted_array = []

            # Очищаем поле отсортированного массива
            self.sorted_text.config(state="normal")
            self.sorted_text.delete("1.0", tk.END)
            self.sorted_text.config(state="disabled")

            messagebox.showinfo("Успех", f"Массив '{name}' загружен: {len(array)} элементов")

    def show_stats(self):
        """Отображение статистики базы данных."""
        stats = self.db.get_array_stats()

        stats_text = f"""Статистика массивов:
• Общее количество массивов: {stats['total_arrays']}
• Общее количество элементов: {stats['total_elements']}
• Средний размер массива: {stats['average_size']}"""

        messagebox.showinfo("Статистика", stats_text)

    def generate_random_arrays(self):
        """Генерация и сохранение 100 случайных массивов в базу данных и .txt файлы."""
        try:
            print("Начало генерации 100 случайных массивов")
            self.root.config(cursor="watch")
            self.root.update()

            # Создаем папку для .txt файлов если не существует
            random_dir = Path("random_arrays")
            random_dir.mkdir(exist_ok=True)

            saved_files_count = 0
            saved_db_count = 0

            for i in range(1, 101):
                size = random.randint(5, 50)  # Размер от 5 до 50 элементов
                array = [random.randint(-100, 100) for _ in range(size)]
                name = f"random_{i:03d}"
                print(f"Генерирую массив {name}, размер {size}")

                # Сохраняем в базу данных
                if self.db.save_array(name, array):
                    saved_db_count += 1

                # Сохраняем в .txt файл
                file_path = random_dir / f"{name}.txt"
                try:
                    content = ' '.join(str(x) for x in array)
                    with open(file_path, 'w', encoding='utf-8') as f:
                        f.write(content)
                    saved_files_count += 1
                    print(f"Сохранен файл {file_path}")
                except Exception as file_e:
                    print(f"Не удалось сохранить файл {file_path}: {file_e}")

            self.root.config(cursor="")
            messagebox.showinfo("Успех",
                              f"Сгенерировано и сохранено:\n"
                              f"В базу данных: {saved_db_count} массивов\n"
                              f"В файлы .txt: {saved_files_count} файл(ов)\n"
                              f"Файлы сохранены в папке '{random_dir}'")
            print(f"Конец генерации, в БД сохранено {saved_db_count}, файлов {saved_files_count}")
            self.refresh_arrays_list()
        except Exception as e:
            self.root.config(cursor="")
            messagebox.showerror("Ошибка", f"Не удалось сгенерировать массивы: {str(e)}")
            print(f"Exception in generate_random_arrays: {e}")

    def load_from_csv(self):
        """Загрузка массива из CSV файла."""
        file_path = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv")])
        if not file_path:
            return

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                array = []
                for row in reader:
                    for item in row:
                        array.append(int(item.strip()))
                if array:
                    self.current_array = array
                    self.display_original_array(array)
                    self.sorted_array = []

                    # Очищаем поле отсортированного массива
                    self.sorted_text.config(state="normal")
                    self.sorted_text.delete("1.0", tk.END)
                    self.sorted_text.config(state="disabled")

                    messagebox.showinfo("Успех", f"Массив загружен из CSV: {len(array)} элементов")
                else:
                    messagebox.showerror("Ошибка", "CSV файл пуст или не содержит чисел")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить файл: {str(e)}")

    def load_from_txt(self):
        """Загрузка массива из TXT файла."""
        file_path = filedialog.askopenfilename(filetypes=[("Text files", "*.txt")])
        if not file_path:
            return

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                parts = content.replace(',', ' ').split()
                array = [int(p.strip()) for p in parts if p.strip()]
                if array:
                    self.current_array = array
                    self.display_original_array(array)
                    self.sorted_array = []

                    # Очищаем поле отсортированного массива
                    self.sorted_text.config(state="normal")
                    self.sorted_text.delete("1.0", tk.END)
                    self.sorted_text.config(state="disabled")

                    messagebox.showinfo("Успех", f"Массив загружен из TXT: {len(array)} элементов")
                else:
                    messagebox.showerror("Ошибка", "TXT файл пуст или не содержит чисел")
        except ValueError as e:
            messagebox.showerror("Ошибка", f"Некорректные данные в файле: {str(e)}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить файл: {str(e)}")

    def export_original_to_csv(self):
        """Экспорт исходного массива в CSV."""
        if not self.current_array:
            messagebox.showerror("Ошибка", "Нет массива для экспорта")
            return

        file_path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
        if not file_path:
            return

        try:
            with open(file_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(self.current_array)
            messagebox.showinfo("Успех", "Массив экспортирован в CSV")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось экспортировать: {str(e)}")

    def export_original_to_txt(self):
        """Экспорт исходного массива в TXT."""
        if not self.current_array:
            messagebox.showerror("Ошибка", "Нет массива для экспорта")
            return

        file_path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text files", "*.txt")])
        if not file_path:
            return

        try:
            content = ' '.join(str(x) for x in self.current_array)
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            messagebox.showinfo("Успех", "Массив экспортирован в TXT")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось экспортировать: {str(e)}")

    def export_sorted_to_csv(self):
        """Экспорт отсортированного массива в CSV."""
        if not self.sorted_array:
            messagebox.showerror("Ошибка", "Нет отсортированного массива для экспорта")
            return

        file_path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
        if not file_path:
            return

        try:
            with open(file_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(self.sorted_array)
            messagebox.showinfo("Успех", "Отсортированный массив экспортирован в CSV")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось экспортировать: {str(e)}")

    def export_sorted_to_txt(self):
        """Экспорт отсортированного массива в TXT."""
        if not self.sorted_array:
            messagebox.showerror("Ошибка", "Нет отсортированного массива для экспорта")
            return

        file_path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text files", "*.txt")])
        if not file_path:
            return

        try:
            content = ' '.join(str(x) for x in self.sorted_array)
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            messagebox.showinfo("Успех", "Отсортированный массив экспортирован в TXT")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось экспортировать: {str(e)}")

    def visualize_sort(self):
        """Визуализация процесса сортировки."""
        if not self.current_array:
            messagebox.showerror("Ошибка", "Нет массива для визуализации")
            return

        vis_window = tk.Toplevel(self.root)
        vis_window.title("Визуализация сортировки")
        vis_window.geometry("800x500")

        canvas = tk.Canvas(vis_window, bg='white')
        canvas.pack(fill="both", expand=True)

        sorted_array = quicksort(self.current_array.copy())
        max_val = max(max(self.current_array), max(sorted_array)) if self.current_array else 1
        n = len(self.current_array)
        bar_width = 800 // n if n > 0 else 50

        # Отрисовать исходный массив вверху
        ttk.Label(vis_window, text="Исходный массив").pack()
        for i, val in enumerate(self.current_array):
            height = (val / max_val) * 200
            x0 = i * bar_width
            y0 = 50 + (200 - height)
            x1 = (i+1) * bar_width
            y1 = 250
            canvas.create_rectangle(x0, y0, x1, y1, fill='red')

        # Отрисовать отсортированный массив внизу
        ttk.Label(vis_window, text="Отсортированный массив").pack()
        for i, val in enumerate(sorted_array):
            height = (val / max_val) * 200
            x0 = i * bar_width
            y0 = 300 + (200 - height)
            x1 = (i+1) * bar_width
            y1 = 500
            canvas.create_rectangle(x0, y0, x1, y1, fill='green')

        # Показать в главном окне
        self.sorted_array = sorted_array
        self.display_sorted_array(self.sorted_array)

    def open_tests_window(self):
        """Открытие окна с тестами базы данных."""
        tests_window = tk.Toplevel(self.root)
        tests_window.title("Тесты базы данных")
        tests_window.geometry("900x700")

        # Создаем notebook для вкладок
        notebook = ttk.Notebook(tests_window)
        notebook.pack(fill="both", expand=True, padx=10, pady=10)

        # Вкладка с описанием тестов
        description_tab = ttk.Frame(notebook)
        notebook.add(description_tab, text="Описание тестов")

        # Добавляем описание тестов
        description_text = scrolledtext.ScrolledText(description_tab, wrap=tk.WORD, padx=10, pady=10)
        description_text.pack(fill="both", expand=True)

        description_content = """Тесты работы с базой данных массивов:

Тест A: Добавление 100 массивов
- Генерируются случайные массивы разного размера
- Каждый массив сохраняется в базу данных
- Результат: успех/неудача и время выполнения

Тест B: Добавление 1000 массивов
- Аналогично тесту А, но с большим количеством массивов

Тест C: Добавление 10000 массивов
- Аналогично предыдущим тестам, но с еще большим количеством

Тест D: Выгрузка и сортировка 100 массивов
- Запускается 3 раза для БД с 100, 1000 и 10000 записей
- Из базы данных случайным образом выбираются 100 массивов
- Каждый массив сортируется с помощью quicksort
- Результат: успех/неудача, общее время и среднее время на массив

Тест E: Очистка базы данных
- Запускается 3 раза для БД с 100, 1000 и 10000 записей
- Удаляются все массивы из базы данных
- Проверяется, что база данных пуста
- Результат: успех/неудача и время выполнения

Все тесты работают напрямую с функциями программы и не являются частью графического интерфейса пользователя."""

        description_text.insert(tk.END, description_content)
        description_text.config(state="disabled")

        # Вкладка с результатами
        results_tab = ttk.Frame(notebook)
        notebook.add(results_tab, text="Результаты")

        # Создаем фрейм для кнопок тестов
        buttons_frame = ttk.Frame(results_tab)
        buttons_frame.pack(fill="x", pady=(10, 0))

        ttk.Button(buttons_frame, text="Тест A (100)", command=lambda: self.run_single_test('A', results_text)).pack(side="left", padx=(0, 5))
        ttk.Button(buttons_frame, text="Тест B (1000)", command=lambda: self.run_single_test('B', results_text)).pack(side="left", padx=(0, 5))
        ttk.Button(buttons_frame, text="Тест C (10000)", command=lambda: self.run_single_test('C', results_text)).pack(side="left", padx=(0, 5))
        ttk.Button(buttons_frame, text="Тест D (Выгрузка)", command=lambda: self.run_single_test('D', results_text)).pack(side="left", padx=(0, 5))
        ttk.Button(buttons_frame, text="Тест E (Очистка)", command=lambda: self.run_single_test('E', results_text)).pack(side="left", padx=(0, 5))
        ttk.Button(buttons_frame, text="Все тесты", command=lambda: self.run_single_test('ALL', results_text)).pack(side="left", padx=(0, 5))
        ttk.Button(buttons_frame, text="Очистить", command=lambda: results_text.delete(1.0, tk.END)).pack(side="left", padx=(10, 0))

        # Создаем поле для результатов
        results_text = scrolledtext.ScrolledText(results_tab, wrap=tk.WORD, padx=10, pady=10)
        results_text.pack(fill="both", expand=True, pady=(10, 0))

        # Поле для статуса
        status_frame = ttk.Frame(results_tab)
        status_frame.pack(fill="x", pady=(5, 0))

        self.test_status_label = ttk.Label(status_frame, text="Готов к запуску тестов")
        self.test_status_label.pack(side="left")

        # Progress bar
        self.test_progress = ttk.Progressbar(status_frame, mode='determinate', length=200)
        self.test_progress.pack(side="right")

    def run_test(self, test_type):
        """Запуск теста из меню."""
        self.open_tests_window()

    def generate_random_array(self, min_size=1, max_size=1000, min_value=-1000, max_value=1000):
        """Генерация случайного массива."""
        size = random.randint(min_size, max_size)
        return [random.randint(min_value, max_value) for _ in range(size)]

    def setup_database_with_arrays(self, count, db_path):
        """Подготовка базы данных с заданным количеством массивов."""
        if os.path.exists(db_path):
            os.remove(db_path)

        db = ArrayDatabase(db_path)

        for i in range(count):
            array = self.generate_random_array(min_size=10, max_size=500)
            db.save_array(f"setup_array_{i:05d}", array)

        return True

    def run_single_test(self, test_type, results_text):
        """Запуск отдельного теста."""
        def log_result(message):
            results_text.insert(tk.END, message + "\n")
            results_text.see(tk.END)
            results_text.update()

        def update_status(message, progress=None):
            self.test_status_label.config(text=message)
            if progress is not None:
                self.test_progress.config(value=progress)
            self.test_status_label.update()

        update_status("Запуск тестов...")
        self.test_progress.config(mode='determinate', maximum=100)
        self.test_progress.config(value=0)

        try:
            if test_type in ['A', 'B', 'C', 'ALL']:
                # Тесты добавления массивов
                if test_type == 'A':
                    count = 100
                elif test_type == 'B':
                    count = 1000
                elif test_type == 'C':
                    count = 10000
                else:
                    count = 100

                update_status(f"Запуск теста {'A' if count == 100 else 'B' if count == 1000 else 'C'} ({count} массивов)...")

                start_time = time.time()

                success = True
                test_db_path = f"test_{count}_arrays.db"
                db = ArrayDatabase(test_db_path)

                for i in range(count):
                    try:
                        array = self.generate_random_array(min_size=5, max_size=200)
                        if not db.save_array(f"test_array_{i:05d}", array):
                            success = False
                            break
                    except Exception as e:
                        log_result(f"Ошибка при сохранении массива {i}: {e}")
                        success = False
                        break

                    if i % (count // 10) == 0:  # Обновлять каждые 10%
                        update_status(f"Сохранено {i}/{count} массивов...", (i / count) * 100)

                execution_time = time.time() - start_time

                log_result(f"{'='*60}")
                log_result(f"TECT {test_type}: ДОБАВЛЕНИЕ {count} МАССИВОВ")
                log_result(f"{'='*60}")
                log_result(f"Результат: Успех = {success}, Время = {execution_time:.4f} сек")

            elif test_type == 'D':
                update_status("Запуск теста D (выгрузка и сортировка)...")
                log_result(f"{'='*80}")
                log_result("TECT D: ВЫГРУЗКА И СОРТИРОВКА 100 МАССИВОВ")
                log_result('='*80)

                for db_size in [100, 1000, 10000]:
                    update_status(f"Подготовка БД с {db_size} записями...")
                    test_db_path = f"test_d_{db_size}.db"
                    self.setup_database_with_arrays(db_size, test_db_path)

                    update_status(f"Сортировка 100 массивов из БД с {db_size} записями...")
                    db = ArrayDatabase(test_db_path)
                    all_arrays = db.get_all_arrays()

                    if len(all_arrays) < db_size:
                        log_result(f"Ошибка: в БД меньше {db_size} записей")
                        continue

                    # Выбираем 100 случайных массивов (или все, если меньше 100)
                    selected_arrays = random.sample(all_arrays, min(100, len(all_arrays)))

                    start_time = time.time()
                    success = True
                    sorting_times = []

                    for array_info in selected_arrays:
                        array = db.load_array(array_info['name'])
                        if array is None:
                            success = False
                            break

                        sort_start = time.time()
                        quicksort(array)
                        sort_time = time.time() - sort_start
                        sorting_times.append(sort_time)

                    total_time = time.time() - start_time
                    avg_time = sum(sorting_times) / len(sorting_times) if sorting_times else 0

                    log_result(f"БД с {db_size} записями: Успех = {success}, Общее время = {total_time:.4f} сек, Среднее время на массив = {avg_time:.6f} сек")

            elif test_type == 'E':
                update_status("Запуск теста E (очистка БД)...")
                log_result(f"{'='*60}")
                log_result("TECT E: ОЧИСТКА БАЗЫ ДАННЫХ")
                log_result('='*60)

                for db_size in [100, 1000, 10000]:
                    update_status(f"Подготовка БД с {db_size} записями...")
                    test_db_path = f"test_e_{db_size}.db"
                    self.setup_database_with_arrays(db_size, test_db_path)

                    update_status(f"Очистка БД с {db_size} записями...")
                    db = ArrayDatabase(test_db_path)
                    stats = db.get_array_stats()

                    if stats['total_arrays'] < db_size:
                        log_result(f"Ошибка: в БД меньше {db_size} записей")
                        continue

                    start_time = time.time()
                    success = True

                    all_arrays = db.get_all_arrays()
                    for array_info in all_arrays:
                        if not db.delete_array(array_info['name']):
                            success = False
                            break

                    # Проверяем, что БД пуста
                    final_stats = db.get_array_stats()
                    if final_stats['total_arrays'] != 0:
                        success = False

                    execution_time = time.time() - start_time

                    log_result(f"БД с {db_size} записями: Успех = {success}, Время = {execution_time:.4f} сек")

            elif test_type == 'ALL':
                update_status("Запуск всех тестов...")
                # Запускаем все тесты последовательно
                for test_letter in ['A', 'B', 'C', 'D', 'E']:
                    self.run_single_test(test_letter, results_text)

            update_status("Тесты завершены", 100)

        except Exception as e:
            update_status(f"Ошибка: {str(e)}")
            log_result(f"Ошибка выполнения теста: {str(e)}")


def run_app():
    """Запуск приложения."""
    root = tk.Tk()
    app = ArraySorterGUI(root)
    root.mainloop()


if __name__ == "__main__":
    run_app()

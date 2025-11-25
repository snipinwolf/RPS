"""
Модуль графического интерфейса.
Предоставляет GUI для работы с сортировкой массивов.
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
import csv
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
        self.create_widgets()
        self.setup_layout()

    def setup_window(self):
        """Настройка главного окна приложения."""
        self.root.title("Сортировка Массивов")
        self.root.geometry("800x600")
        self.root.resizable(True, True)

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



def run_app():
    """Запуск приложения."""
    root = tk.Tk()
    app = ArraySorterGUI(root)
    root.mainloop()


if __name__ == "__main__":
    run_app()

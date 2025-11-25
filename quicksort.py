"""
Модуль для реализации быстрой сортировки (quicksort).
Предоставляет функцию быстрой сортировки массива целых чисел.
"""


def quicksort(arr):
    """
    Быстрая сортировка массива целых чисел.
    Использует рекурсивный алгоритм quicksort.

    Args:
        arr (list): Список целых чисел для сортировки

    Returns:
        list: Отсортированный список целых чисел
    """
    # Если массив пустой или содержит один элемент, считаем его отсортированным
    if len(arr) <= 1:
        return arr

    # Выбираем опорный элемент (pivot) - средний элемент массива
    pivot_index = len(arr) // 2
    pivot = arr[pivot_index]

    # Создаем подмассивы для элементов меньше и больше опорного
    left = []   # Элементы меньше опорного
    right = []  # Элементы больше опорного
    equal = []  # Элементы равные опорному

    # Разделяем массив на три части
    for element in arr:
        if element < pivot:
            left.append(element)
        elif element > pivot:
            right.append(element)
        else:
            equal.append(element)

    # Рекурсивно сортируем левую и правую части, объединяем результаты
    return quicksort(left) + equal + quicksort(right)


def quicksort_in_place(arr, low=None, high=None):
    """
    Быстрая сортировка in-place (на месте).
    Более эффективная версия, которая не создает новые массивы.

    Args:
        arr (list): Список для сортировки на месте
        low (int): Индекс начала сортировки (по умолчанию 0)
        high (int): Индекс конца сортировки (по умолчанию len(arr)-1)

    Returns:
        None: Массив сортируется на месте
    """
    if low is None:
        low = 0
    if high is None:
        high = len(arr) - 1

    if low < high:
        # Разделяем массив и получаем индекс опорного элемента
        pivot_index = partition(arr, low, high)

        # Рекурсивно сортируем левую и правую части
        quicksort_in_place(arr, low, pivot_index - 1)
        quicksort_in_place(arr, pivot_index + 1, high)


def partition(arr, low, high):
    """
    Функция разделения массива.
    Выбирает опорный элемент и переставляет элементы массива таким образом,
    что элементы меньше опорного оказываются слева, а больше - справа.

    Args:
        arr (list): Массив для разделения
        low (int): Начальный индекс
        high (int): Конечный индекс

    Returns:
        int: Индекс опорного элемента после разделения
    """
    # Выбираем опорный элемент (крайний правый)
    pivot = arr[high]

    # Индекс меньшего элемента
    i = low - 1

    for j in range(low, high):
        # Если текущий элемент меньше или равен опорному
        if arr[j] <= pivot:
            i += 1
            # Меняем местами
            arr[i], arr[j] = arr[j], arr[i]

    # Ставим опорный элемент на свое место
    arr[i + 1], arr[high] = arr[high], arr[i + 1]

    return i + 1

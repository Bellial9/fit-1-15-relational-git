"""
Модуль алгоритмів сортування.
Найкраще з обох версій + додаткові покращення.
"""

from __future__ import annotations
from typing import TypeVar, Sequence, Callable, Any
from bisect import insort_left
import statistics
from timeit import timeit

T = TypeVar('T')


# ==================== АЛГОРИТМИ СОРТУВАННЯ ====================

def bubble_sort(
    arr: Sequence[T],
    *,
    key: Callable[[T], Any] | None = None,
    reverse: bool = False
) -> list[T]:
    """
    Сортування бульбашкою з оптимізацією раннього виходу.
    
    Складність: O(n²) найгірший, O(n) найкращий (відсортований)
    Стабільний: Так
    """
    if len(arr) <= 1:
        return list(arr)
    
    a = list(arr)
    n = len(a)
    get_key = key or (lambda x: x)
    
    for i in range(n - 1):
        swapped = False
        for j in range(n - 1 - i):
            left, right = get_key(a[j]), get_key(a[j + 1])
            should_swap = left < right if reverse else left > right
            
            if should_swap:
                a[j], a[j + 1] = a[j + 1], a[j]
                swapped = True
        
        if not swapped:
            break
    
    return a


def selection_sort(
    arr: Sequence[T],
    *,
    key: Callable[[T], Any] | None = None,
    reverse: bool = False
) -> list[T]:
    """
    Сортування вибором.
    
    Складність: O(n²) завжди
    Переваги: Мінімум обмінів O(n) — добре для важких swap операцій
    Стабільний: Ні
    """
    if len(arr) <= 1:
        return list(arr)
    
    a = list(arr)
    n = len(a)
    get_key = key or (lambda x: x)
    
    for i in range(n - 1):
        target_idx = i
        target_key = get_key(a[i])
        
        for j in range(i + 1, n):
            current_key = get_key(a[j])
            is_better = current_key > target_key if reverse else current_key < target_key
            
            if is_better:
                target_idx = j
                target_key = current_key
        
        if target_idx != i:
            a[i], a[target_idx] = a[target_idx], a[i]
    
    return a


def insertion_sort(
    arr: Sequence[T],
    *,
    key: Callable[[T], Any] | None = None,
    reverse: bool = False
) -> list[T]:
    """
    Сортування вставками.
    
    Складність: O(n²) найгірший, O(n) для майже відсортованих
    Стабільний: Так
    Найкращий вибір серед O(n²) для малих масивів
    """
    if len(arr) <= 1:
        return list(arr)
    
    a = list(arr)
    get_key = key or (lambda x: x)
    
    for i in range(1, len(a)):
        current = a[i]
        current_key = get_key(current)
        j = i - 1
        
        while j >= 0:
            compare_key = get_key(a[j])
            should_shift = compare_key < current_key if reverse else compare_key > current_key
            
            if not should_shift:
                break
            
            a[j + 1] = a[j]
            j -= 1
        
        a[j + 1] = current
    
    return a


def insertion_sort_bisect(
    arr: Sequence[T],
    *,
    key: Callable[[T], Any] | None = None,
    reverse: bool = False
) -> list[T]:
    """
    Сортування вставками з бінарним пошуком.
    
    Складність: O(n²) через зсуви, але O(n log n) порівнянь
    🏆 Найшвидший серед O(n²) алгоритмів!
    
    Примітка: key/reverse підтримуються через обгортку
    """
    if len(arr) <= 1:
        return list(arr)
    
    # Для key/reverse використовуємо декорування
    if key or reverse:
        decorated = [(key(x) if key else x, i, x) for i, x in enumerate(arr)]
        decorated_sorted = insertion_sort_bisect(decorated)
        if reverse:
            decorated_sorted = decorated_sorted[::-1]
        return [x[2] for x in decorated_sorted]
    
    a = list(arr)
    for i in range(1, len(a)):
        if a[i] < a[i - 1]:
            item = a.pop(i)
            insort_left(a, item, hi=i)
    
    return a


def shell_sort(
    arr: Sequence[T],
    *,
    key: Callable[[T], Any] | None = None,
    reverse: bool = False
) -> list[T]:
    """
    Сортування Шелла — покращене сортування вставками.
    
    Складність: O(n log²n) до O(n^1.5) залежно від gaps
    Стабільний: Ні
    """
    if len(arr) <= 1:
        return list(arr)
    
    a = list(arr)
    n = len(a)
    get_key = key or (lambda x: x)
    
    # Послідовність Марцина Ціури (емпірично оптимальна)
    gaps = [701, 301, 132, 57, 23, 10, 4, 1]
    
    for gap in gaps:
        if gap >= n:
            continue
        
        for i in range(gap, n):
            current = a[i]
            current_key = get_key(current)
            j = i
            
            while j >= gap:
                compare_key = get_key(a[j - gap])
                should_shift = compare_key < current_key if reverse else compare_key > current_key
                
                if not should_shift:
                    break
                
                a[j] = a[j - gap]
                j -= gap
            
            a[j] = current
    
    return a


def python_sort(
    arr: Sequence[T],
    *,
    key: Callable[[T], Any] | None = None,
    reverse: bool = False
) -> list[T]:
    """
    Вбудований Timsort — найшвидший у 99.9% випадків.
    
    Складність: O(n log n)
    Стабільний: Так
    """
    return sorted(arr, key=key, reverse=reverse)


# ==================== БЕНЧМАРК ====================

def benchmark(sort_func, data: list, runs: int = 10) -> float:
    """Повертає середній час у мілісекундах."""
    times = []
    for _ in range(runs):
        copy_data = data[:]
        t = timeit(lambda: sort_func(copy_data), number=1)
        times.append(t)
    return statistics.mean(times) * 1000


def run_benchmark():
    """Запуск повного бенчмарку."""
    import random
    
    sizes = [100, 500, 1000, 2000]
    algorithms = [
        ("Bubble", bubble_sort),
        ("Selection", selection_sort),
        ("Insertion", insertion_sort),
        ("Insert+bisect", insertion_sort_bisect),
        ("Shell", shell_sort),
        ("Timsort", python_sort),
    ]
    
    print("\n" + "=" * 80)
    print("🚀 БЕНЧМАРК АЛГОРИТМІВ СОРТУВАННЯ")
    print("=" * 80)
    
    # Заголовок
    header = f"{'Розмір':>8} |"
    for name, _ in algorithms:
        header += f" {name:>12}"
    print(header)
    print("-" * 80)
    
    for size in sizes:
        # Випадкові дані
        data = [random.randint(0, 10000) for _ in range(size)]
        
        row = f"{size:>8} |"
        for name, func in algorithms:
            ms = benchmark(func, data)
            row += f" {ms:>10.2f}ms"
        print(row)
    
    print("-" * 80)
    print("💡 Менше = краще. Timsort завжди перемагає на великих даних!")


# ==================== ТЕСТУВАННЯ ====================

def run_tests():
    """Повний набір тестів."""
    import random
    
    print("=" * 80)
    print("🧪 ТЕСТУВАННЯ АЛГОРИТМІВ СОРТУВАННЯ")
    print("=" * 80)
    
    algorithms = [
        ("Bubble Sort", bubble_sort),
        ("Selection Sort", selection_sort),
        ("Insertion Sort", insertion_sort),
        ("Insertion+bisect", insertion_sort_bisect),
        ("Shell Sort", shell_sort),
        ("Python sorted()", python_sort),
    ]
    
    test_cases = [
        ("Порожній", []),
        ("Один елемент", [42]),
        ("Відсортований", [1, 2, 3, 4, 5]),
        ("Зворотній", [5, 4, 3, 2, 1]),
        ("Дублікати", [3, 1, 4, 1, 5, 9, 2, 6, 5, 3]),
        ("Негативні", [-5, 3, -1, 0, 2, -3]),
        ("Випадковий", [random.randint(-100, 100) for _ in range(20)]),
    ]
    
    all_passed = True
    
    # 1. Тест коректності
    print("\n📋 Тест коректності:")
    print("-" * 80)
    
    for case_name, arr in test_cases:
        expected = sorted(arr)
        passed = True
        
        for alg_name, alg in algorithms:
            result = alg(arr)
            if result != expected:
                print(f"❌ {alg_name} провалив '{case_name}': {result} != {expected}")
                passed = False
                all_passed = False
        
        status = "✅" if passed else "❌"
        display = arr if len(arr) <= 10 else arr[:10] + ["..."]
        print(f"{status} {case_name}: {display}")
    
    # 2. Тест reverse
    print("\n🔄 Тест reverse=True:")
    print("-" * 80)
    
    arr = [3, 1, 4, 1, 5, 9, 2, 6]
    expected_rev = sorted(arr, reverse=True)
    
    for alg_name, alg in algorithms:
        result = alg(arr, reverse=True)
        status = "✅" if result == expected_rev else "❌"
        if result != expected_rev:
            all_passed = False
        print(f"{status} {alg_name}: {result}")
    
    # 3. Тест key функції
    print("\n🔑 Тест key функції:")
    print("-" * 80)
    
    words = ["banana", "pie", "apple", "fig", "cherry"]
    expected_by_len = sorted(words, key=len)
    
    for alg_name, alg in algorithms:
        result = alg(words, key=len)
        status = "✅" if result == expected_by_len else "❌"
        if result != expected_by_len:
            all_passed = False
        print(f"{status} {alg_name} (by len): {result}")
    
    # 4. Тест key + reverse
    print("\n🔑🔄 Тест key + reverse:")
    print("-" * 80)
    
    people = [("Анна", 25), ("Борис", 30), ("Віка", 20)]
    expected = sorted(people, key=lambda x: x[1], reverse=True)
    
    for alg_name, alg in algorithms:
        result = alg(people, key=lambda x: x[1], reverse=True)
        status = "✅" if result == expected else "❌"
        if result != expected:
            all_passed = False
        ages = [p[1] for p in result]
        print(f"{status} {alg_name} (by age, desc): {ages}")
    
    # 5. Тест незмінності оригіналу
    print("\n🔒 Тест незмінності оригіналу:")
    print("-" * 80)
    
    original = [3, 1, 4, 1, 5]
    for alg_name, alg in algorithms:
        test_arr = original.copy()
        _ = alg(test_arr)
        if test_arr != original:
            print(f"❌ {alg_name} змінив оригінал!")
            all_passed = False
    
    print("✅ Всі алгоритми не змінюють оригінал")
    
    # Підсумок
    print("\n" + "=" * 80)
    if all_passed:
        print("🎉 ВСІ ТЕСТИ ПРОЙДЕНО!")
    else:
        print("⚠️  Деякі тести провалено!")
    print("=" * 80)
    
    return all_passed


# ==================== ГОЛОВНИЙ БЛОК ====================

if __name__ == "__main__":
    # Демонстрація
    print("📌 ДЕМОНСТРАЦІЯ:")
    arr = [64, 34, 25, 12, 22, 11, 90]
    print(f"Оригінал:        {arr}")
    print(f"Bubble:          {bubble_sort(arr)}")
    print(f"Selection:       {selection_sort(arr)}")
    print(f"Insertion:       {insertion_sort(arr)}")
    print(f"Insert+bisect:   {insertion_sort_bisect(arr)}")
    print(f"Shell:           {shell_sort(arr)}")
    print(f"Python sorted(): {python_sort(arr)}")
    
    # Тести
    run_tests()
    
    # Бенчмарк
    run_benchmark()
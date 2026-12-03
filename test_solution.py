# Лабораторная работа №14. Основы тестирования и отладки программ

**Вариант 1 — Площадь прямоугольника.** Python 3, `unittest`, `pdb`.

## Назначение проекта

Функция `rect_area(a, b)` вычисляет площадь прямоугольника. Проект показывает полный цикл:
воспроизведение дефекта тестом → исследование в отладчике `pdb` → исправление → повторное
(регрессионное) тестирование → новое требование по принципу «сначала тест».

## Запуск тестов

Все команды выполняются из каталога `lab14`:

```
python -m unittest -v
```

## Структура

| Файл | Назначение |
|---|---|
| `solution.py` | итоговая реализация функции |
| `test_solution.py` | модульные тесты (8 шт.) |
| `original/solution_buggy.py` | исходная версия с дефектом |
| `original/solution_fixed.py` | версия после исправления, до творческого задания |
| `logs/` | фактический вывод консоли на каждом этапе |

---

# Отчёт

## 1. Условие варианта

Площадь прямоугольника — две положительные стороны; проверить нулевую и отрицательную сторону.

## 2. Контракт функции

`rect_area(a, b) -> int | float`

* **Предусловия:** `a` и `b` — числа (`int` или `float`, но не `bool`), строго больше нуля.
* **Постусловие:** возвращается `a * b`.
* **Нарушение контракта:** если сторона не число, равна нулю или отрицательна — `ValueError`.

## 3. Исходный фрагмент (с дефектом)

```python
# solution.py — исходная версия с дефектом
def rect_area(a, b):
    """Площадь прямоугольника со сторонами a и b."""
    for side in (a, b):
        if not isinstance(side, (int, float)):
            raise ValueError("Сторона должна быть числом")
    if a < 0 or b < 0:  # дефект: нулевая сторона проходит проверку
        raise ValueError("Стороны должны быть положительными")
    return a * b
```

## 4. Исправленный фрагмент

```python
# solution.py — исправленная версия (до творческого задания)
def rect_area(a, b):
    """Площадь прямоугольника со сторонами a и b."""
    for side in (a, b):
        if not isinstance(side, (int, float)):
            raise ValueError("Сторона должна быть числом")
    if a <= 0 or b <= 0:
        raise ValueError("Стороны должны быть положительными")
    return a * b
```

Разница:

```diff
--- solution_buggy.py
+++ solution_fixed.py
@@ -1,9 +1,9 @@
-# solution.py — исходная версия с дефектом
+# solution.py — исправленная версия (до творческого задания)
 def rect_area(a, b):
     """Площадь прямоугольника со сторонами a и b."""
     for side in (a, b):
         if not isinstance(side, (int, float)):
             raise ValueError("Сторона должна быть числом")
-    if a < 0 or b < 0:  # дефект: нулевая сторона проходит проверку
+    if a <= 0 or b <= 0:
         raise ValueError("Стороны должны быть положительными")
     return a * b
```

## 5. Причина дефекта

Проверка использовала строгое сравнение `a < 0 or b < 0`. Оно отсекает только отрицательные
значения, а ноль проходит проверку: для `rect_area(0, 5)` условие равно `False`, исключение не
возникает и функция возвращает площадь `0` — «прямоугольник» с нулевой стороной. Контракт
требует **положительные** стороны, поэтому правильное условие — `a <= 0 or b <= 0`.
Это типичная ошибка на границе диапазона (off-by-one в сравнении).

## 6. Снимок отладчика

В исходную версию временно вставлен `breakpoint()` перед `return a * b`, затем отдельно запущен
падающий тест. Команды `p` показали, что при `a = 0` текущее условие даёт `False`, а
правильное `a <= 0 or b <= 0` дало бы `True`. После этого `breakpoint()` был удалён.

```
$ # в solution.py перед "return a * b" временно вставлен breakpoint()
$ python -m unittest test_solution.RectAreaTests.test_zero_side
> /home/claude/lab14/solution.py(9)rect_area()
-> breakpoint()
(Pdb) p a
0
(Pdb) p b
5
(Pdb) p a < 0 or b < 0
False
(Pdb) p a <= 0 or b <= 0
True
(Pdb) n
> /home/claude/lab14/solution.py(10)rect_area()
-> return a * b
(Pdb) c
F
======================================================================
FAIL: test_zero_side (test_solution.RectAreaTests.test_zero_side)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/home/claude/lab14/test_solution.py", line 20, in test_zero_side
    with self.assertRaises(ValueError):
         ~~~~~~~~~~~~~~~~~^^^^^^^^^^^^
AssertionError: ValueError not raised

----------------------------------------------------------------------
Ran 1 test in 0.009s

FAILED (failures=1)
```

| Переменная / выражение | Значение | Вывод |
|---|---|---|
| `a` | `0` | граничное значение дошло до `return` |
| `b` | `5` | корректно |
| `a < 0 or b < 0` | `False` | текущая проверка не срабатывает — причина дефекта |
| `a <= 0 or b <= 0` | `True` | правильная проверка поймала бы ноль |

## 7. Код тестов

Каждый тест построен по схеме Arrange–Act–Assert. Покрыты: обычный случай, два граничных
(минимальная положительная сторона и ноль), некорректный ввод (отрицательная сторона, не число)
и дополнительный сценарий (квадрат, перестановка сторон), а также тест творческого задания.

```python
import unittest
from solution import rect_area


class RectAreaTests(unittest.TestCase):
    # обычный случай
    def test_normal(self):
        self.assertEqual(rect_area(3, 4), 12)

    # дробные стороны -> приближенное сравнение
    def test_fractional(self):
        self.assertAlmostEqual(rect_area(2.5, 4.2), 10.5)

    # граничный случай: минимальная положительная сторона
    def test_small_side(self):
        self.assertAlmostEqual(rect_area(0.001, 1000), 1.0)

    # граничный случай: нулевая сторона недопустима
    def test_zero_side(self):
        with self.assertRaises(ValueError):
            rect_area(0, 5)
        with self.assertRaises(ValueError):
            rect_area(5, 0)

    # некорректный ввод: отрицательная сторона
    def test_negative_side(self):
        with self.assertRaises(ValueError):
            rect_area(-1, 5)

    # некорректный ввод: не число
    def test_not_number(self):
        with self.assertRaises(ValueError):
            rect_area("3", 4)

    # дополнительный сценарий: квадрат и порядок сторон
    def test_square_and_symmetry(self):
        self.assertEqual(rect_area(1, 1), 1)
        self.assertEqual(rect_area(7, 2), rect_area(2, 7))

    # творческое задание: bool не является длиной стороны
    def test_bool_rejected(self):
        with self.assertRaises(ValueError):
            rect_area(True, 5)
        with self.assertRaises(ValueError):
            rect_area(5, False)


if __name__ == "__main__":
    unittest.main()
```

## 8. Вывод консоли до исправления (зафиксирован FAIL)

```
$ python -m unittest -v
test_fractional (test_solution.RectAreaTests.test_fractional) ... ok
test_negative_side (test_solution.RectAreaTests.test_negative_side) ... ok
test_normal (test_solution.RectAreaTests.test_normal) ... ok
test_not_number (test_solution.RectAreaTests.test_not_number) ... ok
test_small_side (test_solution.RectAreaTests.test_small_side) ... ok
test_square_and_symmetry (test_solution.RectAreaTests.test_square_and_symmetry) ... ok
test_zero_side (test_solution.RectAreaTests.test_zero_side) ... FAIL

======================================================================
FAIL: test_zero_side (test_solution.RectAreaTests.test_zero_side)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/home/claude/lab14/test_solution.py", line 20, in test_zero_side
    with self.assertRaises(ValueError):
         ~~~~~~~~~~~~~~~~~^^^^^^^^^^^^
AssertionError: ValueError not raised

----------------------------------------------------------------------
Ran 7 tests in 0.001s

FAILED (failures=1)
```

## 9. Вывод консоли после исправления

```
$ python -m unittest -v
test_fractional (test_solution.RectAreaTests.test_fractional) ... ok
test_negative_side (test_solution.RectAreaTests.test_negative_side) ... ok
test_normal (test_solution.RectAreaTests.test_normal) ... ok
test_not_number (test_solution.RectAreaTests.test_not_number) ... ok
test_small_side (test_solution.RectAreaTests.test_small_side) ... ok
test_square_and_symmetry (test_solution.RectAreaTests.test_square_and_symmetry) ... ok
test_zero_side (test_solution.RectAreaTests.test_zero_side) ... ok

----------------------------------------------------------------------
Ran 7 tests in 0.000s

OK
```

Ожидаемые результаты тестов не менялись — изменён только код функции.

## 10. Таблица результатов

Значения в столбцах «Фактический» получены запуском функции, а не выписаны заранее.

| Сценарий | Вход | Ожидаемый | Фактический (до исправления) | Фактический (после) | Статус |
|---|---|---|---|---|---|
| 1. Обычный случай | `(3, 4)` | `12` | `12` | `12` | PASS |
| 2. Дробные стороны | `(2.5, 4.2)` | `10.5` (≈) | `10.5` | `10.5` | PASS |
| 3. Граница: малая сторона | `(0.001, 1000)` | `1.0` (≈) | `1.0` | `1.0` | PASS |
| 4. Граница: нулевая сторона | `(0, 5)`, `(5, 0)` | `ValueError` | `0` | `ValueError` | FAIL → PASS |
| 5. Отрицательная сторона | `(-1, 5)` | `ValueError` | `ValueError` | `ValueError` | PASS |
| 6. Не число | `("3", 4)` | `ValueError` | `ValueError` | `ValueError` | PASS |
| 7. Квадрат | `(1, 1)` | `1` | `1` | `1` | PASS |
| 8. Творческое: bool | `(True, 5)` | `ValueError` | `5` | `ValueError` | FAIL → PASS |

## 11. Творческое задание

**Новое требование:** значения `True`/`False` не считаются длинами сторон и должны вызывать
`ValueError`. В Python `bool` — подкласс `int`, поэтому `isinstance(True, int)` даёт `True`, и
функция тихо считала `rect_area(True, 5) == 5`.

**Шаг 1 — сначала тест** (`test_bool_rejected`). Запуск на старой реализации — тест падает:

```
$ python -m unittest -v
test_bool_rejected (test_solution.RectAreaTests.test_bool_rejected) ... FAIL
test_fractional (test_solution.RectAreaTests.test_fractional) ... ok
test_negative_side (test_solution.RectAreaTests.test_negative_side) ... ok
test_normal (test_solution.RectAreaTests.test_normal) ... ok
test_not_number (test_solution.RectAreaTests.test_not_number) ... ok
test_small_side (test_solution.RectAreaTests.test_small_side) ... ok
test_square_and_symmetry (test_solution.RectAreaTests.test_square_and_symmetry) ... ok
test_zero_side (test_solution.RectAreaTests.test_zero_side) ... ok

======================================================================
FAIL: test_bool_rejected (test_solution.RectAreaTests.test_bool_rejected)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/home/claude/lab14/test_solution.py", line 42, in test_bool_rejected
    with self.assertRaises(ValueError):
         ~~~~~~~~~~~~~~~~~^^^^^^^^^^^^
AssertionError: ValueError not raised

----------------------------------------------------------------------
Ran 8 tests in 0.001s

FAILED (failures=1)
```

**Шаг 2 — реализация** (итоговый `solution.py`):

```python
# solution.py — итоговая версия (исправление + творческое задание)
"""Лабораторная работа №14, вариант 1: площадь прямоугольника.

Контракт rect_area(a, b):
  * a, b — положительные числа (int или float), строго больше нуля;
  * bool не считается числом (True/False — не длины сторон);
  * возвращает a * b;
  * при нарушении любого условия вызывает ValueError.
"""


def rect_area(a, b):
    """Площадь прямоугольника со сторонами a и b."""
    for side in (a, b):
        # bool — подкласс int, поэтому исключаем его явно (творческое задание)
        if isinstance(side, bool) or not isinstance(side, (int, float)):
            raise ValueError("Сторона должна быть числом")
    if a <= 0 or b <= 0:
        raise ValueError("Стороны должны быть положительными")
    return a * b
```

**Шаг 3 — повторный запуск всех тестов:**

```
$ python -m unittest -v
test_bool_rejected (test_solution.RectAreaTests.test_bool_rejected) ... ok
test_fractional (test_solution.RectAreaTests.test_fractional) ... ok
test_negative_side (test_solution.RectAreaTests.test_negative_side) ... ok
test_normal (test_solution.RectAreaTests.test_normal) ... ok
test_not_number (test_solution.RectAreaTests.test_not_number) ... ok
test_small_side (test_solution.RectAreaTests.test_small_side) ... ok
test_square_and_symmetry (test_solution.RectAreaTests.test_square_and_symmetry) ... ok
test_zero_side (test_solution.RectAreaTests.test_zero_side) ... ok

----------------------------------------------------------------------
Ran 8 tests in 0.000s

OK
```

**Почему тест защищает от повторного появления ошибки.** Тест закрепляет требование в виде
исполняемой проверки. Если кто-то «упростит» проверку типа до `isinstance(side, (int, float))`
или вернёт строгое `< 0`, соответствующий тест (`test_bool_rejected` или `test_zero_side`)
сразу упадёт при обычном `python -m unittest`. Ошибка будет найдена при следующем запуске,
а не пользователем. Это и есть регрессионное тестирование.

## 12. Вывод

Тест `test_zero_side` воспроизвёл дефект (FAIL: `ValueError not raised`). Отладчик `pdb` показал
причину: при `a = 0` строгое условие `a < 0` ложно. После замены на `a <= 0` все 7 тестов прошли.
Творческое требование (отказ от `bool`) сделано через «сначала тест»: тест сначала упал, затем
после реализации прошли все 8 тестов. Граничные значения (ноль, минимальная положительная
сторона) — главный источник ошибок в этой задаче, и именно они должны быть в тестах.

---

## Ответы на контрольные вопросы

1. **Чем тестирование отличается от отладки?** Тестирование выявляет *факт* несоответствия
   программы требованиям (ожидаемое ≠ фактическое). Отладка ищет *причину* найденного дефекта
   и место в коде, где её нужно устранить.
2. **Что такое модульный тест?** Автоматическая проверка отдельной функции или метода,
   изолированно от интерфейса и остальной программы.
3. **Что такое контракт функции?** Формальное описание: какие входные данные допустимы
   (предусловия), что функция гарантирует на выходе (постусловия) и как реагирует на
   нарушения (например, `ValueError`).
4. **Зачем проверять граничные значения?** Ошибки чаще всего возникают на краях диапазонов
   (`<` вместо `<=`, ±1). В этом варианте дефект проявлялся только при стороне, равной 0.
5. **Как работает assertEqual?** `assertEqual(a, b)` сравнивает значения оператором `==`;
   если они не равны, тест помечается как FAIL с сообщением, где показаны оба значения.
6. **Когда нужен assertAlmostEqual?** При сравнении чисел с плавающей точкой, которые
   хранятся неточно (`0.1 + 0.2 != 0.3`). По умолчанию сравнение идёт с округлением до 7 знаков.
7. **Как проверить исключение?** Через контекстный менеджер
   `with self.assertRaises(ValueError): func(...)` — тест проходит, только если внутри блока
   возникло указанное исключение.
8. **Что такое точка останова?** Место в программе, где выполнение приостанавливается, чтобы
   посмотреть значения переменных и идти по коду пошагово (`breakpoint()` в Python).
9. **Как посмотреть значения переменных в pdb?** Командой `p имя` (или `p выражение`),
   `pp` — красивый вывод, `args` — аргументы функции, `ll` — текущий код; `n` — следующая
   строка, `s` — войти в вызов, `c` — продолжить.
10. **Почему тесты должны быть независимыми?** Чтобы результат не зависел от порядка запуска
    и от других тестов: падение одного теста не должно ломать другие, а каждый тест можно
    запустить отдельно. Для объектов с состоянием в каждом тесте создают новый объект.
11. **Что такое регрессионное тестирование?** Повторный запуск всех тестов после изменения
    кода, чтобы убедиться, что исправление или новая функция не сломали то, что работало.
12. **Почему успешные тесты не доказывают отсутствие всех ошибок?** Тесты проверяют только
    выбранные входные данные; все возможные входы перебрать нельзя. Тесты показывают наличие
    ошибок, но не их отсутствие (Э. Дейкстра).

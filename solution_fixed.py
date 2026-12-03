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

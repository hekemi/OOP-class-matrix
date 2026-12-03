import io
import unittest

from matrix import Matrix


class MatrixTests(unittest.TestCase):
    def test_add_and_in_place_add(self):
        left = Matrix([[1, 2], [3, 4]])
        right = Matrix([[5, 6], [7, 8]])
        expected = Matrix([[6, 8], [10, 12]])
        result = left + right

        print(
            "Обычное сложение:\n"
            f"{left}\n+\n{right}\n"
            f"Ожидаемый ответ:\n{expected}\n"
            f"Полученный ответ:\n{result}"
        )
        self.assertEqual(result, expected)

        print(
            "Сложение с изменением левой матрицы (left += right):\n"
            f"Ожидаемый ответ:\n{expected}"
        )
        left += right
        print(f"Полученный ответ:\n{left}")
        self.assertEqual(left, expected)

    def test_multiply(self):
        left = Matrix([[1, 2, 3], [4, 5, 6]])
        right = Matrix([[7, 8], [9, 10], [11, 12]])
        expected = Matrix([[58, 64], [139, 154]])
        result = left * right

        print(
            "Умножение матриц:\n"
            f"{left}\n*\n{right}\n"
            f"Ожидаемый ответ:\n{expected}\n"
            f"Полученный ответ:\n{result}"
        )
        self.assertEqual(result, expected)

    def test_copy_and_assign_are_independent(self):
        original = Matrix([[1, 2]])
        copied = Matrix(original)
        assigned = Matrix([[0]])
        assigned.assign(original)

        original += Matrix([[2, 3]])
        expected = Matrix([[1, 2]])
        print(
            "Копирование и присваивание, затем изменение оригинала:\n"
            f"Оригинал после прибавления [2 3]:\n{original}\n"
            f"Ожидаемые копия и присвоенная матрица:\n{expected}\n"
            f"Копия:\n{copied}\n"
            f"Присвоенная матрица:\n{assigned}"
        )
        self.assertEqual(copied, expected)
        self.assertEqual(assigned, expected)

    def test_invalid_dimensions_raise_value_error(self):
        print(
            "Сложение [1 2] + [1; 2]: ожидается ValueError "
            "(размеры 1x2 и 2x1 несовместимы)."
        )
        with self.assertRaises(ValueError):
            Matrix([[1, 2]]) + Matrix([[1], [2]])
        print("Получен ожидаемый ValueError.")

        print(
            "Умножение [1 2] * [1 2]: ожидается ValueError "
            "(2 столбца слева, 1 строка справа)."
        )
        with self.assertRaises(ValueError):
            Matrix([[1, 2]]) * Matrix([[1, 2]])
        print("Получен ожидаемый ValueError.")

        left = Matrix([[1], [2]])
        print(
            "Сложение с изменением [1; 2] += [1 2]: ожидается ValueError "
            "(размеры 2x1 и 1x2 несовместимы)."
        )
        with self.assertRaises(ValueError):
            left += Matrix([[1, 2]])
        print("Получен ожидаемый ValueError.")

    def test_file_stream_round_trip(self):
        matrix = Matrix([[1, 2.5], [-3, 4]])
        stream = io.StringIO()

        matrix.write_to(stream)
        serialized = stream.getvalue()
        stream.seek(0)
        result = Matrix.read_from(stream)

        print(
            "Запись и чтение матрицы через поток:\n"
            f"Исходная матрица:\n{matrix}\n"
            f"Записанный текст:\n{serialized}"
            f"Ожидаемая матрица после чтения:\n{matrix}\n"
            f"Полученная матрица:\n{result}"
        )
        self.assertEqual(result, matrix)

    def test_rejects_ragged_rows_and_malformed_input(self):
        print(
            "Создание матрицы [[1, 2], [3]]: ожидается ValueError, "
            "так как строки имеют разную длину."
        )
        with self.assertRaises(ValueError):
            Matrix([[1, 2], [3]])
        print("Получен ожидаемый ValueError.")

        malformed_input = "2 2\n1 2 3\n"
        print(
            "Чтение текста '2 2\\n1 2 3\\n': ожидается ValueError, "
            "так как для матрицы 2x2 указано только 3 значения."
        )
        with self.assertRaises(ValueError):
            Matrix.read_from(io.StringIO(malformed_input))
        print("Получен ожидаемый ValueError.")

    def test_file_round_trip_preserves_zero_row_dimensions(self):
        serialized = "0 3\n"
        matrix = Matrix.read_from(io.StringIO(serialized))
        stream = io.StringIO()

        matrix.write_to(stream)
        written = stream.getvalue()
        stream.seek(0)
        result = Matrix.read_from(stream)

        print(
            "Чтение матрицы с 0 строками и 3 столбцами, затем запись и чтение:\n"
            f"Исходный текст: {serialized!r}\n"
            f"Ожидаемая форма: (0, 3)\n"
            f"Записанный текст: {written!r}\n"
            f"Полученная форма: {result.shape}"
        )
        self.assertEqual(result.shape, (0, 3))


if __name__ == "__main__":
    unittest.main()
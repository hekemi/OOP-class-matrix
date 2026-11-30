import io
import unittest

from matrix import Matrix


class MatrixTests(unittest.TestCase):
    def test_add_and_in_place_add(self):
        left = Matrix([[1, 2], [3, 4]])
        right = Matrix([[5, 6], [7, 8]])

        self.assertEqual(left + right, Matrix([[6, 8], [10, 12]]))
        left += right
        self.assertEqual(left, Matrix([[6, 8], [10, 12]]))

    def test_multiply(self):
        left = Matrix([[1, 2, 3], [4, 5, 6]])
        right = Matrix([[7, 8], [9, 10], [11, 12]])

        self.assertEqual(left * right, Matrix([[58, 64], [139, 154]]))

    def test_copy_and_assign_are_independent(self):
        original = Matrix([[1, 2]])
        copied = Matrix(original)
        assigned = Matrix([[0]])
        assigned.assign(original)

        original += Matrix([[2, 3]])
        self.assertEqual(copied, Matrix([[1, 2]]))
        self.assertEqual(assigned, Matrix([[1, 2]]))

    def test_invalid_dimensions_raise_value_error(self):
        with self.assertRaises(ValueError):
            Matrix([[1, 2]]) + Matrix([[1], [2]])
        with self.assertRaises(ValueError):
            Matrix([[1, 2]]) * Matrix([[1, 2]])
        left = Matrix([[1], [2]])
        with self.assertRaises(ValueError):
            left += Matrix([[1, 2]])

    def test_file_stream_round_trip(self):
        matrix = Matrix([[1, 2.5], [-3, 4]])
        stream = io.StringIO()

        matrix.write_to(stream)
        stream.seek(0)

        self.assertEqual(Matrix.read_from(stream), matrix)

    def test_rejects_ragged_rows_and_malformed_input(self):
        with self.assertRaises(ValueError):
            Matrix([[1, 2], [3]])
        with self.assertRaises(ValueError):
            Matrix.read_from(io.StringIO("2 2\n1 2 3\n"))

    def test_file_round_trip_preserves_zero_row_dimensions(self):
        matrix = Matrix.read_from(io.StringIO("0 3\n"))
        stream = io.StringIO()

        matrix.write_to(stream)
        stream.seek(0)

        self.assertEqual(Matrix.read_from(stream).shape, (0, 3))


if __name__ == "__main__":
    unittest.main()

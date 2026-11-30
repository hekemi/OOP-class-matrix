class Matrix:
    def __init__(self, rows):
        if isinstance(rows, Matrix):
            self._rows = [row[:] for row in rows._rows]
            self._columns = rows._columns
            return

        self._rows = [list(row) for row in rows]
        self._columns = len(self._rows[0]) if self._rows else 0
        if self._rows and any(len(row) != len(self._rows[0]) for row in self._rows):
            raise ValueError("all matrix rows must have the same length")

    @property
    def shape(self):
        return len(self._rows), self._columns

    def copy(self):
        return Matrix(self)

    def assign(self, other):
        if not isinstance(other, Matrix):
            raise TypeError("can only assign another Matrix")
        self._rows = [row[:] for row in other._rows]
        self._columns = other._columns
        return self

    def __add__(self, other):
        if not isinstance(other, Matrix):
            return NotImplemented
        if self.shape != other.shape:
            raise ValueError("matrix addition requires equal dimensions")
        return Matrix._from_rows(
            [
                [left + right for left, right in zip(a_row, b_row)]
                for a_row, b_row in zip(self._rows, other._rows)
            ],
            self._columns,
        )

    def __iadd__(self, other):
        if not isinstance(other, Matrix):
            return NotImplemented
        if self.shape != other.shape:
            raise ValueError("matrix addition requires equal dimensions")
        rows = [
            [left + right for left, right in zip(a_row, b_row)]
            for a_row, b_row in zip(self._rows, other._rows)
        ]
        self._rows = rows
        return self

    def __mul__(self, other):
        if not isinstance(other, Matrix):
            return NotImplemented
        rows, shared = self.shape
        other_rows, columns = other.shape
        if shared != other_rows:
            raise ValueError("matrix multiplication requires left columns to equal right rows")
        return Matrix._from_rows(
            [
                [
                    sum(
                        self._rows[row][index] * other._rows[index][column]
                        for index in range(shared)
                    )
                    for column in range(columns)
                ]
                for row in range(rows)
            ],
            columns,
        )

    def __eq__(self, other):
        if not isinstance(other, Matrix):
            return NotImplemented
        return self.shape == other.shape and self._rows == other._rows

    @classmethod
    def _from_rows(cls, rows, columns):
        matrix = cls(rows)
        if not matrix._rows:
            matrix._columns = columns
        return matrix

    def __str__(self):
        return "\n".join(" ".join(map(str, row)) for row in self._rows)

    def write_to(self, stream):
        rows, columns = self.shape
        stream.write(f"{rows} {columns}\n")
        for row in self._rows:
            stream.write(" ".join(map(str, row)) + "\n")

    @classmethod
    def read_from(cls, stream):
        tokens = stream.read().split()
        if len(tokens) < 2:
            raise ValueError("matrix input must start with row and column counts")
        try:
            rows, columns = map(int, tokens[:2])
        except ValueError as error:
            raise ValueError("matrix dimensions must be integers") from error
        if rows < 0 or columns < 0:
            raise ValueError("matrix dimensions cannot be negative")

        expected = rows * columns
        if len(tokens) != expected + 2:
            raise ValueError("matrix input has an incorrect number of values")
        values = []
        for token in tokens[2:]:
            try:
                values.append(int(token))
            except ValueError:
                try:
                    values.append(float(token))
                except ValueError as error:
                    raise ValueError(f"invalid matrix value: {token}") from error

        return cls._from_rows(
            [values[row * columns:(row + 1) * columns] for row in range(rows)],
            columns,
        )

import unittest
from app import create_app, db
from app.modules.matrix.services import (
    parse_input_matrix,
    step_matrix_addition,
    step_scalar_multiplication,
    step_matrix_multiplication,
    step_matrix_transpose,
    step_matrix_trace,
    step_matrix_determinant,
    step_matrix_inverse
)
from config import Config

class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False

class MatrixTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app(TestConfig)
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_parse_input_matrix(self):
        matrix_data = [["1", "1/2"], ["-3.5", "0"]]
        res = parse_input_matrix(matrix_data)
        self.assertEqual(res[0, 0], 1)
        self.assertEqual(float(res[0, 1]), 0.5)
        self.assertEqual(res[1, 0], -3.5)
        self.assertEqual(res[1, 1], 0)

    def test_matrix_addition(self):
        A = [["1", "2"], ["3", "4"]]
        B = [["5", "6"], ["7", "8"]]
        res = step_matrix_addition(A, B, subtract=False)
        self.assertIn("steps", res)
        self.assertIn("result", res)
        # Expected result is [6, 8; 10, 12]
        self.assertEqual(res["result"], "\\left[\\begin{matrix}6 & 8\\\\10 & 12\\end{matrix}\\right]")

    def test_scalar_multiplication(self):
        A = [["1", "-2"], ["3", "4"]]
        res = step_scalar_multiplication(A, "-1/2")
        self.assertEqual(res["result"], "\\left[\\begin{matrix}- \\frac{1}{2} & 1\\\\- \\frac{3}{2} & -2\\end{matrix}\\right]")

    def test_matrix_multiplication(self):
        A = [["1", "2"], ["3", "4"]]
        B = [["2", "0"], ["1", "3"]]
        # AB = [4, 6; 10, 12]
        res = step_matrix_multiplication(A, B)
        self.assertEqual(res["result"], "\\left[\\begin{matrix}4 & 6\\\\10 & 12\\end{matrix}\\right]")

    def test_transpose_and_trace(self):
        A = [["1", "2", "3"], ["4", "5", "6"]]
        res_t = step_matrix_transpose(A)
        self.assertEqual(res_t["result"], "\\left[\\begin{matrix}1 & 4\\\\2 & 5\\\\3 & 6\\end{matrix}\\right]")

        B = [["2", "3"], ["1", "5"]]
        res_tr = step_matrix_trace(B)
        self.assertEqual(res_tr["result"], "7")

    def test_determinant(self):
        A = [["2", "3"], ["1", "5"]]  # Det = 10 - 3 = 7
        res = step_matrix_determinant(A)
        self.assertEqual(res["result"], "7")

    def test_inverse(self):
        A = [["2", "1"], ["5", "3"]]  # Det = 1. Inv = [3, -1; -5, 2]
        res = step_matrix_inverse(A)
        self.assertEqual(res["result"], "\\left[\\begin{matrix}3 & -1\\\\-5 & 2\\end{matrix}\\right]")

        # Singularity check
        singular = [["1", "2"], ["2", "4"]]
        with self.assertRaises(ValueError):
            step_matrix_inverse(singular)

if __name__ == '__main__':
    unittest.main()

import unittest
from app import create_app, db
from app.modules.systems.services import (
    solve_system_gauss_jordan
)
from config import Config


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'


class SystemsTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app(TestConfig)
        self.ctx = self.app.app_context()
        self.ctx.push()
        db.create_all()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.ctx.pop()

    def test_unique_solution(self):
        A = [['2', '1', '-1'], ['-3', '-1', '2'], ['-2', '1', '2']]
        b = ['8', '-11', '-3']
        res = solve_system_gauss_jordan(A, b)
        self.assertEqual(res['solution_type'], 'unique')
        self.assertIn('steps', res)

    def test_infinite_solutions(self):
        A = [['1', '1', '1'], ['2', '2', '2'], ['3', '3', '3']]
        b = ['1', '2', '3']
        res = solve_system_gauss_jordan(A, b)
        self.assertEqual(res['solution_type'], 'infinite')

    def test_inconsistent_system(self):
        A = [['1', '2'], ['2', '4']]
        b = ['1', '5']
        res = solve_system_gauss_jordan(A, b)
        self.assertEqual(res['solution_type'], 'inconsistent')

    def test_dimension_mismatch(self):
        A = [['1', '2'], ['3', '4']]
        b = ['1', '2', '3']  # 3 entries but A has 2 rows
        with self.assertRaises(ValueError):
            solve_system_gauss_jordan(A, b)


if __name__ == '__main__':
    unittest.main()

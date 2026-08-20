import unittest
from app import create_app, db
from app.modules.vectors.services import (
    step_dot_product,
    step_cross_product,
    step_magnitude,
    step_angle_between,
    step_projection,
    step_gram_schmidt,
    step_cramers_rule,
    step_linear_transformation_analysis
)
from config import Config


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'


class VectorsTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app(TestConfig)
        self.ctx = self.app.app_context()
        self.ctx.push()
        db.create_all()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.ctx.pop()

    def test_dot_product(self):
        res = step_dot_product(['1', '2', '3'], ['4', '-5', '6'])
        # 1*4 + 2*(-5) + 3*6 = 4 - 10 + 18 = 12
        self.assertEqual(res['result'], '12')

    def test_cross_product(self):
        # i x j = k
        res = step_cross_product(['1', '0', '0'], ['0', '1', '0'])
        self.assertIn('steps', res)
        self.assertIn('result', res)
        self.assertEqual(res['result'], '\\left[\\begin{matrix}0\\\\0\\\\1\\end{matrix}\\right]')

    def test_magnitude(self):
        res = step_magnitude(['3', '4'])
        self.assertEqual(res['result'], '5')

    def test_angle_orthogonal(self):
        res = step_angle_between(['1', '0', '0'], ['0', '1', '0'])
        import sympy as sp
        self.assertEqual(res['result'], str(sp.latex(sp.pi / 2)))

    def test_projection(self):
        res = step_projection(['2', '3'], ['1', '0'])
        # proj of (2,3) onto (1,0) = 2*(1,0) = (2,0)
        self.assertIn('2', res['result'])

    def test_gram_schmidt(self):
        res = step_gram_schmidt([['1', '1', '0'], ['1', '0', '1'], ['0', '1', '1']])
        self.assertIn('steps', res)
        self.assertGreaterEqual(len(res['steps']), 4)
        self.assertIn('result', res)

    def test_cramers_rule(self):
        A = [['2', '1'], ['5', '3']]
        b = ['4', '7']
        res = step_cramers_rule(A, b)
        self.assertIn('steps', res)
        self.assertIn('result', res)

    def test_cramers_rule_singular(self):
        A = [['1', '2'], ['2', '4']]
        b = ['1', '2']
        with self.assertRaises(ValueError):
            step_cramers_rule(A, b)

    def test_transformation_rank_nullity(self):
        M = [['1', '0', '0'], ['0', '1', '0']]
        res = step_linear_transformation_analysis(M)
        self.assertIn('rank', res['result'])
        self.assertIn('2', res['result'])
        self.assertIn('1', res['result'])


if __name__ == '__main__':
    unittest.main()

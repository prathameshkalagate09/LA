import unittest
from app import create_app, db
from app.modules.transformations.services import (
    step_linearity_verification
)
from config import Config


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'


class TransformationsTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app(TestConfig)
        self.ctx = self.app.app_context()
        self.ctx.push()
        db.create_all()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.ctx.pop()

    def test_linearity_verification(self):
        M = [['1', '2'], ['0', '1']]
        u = ['1', '3']
        v = ['2', '-1']
        res = step_linearity_verification(M, u, v, '2')
        self.assertIn('steps', res)
        self.assertEqual(res['checks']['additivity'], True)
        self.assertEqual(res['checks']['homogeneity'], True)
        self.assertEqual(res['checks']['is_linear'], True)

    def test_dimension_mismatch_vectors(self):
        M = [['1', '2', '3'], ['0', '1', '4']]
        u = ['1', '2']
        v = ['3', '4']
        with self.assertRaises(ValueError):
            step_linearity_verification(M, u, v, '3')


if __name__ == '__main__':
    unittest.main()

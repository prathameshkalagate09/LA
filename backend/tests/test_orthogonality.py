import unittest
from app import create_app, db
from app.modules.orthogonality.services import (
    step_inner_product,
    step_orthogonal_projection,
    step_gram_schmidt
)
from config import Config


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False


class OrthogonalityTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app(TestConfig)
        self.ctx = self.app.app_context()
        self.ctx.push()
        db.create_all()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.ctx.pop()

    def test_inner_product(self):
        u = ["1", "2"]
        v = ["3", "4"]
        res = step_inner_product(u, v)
        self.assertIn("steps", res)
        self.assertIn("result", res)
        self.assertIn("11", res["result"])  # 1*3 + 2*4 = 11

    def test_orthogonal_projection(self):
        u = ["3", "1"]
        v = ["1", "0"]
        res = step_orthogonal_projection(u, v)
        self.assertIn("steps", res)
        self.assertIn("proj", res["result"])

    def test_gram_schmidt(self):
        v1 = ["1", "1", "0"]
        v2 = ["1", "0", "1"]
        res = step_gram_schmidt([v1, v2])
        self.assertIn("steps", res)
        self.assertIn("result", res)
        self.assertIn("plot_data", res)


if __name__ == '__main__':
    unittest.main()

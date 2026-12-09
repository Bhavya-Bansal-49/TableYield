import unittest

from streamlit.testing.v1 import AppTest


class DashboardTests(unittest.TestCase):
    def test_plan_and_zero_budget(self):
        app = AppTest.from_file("app.py").run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.dataframe[0].value), 21)
        self.assertTrue((app.dataframe[0].value["Reserved ($)"] > 0).any())

        app.slider[0].set_value(0).run()
        self.assertFalse(app.exception)
        self.assertEqual(set(app.dataframe[0].value["Recommendation"]), {"No action"})
        self.assertEqual(app.metric[3].value, "$0 / $0")

    def test_capacity_and_response_controls(self):
        app = AppTest.from_file("app.py").run()
        app.slider[2].set_value(50)
        app.slider[3].set_value(0).run()
        self.assertFalse(app.exception)
        plan = app.dataframe[0].value
        self.assertEqual(set(plan["Recommendation"]), {"No action"})
        self.assertLessEqual(plan["Capacity"].max(), 20)
        self.assertTrue((plan["Organic covers"] <= plan["Capacity"]).all())

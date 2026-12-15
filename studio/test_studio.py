import unittest
from streamlit.testing.v1 import AppTest
from engine import demo, validate, segment, weekly, plan


class Tests(unittest.TestCase):
    def test_data(self):
        data = demo()
        for key, df in data.items():
            validate(key, df)
        df = data['Campaigns']
        self.assertAlmostEqual(plan(df,100000)['Trial INR'].sum(),100000)
        self.assertTrue(plan(df.assign(Spend=0),1).ROAS.isna().all())
        self.assertIsNone(weekly(df.drop(index=[75,76,77]))[1])
        self.assertEqual(weekly(df)[1].loc['Revenue','Latest 7 days'],df.tail(21).Revenue.sum())
        self.assertEqual(segment(data['Customers'])[1].Customers.sum(),120)
        with self.assertRaises(ValueError):
            validate('Campaigns',df.assign(Spend=-1))

    def test_views(self):
        app = AppTest.from_file('app.py',default_timeout=30).run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.metric),4)
        for name in ['Customers','Reviews','Competitors','Strategy']:
            app.sidebar.radio[0].set_value(name).run()
            self.assertFalse(app.exception)
            self.assertEqual(app.title[-1].value if app.title[-1].value!='GrowthLens' else app.title[0].value,name)

    def test_pdf(self):
        from pdf_export import report
        self.assertTrue(report(['Report']*80).startswith(b'%PDF'))

import unittest
import os
from unittest.mock import patch
from pathlib import Path
from streamlit.testing.v1 import AppTest

APP=Path(__file__).resolve().parents[1]/'app.py'
def by_label(elements,label):return next(e for e in elements if e.label==label)

class AppFlow(unittest.TestCase):
    def setUp(self):
        keys=patch.dict(os.environ,{'AGRONOVA_MODEL_URL':'','AGRONOVA_MODEL':'','AGRONOVA_MODEL_KEY':''})
        keys.start()
        self.addCleanup(keys.stop)
        self.app=AppTest.from_file(str(APP),default_timeout=20).run()
    def check(self):self.assertEqual([e.value for e in self.app.exception],[])
    def test_six_pages_render(self):
        for page in ['Field desk','Live AI','Notebook','Sources','Validation lab','About']:
            self.app.radio(key='page').set_value(page).run();self.check()
    def test_unconfigured_live_page(self):
        a=self.app
        a.radio(key='page').set_value('Live AI').run()
        self.assertFalse(any(b.label=='Send to Live AI' for b in a.button))
        by_label(a.button,'Open Field desk').click().run()
        self.assertEqual(a.session_state['page'],'Field desk')
        self.check()

    def test_create_save_feedback_and_notebook(self):
        a=self.app
        by_label(a.button,'Create my field note').click().run();self.check()
        self.assertEqual(a.session_state['result']['field']['region'],'Beed, Maharashtra')
        by_label(a.button,'Save to notebook').click().run();self.check()
        by_label(a.button,'Save to notebook').click().run();self.check()
        self.assertEqual(len(a.session_state['notebook']),1)
        by_label(a.text_area,'What was useful or missing?').set_value('Need the soil units.').run()
        by_label(a.button,'Save feedback').click().run();self.check()
        self.assertEqual(len(a.session_state['feedback']),1)
        a.radio(key='page').set_value('Notebook').run();self.check()
        self.assertEqual(a.metric[0].value,'1')
    def test_country_changes_preserve_correct_region(self):
        for country,region in [('Ghana','Tamale, Northern Region'),('Canada','Guelph, Ontario')]:
            if self.app.session_state['result']:by_label(self.app.button,'Edit field details').click().run()
            self.app.selectbox(key='country').select(country).run()
            by_label(self.app.button,'Create my field note').click().run();self.check()
            self.assertEqual(self.app.session_state['result']['field']['region'],region)
            self.assertNotIn('Beed',self.app.session_state['result']['field']['question'])
    def test_all_tools_generate_and_selection_is_visible(self):
        a=self.app
        for feature in ['Crop choices','Crop health','Weather & timing','Soil & nutrients','Sustainable practices']:
            if a.session_state['result']:by_label(a.button,'Edit field details').click().run()
            a.session_state['tool']=feature;a.run()
            by_label(a.button,'Create my field note').click().run();self.check()
            self.assertEqual(a.session_state['result']['field']['feature'],feature)
    def test_failed_request_clears_stale_result(self):
        a=self.app
        by_label(a.button,'Create my field note').click().run()
        by_label(a.button,'Edit field details').click().run()
        by_label(a.text_area,'What would you like to understand?').set_value(' ')
        by_label(a.button,'Create my field note').click().run();self.check()
        self.assertIsNone(a.session_state['result'])
        self.assertTrue(len(a.error)>0)
    def test_lab_review_export_state(self):
        a=self.app;a.radio(key='page').set_value('Validation lab').run()
        by_label(a.button,'Run this case').click().run();self.check()
        self.assertEqual(len(a.session_state['lab_runs']),1)
        self.assertIsNone(a.session_state['lab_runs'][0]['review'])
        by_label(a.button,'Save review').click().run();self.check()
        self.assertIsNotNone(a.session_state['lab_runs'][0]['review'])
    def test_device_log_requires_real_observations(self):
        a=self.app;a.radio(key='page').set_value('Validation lab').run()
        by_label(a.button,'Record device check').click().run();self.check()
        self.assertEqual(a.session_state['device_checks'],[])

if __name__=='__main__':unittest.main()

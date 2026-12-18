import json
import os
from pathlib import Path
from unittest.mock import patch
from streamlit.testing.v1 import AppTest
import threading
import unittest
from http.server import BaseHTTPRequestHandler,HTTPServer
from agronova.engine import check_connection,AdviceError,Field,guided,local_model,make_record,markdown_export,validate_response
from agronova.knowledge import CASES,FEATURES,sources_for

def field(**overrides):
    data=dict(country='India',region='Beed, Maharashtra',crop='Soybean',stage='Before sowing',feature='Crop choices',question='What field details do you need before choosing a crop?')
    return Field(**(data|overrides))

class FieldTests(unittest.TestCase):
    def test_all_country_feature_combinations(self):
        for country in ['India','Ghana','Canada']:
            for feature in FEATURES:
                with self.subTest(country=country,feature=feature):
                    r=make_record(field(country=country,feature=feature))
                    self.assertEqual(r['mode'],'Guided notes')
                    self.assertIsNone(r['generation']['model'])
                    self.assertEqual(len(r['answer']['actions']),3)
                    self.assertTrue(all(s['country'] in (country,'Global') for s in r['sources']))
                    self.assertFalse(r['generation']['live_model_request'])
    def test_custom_plan(self):
        a = guided(field(water='Rainfed', stage='Seedling', preference='Low cost'))
        b = guided(field(water='Limited irrigation', stage='Flowering', preference='Water conservation'))
        self.assertNotEqual(a['actions'][0], b['actions'][0])
        self.assertNotEqual(a['priority'], b['priority'])
        self.assertNotEqual(a['questions'], b['questions'])

    def test_unmeasured_is_distinct_from_neutral(self):
        a = guided(field(feature='Soil & nutrients', ph=None))
        self.assertNotIn('neutral', a['summary'])

    def test_export_completed(self):
        record = make_record(field())
        record['done'] = [1,3]
        self.assertEqual(markdown_export(record).count('- [x] '), 2)

    def test_remote_config(self):
        check_connection('https://school.example/v1','model','test')
        for url, key in [('https://school.example/v1',''),('https://school.example/v1/chat/completions','key'),
                         ('https://school.example/v1?key=abc','key'),('https://name:pw@school.example/v1','key')]:
            with self.assertRaises(AdviceError):
                check_connection(url,'model',key)

    def test_blank_question_rejected(self):
        with self.assertRaises(AdviceError):field(question=' ').validate()
    def test_missing_location_rejected(self):
        with self.assertRaises(AdviceError):field(region='').validate()
    def test_long_question_rejected(self):
        with self.assertRaises(AdviceError):field(question='x'*1501).validate()
    def test_invalid_country_rejected(self):
        with self.assertRaises(AdviceError):field(country='Unknown').validate()
    def test_bad_ph_rejected(self):
        with self.assertRaises(AdviceError):field(ph=15).validate()
    def test_ph_explanation(self):
        for ph,word in [(6,'acidic'),(7,'neutral'),(8.1,'alkaline')]:
            self.assertIn(word,guided(field(feature='Soil & nutrients',ph=ph))['summary'])
    def test_guided_does_not_claim_translation(self):
        with self.assertRaises(AdviceError):guided(field(language='Marathi'))
    def test_unsupported_citation_is_blocked(self):
        a=guided(field());a['source_ids']=['FAKE']
        with self.assertRaises(AdviceError):validate_response(a,{'IN1'})
    def test_missing_reason_is_blocked(self):
        a=guided(field());a['actions'][0].pop('why')
        with self.assertRaises(AdviceError):validate_response(a,set(a['source_ids']))
    def test_dose_is_blocked(self):
        a=guided(field());a['actions'][0]['step']='Apply 20 kg per ha.'
        with self.assertRaises(AdviceError):validate_response(a,set(a['source_ids']))
    def test_unknown_shape_is_blocked(self):
        with self.assertRaises(AdviceError):validate_response(['hello'],set())
    def test_unique_records_and_export(self):
        a,b=make_record(field()),make_record(field())
        self.assertNotEqual(a['id'],b['id'])
        export=markdown_export(a)
        self.assertIn(a['field']['question'],export)
        self.assertIn('Why:',export)
        self.assertIn('https://',export)
        self.assertIn('Guided notes',export)
    def test_six_regional_cases(self):
        self.assertEqual(len(CASES),6)
        self.assertEqual({c['country'] for c in CASES},{'India','Ghana','Canada'})
        for c in CASES:
            self.assertTrue(set(c['sources'])<={s['id'] for s in sources_for(c['country'],c['feature'])})

class TransportTests(unittest.TestCase):
    """Synthetic HTTP server tests transport behaviour, not model quality."""
    @classmethod
    def setUpClass(cls):
        class Handler(BaseHTTPRequestHandler):
            def log_message(self,*args):pass
            def do_POST(self):
                request=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
                TransportTests.request=request
                mode=request['model']
                if mode=='busy':self.send_response(429);self.end_headers();return
                if mode=='garbage':
                    self.send_response(200);self.end_headers();self.wfile.write(b'not-json');return
                answer=guided(field())
                if mode=='citation':answer['source_ids']=['FAKE']
                content='not json' if mode=='invalid' else json.dumps(answer)
                response={'model':'synthetic-test-only','choices':[{'message':{'content':content},'finish_reason':'length' if mode=='truncated' else 'stop'}],'usage':{'total_tokens':10}}
                self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(json.dumps(response).encode())
        cls.server=HTTPServer(('127.0.0.1',0),Handler)
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start()
        cls.url=f'http://127.0.0.1:{cls.server.server_port}/v1'
    @classmethod
    def tearDownClass(cls):cls.server.shutdown();cls.server.server_close();cls.thread.join()
    def test_live_screen_with_fixture(self):
        path = Path(__file__).resolve().parents[1]/'app.py'
        keys = dict(AGRONOVA_MODEL_URL=self.url, AGRONOVA_MODEL='test', AGRONOVA_MODEL_KEY='example-key-only')
        with patch.dict(os.environ, keys):
            a = AppTest.from_file(str(path), default_timeout=15).run()
            a.radio(key='page').set_value('Live AI').run()
            next(b for b in a.button if b.label=='Send to Live AI').click().run()
            self.assertFalse(a.exception)
            record = a.session_state['live_result']
            self.assertEqual(record['generation']['model'], 'synthetic-test-only')
            self.assertNotIn('example-key-only', json.dumps(record))
            self.assertTrue(record['generation']['live_model_request'])
            self.assertEqual(self.request['response_format'], {'type':'json_object'})

    def test_structured_http_roundtrip(self):
        answer,meta=local_model(field(),self.url,'test',temperature=.4,max_tokens=512)
        self.assertEqual(meta['model'],'synthetic-test-only')
        self.assertEqual(self.request['temperature'],.4)
        self.assertEqual(self.request['max_tokens'],512)
        self.assertEqual(json.loads(self.request['messages'][1]['content'])['field']['region'],'Beed, Maharashtra')
        self.assertEqual(len(answer['actions']),3)
    def test_malformed_json(self):
        with self.assertRaises(AdviceError):local_model(field(),self.url,'invalid')
    def test_malformed_http_body(self):
        with self.assertRaisesRegex(AdviceError,'unreadable'):local_model(field(),self.url,'garbage')
    def test_busy_server(self):
        with self.assertRaisesRegex(AdviceError,'busy'):local_model(field(),self.url,'busy')
    def test_truncated_answer(self):
        with self.assertRaisesRegex(AdviceError,'cut off'):local_model(field(),self.url,'truncated')
    def test_hallucinated_source(self):
        with self.assertRaisesRegex(AdviceError,'source'):local_model(field(),self.url,'citation')
    def test_remote_plain_http_rejected(self):
        with self.assertRaisesRegex(AdviceError,'HTTPS'):local_model(field(),'http://example.com/v1','test')
    def test_unreachable_connection(self):
        with self.assertRaises(AdviceError):local_model(field(),'http://127.0.0.1:1/v1','test',timeout=.1)

if __name__=='__main__':unittest.main()

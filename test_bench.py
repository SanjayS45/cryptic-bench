import unittest
from audit import *
R=dict(id='demo',clue='Quiet after listen changes',enum='6',answer='SILENT')
class Checks(unittest.TestCase):
    def test_format(self):
        self.assertEqual(norm("  O’Neil-l "), "ONEILL")
        for s in ['SILENT.','SILENT / LISTEN','S1LENT','answer: SILENT','A\nB','']:
            self.assertFalse(norm(s))
    def test_data(self):
        validate([R])
        for rows in [[],[R,R],[dict(R,enum='7')],[dict(R,answer='?')]]:
            with self.assertRaises(ValueError):validate(rows)
    def test_budget(self):
        prompts=[]
        def ask(p):
            prompts.append(p)
            return ['listen','salute','silent'][len(prompts)-1]
        z=play(R,ask)
        self.assertNotIn('SILENT',prompts[0])
        self.assertIn('S_____',prompts[1]); self.assertIn('S____T',prompts[2])
        self.assertEqual([x['count'] for x in summary([z],3)['cumulative']],[0,0,1])
        self.assertEqual(len(play(R,lambda p:'silent')['attempts']),1)
        self.assertEqual(len(play(R,lambda p:'x',1)['attempts']),1)
    def test_statistics(self):
        self.assertAlmostEqual(wilson(0,28)[1],.1206433,6)
        self.assertEqual(paired([True]*6,[False]*6)['exact_p'],.03125)
    def test_tamper(self):
        run=dict(meta=dict(turns=3,data_sha256='abc'),records=[play(R,lambda p:'silent')])
        run['stats']=summary(run['records'],3)
        audit([R],run,'abc')
        run['records'][0]['attempts'][0]['raw']='listen'
        with self.assertRaises(ValueError):audit([R],run,'abc')

class HTTP(unittest.TestCase):
    def test_adapters(self):
        from http.server import HTTPServer, BaseHTTPRequestHandler
        import tempfile,subprocess,threading
        prompts=[]
        class Stub(BaseHTTPRequestHandler):
            def do_POST(self):
                body=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
                prompts.append(body['messages'][0]['content'])
                answer='LISTEN' if len(prompts)%2 else 'SILENT'
                self.send_response(200);self.end_headers()
                self.wfile.write(json.dumps({'choices':[{'message':{'content':answer}}]}).encode())
        with HTTPServer(('127.0.0.1',0),Stub) as server,tempfile.TemporaryDirectory() as d:
            threading.Thread(target=server.serve_forever,daemon=True).start()
            data=Path(d)/'demo.json';data.write_text(json.dumps([R]))
            for script in ['bench.py','completion.py']:
                output=Path(d)/(script+'.json')
                subprocess.run([sys.executable,script,'mock',str(output),'--data',str(data),'--url',f'http://127.0.0.1:{server.server_port}/'],env={**os.environ,'BENCH_KEY':'test'},check=True)
                run=json.loads(output.read_text());audit([R],run,digest(data))
                self.assertEqual(run['stats']['calls'],2)
            server.shutdown()

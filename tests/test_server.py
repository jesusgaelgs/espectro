import base64, os, subprocess, sys, tempfile, time, unittest, urllib.error, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = 'http://127.0.0.1:8799'
ID = '123e4567-e89b-12d3-a456-426614174000'


def request(path, method='GET', password=None):
    req = urllib.request.Request(URL + path, method=method)
    if password:
        req.add_header('Authorization', 'Basic ' + base64.b64encode(f'gael:{password}'.encode()).decode())
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, ''


class ServerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = tempfile.TemporaryDirectory()
        with open(cls.data.name + '/clave.txt', 'w') as f:
            f.write('secreta')
        cls.proc = subprocess.Popen([sys.executable, '-B', ROOT + '/server.py'],
                                    env={**os.environ, 'DATA': cls.data.name, 'PORT': '8799'})
        for _ in range(50):
            try:
                request('/')
                break
            except OSError:
                time.sleep(0.1)

    @classmethod
    def tearDownClass(cls):
        cls.proc.kill()
        cls.proc.wait()
        cls.data.cleanup()

    def test_server(self):
        self.assertIn('Espectro', request('/')[1])
        self.assertEqual(request('/server.py')[0], 404)
        self.assertEqual(request('/portada.png', 'HEAD')[0], 200)
        self.assertEqual(request(f'/c/visita/{ID}', 'POST')[0], 204)
        self.assertEqual(request(f'/c/visita/{ID}', 'POST')[0], 204)
        self.assertEqual(request(f'/c/otro/{ID}', 'POST')[0], 404)
        self.assertEqual(request('/estadisticas')[0], 401)
        self.assertEqual(request('/estadisticas', password='mala')[0], 401)
        self.assertIn('Entraron<td>1<td>2', request('/estadisticas', password='secreta')[1])


if __name__ == '__main__':
    unittest.main()

"""D-205 HTTP regression and live scene assertions. Run with Python 3.9+."""
import http.client
from pathlib import Path
import socket
import subprocess
import sys
import time
import unittest
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
PREVIEW = ROOT / 'AGENT_OS_3D_YERLESIM'
MODELS = ROOT / 'superagent/09_visualization'
MODULES = ('layout.js', 'vendor/loaders/GLTFLoader.js', 'vendor/utils/BufferGeometryUtils.js')
ROLES = ('ARCHITECT', 'BUILDER', 'VERIFIER', 'COMMITTER', 'SYSTEM')


def request(port, path, method='GET'):
    conn = http.client.HTTPConnection('127.0.0.1', port, timeout=8)
    try:
        conn.request(method, path)
        response = conn.getresponse()
        return response.status, response.read()
    finally:
        conn.close()


class ViewerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with socket.socket() as sock:
            sock.bind(('127.0.0.1', 0))
            cls.port = sock.getsockname()[1]
        cls.server = subprocess.Popen([sys.executable, str(ROOT / 'office3d/serve.py'),
                                       '--port', str(cls.port)], stderr=subprocess.DEVNULL)
        cls.addClassCleanup(cls.stop)
        for _ in range(60):
            if cls.server.poll() is not None:
                raise RuntimeError('Viewer exited during startup')
            try:
                request(cls.port, '/')
                return
            except ConnectionRefusedError:
                time.sleep(.1)
        raise TimeoutError('Viewer startup')

    @classmethod
    def stop(cls):
        cls.server.terminate()
        cls.server.wait(timeout=10)

    def test_viewer(self):
        for name in ('office3d_interior.js', 'office3d_isometric.js', 'office3d_tasks.js',
                     'index.html', 'office3d.js', 'office3d_layout.js', 'office3d_console.js',
                     'office3d_assets.js', 'office3d_anim.js', 'office3d_chat.js', 'vendor/three.module.min.js'):
            with self.subTest(name=name):
                data = (ROOT / 'office3d' / name).read_bytes()
                self.assertEqual(request(self.port, '/' + name), (200, data))
        self.assertEqual(request(self.port, '/?v=205'), (200, (ROOT / 'office3d/index.html').read_bytes()))
        self.assertEqual(request(self.port, '/', 'HEAD'), (200, b''))

    def test_only_viewer_resources(self):
        for path in ('/models/', '/layout/', '/layout/preview.js', '/layout/BASLAT.py',
                     '/serve.py', '/vendor/', '/models/unknown.glb', '/office_events.jsonl'):
            with self.subTest(path=path):
                self.assertEqual(request(self.port, path)[0], 404)

    @unittest.skipUnless((PREVIEW / 'layout.js').exists(), 'Local 8901 assets required')
    def test_local_assets(self):
        for name in MODULES:
            self.assertEqual(request(self.port, '/layout/' + name), (200, (PREVIEW / name).read_bytes()))
        models = list(MODELS.glob('*.glb'))
        self.assertEqual(len(models), 11)
        for path in models:
            with self.subTest(name=path.name):
                self.assertEqual(request(self.port, '/models/' + quote(path.name)), (200, path.read_bytes()))


# Evaluate this read-only probe in a real 8899 browser after the shortcut launch.
SCENE = '''(async () => {
  const office = await import('./office3d.js');
  const layout = await office.layoutReady;
  const actors = {};
  for (const [role, rig] of Object.entries(office.chars)) {
    actors[role] = {
      model: rig.avatar?.userData.kind, state: rig.avatar?.userData.state,
      visible: rig.group.visible && rig.avatar?.visible && !rig.hips.visible,
      bound: rig.avatar?.parent === rig.group && rig.targets?.length > 0 &&
        rig.targets.every(mesh => mesh.visible && mesh.userData.role === role),
      position: rig.group.position.toArray(), moving: rig.mover.t < 1,
      balloon: rig.balloon.visible, color: rig.statusRing?.material.color.getHex()
    };
  }
  const assets = performance.getEntriesByType('resource').filter(r => r.name.endsWith('.glb'));
  return {
    connection: document.querySelector('#conn').textContent, actors,
    models: assets.map(r => [decodeURIComponent(r.name.split('/').pop()), r.responseStatus]),
    missing: layout?.missing, slots: office.SLOTS,
    instances: layout?.instances.filter(o => o.visible).map(o => [o.userData.kind, ...o.position.toArray()]),
    board: Object.fromEntries([...document.querySelectorAll('#bottom .col')].map(col =>
      [col.querySelector('h2').textContent, col.querySelector('.ids').textContent])),
    card: document.querySelector('#card').innerText
  };
})()'''


def check_scene(data, state, task):
    """One isolated BUILDER task. No writes or synthetic events in the viewer."""
    check = unittest.TestCase()
    check.assertEqual(data['connection'], 'BRIDGE ONLINE')
    check.assertEqual(data['missing'], [])
    check.assertEqual(len(data['models']), 11)
    check.assertEqual(sorted(data['models']), sorted([p.name, 200] for p in MODELS.glob('*.glb')))
    check.assertEqual(len(data['instances']), 24)
    check.assertEqual(len(data['board']), 5)
    check.assertEqual([s for s, ids in data['board'].items() if task in ids], [state])
    slots = [[-6.4, 3.4], [0, 3.4], [6.4, 3.4], [-3.2, -3.4], [3.2, -3.4]]
    check.assertEqual(data['slots'], slots)
    for index, role in enumerate(ROLES):
        actor = data['actors'][role]
        if role != 'BUILDER' or state == 'SCHEDULED':
            x, z = slots[index]
            check.assertAlmostEqual(actor['position'][0], x + (-1.38 if index % 2 else 1.38))
            check.assertAlmostEqual(actor['position'][2], z - .86)
        check.assertEqual(actor['model'], role.lower())
        check.assertTrue(actor['visible'] and actor['bound'])
        check.assertFalse(actor['moving'])
        expected = state if role == 'BUILDER' else 'SCHEDULED'
        check.assertEqual(actor['state'], expected)
        check.assertEqual(actor['balloon'], expected == 'WAITING_DECISION')
    for kind, count in [('desk', 5), ('monitor', 5), ('chair', 5), ('sofa', 1), ('plant', 2), ('guest', 1)]:
        check.assertEqual(sum(item[0] == kind for item in data['instances']), count)


if __name__ == '__main__':
    unittest.main(verbosity=2)

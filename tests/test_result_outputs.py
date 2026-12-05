import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from core.vision_system import VisionSystem


class TestResultOutputs(unittest.TestCase):
    def setUp(self):
        self.vision = VisionSystem(':memory:')
        self.addCleanup(self.vision.close)
        self.vision.start()
        self.request = {'grundbaustein': 'Genesis',
                        'funktionsauswahl': {'K1.1': ['F1', 'F2', 'F3']}}

    def test_display_without_details(self):
        result = self.vision.process(self.request, ['Vision-BLC'])
        self.assertEqual(result['stored_details'], [])
        self.assertEqual(len(result['display_records']), 3)
        self.assertEqual(len(self.vision.output(format='DATA', codec='Vision-BLC')), 1)

    def test_selective_storage(self):
        result = self.vision.process(self.request, ['Vision-BLC'], store_details=True)
        self.assertEqual(len(result['stored']), 1)
        self.assertEqual(len(result['stored_details']), 3)
        rows = self.vision.output(format='DATA', codec='Vision-BLC', category='K1.1')
        self.assertEqual([r['id'] for r in rows], result['stored_details'])
        self.assertEqual([r['status'] for r in rows], ['executed', 'executed', 'pending'])
        self.assertEqual([r['payload'] for r in rows], result['display_records'])

    def test_identity_and_isolation(self):
        result = self.vision.process(self.request, ['Vision-BLC'], source='Display-Test', store_details=True)
        for record in result['display_records']:
            self.assertEqual(record['information_id'], result['information_id'])
            self.assertEqual(record['origin_id'], result['information_id'])
            self.assertEqual(record['session_id'], self.vision.session_id)
            self.assertEqual(record['source'], 'Display-Test')
            self.assertEqual(record['record_type'], 'function')
        result['display_records'][0]['status'] = 'changed'
        self.assertEqual(result['results'][0]['value']['records'][0]['status'], 'executed')
        self.assertEqual(len(self.vision.output(format='DATA', category='K1.1', status='executed')), 2)

    def test_no_details_on_failure(self):
        for value, codecs in [('', ['Vision-BLC']), ('Test', ['Vision-CTX']), ('Test', ['Vision-IFC'])]:
            result = self.vision.process(value, codecs, store_details=True)
            self.assertEqual(result['display_records'], [])
            self.assertEqual(result['stored_details'], [])
        with self.assertRaises(TypeError):
            self.vision.process(self.request, ['Vision-BLC'], store_details=1)

    def test_chain_origin(self):
        result = self.vision.process(self.request, ['Vision-BLC', 'Vision-EDA'], chain=True, store_details=True)
        self.assertTrue(result['completed'])
        self.assertEqual(len(result['display_records']), 3)
        for record in result['display_records']:
            self.assertEqual(record['origin_id'], result['information_id'])
        self.assertEqual(len(result['stored_details']), 3)

    def test_persistence(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / 'results.db'
            with VisionSystem(path) as system:
                result = system.process(self.request, ['Vision-BLC'], store_details=True)
            with VisionSystem(path) as system:
                rows = system.output(format='DATA', codec='Vision-BLC', category='K1.1', information_id=result['information_id'])
                self.assertEqual([r['id'] for r in rows], result['stored_details'])
                self.assertEqual([r['payload'] for r in rows], result['display_records'])


if __name__ == '__main__':
    unittest.main()

"""Integrationstests für den lokalen Programmeinstieg (Genesis I)."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class TestStandalone(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.database = Path(self.temp.name) / 'data' / 'vision.db'

    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, str(ROOT / 'vision.py'), '--database',
             str(self.database), *args], cwd=ROOT, capture_output=True,
            text=True, encoding='utf-8', timeout=30,
            env={**__import__('os').environ, 'PYTHONIOENCODING': 'utf-8'},
        )

    def test_default_start(self):
        result = self.run_cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(json.loads(result.stdout)['running'])
        self.assertTrue(self.database.is_file())

    def test_status(self):
        result = self.run_cli('status')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('Vision-IFC', json.loads(result.stdout)['available_codecs'])

    def test_process(self):
        result = self.run_cli('process', 'Information', '--codec', 'Vision-IFC')
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)
        self.assertTrue(data['completed'])
        self.assertTrue(data['stored'])
        self.assertEqual(data['stored_details'], [])

    def test_json_input(self):
        result = self.run_cli('process', '{"value": 42}', '--json', '--codec', 'Vision-IFC')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(json.loads(result.stdout)['completed'])

    def test_invalid_json(self):
        result = self.run_cli('process', '{', '--json', '--codec', 'Vision-IFC')
        self.assertEqual(result.returncode, 1)
        self.assertIn('Vision:', result.stderr)
        self.assertFalse(self.database.exists())

    def test_missing_codec(self):
        result = self.run_cli('process', 'Information')
        self.assertEqual(result.returncode, 2)
        self.assertIn('--codec', result.stderr)


if __name__ == '__main__':
    unittest.main()

"""Genesis I – Integrationstests für Datenbankfilter und Textausgabe."""
import tempfile
import unittest
from pathlib import Path
from core.vision_eda import VisionEDA
from vision_gui import read_page, read_record, consensus_text, where_clause, PAGE_SIZE


class TestGUIFilters(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / 'vision.db'
        with VisionEDA(self.path) as eda:
            self.ids = eda.store([
                {'codec': 'Vision-BLC', 'category': 'Wissen', 'status': 'executed', 'source': 'gui', 'information_id': 'A'}
                for _ in range(PAGE_SIZE + 1)
            ] + [{'codec': 'Vision-IFC', 'category': 'System', 'status': 'executed', 'source': 'manual', 'information_id': 'B'}])

    def test_individual_filters(self):
        for field, value in [('codec', 'Vision-IFC'), ('category', 'System'), ('source', 'manual'), ('information_id', 'B')]:
            with self.subTest(field=field):
                rows, more = read_page(self.path, filters={field: value})
                self.assertEqual(len(rows), 1)
                self.assertFalse(more)
        self.assertEqual(len(read_page(self.path, filters={'status': 'executed'})[0]), PAGE_SIZE)

    def test_combined_filters(self):
        rows, more = read_page(self.path, filters={'codec': 'Vision-BLC', 'source': 'manual'})
        self.assertEqual((rows, more), ([], False))

    def test_pagination(self):
        filters = {'codec': 'Vision-BLC'}
        first, more = read_page(self.path, filters=filters)
        self.assertTrue(more)
        last, more = read_page(self.path, PAGE_SIZE, filters)
        self.assertEqual(len(last), 1)
        self.assertFalse(more)
        self.assertNotIn(last[0]['id'], {r['id'] for r in first})

    def test_consensus_all_pages(self):
        text = consensus_text(self.path, {'codec': 'Vision-BLC'})
        self.assertIn(f'{PAGE_SIZE + 1} gespeicherte Datensätze', text)
        self.assertIn(f'Vision-BLC ({PAGE_SIZE + 1})', text)
        self.assertNotIn('Vision-IFC (', text)
        self.assertIn('Keine semantische Konsensbildung', text)

    def test_empty_consensus(self):
        self.assertIn('0 gespeicherte Datensätze', consensus_text(self.path, {'status': 'missing'}))

    def test_safe_filters(self):
        with self.assertRaises(ValueError):
            where_clause({'invalid': 'x'})
        self.assertEqual(read_page(self.path, filters={'codec': "' OR 1=1 --"}), ([], False))

    def test_read_only(self):
        before = self.path.read_bytes()
        read_page(self.path)
        read_record(self.path, self.ids[0])
        consensus_text(self.path)
        self.assertEqual(self.path.read_bytes(), before)
        missing = self.path.parent / 'missing.db'
        import sqlite3
        with self.assertRaises(sqlite3.OperationalError):
            read_page(missing)
        self.assertFalse(missing.exists())


if __name__ == '__main__':
    unittest.main()

"""
Taktical Vision
Vision-System / 0.1 Genesis

Automatische Systemintegrationstests.
"""

import unittest
import json

from pathlib import Path
from tempfile import TemporaryDirectory

from core.vision_system import VisionSystem
from core.vision_eda import VisionEDA


class TestVisionSystem(unittest.TestCase):

    def setUp(self):

        self.vision = VisionSystem(
            database=":memory:"
        )

        self.addCleanup(
            self.vision.close
        )

    # 1. Systeminitialisierung
    def test_start(self):

        self.assertFalse(
            self.vision.running
        )

        status = self.vision.start()

        self.assertTrue(
            status["running"]
        )

        self.assertFalse(
            status["closed"]
        )

        self.assertEqual(
            len(status["components"]), 6
        )

        self.assertEqual(
            status["catalog_entries"], 19
        )

        self.assertTrue(
            status["session_id"]
        )

        # Wiederholter Systemstart
        for number in range(100):

            repeated = self.vision.start()

            self.assertEqual(
                repeated["session_id"],
                status["session_id"]
            )

        self.assertEqual(
            len(self.vision.ifc.output()), 1
        )

    # 2. Systemanschluesse
    def test_connections(self):

        status = self.vision.start()

        self.assertEqual(
            set(status["available_codecs"]),
                        {
                "Vision-IFC",
                "Vision-EDA",
                "Vision-BLC"
            }
        )

                self.assertEqual(
            len(status["pending_codecs"]),
            16
        )

        self.assertIn(
            "Vision-BLC",
            status["available_codecs"]
        )
        )

        connection = self.vision.registry.compatible(
            "Vision-IFC",
            "Vision-EDA"
        )

        self.assertTrue(
            connection["compatible"]
        )

        self.assertIn(
            "dict",
            connection["connections"]
        )

    # 3. Informationsverarbeitung
    def test_process(self):

        self.vision.start()

        identifiers = set()

        for number in range(100):

            result = self.vision.process(
                f"Information {number}",
                ["Vision-IFC"]
            )

            self.assertTrue(
                result["completed"]
            )

            self.assertEqual(
                result["summary"]["executed"],
                1
            )

            self.assertEqual(
                result["results"][0]["value"]["text"],
                f"Information {number}"
            )

            identifiers.add(
                result["information_id"]
            )

        self.assertEqual(
            len(identifiers), 100
        )

        # Noch nicht verfuegbarer Codec
                pending = self.vision.process(
            "Grundbaustein",
            ["Vision-CTX"]
        )
        )

        self.assertFalse(
            pending["completed"]
        )

        self.assertEqual(
            pending["results"][0]["status"],
            "pending"
        )

        self.assertEqual(
            pending["results"][0]["message"],
            "Funktion nachrüsten."
        )

    # 4. Verkettung und Ergebnisspeicherung
    def test_chain(self):

        self.vision.start()

        result = self.vision.process(
            "Taktical Vision",
            ["Vision-IFC", "Vision-EDA"],
            chain=True
        )

        self.assertTrue(
            result["completed"]
        )

        self.assertEqual(
            len(result["results"]), 2
        )

        self.assertEqual(
            result["final"]["value"]["stored"],
            1
        )

        self.assertEqual(
            result["summary"]["executed"],
            2
        )

        records = self.vision.output(
            format="DATA"
        )

        stored_ids = {
            row["id"]
            for row in records
        }

        for identifier in result["stored"]:

            self.assertIn(
                identifier,
                stored_ids
            )

        # Verkettung kontrolliert abbrechen
        stopped = self.vision.process(
            "Grundbaustein",
                        [
                "Vision-IFC",
                "Vision-CTX",
                "Vision-EDA"
            ],
            chain=True
        )

        self.assertFalse(
            stopped["completed"]
        )

        self.assertIsNone(
            stopped["final"]
        )

        self.assertEqual(
            len(stopped["results"]), 2
        )

    # 5. Systemdiagnostik und Ausgabe
    def test_output(self):

        self.vision.start()

        result = self.vision.process(
            "Information - Wissen - Weisheit",
            ["Vision-IFC"]
        )

        selected = self.vision.output(
            format="DATA",
            information_id=result["information_id"]
        )

        self.assertEqual(
            len(selected), 3
        )

        executed = self.vision.output(
            format="DATA",
            status="executed"
        )

        self.assertEqual(
            len(executed), 1
        )

        exported = self.vision.output(
            format="JSON",
            fields=("codec", "status"),
            status="executed"
        )

        self.assertEqual(
            json.loads(exported),
            [{
                "codec": "Vision-IFC",
                "status": "executed"
            }]
        )

        status = self.vision.status()

        self.assertTrue(
            status["running"]
        )

        self.assertEqual(
            status["feedback"]["stored"],
            4
        )

    # 6. Kontrolliertes Systemende
    def test_close(self):

        with self.assertRaises(RuntimeError):

            self.vision.process(
                "Test",
                ["Vision-IFC"]
            )

        with TemporaryDirectory() as folder:

            path = Path(folder) / "system_test.db"

            with VisionSystem(path) as system:

                result = system.process(
                    "Dauerhafte Information",
                    ["Vision-IFC"]
                )

                session_id = system.session_id

            self.assertTrue(
                system.closed
            )

            self.assertFalse(
                system.running
            )

            # Wiederholtes Schliessen
            system.close()

            with self.assertRaises(RuntimeError):

                system.start()

            with self.assertRaises(RuntimeError):

                system.output()

            # Gespeicherte Daten erneut abrufen
            with VisionEDA(path) as database:

                records = database.select()

                identifiers = {
                    row["id"]
                    for row in records
                }

                for identifier in result["stored"]:

                    self.assertIn(
                        identifier,
                        identifiers
                    )

                shutdown = [
                    row for row in records
                    if row["payload"].get("text")
                    == "Taktical Vision beendet."
                ]

                self.assertEqual(
                    len(shutdown), 1
                )

                self.assertEqual(
                    shutdown[0]["payload"]["session_id"],
                    session_id
                )

            # Neue Sitzung, bestehende Datenbank
            with VisionSystem(path) as restarted:

                self.assertNotEqual(
                    restarted.session_id,
                    session_id
                )

                self.assertTrue(
                    restarted.running
                )


if __name__ == "__main__":
    unittest.main()

    # 7. Vollstaendige BLC-Systemintegration
    def test_blc_system(self):

        self.vision.start()

        request = {
            "grundbaustein": "Genesis",
            "parameter": {
                "vorkommen": {
                    "K1.1": 3
                }
            },
            "funktionsauswahl": {
                "K1.1": ["F1", "F2", "F3"]
            },
            "koordinaten": ["K1.1"],
            "kreuzpunkte": [
                ["K1", "K2"]
            ]
        }

        result = self.vision.process(
            request,
            ["Vision-BLC"],
            source="System-Test"
        )

        self.assertTrue(
            result["completed"]
        )

        self.assertEqual(
            result["summary"]["executed"],
            1
        )

        value = result["results"][0]["value"]

        self.assertEqual(
            value["codec"],
            "Vision-BLC"
        )

        self.assertEqual(
            value["information_id"],
            result["information_id"]
        )

        self.assertEqual(
            value["structure"]["total"],
            1555
        )

        self.assertEqual(
            value["structure"]["functions"],
            4662
        )

        self.assertEqual(
            [
                record["status"]
                for record in value["records"]
            ],
            ["executed", "executed", "pending"]
        )

        self.assertFalse(
            value["context_analysis"]
        )

        # Dauerhafte Ergebnisausgabe
        stored = self.vision.output(
            format="DATA",
            codec="Vision-BLC",
            information_id=result["information_id"]
        )

        self.assertEqual(
            len(stored),
            1
        )

        self.assertEqual(
            stored[0]["id"],
            result["stored"][0]
        )

        self.assertEqual(
            stored[0]["payload"]["value"],
            value
        )

        # Kontrollierter Fehler
        invalid = self.vision.process(
            "",
            ["Vision-BLC"]
        )

        self.assertFalse(
            invalid["completed"]
        )

        self.assertEqual(
            invalid["results"][0]["status"],
            "error"
        )


if __name__ == "__main__":
    unittest.main()


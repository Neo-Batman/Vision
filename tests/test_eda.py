"""
Taktical Vision
Vision-EDA / 0.1 Genesis

Automatische Datenbankpruefung.
"""

import unittest
import json
import csv
import io

from pathlib import Path
from tempfile import TemporaryDirectory

from core.vision_core import VisionCore
from core.vision_ifc import VisionIFC
from core.vision_eda import VisionEDA


class TestVisionEDA(unittest.TestCase):

    def setUp(self):

        self.eda = VisionEDA(":memory:")
        self.addCleanup(self.eda.close)

        self.record = {
            "information_id": "INFO-001",
            "source": "Vision-CORE",
            "codec": "Vision-BLC",
            "category": "Wahrheitsgehalt",
            "status": "executed",
            "value": 42
        }

    # 1. Sammlung
    def test_collect(self):

        single = self.eda.collect(
            self.record
        )

        multiple = self.eda.collect([
            self.record,
            self.record
        ])

        self.assertEqual(len(single), 1)
        self.assertEqual(len(multiple), 2)

        self.assertNotEqual(
            multiple[0]["id"],
            multiple[1]["id"]
        )

        with self.assertRaises(TypeError):

            self.eda.collect("invalid")

        self.assertEqual(
            len(self.eda.select()), 0
        )

    # 2. Informationszuordnung
    def test_assign(self):

        assigned = self.eda.assign(
            self.record
        )

        self.assertTrue(assigned["id"])
        self.assertTrue(assigned["time"])

        self.assertEqual(
            assigned["information_id"],
            "INFO-001"
        )

        self.assertEqual(
            assigned["codec"],
            "Vision-BLC"
        )

        self.assertEqual(
            assigned["category"],
            "Wahrheitsgehalt"
        )

        self.assertEqual(
            json.loads(assigned["payload"]),
            self.record
        )

        with self.assertRaises(ValueError):

            self.eda.assign({
                "value": "x" * 1000001
            })

        with self.assertRaises(ValueError):

            self.eda.assign({
                "value": float("nan")
            })

    # 3. Dauerhafte Speicherung
    def test_store(self):

        with TemporaryDirectory() as folder:

            path = Path(folder) / "vision_test.db"

            with VisionEDA(path) as database:

                records = [
                    {
                        **self.record,
                        "value": number
                    }
                    for number in range(100)
                ]

                identifiers = database.store(
                    records
                )

                self.assertEqual(
                    len(set(identifiers)), 100
                )

                self.assertEqual(
                    len(database.select()), 100
                )

            # Datenbank erneut oeffnen
            with VisionEDA(path) as database:

                results = database.select()

                self.assertEqual(
                    len(results), 100
                )

                self.assertEqual(
                    [
                        row["payload"]["value"]
                        for row in results
                    ],
                    list(range(100))
                )

                self.assertEqual(
                    [
                        row["id"]
                        for row in results
                    ],
                    identifiers
                )

                # Fehlerhafte Sammlung darf
                # nicht teilweise gespeichert werden.
                with self.assertRaises(TypeError):

                    database.store([
                        self.record,
                        {"value": object()}
                    ])

                self.assertEqual(
                    len(database.select()), 100
                )

    # 4. Zusammenfassung
    def test_summary(self):

        self.eda.store([
            self.record,
            {
                **self.record,
                "status": "pending"
            },
            {
                **self.record,
                "codec": "Vision-CORE",
                "category": "Information"
            }
        ])

        summary = self.eda.summary()

        self.assertEqual(
            summary["total"], 3
        )

        self.assertEqual(
            summary["by_codec"]["Vision-BLC"],
            2
        )

        self.assertEqual(
            summary["by_status"]["executed"],
            2
        )

        self.assertEqual(
            summary["by_status"]["pending"],
            1
        )

        self.assertFalse(
            summary["consensus"]
        )

        self.assertEqual(
            summary["hint"],
            "Muss ich erst bauen. "
            "Kontextanalyse. Stay tuned."
        )

    # 5. Selektive Datenabfrage
    def test_select(self):

        self.eda.store([
            {
                **self.record,
                "value": number
            }
            for number in range(10)
        ])

        self.eda.store({
            **self.record,
            "codec": "Vision-IFC",
            "status": "pending"
        })

        selected = self.eda.select(
            codec="Vision-BLC",
            status="executed"
        )

        self.assertEqual(len(selected), 10)

        page = self.eda.select(
            codec="Vision-BLC",
            limit=3,
            offset=2
        )

        self.assertEqual(
            [
                row["payload"]["value"]
                for row in page
            ],
            [2, 3, 4]
        )

        # SQL-Eingaben als Daten behandeln
        invalid = self.eda.select(
            codec="' OR 1=1 --"
        )

        self.assertEqual(invalid, [])

        self.assertEqual(
            len(self.eda.select()), 11
        )

        with self.assertRaises(ValueError):

            self.eda.select(limit=0)

        with self.assertRaises(ValueError):

            self.eda.select(offset=-1)

    # 6. Ergebnisausgang und Systemintegration
    def test_output(self):

        core = VisionCore()
        ifc = VisionIFC()

        core.connect(
            "Vision-TEST",
            lambda info: info.value.upper()
        )

        information = core.receive(
            "Taktical Vision"
        )

        results = core.process(
            information,
            ["Vision-TEST"]
        )

        feedback = ifc.vision_print(
            "Verarbeitung erfolgreich",
            type="success",
            source="Vision-IFC",
            information_id=information.id
        )

        self.eda.store(results)
        self.eda.store(feedback)

        selected = self.eda.output(
            format="DATA",
            information_id=information.id
        )

        self.assertEqual(len(selected), 2)

        self.assertEqual(
            selected[0]["payload"]["value"],
            "TAKTICAL VISION"
        )

        self.assertEqual(
            selected[1]["payload"]["text"],
            "Verarbeitung erfolgreich"
        )

        # JSON-Ausgabe
        exported = self.eda.output(
            format="JSON",
            fields=("codec", "status")
        )

        self.assertEqual(
            len(json.loads(exported)), 2
        )

        # CSV-Ausgabe
        exported = self.eda.output(
            format="CSV",
            fields=("codec", "status")
        )

        rows = list(csv.DictReader(
            io.StringIO(exported)
        ))

        self.assertEqual(len(rows), 2)

        # Text-Ausgabe
        exported = self.eda.output(
            format="TEXT",
            fields=("codec",)
        )

        self.assertIn(
            "Vision-TEST", exported
        )

        # CSV-Formelschutz
        self.eda.store({
            "source": "=1+1"
        })

        exported = self.eda.output(
            format="CSV",
            fields=("source",),
            source="=1+1"
        )

        rows = list(csv.DictReader(
            io.StringIO(exported)
        ))

        self.assertEqual(
            rows[0]["source"], "'=1+1"
        )

        with self.assertRaises(ValueError):

            self.eda.output(
                format="UNKNOWN"
            )

        with self.assertRaises(ValueError):

            self.eda.output(
                fields=("unknown",)
            )


if __name__ == "__main__":
    unittest.main()

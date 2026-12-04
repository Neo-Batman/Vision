"""
Taktical Vision
Vision-IFC / 0.1 Genesis

Automatische Informations- und Meldungspruefung.
"""

import unittest

from datetime import datetime
from concurrent.futures import ThreadPoolExecutor

from core.vision_ifc import VisionIFC, Feedback


class TestVisionIFC(unittest.TestCase):

    def setUp(self):

        self.ifc = VisionIFC()

    # 1. Informationseingang
    def test_receive(self):

        event = self.ifc.receive(
            text="Taktical Vision bereit.",
            type="success",
            source="Vision-CORE",
            channels=("console", "popup"),
            information_id="INFO-001"
        )

        self.assertIsInstance(event, Feedback)

        self.assertTrue(event.id)

        self.assertEqual(
            event.text,
            "Taktical Vision bereit."
        )

        self.assertEqual(
            event.type, "success"
        )

        self.assertEqual(
            event.information_id, "INFO-001"
        )

        timestamp = datetime.fromisoformat(
            event.time
        )

        self.assertIsNotNone(timestamp.tzinfo)

        with self.assertRaises(ValueError):

            self.ifc.receive(
                "Test", type="unknown"
            )

        with self.assertRaises(ValueError):

            self.ifc.receive(
                "Test", channels=("unknown",)
            )

        with self.assertRaises(ValueError):

            self.ifc.receive("x" * 16001)

    # 2. Klassifizierung
    def test_classify(self):

        types = (
            "info",
            "success",
            "warning",
            "error",
            "question",
            "log"
        )

        for kind in types:

            event = self.ifc.receive(
                "Test", type=kind
            )

            result = self.ifc.classify(event)

            self.assertEqual(
                result["type"], kind
            )

            self.assertEqual(
                result["requires_response"],
                kind == "question"
            )

            self.assertEqual(
                result["attention"],
                kind in (
                    "warning",
                    "error",
                    "question"
                )
            )

    # 3. Meldungsspeicherung
    def test_store(self):

        event = self.ifc.receive(
            "Gespeicherte Information"
        )

        event_id = self.ifc.store(event)

        self.assertEqual(
            event_id, event.id
        )

        self.assertEqual(
            len(self.ifc.output()), 1
        )

        # Begrenzten Speicher pruefen
        limited = VisionIFC(capacity=3)

        for number in range(10):

            limited.vision_print(number)

        status = limited.status()

        self.assertEqual(
            status["stored"], 3
        )

        self.assertEqual(
            status["dropped"], 7
        )

        self.assertEqual(
            limited.output()[0]["text"],
            "7"
        )

    # 4. Wiederholte Print-Ausgabe
    def test_vision_print(self):

        identifiers = set()

        for number in range(100):

            event = self.ifc.vision_print(
                "Testmeldung",
                number,
                type="success",
                source="Vision-TEST",
                popup=True
            )

            identifiers.add(event["id"])

            self.assertEqual(
                event["text"],
                f"Testmeldung {number}"
            )

            self.assertIn(
                "popup", event["channels"]
            )

        self.assertEqual(
            len(identifiers), 100
        )

        self.assertEqual(
            len(self.ifc.output()), 100
        )

        # Gleichzeitige Meldungserzeugung
        concurrent = VisionIFC()

        with ThreadPoolExecutor(
            max_workers=4
        ) as executor:

            results = list(executor.map(
                concurrent.vision_print,
                range(100)
            ))

        self.assertEqual(
            len(results), 100
        )

        self.assertEqual(
            len(concurrent.output()), 100
        )

        self.assertEqual(
            len({
                event["id"]
                for event in results
            }),
            100
        )

        self.assertEqual(
            concurrent.status()["dropped"],
            0
        )

    # 5. Selektive Informationsausgabe
    def test_output(self):

        self.ifc.vision_print(
            "System bereit",
            type="success",
            source="Vision-CORE",
            popup=True,
            information_id="INFO-001"
        )

        self.ifc.vision_print(
            "Anschluss fehlt",
            type="warning",
            source="Vision-BLC",
            information_id="INFO-002"
        )

        self.ifc.vision_print(
            "Verarbeitung beendet",
            type="log",
            source="Vision-CORE"
        )

        self.assertEqual(
            len(self.ifc.output(
                type="warning"
            )), 1
        )

        self.assertEqual(
            len(self.ifc.output(
                source="Vision-CORE"
            )), 2
        )

        self.assertEqual(
            len(self.ifc.output(
                channel="popup"
            )), 1
        )

        selected = self.ifc.output(
            information_id="INFO-001"
        )

        self.assertEqual(
            len(selected), 1
        )

        self.assertEqual(
            selected[0]["text"],
            "System bereit"
        )

        # Originaldaten schuetzen
        selected[0]["text"] = "CHANGED"

        self.assertEqual(
            self.ifc.output(
                information_id="INFO-001"
            )[0]["text"],
            "System bereit"
        )

    # 6. Systemstatus
    def test_status(self):

        status = self.ifc.status()

        self.assertEqual(
            status["codec"], "Vision-IFC"
        )

        self.assertEqual(
            status["capacity"], 1000
        )

        self.assertEqual(
            status["stored"], 0
        )

        self.assertEqual(
            status["dropped"], 0
        )

        self.assertEqual(
            status["channels"]["console"]["status"],
            "available"
        )

        for channel in (
            "popup",
            "database",
            "codec"
        ):

            self.assertEqual(
                status["channels"][channel]["status"],
                "pending"
            )

            self.assertEqual(
                status["channels"][channel]["hint"],
                "Funktion nachrüsten."
            )

        with self.assertRaises(ValueError):

            VisionIFC(capacity=0)

        with self.assertRaises(ValueError):

            VisionIFC(capacity=10001)


if __name__ == "__main__":
    unittest.main()

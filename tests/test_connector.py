"""
Taktical Vision
Vision-Connector / 0.1 Genesis

Automatische Kommunikationspruefung.
"""

import unittest

from core.vision_core import VisionCore
from core.vision_registry import Codec, VisionRegistry
from core.vision_connector import VisionConnector


class TestVisionConnector(unittest.TestCase):

    def setUp(self):

        self.core = VisionCore()
        self.registry = VisionRegistry()

        self.connector = VisionConnector(
            self.core,
            self.registry
        )

        self.registry.register(
            Codec(
                name="Vision-TEST-A",
                version="0.1.0",
                description="Textumwandlung",
                inputs=("str",),
                outputs=("str",),
                handler=lambda info: info.value.upper()
            )
        )

        self.registry.register(
            Codec(
                name="Vision-TEST-B",
                version="0.1.0",
                description="Zeichenanzahl",
                inputs=("str",),
                outputs=("int",),
                handler=lambda info: len(info.value)
            )
        )

        self.registry.register(
            Codec(
                name="Vision-TEST-C",
                version="0.1.0",
                description="Zahlenverarbeitung",
                inputs=("int",),
                outputs=("int",),
                handler=lambda info: info.value * 2
            )
        )

        self.registry.register(
            Codec(
                name="Vision-PENDING",
                version="0.1.0",
                description="Offener Anschluss"
            )
        )

    # 1. Informationseingang
    def test_receive(self):

        original = {"value": 10}

        info = self.connector.receive(
            original,
            source="Testquelle"
        )

        original["value"] = 20

        self.assertEqual(
            info.value["value"], 10
        )

        self.assertEqual(
            info.source, "Testquelle"
        )

        self.assertEqual(
            info.kind, "dict"
        )

        self.assertTrue(info.id)

    # 2. Mehrfachauswahl
    def test_select(self):

        result = self.connector.select([
            "Vision-TEST-A",
            "Vision-TEST-B",
            "Vision-TEST-A"
        ])

        self.assertEqual(
            result,
            ["Vision-TEST-A", "Vision-TEST-B"]
        )

        with self.assertRaises(TypeError):

            self.connector.select(
                "Vision-TEST-A"
            )

        with self.assertRaises(ValueError):

            self.connector.select([""])

    # 3. Kompatibilitaet
    def test_compatible(self):

        info = self.connector.receive(
            "Vision"
        )

        valid = self.connector.compatible(
            info, "Vision-TEST-A"
        )

        invalid = self.connector.compatible(
            info, "Vision-TEST-C"
        )

        pending = self.connector.compatible(
            info, "Vision-PENDING"
        )

        unknown = self.connector.compatible(
            info, "UNKNOWN"
        )

        self.assertTrue(
            valid["compatible"]
        )

        self.assertFalse(
            invalid["compatible"]
        )

        self.assertEqual(
            pending["status"], "pending"
        )

        self.assertEqual(
            unknown["status"], "unknown"
        )

    # 4. Informationsuebertragung
    def test_transfer(self):

        for number in range(100):

            info = self.connector.receive(
                "Vision"
            )

            results = self.connector.transfer(
                info,
                [
                    "Vision-TEST-A",
                    "Vision-PENDING",
                    "Vision-TEST-B",
                    "Vision-TEST-C"
                ]
            )

            self.assertEqual(
                results[0]["value"], "VISION"
            )

            self.assertEqual(
                results[1]["status"], "pending"
            )

            self.assertEqual(
                results[2]["value"], 6
            )

            self.assertEqual(
                results[3]["status"],
                "incompatible"
            )

            for result in results:

                self.assertEqual(
                    result["information_id"],
                    info.id
                )

        # Fehlerhafter Ausgangstyp
        self.registry.register(
            Codec(
                name="Vision-INVALID",
                version="0.1.0",
                description="Fehlerhafter Ausgang",
                inputs=("str",),
                outputs=("int",),
                handler=lambda info: info.value
            )
        )

        invalid = self.connector.transfer(
            info, ["Vision-INVALID"]
        )

        self.assertEqual(
            invalid[0]["status"], "error"
        )

    # 5. Kontrollierte Verkettung
    def test_chain(self):

        for number in range(100):

            info = self.connector.receive(
                "Vision"
            )

            result = self.connector.chain(
                info,
                [
                    "Vision-TEST-A",
                    "Vision-TEST-B",
                    "Vision-TEST-C"
                ]
            )

            self.assertTrue(
                result["completed"]
            )

            self.assertEqual(
                result["final"]["value"], 12
            )

            self.assertEqual(
                result["origin_id"], info.id
            )

            self.assertEqual(
                len(result["results"]), 3
            )

        # Abbruch bei fehlender Funktion
        stopped = self.connector.chain(
            info,
            [
                "Vision-TEST-A",
                "Vision-PENDING",
                "Vision-TEST-B"
            ]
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

        # Abbruch bei inkompatiblen Daten
        incompatible = self.connector.chain(
            info,
            [
                "Vision-TEST-A",
                "Vision-TEST-C"
            ]
        )

        self.assertFalse(
            incompatible["completed"]
        )

        self.assertEqual(
            incompatible["results"][-1]["status"],
            "incompatible"
        )

    # 6. Selektiver Ergebnisausgang
    def test_output(self):

        info = self.connector.receive(
            "Vision"
        )

        results = self.connector.transfer(
            info,
            [
                "Vision-TEST-A",
                "Vision-PENDING",
                "Vision-TEST-B"
            ]
        )

        executed = self.connector.output(
            results,
            status="executed"
        )

        pending = self.connector.output(
            results,
            status="pending"
        )

        selected = self.connector.output(
            results,
            codec="Vision-TEST-B"
        )

        self.assertEqual(len(executed), 2)
        self.assertEqual(len(pending), 1)
        self.assertEqual(len(selected), 1)

        self.assertEqual(
            selected[0]["value"], 6
        )

        self.assertEqual(
            pending[0]["message"],
            "Funktion nachrüsten."
        )

        # Originalergebnisse schuetzen
        selected[0]["value"] = 999

        self.assertEqual(
            results[2]["value"], 6
        )


if __name__ == "__main__":
    unittest.main()

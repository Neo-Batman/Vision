"""
Taktical Vision
Vision-Catalog / 0.1 Genesis

Automatische Funktionspruefung.
"""

import unittest

from core.vision_core import VisionCore
from core.vision_registry import Codec, VisionRegistry
from core.vision_catalog import VisionCatalog


class TestVisionCatalog(unittest.TestCase):

    def setUp(self):

        self.core = VisionCore()
        self.registry = VisionRegistry()
        self.catalog = VisionCatalog()

    # 1. Katalogumfang
    def test_count(self):

        self.assertEqual(
            self.catalog.count(), 19
        )

        names = [
            entry["name"]
            for entry in self.catalog.select()
        ]

        self.assertEqual(
            len(names), len(set(names))
        )

    # 2. Identifizierung
    def test_identify(self):

        entry = self.catalog.identify(
            "Vision-BLC"
        )

        self.assertEqual(
            entry["name"], "Vision-BLC"
        )

        self.assertEqual(
            entry["group"], "analysis"
        )

        self.assertIsNone(
            self.catalog.identify("UNKNOWN")
        )

        # Originaldaten vor Aenderung schuetzen
        entry["name"] = "CHANGED"

        self.assertEqual(
            self.catalog.identify(
                "Vision-BLC"
            )["name"],
            "Vision-BLC"
        )

    # 3. Selektive Ausgabe
    def test_select(self):

        groups = {
            "information": 6,
            "analysis": 3,
            "language": 6,
            "system": 4
        }

        for group, expected in groups.items():

            self.assertEqual(
                len(self.catalog.select(group)),
                expected
            )

        self.assertEqual(
            self.catalog.select("UNKNOWN"), []
        )

    # 4. Katalogerweiterung
    def test_add(self):

        self.catalog.add(
            "Vision-TEST",
            "Automatischer Test-Codec",
            "test"
        )

        self.assertEqual(
            self.catalog.count(), 20
        )

        with self.assertRaises(ValueError):

            self.catalog.add(
                "Vision-TEST",
                "Doppelter Eintrag",
                "test"
            )

        with self.assertRaises(ValueError):

            self.catalog.add(
                "", "Test", "test"
            )

    # 5. Registry-Anschluss
    def test_load(self):

        first = self.catalog.load(
            self.registry
        )

        self.assertEqual(
            len(first["registered"]), 19
        )

        # Wiederholtes Laden
        for number in range(100):

            result = self.catalog.load(
                self.registry
            )

            self.assertEqual(
                len(result["registered"]), 0
            )

            self.assertEqual(
                len(result["existing"]), 19
            )

        self.assertEqual(
            len(self.registry.select()), 19
        )

    # 6. Entwicklungsstatus und CORE-Anschluss
    def test_status(self):

        before = self.catalog.status(
            self.registry
        )

        self.assertTrue(all(
            entry["status"] == "not_registered"
            for entry in before
        ))

        # Kontrollierter Testanschluss
        self.catalog.add(
            "Vision-TEST",
            "Kontrollierter Testanschluss",
            "test"
        )

        self.registry.register(
            Codec(
                name="Vision-TEST",
                version="0.1.0",
                description="Testanschluss",
                inputs=("str",),
                outputs=("str",),
                handler=lambda info: info.value
            )
        )

        self.catalog.load(self.registry)

        status = {
            entry["name"]: entry
            for entry in self.catalog.status(
                self.registry
            )
        }

        self.assertEqual(
            status["Vision-BLC"]["status"],
            "pending"
        )

        self.assertEqual(
            status["Vision-BLC"]["hint"],
            "Funktion nachrüsten."
        )

        self.assertEqual(
            status["Vision-TEST"]["status"],
            "available"
        )

        connection = self.registry.provide(
            self.core, "Vision-TEST"
        )

        self.assertEqual(
            connection["status"], "connected"
        )

        info = self.core.receive(
            "Taktical Vision"
        )

        results = self.core.process(
            info,
            ["Vision-TEST", "Vision-BLC"]
        )

        self.assertEqual(
            results[0].status, "executed"
        )

        self.assertEqual(
            results[0].value, "Taktical Vision"
        )

        self.assertEqual(
            results[1].status, "pending"
        )


if __name__ == "__main__":
    unittest.main()

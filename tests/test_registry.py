"""
Taktical Vision
Vision-Registry / 0.1 Genesis

Automatische Funktionspruefung.
"""

import unittest

from core.vision_core import VisionCore
from core.vision_registry import Codec, VisionRegistry


class TestVisionRegistry(unittest.TestCase):

    def setUp(self):

        self.core = VisionCore()
        self.registry = VisionRegistry()

        self.active = Codec(
            name="Vision-TEST",
            version="0.1.0",
            description="Aktiver Test-Codec",
            inputs=("str",),
            outputs=("str",),
            handler=lambda info: info.value
        )

        self.pending = Codec(
            name="Vision-PENDING",
            version="0.1.0",
            description="Offener Funktionsanschluss",
            inputs=("str",),
            outputs=("dict",)
        )

        self.registry.register(self.active)
        self.registry.register(self.pending)

    # 1. Registrierung
    def test_register(self):

        with self.assertRaises(ValueError):
            self.registry.register(self.active)

        with self.assertRaises(TypeError):
            self.registry.register("invalid")

        self.assertEqual(
            len(self.registry.select()), 2
        )

    # 2. Identifizierung
    def test_identify(self):

        info = self.registry.identify(
            "Vision-TEST"
        )

        self.assertEqual(
            info["name"], "Vision-TEST"
        )

        self.assertEqual(
            info["version"], "0.1.0"
        )

        self.assertIsNone(
            self.registry.identify("UNKNOWN")
        )

    # 3. Verfuegbarkeit
    def test_availability(self):

        self.assertTrue(
            self.registry.availability(
                "Vision-TEST"
            )
        )

        self.assertFalse(
            self.registry.availability(
                "Vision-PENDING"
            )
        )

        self.assertFalse(
            self.registry.availability("UNKNOWN")
        )

    # 4. Selektion
    def test_select(self):

        active = self.registry.select(
            available=True
        )

        pending = self.registry.select(
            available=False
        )

        self.assertEqual(len(active), 1)
        self.assertEqual(len(pending), 1)

        self.assertEqual(
            pending[0]["hint"],
            "Funktion nachrüsten."
        )

        self.assertEqual(
            len(self.registry.select(
                input_type="str"
            )), 2
        )

        self.assertEqual(
            len(self.registry.select(
                input_type="int"
            )), 0
        )

    # 5. Kompatibilitaet
    def test_compatible(self):

        result = self.registry.compatible(
            "Vision-TEST",
            "Vision-PENDING"
        )

        self.assertTrue(
            result["compatible"]
        )

        self.assertEqual(
            result["connections"], ["str"]
        )

        reverse = self.registry.compatible(
            "Vision-PENDING",
            "Vision-TEST"
        )

        self.assertFalse(
            reverse["compatible"]
        )

        unknown = self.registry.compatible(
            "UNKNOWN",
            "Vision-TEST"
        )

        self.assertEqual(
            unknown["status"], "unknown"
        )

    # 6. Bereitstellung und CORE-Verbindung
    def test_provide(self):

        result = self.registry.provide(
            self.core, "Vision-TEST"
        )

        self.assertEqual(
            result["status"], "connected"
        )

        pending = self.registry.provide(
            self.core, "Vision-PENDING"
        )

        self.assertEqual(
            pending["status"], "pending"
        )

        # 100 aufeinanderfolgende Ausfuehrungen
        for number in range(100):

            value = f"Taktical Vision {number}"

            info = self.core.receive(value)

            results = self.core.process(
                info,
                ["Vision-TEST", "Vision-PENDING"]
            )

            self.assertEqual(
                results[0].status, "executed"
            )

            self.assertEqual(
                results[0].value, value
            )

            self.assertEqual(
                results[1].status, "pending"
            )

            self.assertEqual(
                results[0].information_id,
                info.id
            )

        duplicate = self.registry.provide(
            self.core, "Vision-TEST"
        )

        self.assertEqual(
            duplicate["status"], "error"
        )


if __name__ == "__main__":
    unittest.main()

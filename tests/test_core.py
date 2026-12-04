"""
Taktical Vision
Vision-CORE / Genesis
Automatische Funktionsprüfung
"""

import unittest

from core.vision_core import VisionCore


class TestVisionCore(unittest.TestCase):

    def setUp(self):
        self.core = VisionCore()

    # 1. Informationsaufnahme
    def test_receive(self):
        info = self.core.receive("Vision")

        self.assertEqual(info.value, "Vision")
        self.assertEqual(info.source, "manual")
        self.assertTrue(info.id)

    # 2. Informationserkennung
    def test_identify(self):
        self.assertEqual(
            self.core.identify("Vision"), "str"
        )

        self.assertEqual(
            self.core.identify(0), "int"
        )

        with self.assertRaises(ValueError):
            self.core.identify(object())

    # 3. Codec-Anschluss
    def test_connect(self):
        self.core.connect(
            "TEST", lambda info: info.value
        )

        with self.assertRaises(ValueError):
            self.core.connect(
                "TEST", lambda info: info.value
            )

    # 4. Wiederholte Verarbeitung
    def test_process(self):
        self.core.connect(
            "TEST", lambda info: info.value
        )

        for number in range(100):
            info = self.core.receive(number)

            results = self.core.process(
                info, ["TEST"]
            )

            self.assertEqual(
                results[0].status, "executed"
            )

            self.assertEqual(
                results[0].value, number
            )

    # 5. Fehler- und Ergebnisbewertung
    def test_evaluate(self):
        def error_function(info):
            raise ValueError("Testfehler")

        self.core.connect(
            "ERROR", error_function
        )

        self.core.connect(
            "TEST", lambda info: info.value
        )

        info = self.core.receive(0)

        results = self.core.process(
            info, ["ERROR", "TEST", "Vision-BLC"]
        )

        self.assertEqual(
            self.core.evaluate(results),
            {
                "executed": 1,
                "pending": 1,
                "error": 1
            }
        )

    # 6. Selektive Ergebnisausgabe
    def test_output(self):
        self.core.connect(
            "TEST", lambda info: info.value
        )

        info = self.core.receive("Vision")

        results = self.core.process(
            info, ["TEST", "Vision-BLC"]
        )

        selected = self.core.output(
            results, "pending"
        )

        self.assertEqual(len(selected), 1)

        self.assertEqual(
            selected[0].message,
            "Funktion nachrüsten."
        )


if __name__ == "__main__":
    unittest.main()

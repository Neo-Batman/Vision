"""
Taktical Vision
Vision-BLC / 1.2 Genesis

Automatische Pruefung des Analysemodells.
"""

import unittest
import json

from decimal import Decimal
from collections import Counter

from core.vision_blc import (
    generate,
    kreuzpunkte,
    ausfuehren,
    serialize
)


class TestVisionBLC(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.model = generate(
            "Genesis",
            vorkommen={"K1.1": 3}
        )

        cls.nodes = {
            node["id"]: node
            for node in cls.model["kategorienpunkte"]
        }

    # 1. Informationskoordinate und Kategorien
    def test_structure(self):

        self.assertEqual(
            len(self.nodes), 1555
        )

        levels = Counter(
            node["ebene"]
            for node in self.nodes.values()
        )

        self.assertEqual(
            dict(levels),
            {
                0: 1,
                1: 6,
                2: 36,
                3: 216,
                4: 1296
            }
        )

        self.assertEqual(
            self.nodes["K0"]["position"],
            [Decimal("0"), Decimal("0")]
        )

        expected = (
            "Herkunft",
            "Beschaffenheit",
            "Wahrheitsgehalt",
            "Zusammenhang",
            "Relevanz",
            "Wirkung"
        )

        for number, name in enumerate(
            expected, 1
        ):

            self.assertEqual(
                self.nodes[f"K{number}"]["bezeichnung"],
                name
            )

        for node in self.nodes.values():

            for parent in node["eltern"]:

                self.assertIn(
                    parent, self.nodes
                )

    # 2. Progressive Echoberechnung
    def test_progressive(self):

        node = self.nodes["K1"]

        echoes = [
            echo for echo in node["echos"]
            if echo["richtung"] == "+"
        ]

        self.assertEqual(
            self.model["Y"],
            Decimal("32")
        )

        self.assertEqual(
            len(echoes), 6
        )

        for number, echo in enumerate(
            echoes, 1
        ):

            self.assertEqual(
                echo["linie"],
                "durchgehend"
            )

            self.assertTrue(
                echo["aktiv"]
            )

            self.assertEqual(
                echo["intensitaet_relativ"],
                Decimal("0.667") ** number
            )

            if number > 1:

                previous = echoes[number - 2]

                self.assertEqual(
                    echo["abstand"],
                    previous["abstand"]
                    * Decimal("0.667")
                )

                self.assertGreater(
                    echo["radius"],
                    previous["radius"]
                )

    # 3. Retrograde Echoberechnung
    def test_retrograde(self):

        echoes = [
            echo
            for echo in self.nodes["K1"]["echos"]
            if echo["richtung"] == "-"
        ]

        self.assertEqual(
            len(echoes), 4
        )

        self.assertEqual(
            [
                echo["intensitaet_relativ"]
                for echo in echoes
            ],
            [
                Decimal("0.75"),
                Decimal("0.50"),
                Decimal("0.25"),
                Decimal("0.00")
            ]
        )

        for number, echo in enumerate(echoes):

            self.assertEqual(
                echo["linie"],
                "punktiert"
            )

            self.assertIsNotNone(
                echo["punktierung"]
            )

            if number > 0:

                previous = echoes[number - 1]

                self.assertEqual(
                    echo["abstand"],
                    previous["abstand"]
                    * Decimal("0.75")
                )

                self.assertLess(
                    echo["radius"],
                    previous["radius"]
                )

        self.assertFalse(
            echoes[-1]["aktiv"]
        )

    # 4. Symbiotische Worthauptkreationen
    def test_intersections(self):

        intersections = kreuzpunkte(
            self.nodes["K1"],
            self.nodes["K2"]
        )

        self.assertGreater(
            len(intersections), 0
        )

        for point in intersections:

            self.assertEqual(
                point["hauptwort"],
                "Identifikation"
            )

            self.assertEqual(
                point["status"],
                "Funktionsvorschlag"
            )

            self.assertFalse(
                point["konsensneubildung"]
            )

            self.assertEqual(
                len(point["position"]), 2
            )

            self.assertEqual(
                len(point["funktionen"]), 3
            )

        self.assertEqual(
            kreuzpunkte(
                self.nodes["K1"],
                self.nodes["K1"]
            ),
            []
        )

    # 5. Prioritaet und Funktionsanschluesse
    def test_functions(self):

        functions = [
            function
            for node in self.nodes.values()
            for function in node["funktionen"]
        ]

        self.assertEqual(
            len(functions), 4662
        )

        executable = [
            function
            for function in functions
            if function["ausfuehrbar"]
        ]

        self.assertEqual(
            len(executable), 2
        )

        node = self.nodes["K1.1"]

        self.assertEqual(
            node["vorkommen"], 3
        )

        self.assertAlmostEqual(
            float(node["prioritaet"]),
            float(
                Decimal("3")
                * node["ausfuehrungsintensitaet"]
            ),
            places=10
        )

        results = ausfuehren(
            self.model,
            {
                "K1.1": ["F1", "F2", "F3"]
            }
        )

        self.assertEqual(
            len(results), 3
        )

        self.assertEqual(
            results[0]["status"],
            "ausgefuehrt"
        )

        self.assertEqual(
            results[0]["ergebnis"],
            node["position"]
        )

        self.assertEqual(
            results[1]["status"],
            "ausgefuehrt"
        )

        self.assertAlmostEqual(
            float(results[1]["ergebnis"]),
            4 / 3,
            places=10
        )

        self.assertEqual(
            results[2]["status"],
            "nicht_ausfuehrbar"
        )

        self.assertIsNone(
            results[2]["ergebnis"]
        )

        self.assertFalse(
            self.model["kontextanalyse"]["aktiv"]
        )

    # 6. Selektive Ergebnisausgabe
    def test_output(self):

        records = ausfuehren(
            self.model,
            {"K1.1": ["F1", "F2"]}
        )

        exported = serialize(records)

        decoded = json.loads(exported)

        self.assertEqual(
            len(decoded), 2
        )

        self.assertEqual(
            decoded[0]["kategorie"],
            "K1.1"
        )

        self.assertEqual(
            decoded[0]["funktion"],
            "F1"
        )

        self.assertEqual(
            decoded[1]["funktion"],
            "F2"
        )

        self.assertAlmostEqual(
            float(decoded[1]["ergebnis"]),
            4 / 3,
            places=10
        )

        self.assertEqual(
            decoded[0]["lauf"],
            decoded[1]["lauf"]
        )

        with self.assertRaises(ValueError):

            generate(
                "Test",
                radius="0"
            )

        with self.assertRaises(ValueError):

            generate(
                "Test",
                modus="unknown"
            )

        with self.assertRaises(ValueError):

            ausfuehren(
                self.model,
                {"K1.1": ["F1", "F1"]}
            )


if __name__ == "__main__":
    unittest.main()

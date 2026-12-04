"""
Taktical Vision
Vision-BLC-Adapter / 0.1 Genesis

Verbindung zwischen Vision-BLC 1.2
und der Genesis-Systemarchitektur.
"""

import json

from collections import Counter
from decimal import Decimal

from core.vision_blc import (
    generate,
    ausfuehren,
    kreuzpunkte
)

from core.vision_registry import Codec


VERSION = "0.1.0"

PENDING = "Funktion nachrüsten."


class VisionBLCAdapter:

    PARAMETERS = (
        "wert",
        "volumen",
        "masse",
        "bewegung",
        "radius",
        "bewertung",
        "modus",
        "up",
        "down",
        "anzahl",
        "genauigkeit",
        "zeit",
        "kategorien",
        "echo_werte",
        "vorkommen"
    )

    MAX_OUTPUT = 500000

    # 1. Informationsaufnahme
    def receive(self, information):

        value = information.value

        if isinstance(value, str):

            request = {
                "grundbaustein": value
            }

        elif isinstance(value, dict):

            request = dict(value)

        else:

            raise TypeError(
                "Text oder Analyseauftrag erforderlich"
            )

        allowed = {
            "grundbaustein",
            "parameter",
            "funktionsauswahl",
            "koordinaten",
            "kreuzpunkte"
        }

        if set(request) - allowed:

            raise ValueError(
                "Unbekannte Analyseanweisung"
            )

        base = request.get(
            "grundbaustein"
        )

        if not isinstance(base, str):

            raise TypeError(
                "Grundbaustein erforderlich"
            )

        if not base.strip():

            raise ValueError(
                "Grundbaustein fehlt"
            )

        if len(base) > 16000:

            raise ValueError(
                "Grundbaustein zu gross"
            )

        parameters = request.get(
            "parameter", {}
        )

        if not isinstance(parameters, dict):

            raise TypeError(
                "Parameterobjekt erforderlich"
            )

        if set(parameters) - set(
            self.PARAMETERS
        ):

            raise ValueError(
                "Unbekannter BLC-Parameter"
            )

        count = parameters.get(
            "anzahl", 6
        )

        precision = parameters.get(
            "genauigkeit", 12
        )

        if type(count) is not int:

            raise TypeError(
                "Ganzzahl erforderlich"
            )

        if not 1 <= count <= 12:

            raise ValueError(
                "Echoanzahl ausserhalb des Limits"
            )

        if type(precision) is not int:

            raise TypeError(
                "Ganzzahl erforderlich"
            )

        if not 1 <= precision <= 24:

            raise ValueError(
                "Ungueltige Genauigkeit"
            )

        return request

    # 2. Modellgenerierung
    def build(self, request):

        return generate(
            request["grundbaustein"],
            **request.get("parameter", {})
        )

    # 3. Funktionsselektion
    def select(self, model, request):

        nodes = {
            node["id"]: node
            for node in model["kategorienpunkte"]
        }

        selection = request.get(
            "funktionsauswahl", {}
        )

        coordinates = request.get(
            "koordinaten", []
        )

        pairs = request.get(
            "kreuzpunkte", []
        )

        if not isinstance(selection, dict):

            raise TypeError(
                "Funktionsauswahl erforderlich"
            )

        if not isinstance(coordinates, list):

            raise TypeError(
                "Koordinatenliste erforderlich"
            )

        if not isinstance(pairs, list):

            raise TypeError(
                "Kreuzpunktliste erforderlich"
            )

        if len(coordinates) > 36:

            raise ValueError(
                "Zu viele Koordinaten"
            )

        if len(selection) > 36:

            raise ValueError(
                "Zu viele Funktionsgruppen"
            )

        if len(pairs) > 6:

            raise ValueError(
                "Zu viele Kreuzpunktpaare"
            )

        for key, functions in selection.items():

            if key not in nodes:

                raise ValueError(
                    "Unbekannte Koordinate"
                )

            if not isinstance(functions, list):

                raise TypeError(
                    "Funktionsliste erforderlich"
                )

            if any(
                function not in ("F1", "F2", "F3")
                for function in functions
            ):

                raise ValueError(
                    "Unbekannte Funktion"
                )

            if len(set(functions)) != len(functions):

                raise ValueError(
                    "Doppelte Funktionsauswahl"
                )

        for key in coordinates:

            if not isinstance(key, str):

                raise TypeError(
                    "Koordinaten-ID erforderlich"
                )

            if key not in nodes:

                raise ValueError(
                    "Unbekannte Koordinate"
                )

        for pair in pairs:

            if not isinstance(pair, list):

                raise TypeError(
                    "Koordinatenpaar erforderlich"
                )

            if len(pair) != 2:

                raise ValueError(
                    "Zwei Koordinaten erforderlich"
                )

            for key in pair:

                if not isinstance(key, str):

                    raise TypeError(
                        "Koordinaten-ID erforderlich"
                    )

                if key not in nodes:

                    raise ValueError(
                        "Unbekannte Koordinate"
                    )

        return {
            "nodes": nodes,
            "functions": selection,
            "coordinates": coordinates,
            "pairs": pairs
        }

    # 4. Funktionsausfuehrung
    def execute(self, model, selected):

        functions = ausfuehren(
            model,
            selected["functions"]
        )

        coordinates = []

        for key in selected["coordinates"]:

            node = selected["nodes"][key]

            coordinates.append({
                "id": node["id"],
                "ebene": node["ebene"],
                "bezeichnung": node["bezeichnung"],
                "position": node["position"],
                "radius": node["radius"],
                "vorkommen": node["vorkommen"],
                "prioritaet": node["prioritaet"],
                "echo_delta": node["echo_delta"],
                "echos": node["echos"]
            })

        intersections = []

        for first, second in selected["pairs"]:

            points = kreuzpunkte(
                selected["nodes"][first],
                selected["nodes"][second]
            )

            intersections.append({
                "first": first,
                "second": second,
                "count": len(points),
                "points": points
            })

        return {
            "functions": functions,
            "coordinates": coordinates,
            "intersections": intersections
        }

    # 5. Ergebnisaufbereitung
    def prepare(
        self,
        information,
        model,
        results
    ):

        nodes = model["kategorienpunkte"]

        counts = Counter(
            node["ebene"]
            for node in nodes
        )

        functions = [
            function
            for node in nodes
            for function in node["funktionen"]
        ]

        executable = sum(
            bool(function["ausfuehrbar"])
            for function in functions
        )

        records = []

        for record in results["functions"]:

            status = (
                "executed"
                if record["status"] == "ausgefuehrt"
                else "pending"
            )

            records.append({
                **record,
                "information_id": information.id,
                "source": information.source,
                "codec": "Vision-BLC",
                "category": record["kategorie"],
                "blc_status": record["status"],
                "status": status
            })

        return {
            "codec": "Vision-BLC",
            "version": "1.2",
            "adapter_version": VERSION,
            "information_id": information.id,

            "grundbaustein": model["grundbaustein"],

            "Y": model["Y"],

            "structure": {
                "total": len(nodes),
                "levels": dict(counts),
                "functions": len(functions),
                "executable": executable,
                "pending": (
                    len(functions) - executable
                )
            },

            "records": records,

            "coordinates": results["coordinates"],

            "intersections": results["intersections"],

            "context_analysis": False,

            "hint": (
                "Muss ich erst bauen. "
                "Kontextanalyse. Stay tuned."
            )
        }

    # 6. Selektiver Ergebnisausgang
    def output(self, result):

        def convert(value):

            if isinstance(value, Decimal):

                if not value.is_finite():

                    raise ValueError(
                        "Nicht endlicher Dezimalwert"
                    )

                return str(value)

            raise TypeError(
                "Nicht serialisierbarer Datentyp"
            )

        encoded = json.dumps(
            result,
            ensure_ascii=False,
            allow_nan=False,
            default=convert
        )

        if len(encoded.encode("utf-8")) > self.MAX_OUTPUT:

            raise ValueError(
                "Ausgabe zu gross. "
                "Bitte Selektion verkleinern."
            )

        return json.loads(encoded)

    # Vollstaendiger Analyseablauf
    def process(self, information):

        request = self.receive(information)

        model = self.build(request)

        selected = self.select(
            model,
            request
        )

        results = self.execute(
            model,
            selected
        )

        prepared = self.prepare(
            information,
            model,
            results
        )

        return self.output(prepared)

    # Registry-Anschluss
    def codec(self):

        return Codec(
            name="Vision-BLC",
            version="1.2",
            description=(
                "Blume des Lebens Analysemodell"
            ),
            inputs=("str", "dict"),
            outputs=("dict",),
            handler=self.process
        )

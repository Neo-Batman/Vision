"""
Taktical Vision
Vision-Connector / 0.1 Genesis

Kontrollierte Kommunikation zwischen Codecs.
"""

from copy import deepcopy
from dataclasses import asdict

from core.vision_core import VisionCore
from core.vision_registry import VisionRegistry


PENDING = "Funktion nachrüsten."


class VisionConnector:

    def __init__(self, core, registry):

        if not isinstance(core, VisionCore):
            raise TypeError("Vision-CORE erforderlich")

        if not isinstance(registry, VisionRegistry):
            raise TypeError("Registry erforderlich")

        self.core = core
        self.registry = registry
        self._connected = set()

    # 1. Informationseingang
    def receive(self, value, source="manual"):

        return self.core.receive(
            deepcopy(value),
            source
        )

    # 2. Codec-Selektion
    def select(self, names):

        if not isinstance(names, (list, tuple)):
            raise TypeError("Codec-Liste erforderlich")

        selected = []

        for name in names:

            if not isinstance(name, str):
                raise TypeError("Codec-Name erforderlich")

            if not name.strip():
                raise ValueError("Codec-Name fehlt")

            if name not in selected:
                selected.append(name)

        return selected

    # 3. Kompatibilitaetspruefung
    def compatible(self, information, name):

        codec = self.registry.identify(name)

        if codec is None:
            return {
                "compatible": False,
                "status": "unknown"
            }

        if not codec["available"]:
            return {
                "compatible": False,
                "status": "pending",
                "hint": PENDING
            }

        if not codec["inputs"]:
            return {
                "compatible": False,
                "status": "undefined",
                "hint": PENDING
            }

        return {
            "compatible": (
                information.kind in codec["inputs"]
            ),
            "status": "checked"
        }

    # Interner kontrollierter Funktionsanschluss
    def _transfer(self, information, name):

        check = self.compatible(
            information, name
        )

        record = {
            "information_id": information.id,
            "source": information.source,
            "codec": name,
            "status": "pending",
            "value": None,
            "message": ""
        }

        if not check["compatible"]:

            if check["status"] == "checked":
                record["status"] = "incompatible"
                record["message"] = (
                    "Informationstyp nicht kompatibel"
                )

            else:
                record["message"] = PENDING

            return record

        if name not in self._connected:

            connection = self.registry.provide(
                self.core, name
            )

            if connection["status"] != "connected":

                record["status"] = "error"
                record["message"] = connection.get(
                    "message",
                    "Anschluss fehlgeschlagen"
                )

                return record

            self._connected.add(name)

        # Veraenderbare Eingangsdaten kopieren
        isolated = deepcopy(information)

        result = self.core.process(
            isolated, [name]
        )[0]

        record.update(asdict(result))

        if record["status"] == "executed":

            metadata = self.registry.identify(name)

            try:
                output_type = self.core.identify(
                    record["value"]
                )

                if not metadata["outputs"]:
                    raise ValueError(PENDING)

                if output_type not in metadata["outputs"]:
                    raise ValueError(
                        "Ausgangstyp nicht kompatibel"
                    )

            except ValueError as error:

                record["status"] = "error"
                record["message"] = str(error)

        return record

    # 4. Mehrfachauswahl und Uebertragung
    def transfer(self, information, names):

        results = []

        for name in self.select(names):

            results.append(
                self._transfer(information, name)
            )

        return results

    # 5. Kontrollierte Verkettung
    def chain(self, information, names):

        selected = self.select(names)

        current = information
        results = []
        completed = True

        for name in selected:

            result = self._transfer(
                current, name
            )

            results.append(result)

            if result["status"] != "executed":

                completed = False
                break

            current = self.receive(
                result["value"],
                source=name
            )

        return {
            "origin_id": information.id,
            "completed": completed,
            "results": results,
            "final": (
                asdict(current)
                if completed else None
            )
        }

    # 6. Selektiver Ergebnisausgang
    def output(self, results, status=None, codec=None):

        selected = []

        for result in results:

            if status is not None:

                if result["status"] != status:
                    continue

            if codec is not None:

                if result["codec"] != codec:
                    continue

            selected.append(deepcopy(result))

        return selected

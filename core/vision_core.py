"""
Taktical Vision
Vision-CORE / 0.1 Genesis

Zentraler Informationsmechanismus.
"""

from dataclasses import dataclass
from typing import Any
from uuid import uuid4


@dataclass(frozen=True)
class Information:
    id: str
    source: str
    value: Any
    kind: str


@dataclass(frozen=True)
class Result:
    information_id: str
    codec: str
    status: str
    value: Any = None
    message: str = ""


class VisionCore:

    def __init__(self):
        self._registry = {}

    # 1. Informationsaufnahme
    def receive(self, value, source="manual"):
        return Information(
            id=str(uuid4()),
            source=source,
            value=value,
            kind=self.identify(value)
        )

    # 2. Informationserkennung
    def identify(self, value):
        allowed = (
            str, int, float, bool,
            list, dict, type(None)
        )

        if type(value) not in allowed:
            raise ValueError(
                "Unbekannter Informationstyp"
            )

        return type(value).__name__

    # 3. Codec-Anschluss
    def connect(self, name, handler):
        if not isinstance(name, str) or not name:
            raise ValueError("Ungültiger Codec-Name")

        if not callable(handler):
            raise ValueError("Ungültige Funktion")

        if name in self._registry:
            raise ValueError("Codec bereits registriert")

        self._registry[name] = handler

    # 4. Informationsverarbeitung
    def process(self, information, names):
        results = []

        for name in names:
            handler = self._registry.get(name)

            if handler is None:
                results.append(Result(
                    information.id,
                    name,
                    "pending",
                    message="Funktion nachrüsten."
                ))
                continue

            try:
                value = handler(information)

                results.append(Result(
                    information.id,
                    name,
                    "executed",
                    value=value
                ))

            except Exception as error:
                results.append(Result(
                    information.id,
                    name,
                    "error",
                    message=type(error).__name__
                ))

        return results

    # 5. Ergebnisbewertung
    def evaluate(self, results):
        return {
            status: sum(
                r.status == status for r in results
            )
            for status in (
                "executed", "pending", "error"
            )
        }

    # 6. Selektive Ergebnisausgabe
    def output(self, results, status=None):
        return [
            r for r in results
            if status is None or r.status == status
        ]

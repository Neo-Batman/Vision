"""
Taktical Vision
Vision-System / 0.1 Genesis

Zentraler Programmeinstieg.
"""

from uuid import uuid4
from collections import Counter

from core.vision_core import VisionCore
from core.vision_registry import Codec, VisionRegistry
from core.vision_catalog import VisionCatalog
from core.vision_connector import VisionConnector
from core.vision_ifc import VisionIFC
from core.vision_eda import VisionEDA
from core.vision_blc_adapter import VisionBLCAdapter


VERSION = "0.1.0"


class VisionSystem:

    def __init__(
        self,
        database="data/vision_eda.db"
    ):

        self.session_id = str(uuid4())

        self.core = VisionCore()
        self.registry = VisionRegistry()
        self.catalog = VisionCatalog()
        self.ifc = VisionIFC()

        self.connector = VisionConnector(
            self.core,
            self.registry
        )

        self.eda = VisionEDA(database)
                self.blc = VisionBLCAdapter()

        self.running = False
        self.closed = False

    # 1. Systeminitialisierung
    def start(self):

        if self.closed:
            raise RuntimeError(
                "System bereits geschlossen"
            )

        if self.running:
            return self.status()

        self._register_system_codecs()

        self.catalog.load(
            self.registry
        )

        self._feedback(
            "Taktical Vision bereit.",
            kind="success"
        )

        self.running = True

        return self.status()

    # Interne Betriebspruefung
    def _require_running(self):

        if not self.running or self.closed:
            raise RuntimeError(
                "Vision-System nicht aktiv"
            )

    # 2. Systemanschluesse
    def _register_system_codecs(self):

        codecs = (

            self.blc.codec(),

            Codec(
                name="Vision-IFC",
                version=VERSION,
                description=(
                    "Strukturierte Informationsausgabe"
                ),
                inputs=(
                    "str", "int", "float",
                    "bool", "list", "dict",
                    "NoneType"
                ),
                outputs=("dict",),
                handler=self._ifc_handler
            ),

            Codec(
                name="Vision-EDA",
                version=VERSION,
                description=(
                    "Dauerhafte Ergebnisspeicherung"
                ),
                inputs=("dict", "list"),
                outputs=("dict",),
                handler=self._eda_handler
            ),

        )

        for codec in codecs:

            if self.registry.identify(
                codec.name
            ) is None:

                self.registry.register(codec)

    def _ifc_handler(self, information):

        return self.ifc.vision_print(
            information.value,
            source=information.source,
            information_id=information.id
        )

    def _eda_handler(self, information):

        records = information.value

        if isinstance(records, dict):
            records = [records]

        prepared = []

        for record in records:

            if not isinstance(record, dict):
                raise TypeError(
                    "Datensatz erforderlich"
                )

            prepared.append({
                **record,
                "information_id": record.get(
                    "information_id",
                    information.id
                )
            })

        identifiers = self.eda.store(
            prepared
        )

        return {
            "stored": len(identifiers),
            "identifiers": identifiers
        }

    # Interne Informationsausgabe
    def _feedback(
        self,
        text,
        kind="info",
        information_id=""
    ):

        event = self.ifc.vision_print(
            text,
            type=kind,
            source="Vision-System",
            information_id=information_id
        )

        self.eda.store({
            **event,
            "codec": "Vision-IFC",
            "category": "System",
            "session_id": self.session_id
        })

        return event

    # 3. Informationsaufnahme und Verarbeitung
    def process(
        self,
        value,
        codecs,
        source="manual",
        chain=False
    ):

        self._require_running()

        information = self.connector.receive(
            value,
            source
        )

        self._feedback(
            "Information empfangen.",
            information_id=information.id
        )

        if chain:

            processing = self.connector.chain(
                information,
                codecs
            )

            results = processing["results"]

            final = processing["final"]

            completed = processing["completed"]

        else:

            results = self.connector.transfer(
                information,
                codecs
            )

            final = None

            completed = all(
                result["status"] == "executed"
                for result in results
            )

        # 4. Ergebnisspeicherung
        prepared = [
            {
                **result,
                "origin_id": information.id,
                "session_id": self.session_id
            }
            for result in results
        ]

        identifiers = self.eda.store(
            prepared
        )

        counts = dict(Counter(
            result["status"]
            for result in results
        ))

        self._feedback(
            "Verarbeitung beendet.",
            kind=(
                "success"
                if completed else "warning"
            ),
            information_id=information.id
        )

        return {
            "session_id": self.session_id,
            "information_id": information.id,
            "completed": completed,
            "chain": chain,
            "results": results,
            "summary": counts,
            "stored": identifiers,
            "final": final
        }

    # 5. Systemdiagnostik
    def status(self):

        entries = self.catalog.status(
            self.registry
        )

        return {
            "system": "Taktical Vision",
            "version": VERSION,
            "session_id": self.session_id,
            "running": self.running,
            "closed": self.closed,

            "components": (
                "Vision-CORE",
                "Vision-Registry",
                "Vision-Catalog",
                "Vision-Connector",
                "Vision-IFC",
                "Vision-EDA"
            ),

            "catalog_entries": len(entries),

            "available_codecs": [
                entry["name"]
                for entry in entries
                if entry["available"]
            ],

            "pending_codecs": [
                entry["name"]
                for entry in entries
                if not entry["available"]
            ],

            "feedback": self.ifc.status()
        }

    # Selektiver Datenbankausgang
    def output(
        self,
        format="JSON",
        fields=None,
        **filters
    ):

        self._require_running()

        return self.eda.output(
            format=format,
            fields=fields,
            **filters
        )

    # 6. Kontrolliertes Systemende
    def close(self):

        if self.closed:
            return

        try:

            if self.running:

                self._feedback(
                    "Taktical Vision beendet.",
                    kind="log"
                )

        finally:

            self.running = False
            self.closed = True
            self.eda.close()

    def __enter__(self):

        try:

            self.start()

        except Exception:

            self.close()
            raise

        return self

    def __exit__(
        self,
        exc_type,
        exc_value,
        traceback
    ):

        self.close()


# Direkter Programmstart
if __name__ == "__main__":

    import json

    with VisionSystem() as vision:

        print(
            "\nTAKTICAL VISION - GENESIS\n"
        )

        print(json.dumps(
            vision.status(),
            ensure_ascii=False,
            indent=2
        ))

        result = vision.process(
            "Information - Wissen - Weisheit",
            ["Vision-IFC"]
        )

        print("\nVERARBEITUNGSERGEBNIS\n")

        print(json.dumps(
            result,
            ensure_ascii=False,
            indent=2
        ))

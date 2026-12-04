"""
Taktical Vision
Vision-Catalog / 0.1 Genesis

Zentraler Katalog der Vision-Codecs.
"""

from core.vision_registry import Codec, VisionRegistry


CATALOG_VERSION = "0.1.0"

PENDING = "Funktion nachrüsten."


# Name, Beschreibung, Entwicklungsgruppe

CATALOG = (

    # Informationsgrundlagen

    ("Vision-ZSC",
     "Nullpunkt- und Informationskoordinatensuche",
     "information"),

    ("Vision-CFC",
     "Logische und bedingte Informationsanalyse",
     "information"),

    ("Vision-WDC",
     "Wort- und Zeichendatenbank",
     "information"),

    ("Vision-PWC",
     "Programmiersprachen-Datenbank",
     "information"),

    ("Vision-ASCII",
     "ASCII-Zeichendatenbank",
     "information"),

    ("Vision-GRAMMAR",
     "Grammatikdatenbank",
     "information"),

    # Analyse und Erkenntnis

    ("Vision-AGC",
     "Information, Wissen und Weisheit",
     "analysis"),

    ("Vision-BLC",
     "Blume des Lebens Analysemodell",
     "analysis"),

    ("Vision-CTX",
     "Kontextanalyse und Konsensneubildung",
     "analysis"),

    # Sprach- und Lautforschung

    ("Vision-PEC",
     "Phonemerkennung",
     "language"),

    ("Vision-IPA",
     "Internationale Lautschrift",
     "language"),

    ("Vision-PRC",
     "Prosodie und Betonung",
     "language"),

    ("Vision-ARC",
     "Artikulationsmodell",
     "language"),

    ("Vision-ASC",
     "Akustische Sprachsynthese",
     "language"),

    ("Vision-AVC",
     "Aussprachevalidierung",
     "language"),

    # System und Benutzeroberflaeche

    ("Vision-EDA",
     "Selektive Ergebnisdatenbank",
     "system"),

    ("Vision-IFC",
     "Informationsausgabe und Rueckmeldung",
     "system"),

    ("Vision-WBI",
     "Way Beyond Interface",
     "system"),

    ("Vision-SSC",
     "Secure Server Core",
     "system"),

)


class VisionCatalog:

    def __init__(self):

        self._entries = {}

        for name, description, group in CATALOG:

            self._entries[name] = {
                "name": name,
                "description": description,
                "group": group,
                "version": None
            }

    # 1. Katalogumfang
    def count(self):

        return len(self._entries)

    # 2. Identifizierung
    def identify(self, name):

        entry = self._entries.get(name)

        if entry is None:
            return None

        return dict(entry)

    # 3. Selektive Ausgabe
    def select(self, group=None):

        return [
            dict(entry)
            for entry in self._entries.values()
            if group is None
            or entry["group"] == group
        ]

    # 4. Erweiterung
    def add(self, name, description, group):

        for value in (name, description, group):

            if not isinstance(value, str):
                raise TypeError("Text erforderlich")

            if not value.strip():
                raise ValueError("Leerer Eintrag")

        if name in self._entries:
            raise ValueError(
                "Codec bereits im Katalog"
            )

        self._entries[name] = {
            "name": name,
            "description": description,
            "group": group,
            "version": None
        }

        return name

    # 5. Registry-Anschluss
    def load(self, registry):

        if not isinstance(registry, VisionRegistry):
            raise TypeError("Registry erforderlich")

        registered = []
        existing = []

        for entry in self._entries.values():

            name = entry["name"]

            if registry.identify(name) is not None:

                existing.append(name)
                continue

            registry.register(
                Codec(
                    name=name,
                    version=entry["version"] or "unknown",
                    description=entry["description"]
                )
            )

            registered.append(name)

        return {
            "registered": registered,
            "existing": existing
        }

    # 6. Entwicklungsstatus
    def status(self, registry):

        results = []

        for entry in self._entries.values():

            name = entry["name"]
            metadata = registry.identify(name)
            available = registry.availability(name)

            if metadata is None:
                status = "not_registered"

            elif available:
                status = "available"

            else:
                status = "pending"

            results.append({
                **entry,
                "status": status,
                "available": available,
                "hint": "" if available else PENDING
            })

        return results

"""
Taktical Vision
Vision-IFC / 0.1 Genesis

Information Feedback Codec.
Unabhaengig von Benutzeroberflaeche und Netzwerk.
"""

from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from collections import deque
from threading import RLock
from uuid import uuid4


PENDING = "Funktion nachrüsten."

TYPES = (
    "info",
    "success",
    "warning",
    "error",
    "question",
    "log"
)

CHANNELS = (
    "console",
    "popup",
    "database",
    "codec"
)


@dataclass(frozen=True)
class Feedback:

    id: str
    time: str
    source: str
    type: str
    text: str
    channels: tuple
    information_id: str = ""


class VisionIFC:

    def __init__(self, capacity=1000):

        if type(capacity) is not int:
            raise TypeError("Ganzzahl erforderlich")

        if not 1 <= capacity <= 10000:
            raise ValueError("Ungueltige Kapazitaet")

        self._events = deque(maxlen=capacity)
        self._lock = RLock()
        self._dropped = 0

    # 1. Information erfassen
    def receive(
        self,
        text,
        type="info",
        source="Vision-CORE",
        channels=("console",),
        information_id=""
    ):

        if type not in TYPES:
            raise ValueError(
                "Unbekannter Meldungstyp"
            )

        if not isinstance(source, str):
            raise TypeError("Quelle erforderlich")

        if not isinstance(information_id, str):
            raise TypeError(
                "Informations-ID erforderlich"
            )

        if not isinstance(channels, (list, tuple)):
            raise TypeError(
                "Kanalliste erforderlich"
            )

        for channel in channels:

            if channel not in CHANNELS:
                raise ValueError(
                    "Unbekannter Ausgabekanal"
                )

        message = str(text)

        if len(message) > 16000:
            raise ValueError("Meldung zu lang")

        return Feedback(
            id=str(uuid4()),
            time=datetime.now(
                timezone.utc
            ).isoformat(),
            source=source,
            type=type,
            text=message,
            channels=tuple(
                dict.fromkeys(channels)
            ),
            information_id=information_id
        )

    # 2. Klassifizierung
    def classify(self, event):

        if not isinstance(event, Feedback):
            raise TypeError("Feedback erforderlich")

        return {
            "type": event.type,
            "source": event.source,
            "requires_response": (
                event.type == "question"
            ),
            "attention": (
                event.type in (
                    "warning",
                    "error",
                    "question"
                )
            )
        }

    # 3. Meldung speichern
    def store(self, event):

        if not isinstance(event, Feedback):
            raise TypeError("Feedback erforderlich")

        with self._lock:

            if len(self._events) == self._events.maxlen:
                self._dropped += 1

            self._events.append(event)

        return event.id

    # 4. Print-Anschluss
    def vision_print(
        self,
        *values,
        type="info",
        source="Vision-CORE",
        popup=False,
        information_id="",
        sep=" "
    ):

        text = sep.join(
            str(value) for value in values
        )

        channels = ["console"]

        if popup:
            channels.append("popup")

        event = self.receive(
            text=text,
            type=type,
            source=source,
            channels=channels,
            information_id=information_id
        )

        self.store(event)

        return asdict(event)

    # 5. Selektiver Informationsausgang
    def output(
        self,
        type=None,
        source=None,
        channel=None,
        information_id=None
    ):

        with self._lock:
            events = list(self._events)

        results = []

        for event in events:

            if type is not None:
                if event.type != type:
                    continue

            if source is not None:
                if event.source != source:
                    continue

            if channel is not None:
                if channel not in event.channels:
                    continue

            if information_id is not None:
                if event.information_id != information_id:
                    continue

            results.append(asdict(event))

        return results

    # 6. Ausgabekanal und Systemstatus
    def status(self):

        with self._lock:

            count = len(self._events)
            capacity = self._events.maxlen
            dropped = self._dropped

        return {
            "codec": "Vision-IFC",
            "version": "0.1.0",
            "stored": count,
            "capacity": capacity,
            "dropped": dropped,
            "channels": {
                "console": {
                    "status": "available",
                    "mode": "text_output"
                },
                "popup": {
                    "status": "pending",
                    "hint": PENDING
                },
                "database": {
                    "status": "pending",
                    "hint": PENDING
                },
                "codec": {
                    "status": "pending",
                    "hint": PENDING
                }
            }
        }

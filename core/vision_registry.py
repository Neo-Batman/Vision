"""
Taktical Vision
Vision-Registry / 0.1 Genesis

Zentrale Verwaltung der Vision-Codecs.
"""

from dataclasses import dataclass
from typing import Callable, Optional


PENDING = "Funktion nachrüsten."


@dataclass(frozen=True)
class Codec:

    name: str
    version: str
    description: str

    inputs: tuple = ()
    outputs: tuple = ()

    handler: Optional[Callable] = None

    @property
    def available(self):
        return callable(self.handler)


class VisionRegistry:

    def __init__(self):
        self._codecs = {}

    # 1. Registrierung
    def register(self, codec):

        if not isinstance(codec, Codec):
            raise TypeError("Ungültiger Codec")

        if not codec.name.strip():
            raise ValueError("Codec-Name fehlt")

        if codec.name in self._codecs:
            raise ValueError(
                "Codec bereits registriert"
            )

        if codec.handler is not None:
            if not callable(codec.handler):
                raise TypeError(
                    "Ungültige Codec-Funktion"
                )

        self._codecs[codec.name] = codec

        return codec.name

    # 2. Identifizierung
    def identify(self, name):

        codec = self._codecs.get(name)

        if codec is None:
            return None

        return {
            "name": codec.name,
            "version": codec.version,
            "description": codec.description,
            "inputs": codec.inputs,
            "outputs": codec.outputs,
            "available": codec.available,
            "hint": "" if codec.available else PENDING
        }

    # 3. Verfügbarkeit
    def availability(self, name):

        codec = self._codecs.get(name)

        return (
            codec is not None
            and codec.available
        )

    # 4. Selektion
    def select(self, available=None, input_type=None):

        results = []

        for name, codec in self._codecs.items():

            if available is not None:
                if codec.available != available:
                    continue

            if input_type is not None:
                if input_type not in codec.inputs:
                    continue

            results.append(self.identify(name))

        return results

    # 5. Kompatibilitätsprüfung
    def compatible(self, source, target):

        first = self._codecs.get(source)
        second = self._codecs.get(target)

        if first is None or second is None:
            return {
                "compatible": False,
                "status": "unknown"
            }

        if not first.outputs or not second.inputs:
            return {
                "compatible": False,
                "status": "undefined",
                "hint": PENDING
            }

        shared = sorted(
            set(first.outputs)
            & set(second.inputs)
        )

        return {
            "compatible": bool(shared),
            "status": "checked",
            "connections": shared
        }

    # 6. Bereitstellung für Vision-CORE
    def provide(self, core, name):

        codec = self._codecs.get(name)

        if codec is None:
            return {
                "status": "unknown",
                "codec": name
            }

        if not codec.available:
            return {
                "status": "pending",
                "codec": name,
                "hint": PENDING
            }

        try:
            core.connect(
                codec.name,
                codec.handler
            )

        except (ValueError, TypeError) as error:
            return {
                "status": "error",
                "codec": name,
                "message": str(error)
            }

        return {
            "status": "connected",
            "codec": name
        }

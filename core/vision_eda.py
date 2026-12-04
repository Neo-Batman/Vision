"""
Taktical Vision
Vision-EDA / 0.1 Genesis

Ergebnisdatenbank mit selektivem Ausgabeanschluss.
"""

import sqlite3
import json
import csv
import io

from pathlib import Path
from uuid import uuid4
from datetime import datetime, timezone
from dataclasses import is_dataclass, asdict
from collections import Counter


PENDING = "Funktion nachrüsten."


class VisionEDA:

    def __init__(
        self,
        path="data/vision_eda.db"
    ):

        if str(path) != ":memory:":

            Path(path).parent.mkdir(
                parents=True,
                exist_ok=True
            )

        self._db = sqlite3.connect(
            str(path),
            timeout=5
        )

        self._db.row_factory = sqlite3.Row

        self._db.execute("""
            CREATE TABLE IF NOT EXISTS results (
                id TEXT PRIMARY KEY,
                time TEXT NOT NULL,
                information_id TEXT NOT NULL,
                source TEXT NOT NULL,
                codec TEXT NOT NULL,
                category TEXT NOT NULL,
                status TEXT NOT NULL,
                payload TEXT NOT NULL
            )
        """)

        for field in (
            "information_id",
            "source",
            "codec",
            "category",
            "status"
        ):

            self._db.execute(
                f"CREATE INDEX IF NOT EXISTS "
                f"idx_{field} ON results({field})"
            )

        self._db.commit()

    # 1. Sammlung
    def collect(self, records):

        if isinstance(records, dict):
            records = [records]

        elif is_dataclass(records):
            records = [records]

        if not isinstance(records, (list, tuple)):
            raise TypeError(
                "Ergebnisliste erforderlich"
            )

        return [
            self.assign(record)
            for record in records
        ]

    # 2. Informationszuordnung
    def assign(self, record):

        if is_dataclass(record):
            record = asdict(record)

        if not isinstance(record, dict):
            raise TypeError(
                "Ergebnisdatensatz erforderlich"
            )

        payload = json.dumps(
            record,
            ensure_ascii=False,
            allow_nan=False
        )

        if len(payload.encode("utf-8")) > 1000000:
            raise ValueError(
                "Ergebnisdatensatz zu gross"
            )

        return {
            "id": str(uuid4()),

            "time": datetime.now(
                timezone.utc
            ).isoformat(),

            "information_id": str(
                record.get("information_id", "")
            ),

            "source": str(
                record.get("source", "unknown")
            ),

            "codec": str(
                record.get(
                    "codec",
                    record.get("source", "unknown")
                )
            ),

            "category": str(
                record.get(
                    "category",
                    record.get("kategorie", "")
                )
            ),

            "status": str(
                record.get("status", "unclassified")
            ),

            "payload": payload
        }

    # 3. Dauerhafte Speicherung
    def store(self, records):

        collected = self.collect(records)

        with self._db:

            self._db.executemany("""
                INSERT INTO results (
                    id,
                    time,
                    information_id,
                    source,
                    codec,
                    category,
                    status,
                    payload
                )
                VALUES (
                    :id,
                    :time,
                    :information_id,
                    :source,
                    :codec,
                    :category,
                    :status,
                    :payload
                )
            """, collected)

        return [
            record["id"]
            for record in collected
        ]

    # 4. Zusammenfassung
    def summary(self, **filters):

        results = self.select(**filters)

        return {
            "total": len(results),

            "by_codec": dict(Counter(
                row["codec"]
                for row in results
            )),

            "by_status": dict(Counter(
                row["status"]
                for row in results
            )),

            "by_category": dict(Counter(
                row["category"]
                for row in results
            )),

            "consensus": False,

            "hint": (
                "Muss ich erst bauen. "
                "Kontextanalyse. Stay tuned."
            )
        }

    # 5. Selektive Datenabfrage
    def select(
        self,
        information_id=None,
        source=None,
        codec=None,
        category=None,
        status=None,
        limit=1000,
        offset=0
    ):

        if type(limit) is not int:
            raise TypeError("Ganzzahl erforderlich")

        if not 1 <= limit <= 10000:
            raise ValueError("Ungueltiges Limit")

        if type(offset) is not int or offset < 0:
            raise ValueError("Ungueltiger Offset")

        filters = {
            "information_id": information_id,
            "source": source,
            "codec": codec,
            "category": category,
            "status": status
        }

        conditions = []
        values = []

        for field, value in filters.items():

            if value is not None:

                conditions.append(
                    f"{field} = ?"
                )

                values.append(value)

        query = "SELECT * FROM results"

        if conditions:

            query += (
                " WHERE "
                + " AND ".join(conditions)
            )

        query += (
            " ORDER BY rowid ASC"
            " LIMIT ? OFFSET ?"
        )

        values.extend([limit, offset])

        rows = self._db.execute(
            query, values
        ).fetchall()

        results = []

        for row in rows:

            result = dict(row)

            result["payload"] = json.loads(
                result["payload"]
            )

            results.append(result)

        return results

    # 6. Selektiver Ergebnisausgang
    def output(
        self,
        format="JSON",
        fields=None,
        **filters
    ):

        results = self.select(**filters)

        allowed = (
            "id",
            "time",
            "information_id",
            "source",
            "codec",
            "category",
            "status",
            "payload"
        )

        if fields is None:
            fields = allowed

        if not isinstance(fields, (list, tuple)):
            raise TypeError(
                "Feldliste erforderlich"
            )

        if any(
            field not in allowed
            for field in fields
        ):
            raise ValueError(
                "Unbekanntes Ausgabefeld"
            )

        selected = [
            {
                field: row[field]
                for field in fields
            }
            for row in results
        ]

        format = format.upper()

        if format == "DATA":
            return selected

        if format == "JSON":

            return json.dumps(
                selected,
                ensure_ascii=False,
                indent=2
            )

        if format == "CSV":

            buffer = io.StringIO()

            writer = csv.DictWriter(
                buffer,
                fieldnames=fields
            )

            writer.writeheader()

            for row in selected:

                converted = dict(row)

                if "payload" in converted:

                    converted["payload"] = json.dumps(
                        converted["payload"],
                        ensure_ascii=False
                    )

                # Tabellenkalkulationsformeln
                # nicht automatisch ausfuehren.
                for key, value in converted.items():

                    if isinstance(value, str):

                        if value.lstrip().startswith(
                            ("=", "+", "-", "@")
                        ) or value.startswith(
                            ("\t", "\r", "\n")
                        ):

                            converted[key] = "'" + value

                writer.writerow(converted)

            return buffer.getvalue()

        if format == "TEXT":

            return "\n\n".join(
                "\n".join(
                    f"{key}: {value}"
                    for key, value in row.items()
                )
                for row in selected
            )

        raise ValueError(
            "Unbekanntes Ausgabeformat"
        )

    def close(self):

        self._db.close()

    def __enter__(self):

        return self

    def __exit__(
        self,
        exc_type,
        exc_value,
        traceback
    ):
        self.close()

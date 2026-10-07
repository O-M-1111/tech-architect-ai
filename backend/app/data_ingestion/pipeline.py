import csv
import json
import logging
from pathlib import Path
from typing import Callable

from sqlalchemy.orm import Session

from app.models.ingestion_reject import IngestionReject

logger = logging.getLogger(__name__)


class IngestionPipeline:
    """
    Reads CSV/JSON, applies clean -> normalize -> validate -> load.
    Any row that fails validation is written to ingestion_rejects.
    Nothing is silently discarded.
    """

    def __init__(self, db: Session, source_file: str) -> None:
        self.db = db
        self.source_file = source_file
        self.accepted = 0
        self.rejected = 0
        self.reasons: list[tuple[int, str]] = []

    def run_csv(
        self,
        path: Path,
        row_handler: Callable[[dict], None],
        cleaner: Callable[[dict], dict] | None = None,
    ) -> None:
        with path.open(newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for i, row in enumerate(reader, start=2):
                self._handle(row, i, row_handler, cleaner)

    def run_json(self, path: Path, row_handler: Callable[[dict], None]) -> None:
        with path.open(encoding="utf-8") as f:
            data = json.load(f)
            rows = data if isinstance(data, list) else data.get("rows", [])
            for i, row in enumerate(rows, start=1):
                self._handle(row, i, row_handler, None)

    def _handle(
        self,
        raw_row: dict,
        row_number: int,
        handler: Callable[[dict], None],
        cleaner: Callable[[dict], dict] | None,
    ) -> None:
        try:
            row = cleaner(raw_row) if cleaner else raw_row
            handler(row)
            self.accepted += 1
        except Exception as exc:
            self.rejected += 1
            reason = str(exc)
            self.reasons.append((row_number, reason))
            self.db.add(
                IngestionReject(
                    source_file=self.source_file,
                    row_number=row_number,
                    raw_row=json.dumps(raw_row, default=str),
                    reason=reason,
                )
            )
            self.db.flush()

    def summary(self) -> dict:
        return {
            "source": self.source_file,
            "accepted": self.accepted,
            "rejected": self.rejected,
            "reasons": self.reasons,
        }

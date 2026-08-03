"""Format-agnostic parsing infrastructure (JSON, CSV, TXT, XML)."""

from __future__ import annotations

import csv
import json
import xml.etree.ElementTree as ET
from enum import StrEnum
from pathlib import Path
from typing import Any

from signverse.annotations.exceptions import AnnotationParseError
from signverse.annotations.utils import ensure_path


class ParseFormat(StrEnum):
    JSON = "json"
    CSV = "csv"
    TXT = "txt"
    XML = "xml"
    AUTO = "auto"


class AnnotationParser:
    """Low-level file parsers used by adapters. No dataset semantics."""

    def detect_format(self, path: Path | str) -> ParseFormat:
        suffix = ensure_path(path).suffix.lower()
        mapping = {
            ".json": ParseFormat.JSON,
            ".csv": ParseFormat.CSV,
            ".tsv": ParseFormat.CSV,
            ".txt": ParseFormat.TXT,
            ".xml": ParseFormat.XML,
        }
        fmt = mapping.get(suffix)
        if fmt is None:
            raise AnnotationParseError(f"Unsupported file extension for {path}", path=str(path))
        return fmt

    def parse(
        self,
        path: Path | str,
        *,
        fmt: ParseFormat = ParseFormat.AUTO,
        encoding: str = "utf-8",
        csv_delimiter: str | None = None,
    ) -> Any:
        file_path = ensure_path(path)
        if not file_path.is_file():
            raise AnnotationParseError(
                f"Annotation file not found: {file_path}",
                path=str(file_path),
            )
        resolved = self.detect_format(file_path) if fmt is ParseFormat.AUTO else fmt
        if resolved is ParseFormat.JSON:
            return self.parse_json(file_path, encoding=encoding)
        if resolved is ParseFormat.CSV:
            delimiter = csv_delimiter or ("\t" if file_path.suffix.lower() == ".tsv" else ",")
            return self.parse_csv(file_path, encoding=encoding, delimiter=delimiter)
        if resolved is ParseFormat.TXT:
            return self.parse_txt(file_path, encoding=encoding)
        if resolved is ParseFormat.XML:
            return self.parse_xml(file_path, encoding=encoding)
        raise AnnotationParseError(f"Unsupported format: {resolved}", path=str(file_path))

    def parse_json(self, path: Path | str, *, encoding: str = "utf-8") -> Any:
        file_path = ensure_path(path)
        try:
            with file_path.open("r", encoding=encoding) as handle:
                return json.load(handle)
        except json.JSONDecodeError as exc:
            raise AnnotationParseError(
                f"Invalid JSON in {file_path}: {exc}",
                path=str(file_path),
            ) from exc

    def parse_csv(
        self,
        path: Path | str,
        *,
        encoding: str = "utf-8",
        delimiter: str = ",",
    ) -> list[dict[str, str]]:
        file_path = ensure_path(path)
        with file_path.open("r", encoding=encoding, newline="") as handle:
            # Sniff delimiter when pipe-separated (PHOENIX-style)
            sample = handle.read(4096)
            handle.seek(0)
            if delimiter == "," and sample.count("|") > sample.count(","):
                delimiter = "|"
            reader = csv.DictReader(handle, delimiter=delimiter)
            if reader.fieldnames is None:
                raise AnnotationParseError(f"CSV has no header: {file_path}", path=str(file_path))
            rows: list[dict[str, str]] = []
            for row in reader:
                rows.append({(k or "").strip(): (v or "").strip() for k, v in row.items()})
            return rows

    def parse_txt(self, path: Path | str, *, encoding: str = "utf-8") -> list[str]:
        file_path = ensure_path(path)
        with file_path.open("r", encoding=encoding) as handle:
            return [line.rstrip("\n") for line in handle]

    def parse_xml(self, path: Path | str, *, encoding: str = "utf-8") -> ET.Element:
        file_path = ensure_path(path)
        try:
            tree = ET.parse(file_path)
        except ET.ParseError as exc:
            raise AnnotationParseError(
                f"Invalid XML in {file_path}: {exc}",
                path=str(file_path),
            ) from exc
        return tree.getroot()

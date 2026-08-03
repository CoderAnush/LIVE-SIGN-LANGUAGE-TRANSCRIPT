"""Phase 2 annotation layer unit tests."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from typer.testing import CliRunner

from signverse.annotations.exceptions import AnnotationExportError, AnnotationNotFoundError
from signverse.annotations.exporter import AnnotationExporter, ExportFormat
from signverse.annotations.models import (
    AnnotationBundle,
    DatasetMetadata,
    GlossAnnotation,
    Provenance,
    VideoAnnotation,
    VideoMetadata,
)
from signverse.annotations.parser import AnnotationParser, ParseFormat
from signverse.annotations.registry import AnnotationRegistry
from signverse.annotations.schema import ANNOTATION_SCHEMA_VERSION
from signverse.annotations.validator import AnnotationValidator, ValidationStatus
from signverse.presentation.cli.main import app

runner = CliRunner()


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


@pytest.fixture
def registry() -> AnnotationRegistry:
    return AnnotationRegistry(auto_register_builtins=True)


def test_registry_builtins(registry: AnnotationRegistry) -> None:
    assert registry.list_ids() == ["autsl", "include", "lsat", "phoenix", "wlasl"]
    assert registry.describe("wlasl")["adapter_class"] == "WlaslAdapter"


def test_registry_plugin(registry: AnnotationRegistry) -> None:
    from signverse.annotations.adapters.wlasl import WlaslAdapter

    custom = WlaslAdapter()
    custom.dataset_id = "custom_wlasl"
    registry.register(custom)
    assert registry.is_registered("custom_wlasl")
    registry.unregister("custom_wlasl")
    assert not registry.is_registered("custom_wlasl")


def test_registry_missing(registry: AnnotationRegistry) -> None:
    with pytest.raises(AnnotationNotFoundError):
        registry.get_adapter("does-not-exist")


def test_parser_json_csv_txt_xml(tmp_path: Path) -> None:
    parser = AnnotationParser()
    j = _write(tmp_path / "a.json", '{"ok": true}')
    c = _write(tmp_path / "a.csv", "id,label\nv1,hello\n")
    t = _write(tmp_path / "a.txt", "line1\nline2\n")
    x = _write(tmp_path / "a.xml", "<root><item id='1'/></root>")
    assert parser.detect_format(j) is ParseFormat.JSON
    assert parser.parse_json(j)["ok"] is True
    rows = parser.parse_csv(c)
    assert rows[0]["label"] == "hello"
    assert parser.parse_txt(t) == ["line1", "line2"]
    root = parser.parse_xml(x)
    assert root.tag == "root"


def test_wlasl_adapter(tmp_path: Path, registry: AnnotationRegistry) -> None:
    payload = [
        {
            "gloss": "BOOK",
            "instances": [
                {"video_id": "v001", "split": "train", "signer_id": "s1"},
                {"video_id": "v002", "split": "test", "signer_id": "s2"},
            ],
        }
    ]
    path = _write(tmp_path / "wlasl.json", json.dumps(payload))
    bundle = registry.load_from_path("wlasl", path)
    assert len(bundle.videos) == 2
    assert bundle.videos[0].glosses[0].gloss == "BOOK"
    assert bundle.videos[0].provenance.schema_version == ANNOTATION_SCHEMA_VERSION
    assert bundle.dataset.dataset_id == "wlasl"
    assert {s.signer_id for s in bundle.signers} == {"s1", "s2"}


def test_phoenix_adapter(tmp_path: Path, registry: AnnotationRegistry) -> None:
    csv_body = (
        "name|speaker|orth|translation|start|end\n"
        "01April_2010|Signer01|ICH BUCH|Ich habe ein Buch|0.0|2.5\n"
    )
    path = _write(tmp_path / "PHOENIX-2014-T.train.corpus.csv", csv_body)
    bundle = registry.load_from_path("phoenix", path)
    assert len(bundle.videos) == 1
    video = bundle.videos[0]
    assert video.split == "train"
    assert [g.gloss for g in video.glosses] == ["ICH", "BUCH"]
    assert video.sentences[0].text == "Ich habe ein Buch"


def test_include_adapter(tmp_path: Path, registry: AnnotationRegistry) -> None:
    path = _write(
        tmp_path / "labels.csv",
        "video_id,label,split\nclip1,hello,train\nclip2,world,test\n",
    )
    bundle = registry.load_from_path("include", path)
    assert len(bundle.videos) == 2
    assert bundle.videos[0].glosses[0].gloss == "hello"


def test_autsl_adapter(tmp_path: Path, registry: AnnotationRegistry) -> None:
    path = _write(
        tmp_path / "train_labels.csv",
        "sample,ClassId\nsample_0001,12\nsample_0002,7\n",
    )
    bundle = registry.load_from_path("autsl", path)
    assert len(bundle.videos) == 2
    assert bundle.videos[0].split == "train"
    assert bundle.videos[0].glosses[0].gloss == "12"


def test_lsat_adapter_txt(tmp_path: Path, registry: AnnotationRegistry) -> None:
    path = _write(
        tmp_path / "annotations.txt",
        "vid1\tHOLA MUNDO\nvid2\tGRACIAS\n",
    )
    bundle = registry.load_from_path("lsat", path)
    assert len(bundle.videos) == 2
    assert [g.gloss for g in bundle.videos[0].glosses] == ["HOLA", "MUNDO"]


def test_load_from_raw_defaults(tmp_path: Path, registry: AnnotationRegistry) -> None:
    raw = tmp_path / "raw" / "wlasl"
    raw.mkdir(parents=True)
    _write(
        raw / "wlasl_v0.3.json",
        json.dumps(
            [
                {
                    "gloss": "HOUSE",
                    "instances": [{"video_id": "h1", "split": "train"}],
                }
            ]
        ),
    )
    bundle = registry.load("wlasl", raw_root=raw)
    assert bundle.videos[0].video_id == "h1"


def test_validator_valid(registry: AnnotationRegistry, tmp_path: Path) -> None:
    path = _write(
        tmp_path / "inc.csv",
        "video_id,label,split\na,yes,train\nb,no,test\n",
    )
    bundle = registry.load_from_path("include", path)
    report = AnnotationValidator().validate(bundle)
    assert report.status is ValidationStatus.VALID
    assert report.error_count() == 0


def test_validator_missing_labels_and_dupes() -> None:
    prov = Provenance(dataset="x", source="test")
    empty_video = VideoAnnotation(
        video_id="v1",
        provenance=prov,
        video=VideoMetadata(video_id="v1", provenance=prov),
        glosses=[],
        sentences=[],
    )
    dup_a = VideoAnnotation(
        video_id="same",
        provenance=prov,
        video=VideoMetadata(video_id="same", provenance=prov),
        glosses=[GlossAnnotation(gloss_id="g1", provenance=prov, gloss="A")],
    )
    dup_b = VideoAnnotation(
        video_id="same",
        provenance=prov,
        video=VideoMetadata(video_id="same", provenance=prov),
        glosses=[GlossAnnotation(gloss_id="g2", provenance=prov, gloss="B")],
    )
    bundle = AnnotationBundle(
        dataset=DatasetMetadata(dataset_id="x", provenance=prov, video_count=3),
        videos=[empty_video, dup_a, dup_b],
    )
    report = AnnotationValidator().validate(bundle)
    assert report.status is ValidationStatus.INVALID
    codes = {i.code for i in report.issues}
    assert "missing_label" in codes
    assert "duplicate_id" in codes


def test_validator_invalid_timestamp() -> None:
    prov = Provenance(dataset="x", source="test")
    # Bypass model range validators to exercise AnnotationValidator checks.
    bad = GlossAnnotation.model_construct(
        gloss_id="g1",
        provenance=prov,
        gloss="A",
        start_sec=5.0,
        end_sec=1.0,
    )
    video = VideoAnnotation.model_construct(
        video_id="v1",
        provenance=prov,
        video=VideoMetadata(video_id="v1", provenance=prov),
        split="train",
        glosses=[bad],
        sentences=[],
        frames=[],
        attributes={},
        signer=None,
    )
    bundle = AnnotationBundle(
        dataset=DatasetMetadata(dataset_id="x", provenance=prov),
        videos=[video],
    )
    report = AnnotationValidator().validate(bundle)
    assert any(i.code == "invalid_timestamp" for i in report.issues)


def test_exporter_json_csv(tmp_path: Path, registry: AnnotationRegistry) -> None:
    path = _write(
        tmp_path / "labels.csv",
        "video_id,label,split\nv1,yes,train\n",
    )
    bundle = registry.load_from_path("include", path)
    exporter = AnnotationExporter()
    json_path = exporter.export(bundle, tmp_path / "out.json", fmt=ExportFormat.JSON)
    csv_path = exporter.export(bundle, tmp_path / "out.csv", fmt=ExportFormat.CSV)
    data = json.loads(json_path.read_text(encoding="utf-8"))
    assert data["dataset"]["dataset_id"] == "include"
    assert "v1" in csv_path.read_text(encoding="utf-8")


def test_exporter_parquet_stub(tmp_path: Path, registry: AnnotationRegistry) -> None:
    path = _write(tmp_path / "labels.csv", "video_id,label\nv1,yes\n")
    bundle = registry.load_from_path("include", path)
    with pytest.raises(AnnotationExportError):
        AnnotationExporter().export(bundle, tmp_path / "out.parquet", fmt=ExportFormat.PARQUET)


def test_cli_annotations_list() -> None:
    result = runner.invoke(app, ["annotations", "list"])
    assert result.exit_code == 0
    assert "wlasl" in result.stdout
    assert "phoenix" in result.stdout


def test_cli_annotations_info() -> None:
    result = runner.invoke(app, ["annotations", "info", "wlasl"])
    assert result.exit_code == 0
    payload = json.loads(result.stdout)
    assert payload["dataset_id"] == "wlasl"
    assert payload["annotation_schema_version"] == ANNOTATION_SCHEMA_VERSION


def test_cli_convert_validate_export(tmp_path: Path) -> None:
    native = _write(
        tmp_path / "w.json",
        json.dumps(
            [
                {
                    "gloss": "CAT",
                    "instances": [{"video_id": "c1", "split": "train"}],
                }
            ]
        ),
    )
    out_json = tmp_path / "canon.json"
    out_csv = tmp_path / "canon.csv"
    convert = runner.invoke(
        app,
        ["annotations", "convert", "wlasl", "--path", str(native), "-o", str(out_json)],
    )
    assert convert.exit_code == 0, convert.stdout
    assert out_json.is_file()
    validate = runner.invoke(
        app,
        ["annotations", "validate", "-d", "wlasl", "--path", str(native)],
    )
    assert validate.exit_code == 0, validate.stdout
    assert "valid" in validate.stdout
    export = runner.invoke(
        app,
        [
            "annotations",
            "export",
            "wlasl",
            "--path",
            str(native),
            "-o",
            str(out_csv),
            "-f",
            "csv",
        ],
    )
    assert export.exit_code == 0, export.stdout
    assert out_csv.is_file()

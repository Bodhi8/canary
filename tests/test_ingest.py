"""
tests/test_ingest.py
Tests for signal ingestion connectors.
"""
import pytest
from datetime import datetime, timezone

from canary.ingest.base import BaseStream, SignalRecord, StreamConfig
from canary.ingest.arxiv import ArxivStream


class TestSignalRecord:

    def test_minimal_construction(self):
        record = SignalRecord(
            id="test:001",
            source="test",
            domain="scientific_emergence",
            timestamp=datetime.now(timezone.utc),
            text="A test signal record.",
        )
        assert record.id == "test:001"
        assert record.structured == {}
        assert record.metadata == {}

    def test_full_construction(self):
        record = SignalRecord(
            id="arxiv:2501.00001",
            source="arxiv",
            domain="scientific_emergence",
            timestamp=datetime.now(timezone.utc),
            text="Neural scaling laws in complex systems.",
            structured={"authors": ["Smith, J."], "categories": ["cs.AI"]},
            metadata={"source_url": "https://arxiv.org/abs/2501.00001"},
        )
        assert record.structured["authors"] == ["Smith, J."]
        assert record.metadata["source_url"].startswith("https://")


class TestBaseStream:

    def test_cannot_instantiate_abstract(self):
        with pytest.raises(TypeError):
            BaseStream(StreamConfig(source="test", endpoint="https://example.com"))

    def test_concrete_subclass(self):
        class ConcreteStream(BaseStream):
            def stream(self):
                yield SignalRecord(
                    id="concrete:001",
                    source="concrete",
                    domain="scientific_emergence",
                    timestamp=datetime.now(timezone.utc),
                    text="Test record from concrete stream.",
                )

        stream = ConcreteStream(
            StreamConfig(source="concrete", endpoint="https://example.com")
        )
        records = list(stream.stream())
        assert len(records) == 1
        assert records[0].id == "concrete:001"

    def test_validate_passes_complete_record(self):
        class ConcreteStream(BaseStream):
            def stream(self): yield

        stream = ConcreteStream(
            StreamConfig(source="test", endpoint="https://example.com")
        )
        record = SignalRecord(
            id="valid:001",
            source="test",
            domain="test",
            timestamp=datetime.now(timezone.utc),
            text="Some text.",
        )
        assert stream.validate(record) is True

    def test_validate_fails_empty_id(self):
        class ConcreteStream(BaseStream):
            def stream(self): yield

        stream = ConcreteStream(
            StreamConfig(source="test", endpoint="https://example.com")
        )
        record = SignalRecord(
            id="",
            source="test",
            domain="test",
            timestamp=datetime.now(timezone.utc),
            text="Some text.",
        )
        assert stream.validate(record) is False


class TestArxivStream:

    def test_initialization_defaults(self):
        stream = ArxivStream()
        assert stream.source_name == "arxiv"
        assert len(stream.categories) > 0
        assert stream.config.update_frequency == "hourly"

    def test_initialization_custom_categories(self):
        stream = ArxivStream(categories=["cs.AI", "q-bio"])
        assert stream.categories == ["cs.AI", "q-bio"]

    def test_repr(self):
        stream = ArxivStream()
        assert "arxiv" in repr(stream)

    def test_parse_date_valid(self):
        result = ArxivStream._parse_date("2024-01-15T10:30:00Z")
        assert result is not None
        assert result.year == 2024
        assert result.month == 1

    def test_parse_date_invalid(self):
        result = ArxivStream._parse_date("not-a-date")
        assert result is None

    def test_parse_date_empty(self):
        result = ArxivStream._parse_date("")
        assert result is None

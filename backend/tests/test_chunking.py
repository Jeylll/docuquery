import pytest

from ingest import chunk_text, _group_paragraphs


def test_empty_text():
    assert chunk_text("   ") == []


def test_short_text_is_one_chunk():
    assert chunk_text("Hello world.", 600, 100) == ["Hello world."]


def test_chunks_respect_size_and_overlap():
    text = " ".join(f"word{i}" for i in range(500))
    chunks = chunk_text(text, 200, 40)
    assert len(chunks) > 1
    assert all(len(c) <= 200 for c in chunks)
    # consecutive chunks share some text
    assert chunks[1].split()[0] in chunks[0]


def test_overlap_must_be_smaller_than_size():
    with pytest.raises(ValueError):
        chunk_text("abc", 100, 100)


def test_group_paragraphs_numbers_sections():
    sections = _group_paragraphs(["a" * 2000, "b" * 2000, "c"], limit=3000)
    assert [n for n, _ in sections] == [1, 2]
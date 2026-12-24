"""Files over 100,000 characters are split into segments for fact extraction;
the last, shorter segment has to be read too."""
import pytest

from npcpy.memory import knowledge_store


@pytest.mark.parametrize("length", [100_001, 199_999, 200_000, 250_000])
def test_extract_from_directory_reads_whole_file(tmp_path, monkeypatch, length):
    segments = []

    def fake_get_facts(segment, **kwargs):
        segments.append(segment)
        return [{"statement": f"fact {len(segments)}"}]

    monkeypatch.setattr(knowledge_store, "get_facts", fake_get_facts)
    text = "".join(f"line {i:06d} of the notes\n" for i in range(length // 25 + 1))[:length]
    (tmp_path / "notes.txt").write_bytes(text.encode("utf-8"))

    stats = knowledge_store.KnowledgeStore(str(tmp_path)).extract_from_directory()

    assert "".join(segments) == text
    assert all(segments)
    assert stats["new_memories"] == len(segments)

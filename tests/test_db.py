import os

import pytest

from app import db


def test_to_vector_literal() -> None:
    assert db.to_vector_literal([0.1, 2, -3.5]) == "[0.1,2.0,-3.5]"


def test_replace_documents_rejects_length_mismatch() -> None:
    with pytest.raises(ValueError):
        db.replace_documents("x.md", ["a", "b"], [[0.0] * 1536])


@pytest.mark.skipif(
    os.getenv("RUN_DB_TESTS") != "1", reason="integration test: set RUN_DB_TESTS=1"
)
def test_roundtrip_against_real_database() -> None:
    source = "__pytest__.md"
    vec_a = [1.0] + [0.0] * 1535
    vec_b = [0.0, 1.0] + [0.0] * 1534
    try:
        db.replace_documents(source, ["trecho A", "trecho B"], [vec_a, vec_b])
        db.replace_documents(source, ["trecho A", "trecho B"], [vec_a, vec_b])  # no duplicates
        best = db.match_documents(vec_a, match_count=50)
        mine = [c for c in best if c.source == source]
        assert [c.content for c in mine] == ["trecho A", "trecho B"]
        assert mine[0].similarity == pytest.approx(1.0)
    finally:
        with db.get_connection() as conn:
            conn.execute("delete from documents where source = %s", (source,))

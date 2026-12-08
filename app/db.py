"""Postgres (Supabase) access: document storage, similarity search and chat logging."""

import json
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

import psycopg
from psycopg.rows import dict_row

from app.config import get_settings

SCHEMA_PATH = Path(__file__).resolve().parent.parent / "sql" / "schema.sql"


@dataclass(frozen=True)
class Chunk:
    source: str
    chunk_index: int
    content: str
    similarity: float


@contextmanager
def get_connection() -> Iterator[psycopg.Connection]:
    """Open a connection that commits on success and rolls back on error."""
    # prepare_threshold=None keeps it compatible with Supabase's transaction pooler.
    with psycopg.connect(
        get_settings().database_url, row_factory=dict_row, prepare_threshold=None
    ) as conn:
        yield conn


def to_vector_literal(embedding: Sequence[float]) -> str:
    """Format an embedding as a pgvector text literal, e.g. '[0.1,0.2]'."""
    return "[" + ",".join(str(float(x)) for x in embedding) + "]"


def apply_schema() -> None:
    """Run sql/schema.sql against the database."""
    with get_connection() as conn:
        conn.execute(SCHEMA_PATH.read_text(encoding="utf-8"))


def replace_documents(
    source: str, chunks: Sequence[str], embeddings: Sequence[Sequence[float]]
) -> None:
    """Delete every chunk of `source` and insert the new ones in one transaction."""
    if len(chunks) != len(embeddings):
        raise ValueError("chunks and embeddings must have the same length")
    with get_connection() as conn:
        conn.execute("delete from documents where source = %s", (source,))
        with conn.cursor() as cur:
            cur.executemany(
                "insert into documents (source, chunk_index, content, embedding) "
                "values (%s, %s, %s, %s::vector)",
                [
                    (source, i, content, to_vector_literal(emb))
                    for i, (content, emb) in enumerate(zip(chunks, embeddings))
                ],
            )


def match_documents(query_embedding: Sequence[float], match_count: int = 4) -> list[Chunk]:
    """Return the `match_count` chunks most similar to the query embedding."""
    with get_connection() as conn:
        rows = conn.execute(
            "select source, chunk_index, content, similarity "
            "from match_documents(%s::vector, %s)",
            (to_vector_literal(query_embedding), match_count),
        ).fetchall()
    return [
        Chunk(r["source"], r["chunk_index"], r["content"], float(r["similarity"])) for r in rows
    ]


def log_message(
    session_id: str,
    role: str,
    content: str,
    sources: Sequence[str] = (),
    handoff: bool = False,
) -> None:
    """Store one chat message."""
    with get_connection() as conn:
        conn.execute(
            "insert into messages (session_id, role, content, sources, handoff) "
            "values (%s, %s, %s, %s::jsonb, %s)",
            (session_id, role, content, json.dumps(list(sources), ensure_ascii=False), handoff),
        )

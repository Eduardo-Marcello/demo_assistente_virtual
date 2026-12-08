-- Schema do Assistente Virtual Demo (Academia Pulse).
-- Idempotente: pode ser executado mais de uma vez.

create extension if not exists vector;

create table if not exists documents (
    id          bigserial primary key,
    source      text        not null,
    chunk_index int         not null,
    content     text        not null,
    embedding   vector(1536) not null,
    created_at  timestamptz not null default now(),
    unique (source, chunk_index)
);

create index if not exists documents_embedding_idx
    on documents using hnsw (embedding vector_cosine_ops);

create table if not exists messages (
    id         bigserial primary key,
    session_id text        not null,
    role       text        not null check (role in ('user', 'assistant')),
    content    text        not null,
    sources    jsonb       not null default '[]'::jsonb,
    handoff    boolean     not null default false,
    created_at timestamptz not null default now()
);

create index if not exists messages_session_idx on messages (session_id, created_at);

-- O backend acessa o banco direto (usuário postgres), que ignora RLS.
-- Ativar RLS sem políticas bloqueia o acesso público pela API REST do Supabase.
alter table documents enable row level security;
alter table messages  enable row level security;

-- Busca por similaridade de cosseno (1 = idêntico).
create or replace function match_documents(query_embedding vector(1536), match_count int default 4)
returns table (id bigint, source text, chunk_index int, content text, similarity float)
language sql
stable
set search_path = public, extensions
as $$
    select d.id, d.source, d.chunk_index, d.content,
           1 - (d.embedding <=> query_embedding) as similarity
    from documents d
    order by d.embedding <=> query_embedding
    limit match_count;
$$;

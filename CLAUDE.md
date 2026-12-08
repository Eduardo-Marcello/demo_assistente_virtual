# CLAUDE.md — Assistente Virtual Demo (Academia Pulse)

Este arquivo é lido automaticamente pelo Claude Code. Leia também `docs/SPEC.md` antes de começar.

## O que é este projeto
Demo de portfólio para propostas no Workana: um assistente virtual com IA que responde
dúvidas de clientes de uma academia fictícia ("Academia Pulse") usando RAG sobre a base
de conhecimento em `data/`. Precisa ser simples, funcionar de ponta a ponta e ter um link
público para colocar na proposta.

## Stack (não trocar sem perguntar)
- Python 3.11+, FastAPI, Uvicorn
- Supabase (Postgres + pgvector) para embeddings e registro das conversas
  - Projeto Supabase: `demo_assistente_virtual` (acesso pelo MCP do Supabase; credenciais só no `.env`)
- SDK da OpenAI (chat + embeddings), com o provedor isolado num módulo para trocar depois
- Front: uma página HTML estática com widget de chat (sem framework), servida pelo FastAPI
- Testes: pytest
- Deploy: Render (web service) + Supabase

## Convenções
- Código em inglês (nomes de variáveis, funções, commits); README e textos da interface em português.
- Configuração só por variáveis de ambiente (ver `.env.example`). Nunca commitar `.env` nem chaves.
- Funções pequenas, com type hints. Nada de lógica dentro das rotas: rotas chamam serviços.
- Toda mudança acompanha teste quando fizer sentido.

## Estrutura esperada
```
app/
  main.py            # FastAPI: rotas /chat, /health e página do widget
  config.py          # leitura das variáveis de ambiente
  rag.py             # busca dos trechos relevantes (pgvector)
  llm.py             # chamada ao modelo + prompt do sistema
  handoff.py         # regra de passagem para humano
  db.py              # conexão Supabase/Postgres e registro das conversas
  static/index.html  # widget de chat
scripts/
  ingest.py          # lê data/*.md, divide em trechos, gera embeddings, grava no banco
sql/
  schema.sql         # tabelas + extensão vector + função de busca
tests/
```

## Comandos
- Instalar: `pip install -r requirements.txt`
- Ingerir a base: `python scripts/ingest.py`
- Rodar local: `uvicorn app.main:app --reload`
- Testes: `pytest`

## Como trabalhar
Implemente em etapas, na ordem de `docs/SPEC.md` (seção "Ordem de implementação"),
rodando os testes ao fim de cada etapa. Ao terminar, escreva o README.md final do repositório.

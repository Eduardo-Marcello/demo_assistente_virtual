# Especificação — Assistente Virtual Demo (Academia Pulse)

## Objetivo
Mostrar a clientes do Workana um assistente de atendimento com IA funcionando:
responde dúvidas com base nas informações da empresa, não inventa respostas e
passa para um humano quando não sabe.

## Cenário
"Academia Pulse" é uma academia fictícia. O visitante do site abre o chat e pergunta
sobre planos, preços, horários, aulas, matrícula, cancelamento etc.
A base de conhecimento está em `data/faq_academia.md`.

## Funcionalidades (Fase 1)
1. **Ingestão da base**: `scripts/ingest.py` lê os arquivos `.md` de `data/`, divide em
   trechos (por seção, ~500 tokens), gera embeddings e grava na tabela `documents`.
   Rodar de novo atualiza a base sem duplicar (apagar e reinserir por arquivo).
2. **Chat com RAG**: `POST /chat` recebe `{session_id, message}`, busca os 4 trechos
   mais parecidos, monta o prompt e devolve `{answer, sources, handoff}`.
3. **Regras de resposta** (prompt do sistema):
   - Responder em português, tom simpático e direto, no máximo 4 frases.
   - Usar só as informações dos trechos. Se a resposta não estiver lá, dizer que não
     sabe e oferecer falar com um atendente.
   - Nunca inventar preços, horários ou promoções.
4. **Passagem para humano**: `handoff = true` quando o usuário pede atendente, quando
   a similaridade do melhor trecho fica abaixo de um limite configurável, ou quando o
   modelo indica que não sabe. A resposta informa que a equipe vai entrar em contato
   (na demo, só registrar no banco; o envio real de aviso fica para a Fase 2).
5. **Registro das conversas**: tabela `messages` com sessão, papel, texto, fontes,
   handoff e data.
6. **Widget**: `GET /` serve uma página com a "Academia Pulse" e um chat flutuante no
   canto. Mostrar mensagem de boas-vindas e 3 sugestões de pergunta clicáveis.
7. **Saúde**: `GET /health` retorna `{status: "ok"}`.

## Fora do escopo da demo
WhatsApp, login, painel administrativo, múltiplos clientes. Citar no README como
"possíveis próximas fases".

## Banco (sql/schema.sql)
- `create extension if not exists vector;`
- `documents(id, source, chunk_index, content, embedding vector(1536), created_at)`
- `messages(id, session_id, role, content, sources jsonb, handoff bool, created_at)`
- Função `match_documents(query_embedding, match_count)` retornando conteúdo e similaridade.

## Variáveis de ambiente (.env.example)
OPENAI_API_KEY, OPENAI_CHAT_MODEL, OPENAI_EMBEDDING_MODEL, DATABASE_URL,
HANDOFF_SIMILARITY_THRESHOLD

## Critérios de aceite
- "Quanto custa o plano mensal?" → responde com o preço da base e cita a fonte.
- "Vocês têm piscina?" (não está na base) → diz que não sabe e oferece atendente.
- "Quero falar com uma pessoa" → handoff = true.
- Testes do RAG e das regras de handoff passando (com o LLM mockado).
- Deploy no Render com link público funcionando.

## Ordem de implementação
1. Estrutura do projeto, requirements, config e `/health`.
2. `sql/schema.sql` e `db.py`.
3. `scripts/ingest.py`.
4. `rag.py` + `llm.py` + `handoff.py` e a rota `/chat`, com testes.
5. Widget em `app/static/index.html`.
6. README final (o que é, demo ao vivo, como funciona, como rodar, próximas fases)
   e arquivo `render.yaml` para o deploy.

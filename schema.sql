CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS documents (
    id text PRIMARY KEY,
    name text NOT NULL,
    model text NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS passages (
    document_id text REFERENCES documents(id) ON DELETE CASCADE,
    position integer CHECK (position > 0),
    page integer NOT NULL CHECK (page > 0),
    content text NOT NULL,
    embedding vector(384) NOT NULL,
    PRIMARY KEY (document_id, position)
);

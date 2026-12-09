PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS usuario (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome_usuario TEXT NOT NULL COLLATE NOCASE UNIQUE,
    email TEXT NOT NULL COLLATE NOCASE UNIQUE,
    senha_hash TEXT NOT NULL,
    idioma TEXT NOT NULL DEFAULT 'pt-BR' CHECK (idioma IN ('pt-BR','en-US','es-ES')),
    aparencia TEXT NOT NULL DEFAULT 'clara' CHECK (aparencia IN ('clara','escura','sistema')),
    notificacoes_ativas INTEGER NOT NULL DEFAULT 1 CHECK (notificacoes_ativas IN (0,1)),
    criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    atualizado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CHECK (length(nome_usuario) BETWEEN 3 AND 30),
    CHECK (email GLOB '*@*.?*')
);

CREATE TABLE IF NOT EXISTS token_recuperacao_senha (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id INTEGER NOT NULL REFERENCES usuario(id) ON DELETE CASCADE,
    token_hash TEXT NOT NULL UNIQUE,
    expira_em TEXT NOT NULL,
    usado_em TEXT,
    criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS ix_token_usuario ON token_recuperacao_senha(usuario_id);

CREATE TABLE IF NOT EXISTS sessao (
    token_hash TEXT PRIMARY KEY,
    usuario_id INTEGER NOT NULL REFERENCES usuario(id) ON DELETE CASCADE,
    expira_em TEXT NOT NULL,
    criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS ix_sessao_usuario ON sessao(usuario_id);

CREATE TABLE IF NOT EXISTS jogo (
    id INTEGER PRIMARY KEY,
    slug TEXT NOT NULL UNIQUE,
    nome TEXT NOT NULL UNIQUE,
    regiao TEXT NOT NULL,
    geracao INTEGER NOT NULL CHECK (geracao > 0)
);

INSERT OR IGNORE INTO jogo (id, slug, nome, regiao, geracao) VALUES
    (1,'firered','Pokémon FireRed','Kanto',3),
    (2,'leafgreen','Pokémon LeafGreen','Kanto',3),
    (3,'ruby','Pokémon Ruby','Hoenn',3),
    (4,'sapphire','Pokémon Sapphire','Hoenn',3);

CREATE TABLE IF NOT EXISTS equipe (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id INTEGER NOT NULL REFERENCES usuario(id) ON DELETE CASCADE,
    jogo_id INTEGER NOT NULL REFERENCES jogo(id),
    nome TEXT NOT NULL DEFAULT 'Meu Time',
    criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    atualizado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS ix_equipe_usuario ON equipe(usuario_id);

CREATE TABLE IF NOT EXISTS equipe_pokemon (
    equipe_id INTEGER NOT NULL REFERENCES equipe(id) ON DELETE CASCADE,
    posicao INTEGER NOT NULL CHECK (posicao BETWEEN 1 AND 6),
    pokemon_api_id INTEGER NOT NULL CHECK (pokemon_api_id > 0),
    nome TEXT,
    imagem TEXT,
    tipos TEXT NOT NULL DEFAULT '[]',
    adicionado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (equipe_id, posicao)
);

CREATE TABLE IF NOT EXISTS equipe_pokemon_ataque (
    equipe_id INTEGER NOT NULL,
    posicao INTEGER NOT NULL,
    slot INTEGER NOT NULL CHECK (slot BETWEEN 1 AND 4),
    ataque_api_id INTEGER NOT NULL CHECK (ataque_api_id > 0),
    PRIMARY KEY (equipe_id, posicao, slot),
    UNIQUE (equipe_id, posicao, ataque_api_id),
    FOREIGN KEY (equipe_id, posicao)
        REFERENCES equipe_pokemon(equipe_id, posicao)
        ON DELETE CASCADE
);

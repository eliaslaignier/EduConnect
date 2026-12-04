CREATE DATABASE IF NOT EXISTS educonnect
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_0900_ai_ci;

USE educonnect;

-- ==========================================
-- TABELA PARTICIPANTE
-- ==========================================

CREATE TABLE participante (
    id BIGINT UNSIGNED AUTO_INCREMENT,
    nome VARCHAR(150) NOT NULL,
    email VARCHAR(254) NOT NULL,
    criado_em TIMESTAMP NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT pk_participante
        PRIMARY KEY (id),

    CONSTRAINT uq_participante_email
        UNIQUE (email),

    CONSTRAINT ck_participante_nome
        CHECK (CHAR_LENGTH(TRIM(nome)) >= 2)

) ENGINE = InnoDB;


-- ==========================================
-- TABELA EVENTO
-- ==========================================

CREATE TABLE evento (
    id BIGINT UNSIGNED AUTO_INCREMENT,
    titulo VARCHAR(200) NOT NULL,
    inicio DATETIME NOT NULL,
    fim DATETIME NOT NULL,
    capacidade INT UNSIGNED NOT NULL,
    confirmados INT UNSIGNED NOT NULL DEFAULT 0,

    situacao ENUM(
        'PLANEJADO',
        'ABERTO',
        'ENCERRADO',
        'CANCELADO'
    ) NOT NULL DEFAULT 'PLANEJADO',

    criado_em TIMESTAMP NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT pk_evento
        PRIMARY KEY (id),

    CONSTRAINT ck_evento_titulo
        CHECK (CHAR_LENGTH(TRIM(titulo)) >= 3),

    CONSTRAINT ck_evento_periodo
        CHECK (fim > inicio),

    CONSTRAINT ck_evento_datas
        CHECK (
            YEAR(inicio) BETWEEN 1000 AND 9999
            AND YEAR(fim) BETWEEN 1000 AND 9999
        ),

    CONSTRAINT ck_evento_capacidade
        CHECK (capacidade > 0),

    CONSTRAINT ck_evento_confirmados
        CHECK (confirmados <= capacidade),

    INDEX idx_evento_situacao (situacao)

) ENGINE = InnoDB;


-- ==========================================
-- TABELA INSCRICAO
-- ==========================================

CREATE TABLE inscricao (
    id BIGINT UNSIGNED AUTO_INCREMENT,
    participante_id BIGINT UNSIGNED NOT NULL,
    evento_id BIGINT UNSIGNED NOT NULL,

    situacao ENUM(
        'CONFIRMADA',
        'CANCELADA'
    ) NOT NULL DEFAULT 'CONFIRMADA',

    criado_em TIMESTAMP NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    atualizado_em TIMESTAMP NOT NULL
        DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,

    CONSTRAINT pk_inscricao
        PRIMARY KEY (id),

    CONSTRAINT fk_inscricao_participante
        FOREIGN KEY (participante_id)
        REFERENCES participante(id)
        ON DELETE RESTRICT
        ON UPDATE RESTRICT,

    CONSTRAINT fk_inscricao_evento
        FOREIGN KEY (evento_id)
        REFERENCES evento(id)
        ON DELETE RESTRICT
        ON UPDATE RESTRICT,

    CONSTRAINT uq_inscricao
        UNIQUE (participante_id, evento_id),

    INDEX idx_inscricao_evento_situacao
        (evento_id, situacao)

) ENGINE = InnoDB;

-- ==========================================
-- TRIGGERS DE SEGURANCA E CONCORRENCIA
-- ==========================================

DELIMITER $$

CREATE TRIGGER trg_inscricao_insert
AFTER INSERT ON inscricao
FOR EACH ROW
BEGIN
    IF NEW.situacao = 'CONFIRMADA' THEN

        UPDATE evento
        SET confirmados = confirmados + 1
        WHERE id = NEW.evento_id
          AND situacao = 'ABERTO'
          AND confirmados < capacidade;

        IF ROW_COUNT() = 0 THEN
            SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT =
                'Evento indisponivel ou sem vagas';
        END IF;

    END IF;
END$$


CREATE TRIGGER trg_inscricao_validar
BEFORE UPDATE ON inscricao
FOR EACH ROW
BEGIN

    IF NEW.evento_id <> OLD.evento_id
       OR NEW.participante_id <> OLD.participante_id
       OR NEW.id <> OLD.id THEN

        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT =
            'Identificadores nao podem ser alterados';

    END IF;

END$$


CREATE TRIGGER trg_inscricao_update
AFTER UPDATE ON inscricao
FOR EACH ROW
BEGIN

    IF OLD.situacao = 'CONFIRMADA'
       AND NEW.situacao = 'CANCELADA' THEN

        UPDATE evento
        SET confirmados = confirmados - 1
        WHERE id = OLD.evento_id
          AND confirmados > 0;

        IF ROW_COUNT() = 0 THEN
            SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT =
                'Inconsistencia no contador de vagas';
        END IF;

    ELSEIF OLD.situacao = 'CANCELADA'
       AND NEW.situacao = 'CONFIRMADA' THEN

        UPDATE evento
        SET confirmados = confirmados + 1
        WHERE id = NEW.evento_id
          AND situacao = 'ABERTO'
          AND confirmados < capacidade;

        IF ROW_COUNT() = 0 THEN
            SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT =
                'Evento indisponivel ou sem vagas';
        END IF;

    END IF;

END$$


CREATE TRIGGER trg_inscricao_delete
AFTER DELETE ON inscricao
FOR EACH ROW
BEGIN

    IF OLD.situacao = 'CONFIRMADA' THEN

        UPDATE evento
        SET confirmados = confirmados - 1
        WHERE id = OLD.evento_id
          AND confirmados > 0;

        IF ROW_COUNT() = 0 THEN
            SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT =
                'Inconsistencia no contador de vagas';
        END IF;

    END IF;

END$$

DELIMITER ;
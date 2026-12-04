USE educonnect;

DROP TRIGGER IF EXISTS trg_inscricao_insert;
DROP TRIGGER IF EXISTS trg_inscricao_validar;
DROP TRIGGER IF EXISTS trg_inscricao_update;
DROP TRIGGER IF EXISTS trg_inscricao_delete;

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

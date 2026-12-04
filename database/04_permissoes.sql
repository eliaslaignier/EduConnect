USE educonnect;

-- Remove permissoes administrativas
REVOKE ALL PRIVILEGES ON educonnect.*
FROM 'educonnect_api'@'%';

-- Permissoes sobre participantes
GRANT SELECT, INSERT (nome, email),
UPDATE (nome, email), DELETE
ON educonnect.participante
TO 'educonnect_api'@'%';

-- Permissoes sobre eventos
GRANT SELECT,
INSERT (titulo, inicio, fim, capacidade, situacao),
UPDATE (titulo, inicio, fim, capacidade, situacao),
DELETE
ON educonnect.evento
TO 'educonnect_api'@'%';

-- Permissoes sobre inscricoes
GRANT SELECT,
INSERT (participante_id, evento_id, situacao),
UPDATE (situacao)
ON educonnect.inscricao
TO 'educonnect_api'@'%';
USE educonnect;

-- 01. Eventos disponiveis para inscricao

SELECT
    id,
    titulo,
    inicio,
    fim,
    capacidade,
    confirmados,
    capacidade - confirmados AS vagas_restantes
FROM evento
WHERE situacao = 'ABERTO'
  AND confirmados < capacidade;


-- 02. Quantidade de participantes confirmados por evento

SELECT
    e.id,
    e.titulo,
    COUNT(i.id) AS total_confirmados
FROM evento e
LEFT JOIN inscricao i
    ON e.id = i.evento_id
    AND i.situacao = 'CONFIRMADA'
GROUP BY e.id, e.titulo;


-- 03. Quantidade de vagas restantes

SELECT
    id,
    titulo,
    capacidade,
    confirmados,
    capacidade - confirmados AS vagas_restantes
FROM evento;


-- 04. Eventos sem nenhuma inscricao

SELECT
    e.id,
    e.titulo
FROM evento e
LEFT JOIN inscricao i
    ON e.id = i.evento_id
WHERE i.id IS NULL;


-- 05. Participantes inscritos em mais de um evento

SELECT
    p.id,
    p.nome,
    COUNT(i.id) AS total_eventos
FROM participante p
INNER JOIN inscricao i
    ON p.id = i.participante_id
WHERE i.situacao = 'CONFIRMADA'
GROUP BY p.id, p.nome
HAVING COUNT(i.id) > 1;


-- 06. Eventos que atingiram a capacidade maxima

SELECT
    id,
    titulo,
    capacidade,
    confirmados
FROM evento
WHERE confirmados = capacidade;


-- 07. Inscricoes dos participantes

SELECT
    p.id AS participante_id,
    p.nome,
    e.id AS evento_id,
    e.titulo,
    i.situacao,
    i.criado_em
FROM inscricao i
INNER JOIN participante p
    ON i.participante_id = p.id
INNER JOIN evento e
    ON i.evento_id = e.id;


-- 08. Participantes confirmados em cada evento

SELECT
    e.id AS evento_id,
    e.titulo,
    p.id AS participante_id,
    p.nome,
    p.email
FROM inscricao i
INNER JOIN participante p
    ON i.participante_id = p.id
INNER JOIN evento e
    ON i.evento_id = e.id
WHERE i.situacao = 'CONFIRMADA';


-- 09. Auditoria de consistencia do banco
-- O resultado esperado desta consulta e zero registros.

SELECT
    e.id,
    e.titulo,
    e.capacidade,
    e.confirmados AS contador_registrado,
    COUNT(i.id) AS contador_real
FROM evento e
LEFT JOIN inscricao i
    ON e.id = i.evento_id
    AND i.situacao = 'CONFIRMADA'
GROUP BY
    e.id,
    e.titulo,
    e.capacidade,
    e.confirmados
HAVING
    e.confirmados <> COUNT(i.id)
    OR COUNT(i.id) > e.capacidade;
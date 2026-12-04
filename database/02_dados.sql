USE educonnect;

-- Cadastro de participantes ficticios

INSERT INTO participante (nome, email)
VALUES
    ('Ana Silva', 'ana@example.com'),
    ('Carlos Souza', 'carlos@example.com'),
    ('Mariana Costa', 'mariana@example.com'),
    ('Pedro Almeida', 'pedro@example.com'),
    ('Lucas Santos', 'lucas@example.com');


-- Cadastro de eventos para demonstracao

INSERT INTO evento
    (titulo, inicio, fim, capacidade, situacao)
VALUES
    (
        'Workshop de Inteligencia Artificial',
        '2027-03-10 08:00:00',
        '2027-03-10 12:00:00',
        1,
        'ABERTO'
    ),
    (
        'Curso de Banco de Dados',
        '2027-03-15 14:00:00',
        '2027-03-15 18:00:00',
        30,
        'ABERTO'
    ),
    (
        'Palestra de Computacao em Nuvem',
        '2027-03-20 19:00:00',
        '2027-03-20 21:00:00',
        50,
        'PLANEJADO'
    ),
    (
        'Workshop de Seguranca Digital',
        '2027-03-25 08:00:00',
        '2027-03-25 12:00:00',
        20,
        'CANCELADO'
    );
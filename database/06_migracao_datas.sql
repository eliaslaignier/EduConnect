USE educonnect;

ALTER TABLE evento
ADD CONSTRAINT ck_evento_datas
CHECK (
    YEAR(inicio) BETWEEN 1000 AND 9999
    AND YEAR(fim) BETWEEN 1000 AND 9999
);

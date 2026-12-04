
from api.database import obter_conexao


# ==========================================
# OPERACOES BASICAS COM O BANCO
# ==========================================

def consultar(sql, parametros=()):
    with obter_conexao() as conexao:
        cursor = conexao.cursor(dictionary=True)

        try:
            cursor.execute(sql, parametros)
            return cursor.fetchall()

        finally:
            cursor.close()


def executar(sql, parametros=()):
    with obter_conexao() as conexao:
        cursor = conexao.cursor()

        try:
            cursor.execute(sql, parametros)

            return {
                "id": cursor.lastrowid,
                "linhas_afetadas": cursor.rowcount
            }

        finally:
            cursor.close()


# ==========================================
# CADASTRO DE PARTICIPANTES
# ==========================================

def cadastrar_participante(dados):
    return executar(
        """
        INSERT INTO participante (nome, email)
        VALUES (%s, %s)
        """,
        (dados.nome, str(dados.email).lower())
    )


# ==========================================
# CADASTRO DE EVENTOS
# ==========================================

def cadastrar_evento(dados):
    return executar(
        """
        INSERT INTO evento
        (titulo, inicio, fim, capacidade)
        VALUES (%s, %s, %s, %s)
        """,
        (
            dados.titulo,
            dados.inicio,
            dados.fim,
            dados.capacidade
        )
    )


# ==========================================
# EVENTOS DISPONIVEIS
# ==========================================

def listar_eventos_disponiveis(limite=100, offset=0):
    return consultar(
        """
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
          AND confirmados < capacidade
        ORDER BY inicio, id
        LIMIT %s OFFSET %s
        """,
        (limite, offset)
    )


# ==========================================
# ABERTURA DE EVENTOS
# ==========================================

def abrir_evento(evento_id):
    with obter_conexao() as conexao:
        cursor = conexao.cursor(dictionary=True)

        try:
            cursor.execute(
                "SELECT id, situacao FROM evento WHERE id = %s FOR UPDATE",
                (evento_id,)
            )

            evento = cursor.fetchone()

            if evento is None:
                raise ValueError("Evento inexistente")

            if evento["situacao"] == "ABERTO":
                return {"id": evento_id, "situacao": "ABERTO"}

            if evento["situacao"] != "PLANEJADO":
                raise ValueError("Evento nao pode ser aberto")

            cursor.execute(
                "UPDATE evento SET situacao = 'ABERTO' WHERE id = %s",
                (evento_id,)
            )

            return {"id": evento_id, "situacao": "ABERTO"}

        finally:
            cursor.close()


# ==========================================
# INSCRICAO SEGURA E CONTROLE DE CONCORRENCIA
# ==========================================

def realizar_inscricao(dados):
    with obter_conexao() as conexao:
        cursor = conexao.cursor(dictionary=True)

        try:
            # Bloqueia o evento durante a transacao
            cursor.execute(
                """
                SELECT id, situacao, capacidade, confirmados
                FROM evento
                WHERE id = %s
                FOR UPDATE
                """,
                (dados.evento_id,)
            )

            evento = cursor.fetchone()

            if evento is None:
                raise ValueError("Evento inexistente")

            # Verifica se o participante existe
            cursor.execute(
                """
                SELECT id
                FROM participante
                WHERE id = %s
                """,
                (dados.participante_id,)
            )

            if cursor.fetchone() is None:
                raise ValueError("Participante inexistente")

            # Verifica se ja existe uma inscricao
            cursor.execute(
                """
                SELECT id, situacao
                FROM inscricao
                WHERE participante_id = %s
                  AND evento_id = %s
                FOR UPDATE
                """,
                (
                    dados.participante_id,
                    dados.evento_id
                )
            )

            inscricao = cursor.fetchone()

            # Idempotencia: evita duplicidade
            if inscricao and inscricao["situacao"] == "CONFIRMADA":
                return {
                    "id": inscricao["id"],
                    "situacao": "CONFIRMADA",
                    "mensagem": "Inscricao ja confirmada"
                }

            # Verifica a situacao do evento
            if evento["situacao"] != "ABERTO":
                raise ValueError("Evento nao esta aberto")

            # Verifica a disponibilidade de vagas
            if evento["confirmados"] >= evento["capacidade"]:
                raise ValueError("Evento sem vagas")

            # Reativa uma inscricao cancelada
            if inscricao:
                cursor.execute(
                    """
                    UPDATE inscricao
                    SET situacao = 'CONFIRMADA'
                    WHERE id = %s
                    """,
                    (inscricao["id"],)
                )

                inscricao_id = inscricao["id"]

            else:
                cursor.execute(
                    """
                    INSERT INTO inscricao
                    (participante_id, evento_id)
                    VALUES (%s, %s)
                    """,
                    (
                        dados.participante_id,
                        dados.evento_id
                    )
                )

                inscricao_id = cursor.lastrowid

            return {
                "id": inscricao_id,
                "situacao": "CONFIRMADA",
                "mensagem": "Inscricao realizada com sucesso"
            }

        finally:
            cursor.close()


# ==========================================
# CANCELAMENTO DE INSCRICOES
# ==========================================

def cancelar_inscricao(inscricao_id):
    with obter_conexao() as conexao:
        cursor = conexao.cursor(dictionary=True)

        try:
            cursor.execute(
                """
                SELECT evento_id
                FROM inscricao
                WHERE id = %s
                """,
                (inscricao_id,)
            )

            inscricao = cursor.fetchone()

            if inscricao is None:
                raise ValueError("Inscricao inexistente")

            # Bloqueia o evento durante o cancelamento
            cursor.execute(
                """
                SELECT id
                FROM evento
                WHERE id = %s
                FOR UPDATE
                """,
                (inscricao["evento_id"],)
            )

            cursor.fetchone()

            cursor.execute(
                """
                UPDATE inscricao
                SET situacao = 'CANCELADA'
                WHERE id = %s
                  AND situacao = 'CONFIRMADA'
                """,
                (inscricao_id,)
            )

            return {
                "id": inscricao_id,
                "situacao": "CANCELADA"
            }

        finally:
            cursor.close()


# ==========================================
# CONSULTAS DE PARTICIPANTES E EVENTOS
# ==========================================

def listar_participantes(limite=100, offset=0):
    return consultar(
        """
        SELECT id, nome, email, criado_em
        FROM participante
        ORDER BY id
        LIMIT %s OFFSET %s
        """,
        (limite, offset)
    )


def listar_eventos(limite=100, offset=0):
    return consultar(
        """
        SELECT
            *,
            capacidade - confirmados AS vagas_restantes
        FROM evento
        ORDER BY id
        LIMIT %s OFFSET %s
        """,
        (limite, offset)
    )


def inscricoes_participante(
    participante_id, limite=100, offset=0
):
    return consultar(
        """
        SELECT
            i.id,
            e.titulo,
            e.inicio,
            e.fim,
            i.situacao,
            i.criado_em
        FROM inscricao i
        INNER JOIN evento e
            ON e.id = i.evento_id
        WHERE i.participante_id = %s
        ORDER BY i.id
        LIMIT %s OFFSET %s
        """,
        (participante_id, limite, offset)
    )


def participantes_evento(
    evento_id, limite=100, offset=0
):
    return consultar(
        """
        SELECT
            p.id,
            p.nome,
            p.email,
            i.situacao
        FROM participante p
        INNER JOIN inscricao i
            ON p.id = i.participante_id
        WHERE i.evento_id = %s
          AND i.situacao = 'CONFIRMADA'
        ORDER BY p.id
        LIMIT %s OFFSET %s
        """,
        (evento_id, limite, offset)
    )


# ==========================================
# RELATORIO DE PARTICIPANTES CONFIRMADOS
# ==========================================

def relatorio_confirmados(limite=100, offset=0):
    return consultar(
        """
        SELECT
            e.id,
            e.titulo,
            COUNT(i.id) AS total_confirmados
        FROM evento e
        LEFT JOIN inscricao i
            ON e.id = i.evento_id
            AND i.situacao = 'CONFIRMADA'
        GROUP BY e.id, e.titulo
        ORDER BY e.id
        LIMIT %s OFFSET %s
        """,
        (limite, offset)
    )


# ==========================================
# RELATORIO DE VAGAS RESTANTES
# ==========================================

def relatorio_vagas(limite=100, offset=0):
    return consultar(
        """
        SELECT
            id,
            titulo,
            capacidade,
            confirmados,
            capacidade - confirmados AS vagas_restantes
        FROM evento
        ORDER BY id
        LIMIT %s OFFSET %s
        """,
        (limite, offset)
    )


# ==========================================
# EVENTOS SEM INSCRICOES
# ==========================================

def relatorio_sem_inscricoes(limite=100, offset=0):
    return consultar(
        """
        SELECT e.id, e.titulo
        FROM evento e
        WHERE NOT EXISTS (
            SELECT 1
            FROM inscricao i
            WHERE i.evento_id = e.id
        )
        ORDER BY e.id
        LIMIT %s OFFSET %s
        """,
        (limite, offset)
    )


# ==========================================
# PARTICIPANTES EM MULTIPLOS EVENTOS
# ==========================================

def relatorio_multiplos_eventos(limite=100, offset=0):
    return consultar(
        """
        SELECT
            p.id,
            p.nome,
            COUNT(i.id) AS total_eventos
        FROM participante p
        INNER JOIN inscricao i
            ON p.id = i.participante_id
        WHERE i.situacao = 'CONFIRMADA'
        GROUP BY p.id, p.nome
        HAVING COUNT(i.id) > 1
        ORDER BY total_eventos DESC, p.id
        LIMIT %s OFFSET %s
        """,
        (limite, offset)
    )


# ==========================================
# EVENTOS LOTADOS
# ==========================================

def relatorio_eventos_lotados(limite=100, offset=0):
    return consultar(
        """
        SELECT
            id,
            titulo,
            capacidade,
            confirmados
        FROM evento
        WHERE confirmados = capacidade
        ORDER BY id
        LIMIT %s OFFSET %s
        """,
        (limite, offset)
    )


# ==========================================
# ATUALIZACAO DE PARTICIPANTES
# ==========================================

def atualizar_participante(participante_id, dados):
    with obter_conexao() as conexao:
        cursor = conexao.cursor(dictionary=True)

        try:
            cursor.execute(
                "SELECT id FROM participante WHERE id = %s FOR UPDATE",
                (participante_id,)
            )

            if cursor.fetchone() is None:
                raise ValueError("Participante inexistente")

            cursor.execute(
                "UPDATE participante SET nome = %s, email = %s WHERE id = %s",
                (dados.nome, str(dados.email).lower(), participante_id)
            )

            return {"mensagem": "Participante atualizado"}

        finally:
            cursor.close()


# ==========================================
# EXCLUSAO DE PARTICIPANTES
# ==========================================

def excluir_participante(participante_id):
    return executar(
        """
        DELETE FROM participante
        WHERE id = %s
        """,
        (participante_id,)
    )


# ==========================================
# ATUALIZACAO DE EVENTOS
# ==========================================

def atualizar_evento(evento_id, dados):
    with obter_conexao() as conexao:
        cursor = conexao.cursor(dictionary=True)

        try:
            cursor.execute(
                "SELECT id, confirmados FROM evento WHERE id = %s FOR UPDATE",
                (evento_id,)
            )

            evento = cursor.fetchone()

            if evento is None:
                raise ValueError("Evento inexistente")

            if dados.capacidade < evento["confirmados"]:
                raise ValueError(
                    "Capacidade inferior ao total de inscritos"
                )

            cursor.execute(
                "UPDATE evento SET titulo = %s, inicio = %s, fim = %s, capacidade = %s WHERE id = %s",
                (dados.titulo, dados.inicio, dados.fim,
                 dados.capacidade, evento_id)
            )

            return {"mensagem": "Evento atualizado"}

        finally:
            cursor.close()


# ==========================================
# EXCLUSAO DE EVENTOS
# ==========================================

def excluir_evento(evento_id):
    return executar(
        """
        DELETE FROM evento
        WHERE id = %s
        """,
        (evento_id,)
    )


# ==========================================
# AUDITORIA DE INTEGRIDADE DO BANCO
# ==========================================

def auditar_integridade():
    return consultar(
        """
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
            OR COUNT(i.id) > e.capacidade
        LIMIT 100
        """
    )


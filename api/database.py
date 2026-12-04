import os
import logging

from contextlib import contextmanager
from mysql.connector import pooling, Error
from mysql.connector.errors import InterfaceError

logger = logging.getLogger("educonnect.database")

pool = None


class BancoIndisponivel(Error):
    pass


def iniciar_pool():
    global pool

    pool = pooling.MySQLConnectionPool(
        pool_name="educonnect_pool",
        pool_size=10,
        pool_reset_session=True,

        host=os.getenv("DB_HOST", "db"),
        port=3306,
        database="educonnect",

        user=os.environ["MYSQL_USER"],
        password=os.environ["MYSQL_PASSWORD"],

        connection_timeout=5,
        read_timeout=10,
        write_timeout=10,

        autocommit=False,
        charset="utf8mb4",
        use_unicode=True
    )

    logger.info("Pool de conexoes iniciado")


@contextmanager
def obter_conexao():

    if pool is None:
        raise BancoIndisponivel("Banco de dados indisponivel")

    try:
        conexao = pool.get_connection()

    except InterfaceError as exc:
        if exc.errno == -1:
            logger.warning("Falha ao obter conexao MySQL")
            raise BancoIndisponivel(
                "Banco de dados indisponivel"
            ) from exc
        raise

    preparando = True

    try:

        cursor = conexao.cursor()

        try:
            cursor.execute(
                "SET SESSION innodb_lock_wait_timeout = 5"
            )

            cursor.execute(
                "SET SESSION lock_wait_timeout = 5"
            )

        finally:
            cursor.close()

        preparando = False

        yield conexao

        conexao.commit()

    except Exception as exc:

        try:
            conexao.rollback()

        except Error:
            logger.error(
                "Falha ao executar rollback"
            )

        if (
            preparando
            and isinstance(exc, InterfaceError)
            and exc.errno == -1
        ):
            raise BancoIndisponivel(
                "Banco de dados indisponivel"
            ) from exc

        raise

    finally:

        try:
            conexao.close()

        except Error:
            logger.error(
                "Falha ao devolver conexao ao pool"
            )
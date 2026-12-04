import logging

from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import (
    FastAPI,
    Depends,
    HTTPException,
    Path,
    Query,
    Request
)

from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from mysql.connector import Error

from api import services
from api.database import iniciar_pool, BancoIndisponivel
from api.security import (
    verificar_api_key,
    cabecalhos_seguranca
)

from api.schemas import (
    ParticipanteCreate,
    EventoCreate,
    InscricaoCreate
)


# ==========================================
# CONFIGURACAO DE LOGS
# ==========================================

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("educonnect")


# ==========================================
# INICIALIZACAO DA API
# ==========================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    iniciar_pool()
    logger.info("EduConnect API iniciada")

    yield

    logger.info("EduConnect API encerrada")


app = FastAPI(
    title="EduConnect API",
    description=(
        "Sistema seguro de gerenciamento "
        "de inscricoes em eventos academicos"
    ),
    version="1.0.0",
    lifespan=lifespan
)


app.middleware("http")(cabecalhos_seguranca)


# ==========================================
# VALIDACAO DE PARAMETROS
# ==========================================

ID = Annotated[
    int,
    Path(gt=0, le=18446744073709551615)
]

Limite = Annotated[
    int,
    Query(ge=1, le=100)
]

Offset = Annotated[
    int,
    Query(ge=0, le=10000)
]

protecao = [Depends(verificar_api_key)]


# ==========================================
# TRATAMENTO DE DADOS INVALIDOS
# ==========================================

@app.exception_handler(RequestValidationError)
async def erro_validacao(
    request: Request,
    exc: RequestValidationError
):
    return JSONResponse(
        status_code=422,
        content={
            "erro": "Dados invalidos",
            "mensagem": (
                "Verifique os campos enviados "
                "e os limites permitidos"
            )
        }
    )


# ==========================================
# TRATAMENTO DE REGRAS DE NEGOCIO
# ==========================================

@app.exception_handler(ValueError)
async def erro_regra_negocio(
    request: Request,
    exc: ValueError
):
    mensagem = str(exc)

    mensagens_permitidas = {
        "Evento inexistente": 404,
        "Participante inexistente": 404,
        "Inscricao inexistente": 404,
        "Evento nao esta aberto": 409,
        "Evento sem vagas": 409,
        "Capacidade inferior ao total de inscritos": 409,
        "Evento nao pode ser aberto": 409
    }

    if mensagem in mensagens_permitidas:
        return JSONResponse(
            status_code=mensagens_permitidas[mensagem],
            content={"erro": mensagem}
        )

    logger.error("Erro interno de validacao")

    return JSONResponse(
        status_code=500,
        content={"erro": "Erro interno do servidor"}
    )


# ==========================================
# TRATAMENTO DE ERROS DO MYSQL
# ==========================================

@app.exception_handler(Error)
async def erro_mysql(
    request: Request,
    exc: Error
):
    if isinstance(exc, BancoIndisponivel):
        return JSONResponse(
            status_code=503,
            content={
                "erro": "Servico temporariamente indisponivel"
            },
            headers={"Retry-After": "2"}
        )

    codigo = exc.errno

    if codigo == 1062:
        status = 409
        mensagem = "Registro duplicado"

    elif codigo == 1451:
        status = 409
        mensagem = "Registro possui dependencias"

    elif codigo == 1452:
        status = 409
        mensagem = "Referencia inexistente"

    elif codigo == 1644:
        status = 409
        mensagem = "Operacao viola regras de negocio"

    elif codigo in (3819, 1264, 1406, 1366):
        status = 422
        mensagem = "Dados violam restricoes do banco"

    elif codigo in (1142, 1143):
        status = 403
        mensagem = "Operacao nao autorizada"

    elif codigo in (
        1040, 1205, 1213, 2002, 2003,
        2006, 2013, 2055
    ):
        return JSONResponse(
            status_code=503,
            content={
                "erro": "Servico temporariamente indisponivel"
            },
            headers={"Retry-After": "2"}
        )

    else:
        from mysql.connector.errors import PoolError

        if isinstance(exc, PoolError):
            return JSONResponse(
                status_code=503,
                content={
                    "erro": "Limite de conexoes atingido"
                },
                headers={"Retry-After": "2"}
            )

        status = 500
        mensagem = "Erro interno do banco de dados"

    logger.warning("Operacao SQL rejeitada: codigo %s", codigo)

    return JSONResponse(
        status_code=status,
        content={"erro": mensagem}
    )


# ==========================================
# PROTECAO CONTRA ERROS INESPERADOS
# ==========================================

@app.exception_handler(Exception)
async def erro_inesperado(
    request: Request,
    exc: Exception
):
    logger.error(
        "Falha interna: %s",
        type(exc).__name__
    )

    return JSONResponse(
        status_code=500,
        content={
            "erro": "Erro interno do servidor"
        }
    )


# ==========================================
# DISPONIBILIDADE DA API
# ==========================================

@app.get("/", tags=["Sistema"])
def inicio():
    return {
        "sistema": "EduConnect",
        "versao": "1.0.0",
        "status": "online"
    }


@app.get("/health", tags=["Sistema"])
def health():
    try:
        services.consultar("SELECT 1 AS teste")

        return {
            "api": "online",
            "database": "online"
        }

    except Exception:
        return JSONResponse(
            status_code=503,
            content={
                "api": "online",
                "database": "indisponivel"
            }
        )


# ==========================================
# ROTAS DE PARTICIPANTES
# ==========================================

@app.post(
    "/participantes",
    tags=["Participantes"],
    status_code=201,
    dependencies=protecao
)
def cadastrar_participante(
    dados: ParticipanteCreate
):
    return services.cadastrar_participante(dados)


@app.get(
    "/participantes",
    tags=["Participantes"],
    dependencies=protecao
)
def listar_participantes(
    limite: Limite = 100,
    offset: Offset = 0
):
    return services.listar_participantes(
        limite, offset
    )


@app.put(
    "/participantes/{participante_id}",
    tags=["Participantes"],
    dependencies=protecao
)
def atualizar_participante(
    participante_id: ID,
    dados: ParticipanteCreate
):
    return services.atualizar_participante(
        participante_id, dados
    )


@app.delete(
    "/participantes/{participante_id}",
    tags=["Participantes"],
    dependencies=protecao
)
def excluir_participante(participante_id: ID):
    resultado = services.excluir_participante(
        participante_id
    )

    if resultado["linhas_afetadas"] == 0:
        raise HTTPException(
            404, "Participante inexistente"
        )

    return {"mensagem": "Participante excluido"}


@app.get(
    "/participantes/{participante_id}/inscricoes",
    tags=["Participantes"],
    dependencies=protecao
)
def inscricoes_participante(
    participante_id: ID,
    limite: Limite = 100,
    offset: Offset = 0
):
    return services.inscricoes_participante(
        participante_id, limite, offset
    )


# ==========================================
# ROTAS DE EVENTOS
# ==========================================

@app.post(
    "/eventos",
    tags=["Eventos"],
    status_code=201,
    dependencies=protecao
)
def cadastrar_evento(dados: EventoCreate):
    return services.cadastrar_evento(dados)


@app.get(
    "/eventos",
    tags=["Eventos"],
    dependencies=protecao
)
def listar_eventos(
    limite: Limite = 100,
    offset: Offset = 0
):
    return services.listar_eventos(
        limite, offset
    )


@app.get(
    "/eventos/disponiveis",
    tags=["Eventos"],
    dependencies=protecao
)
def eventos_disponiveis(
    limite: Limite = 100,
    offset: Offset = 0
):
    return services.listar_eventos_disponiveis(
        limite, offset
    )


@app.patch(
    "/eventos/{evento_id}/abrir",
    tags=["Eventos"],
    dependencies=protecao
)
def abrir_evento(evento_id: ID):
    return services.abrir_evento(evento_id)


@app.put(
    "/eventos/{evento_id}",
    tags=["Eventos"],
    dependencies=protecao
)
def atualizar_evento(
    evento_id: ID,
    dados: EventoCreate
):
    return services.atualizar_evento(evento_id, dados)


@app.delete(
    "/eventos/{evento_id}",
    tags=["Eventos"],
    dependencies=protecao
)
def excluir_evento(evento_id: ID):
    resultado = services.excluir_evento(evento_id)

    if resultado["linhas_afetadas"] == 0:
        raise HTTPException(
            404, "Evento inexistente"
        )

    return {"mensagem": "Evento excluido"}


@app.get(
    "/eventos/{evento_id}/participantes",
    tags=["Eventos"],
    dependencies=protecao
)
def participantes_evento(
    evento_id: ID,
    limite: Limite = 100,
    offset: Offset = 0
):
    return services.participantes_evento(
        evento_id, limite, offset
    )


# ==========================================
# ROTAS DE INSCRICOES
# ==========================================

@app.post(
    "/inscricoes",
    tags=["Inscricoes"],
    dependencies=protecao
)
def realizar_inscricao(
    dados: InscricaoCreate
):
    return services.realizar_inscricao(dados)


@app.patch(
    "/inscricoes/{inscricao_id}/cancelar",
    tags=["Inscricoes"],
    dependencies=protecao
)
def cancelar_inscricao(inscricao_id: ID):
    return services.cancelar_inscricao(
        inscricao_id
    )


# ==========================================
# RELATORIOS OBRIGATORIOS
# ==========================================

@app.get(
    "/relatorios/confirmados",
    tags=["Relatorios"],
    dependencies=protecao
)
def relatorio_confirmados(
    limite: Limite = 100,
    offset: Offset = 0
):
    return services.relatorio_confirmados(
        limite, offset
    )


@app.get(
    "/relatorios/vagas",
    tags=["Relatorios"],
    dependencies=protecao
)
def relatorio_vagas(
    limite: Limite = 100,
    offset: Offset = 0
):
    return services.relatorio_vagas(
        limite, offset
    )


@app.get(
    "/relatorios/sem-inscricoes",
    tags=["Relatorios"],
    dependencies=protecao
)
def relatorio_sem_inscricoes(
    limite: Limite = 100,
    offset: Offset = 0
):
    return services.relatorio_sem_inscricoes(
        limite, offset
    )


@app.get(
    "/relatorios/multiplos-eventos",
    tags=["Relatorios"],
    dependencies=protecao
)
def relatorio_multiplos_eventos(
    limite: Limite = 100,
    offset: Offset = 0
):
    return services.relatorio_multiplos_eventos(
        limite, offset
    )


@app.get(
    "/relatorios/lotados",
    tags=["Relatorios"],
    dependencies=protecao
)
def relatorio_eventos_lotados(
    limite: Limite = 100,
    offset: Offset = 0
):
    return services.relatorio_eventos_lotados(
        limite, offset
    )


# ==========================================
# AUDITORIA DE SEGURANCA
# ==========================================

@app.get(
    "/auditoria/integridade",
    tags=["Auditoria"],
    dependencies=protecao
)
def auditoria():
    inconsistencias = services.auditar_integridade()

    return {
        "integridade": not bool(inconsistencias),
        "inconsistencias_detectadas": len(inconsistencias),
        "registros": inconsistencias
    }    
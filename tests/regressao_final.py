import os
import re
import json
import time
import uuid
import shutil
import tempfile
import subprocess

from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError

origem = Path.cwd()
projeto = "educonnect_regressao_" + uuid.uuid4().hex[:8]
pasta = Path(tempfile.mkdtemp(prefix=projeto + "_"))

arquivos = subprocess.check_output(
    ["git", "ls-files", "-z"]
).decode("utf-8").split("\0")

arquivos += [
    "database/06_migracao_datas.sql",
    "nginx/Dockerfile",
    "docs/auditoria_seguranca.md",
    "tests/regressao_final.py"
]

print("1 - PREPARANDO AMBIENTE ISOLADO")

for nome in sorted(set(arquivos)):
    if not nome:
        continue

    relativo = Path(nome)

    if relativo.name.startswith(".env") and relativo.name != ".env.example":
        continue

    fonte = origem / relativo

    if fonte.is_file():
        destino = pasta / relativo
        destino.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(fonte, destino)

assert not (pasta / ".env").exists()

compose = pasta / "docker-compose.yml"
texto = compose.read_text(encoding="utf-8-sig")

for nome in (
    "educonnect_mysql",
    "educonnect_api",
    "educonnect_nginx",
    "educonnect_mysql_data",
    "educonnect_network"
):
    texto = re.sub(
        r"(?m)^([ \t]*(?:container_name|name):[ \t]*)([\"']?)"
        + re.escape(nome)
        + r"\2([ \t]*(?:#.*)?)$",
        lambda m: (
            m.group(1)
            + m.group(2)
            + nome.replace("educonnect", projeto, 1)
            + m.group(2)
            + m.group(3)
        ),
        texto
    )

texto = texto.replace(
    "127.0.0.1:8080:8080",
    "127.0.0.1:8081:8080"
)

compose.write_text(texto, encoding="utf-8")

env = os.environ.copy()

for nome in list(env):
    if nome.startswith("COMPOSE_"):
        env.pop(nome, None)

for arquivo in (origem / ".env", origem / ".env.example"):
    if arquivo.exists():
        for linha in arquivo.read_text(
            encoding="utf-8-sig"
        ).splitlines():
            if "=" in linha and not linha.lstrip().startswith("#"):
                env.pop(linha.split("=", 1)[0].strip(), None)

def dc(*args, **kwargs):
    return subprocess.run(
        ["docker", "compose", "-p", projeto,
         "-f", str(compose), *args],
        cwd=pasta,
        env=env,
        check=True,
        **kwargs
    )

config = json.loads(dc(
    "config", "--format", "json",
    capture_output=True,
    text=True
).stdout)

for grupo in ("volumes", "networks"):
    for recurso in config.get(grupo, {}).values():
        assert not recurso.get("external")
        assert recurso["name"].startswith(projeto)

for nome, servico in config["services"].items():
    container = servico.get("container_name")

    if container:
        assert container.startswith(projeto)

    for montagem in servico.get("volumes", []):
        if montagem.get("type") == "bind":
            fonte = Path(montagem["source"]).resolve()
            assert fonte.is_relative_to(pasta.resolve())

    for porta in servico.get("ports", []):
        assert nome == "nginx"
        assert str(porta["published"]) == "8081"
        assert porta.get("host_ip") == "127.0.0.1"

assert config["services"]["nginx"].get("ports")

chave = config["services"]["api"]["environment"]["API_KEY"]

assert chave == "educonnect-demo-local-2026"

assert (
    config["services"]["db"]["environment"]["MYSQL_USER"]
    == "educonnect_api"
), "Usuario MySQL alterado indevidamente"

assert "educonnect_api" in (
    config["services"]["api"]["environment"].values()
), "Usuario da API alterado indevidamente"

print("USUARIO MYSQL PRESERVADO")
print("ISOLAMENTO APROVADO")

rotas = set()
testes = 0

def req(metodo, rota, esperado=200, dados=None, auth=True):
    global testes

    headers = {"Content-Type": "application/json"}

    if auth:
        headers["X-API-Key"] = chave

    corpo = (
        json.dumps(dados).encode()
        if dados is not None else None
    )

    request = Request(
        "http://127.0.0.1:8081" + rota,
        data=corpo,
        headers=headers,
        method=metodo
    )

    time.sleep(0.10)

    try:
        with urlopen(request, timeout=10) as r:
            status = r.status
            resposta = r.read().decode()
    except HTTPError as erro:
        status = erro.code
        resposta = erro.read().decode()

    aceitos = (
        esperado if isinstance(esperado, tuple)
        else (esperado,)
    )

    assert status in aceitos, (
        metodo, rota, status, aceitos, resposta[:300]
    )

    testes += 1

    rota_base = rota.split("?")[0]
    rota_base = re.sub(r"/\d+(?=/|$)", "/{id}", rota_base)

    rotas.add((metodo, rota_base))

    print("[OK]", status, metodo, rota)

    return json.loads(resposta) if resposta else {}

def identificador(dados, entidade):
    if isinstance(dados, dict):
        for campo in (entidade + "_id", "id"):
            if campo in dados:
                return int(dados[campo])

        for valor in dados.values():
            if isinstance(valor, dict):
                try:
                    return identificador(valor, entidade)
                except ValueError:
                    pass

    raise ValueError("Identificador nao encontrado")

try:
    print("\n2 - INICIALIZANDO AMBIENTE NOVO")

    dc("up", "-d", "--build", "--wait",
       "--wait-timeout", "180")

    print("\n3 - SISTEMA E AUTENTICACAO")

    req("GET", "/", auth=False)
    health = req("GET", "/health", auth=False)

    assert health["api"] == "online"
    assert health["database"] == "online"

    req("GET", "/participantes", 401, auth=False)
    req("GET", "/participantes?limite=999999", 422)

    print("\n4 - PARTICIPANTES")

    p1 = identificador(req(
        "POST", "/participantes", (200, 201),
        {"nome": "Participante Teste A",
         "email": "regressao-a@example.com"}
    ), "participante")

    p2 = identificador(req(
        "POST", "/participantes", (200, 201),
        {"nome": "Participante Teste B",
         "email": "regressao-b@example.com"}
    ), "participante")

    p3 = identificador(req(
        "POST", "/participantes", (200, 201),
        {"nome": "Participante Temporario",
         "email": "regressao-c@example.com"}
    ), "participante")

    req("GET", "/participantes")

    req("PUT", f"/participantes/{p1}", 200,
        {"nome": "Participante Atualizado",
         "email": "regressao-a@example.com"})

    req("DELETE", f"/participantes/{p3}", (200, 204))

    print("\n5 - EVENTOS")

    evento = {
        "titulo": "Evento Regressao Final",
        "inicio": "2027-01-10T09:00:00",
        "fim": "2027-01-10T10:00:00",
        "capacidade": 1
    }

    invalido = dict(evento)
    invalido["inicio"] = "2027-01-10T09:00:00.100000"

    req("POST", "/eventos", 422, invalido)

    e1 = identificador(req(
        "POST", "/eventos", (200, 201), evento
    ), "evento")

    e2 = identificador(req(
        "POST", "/eventos", (200, 201),
        dict(evento, titulo="Evento Temporario")
    ), "evento")

    req("GET", "/eventos")
    req("GET", "/eventos/disponiveis")

    req("PUT", f"/eventos/{e1}", 200,
        dict(evento, titulo="Evento Atualizado"))

    req("DELETE", f"/eventos/{e2}", (200, 204))

    print("\n6 - REGRAS DE INSCRICAO")

    inscricao1 = {"participante_id": p1, "evento_id": e1}
    inscricao2 = {"participante_id": p2, "evento_id": e1}

    req("POST", "/inscricoes", 409, inscricao1)

    req("PATCH", f"/eventos/{e1}/abrir")

    i1 = identificador(req(
        "POST", "/inscricoes", (200, 201), inscricao1
    ), "inscricao")

    repetida = identificador(req(
        "POST", "/inscricoes", (200, 201), inscricao1
    ), "inscricao")

    assert repetida == i1

    req("POST", "/inscricoes", 409, inscricao2)

    req("DELETE", f"/eventos/{e1}", 409)
    req("DELETE", f"/participantes/{p1}", 409)

    req("PATCH", f"/inscricoes/{i1}/cancelar")
    req("PATCH", f"/inscricoes/{i1}/cancelar")

    i2 = identificador(req(
        "POST", "/inscricoes", (200, 201), inscricao2
    ), "inscricao")

    req("POST", "/inscricoes", 409, inscricao1)

    req("PATCH", f"/inscricoes/{i2}/cancelar")

    reativada = identificador(req(
        "POST", "/inscricoes", (200, 201), inscricao1
    ), "inscricao")

    assert reativada == i1

    req("GET", f"/participantes/{p1}/inscricoes")
    req("GET", f"/eventos/{e1}/participantes")

    print("\n7 - RELATORIOS")

    for rota in (
        "/relatorios/confirmados",
        "/relatorios/vagas",
        "/relatorios/sem-inscricoes",
        "/relatorios/multiplos-eventos",
        "/relatorios/lotados"
    ):
        req("GET", rota)

    print("\n8 - INTEGRIDADE FINAL")

    auditoria = req("GET", "/auditoria/integridade")

    assert auditoria["integridade"] is True
    assert auditoria["inconsistencias_detectadas"] == 0

    assert len(rotas) == 22, rotas

    print("\nTOTAL DE TESTES HTTP:", testes)
    print("ROTAS DISTINTAS:", len(rotas))
    print("INCONSISTENCIAS:", auditoria["inconsistencias_detectadas"])
    print("REGRESSAO FUNCIONAL APROVADA")

except Exception as erro:
    print("\nFALHA IDENTIFICADA:", type(erro).__name__)

    print("\n1 - ESTADO DOS CONTAINERS")
    try:
        dc("ps", "-a")
    except Exception:
        pass

    print("\n2 - LOGS FASTAPI")
    try:
        dc("logs", "--no-color", "--tail", "100", "api")
    except Exception:
        pass

    print("\n3 - LOGS MYSQL")
    try:
        dc("logs", "--no-color", "--tail", "60", "db")
    except Exception:
        pass

    print("\n4 - HEALTHCHECK FASTAPI")

    try:
        container = dc(
            "ps", "-a", "-q", "api",
            capture_output=True,
            text=True
        ).stdout.strip()

        if container:
            subprocess.run(
                ["docker", "inspect",
                 "--format", "{{json .State.Health}}",
                 container],
                check=False
            )

    except Exception as diagnostico:
        print("Falha no diagnostico:", diagnostico)

    print("\n5 - CONFIGURACAO DO HEALTHCHECK")

    print(config["services"]["api"].get("healthcheck"))

    raise

finally:
    print("\n9 - LIMPANDO AMBIENTE TEMPORARIO")

    dc("down", "-v", "--remove-orphans")

    shutil.rmtree(pasta)

    print("AMBIENTE ORIGINAL PRESERVADO")

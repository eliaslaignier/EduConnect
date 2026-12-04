# EduConnect API

Sistema de gerenciamento de inscrições em eventos acadêmicos.

## 1. Contextualização

Projeto desenvolvido para a avaliação final da disciplina de Banco de Dados I - Case 04.

O EduConnect permite cadastrar participantes, gerenciar eventos, realizar inscrições e emitir relatórios, preservando a integridade e a consistência dos dados.

## 2. Tecnologias utilizadas

- Python 3.12
- FastAPI
- MySQL 8.4
- NGINX
- Docker e Docker Compose
- Insomnia
- Pydantic
- Uvicorn
- Mermaid
- Git e GitHub

## 3. Arquitetura

```mermaid
flowchart TD
    A[Cliente / Insomnia] --> B[NGINX]
    B --> C[FastAPI]
    C --> D[(MySQL)]
```

O NGINX funciona como proxy reverso e controla o volume de requisições recebidas.

A FastAPI realiza a validação dos dados, autenticação e processamento das regras de negócio.

O MySQL armazena os registros e aplica restrições, transações, bloqueios e triggers.

## 4. Como executar

Requisitos:

- Docker Desktop instalado e em funcionamento.
- Docker Compose.
- Porta 8080 disponível.

Na pasta raiz do projeto, execute:

```bash
docker compose up -d --build
```

Verifique os containers:

```bash
docker compose ps
```

Não é necessário criar um arquivo .env para a demonstração acadêmica local.

## 5. Endereços de acesso

- API: http://localhost:8080
- Swagger: http://localhost:8080/docs
- Health: http://localhost:8080/health
- OpenAPI: http://localhost:8080/openapi.json

## 6. Autenticação

As rotas protegidas exigem o cabeçalho X-API-Key.

Chave pública para demonstração local:

`educonnect-demo-local-2026`

Exemplo:

```bash
curl -H "X-API-Key: educonnect-demo-local-2026" http://localhost:8080/participantes
```

As credenciais padrão são destinadas exclusivamente à demonstração acadêmica local.

Em outros ambientes, devem ser substituídas por credenciais privadas e configurações adequadas de segurança.

O arquivo .env.example apresenta as variáveis disponíveis.

## 7. Modelagem do banco de dados

- [Modelo conceitual](docs/modelo_conceitual.md)
- [Modelo lógico](docs/modelo_logico.md)
- [Modelo físico](database/01_schema.sql)

Entidades:

- Participante
- Evento
- Inscrição

O relacionamento entre participantes e eventos é muitos para muitos, representado pela entidade associativa inscrição.

## 8. Regras de negócio

- Cada participante possui um e-mail único.
- Cada participante possui apenas um registro de inscrição por evento.
- Novas confirmações exigem eventos abertos.
- A quantidade de confirmações não pode superar a capacidade do evento.
- O cancelamento libera uma vaga.
- Inscrições canceladas podem ser reativadas quando o evento estiver aberto e houver vagas.
- Registros com dependências não podem ser excluídos.
- A capacidade não pode ser reduzida abaixo da quantidade de inscritos confirmados.
- Os identificadores das inscrições são imutáveis.

## 9. Segurança

O projeto utiliza mecanismos complementares de proteção:

- Autenticação por API Key.
- Consultas SQL parametrizadas.
- Validação de dados com Pydantic.
- Restrição de campos adicionais.
- Paginação das consultas.
- Controle de requisições pelo NGINX.
- Limite de tamanho das requisições.
- Cabeçalhos HTTP de segurança.
- Tratamento controlado de exceções.
- Princípio do menor privilégio no MySQL.
- Container da API executado sem usuário root.
- Sistema de arquivos da API somente para leitura.
- Bloqueio de elevação de privilégios.
- Remoção de capacidades Linux da API.
- Limites de CPU, memória e processos.
- Isolamento do banco em rede interna.
- Publicação da API apenas na interface local.
- Exclusão de credenciais privadas e backups pelo Git.

Essas medidas reduzem riscos, mas não representam garantia de invulnerabilidade.

### Auditoria de dependências e imagens

As dependências Python foram verificadas com pip-audit.
As imagens Docker foram verificadas com Trivy.

Foram aplicadas atualizações do pip, dos pacotes Debian
e dos pacotes Alpine durante a construção das imagens.

Os resultados, limitações e riscos residuais estão
descritos no relatório de auditoria de segurança.

- [Auditoria de segurança](docs/auditoria_seguranca.md)

## 10. Controle de concorrência

O sistema utiliza transações InnoDB e SELECT FOR UPDATE para controlar operações simultâneas.

Os triggers garantem a atualização do contador de inscrições confirmadas.

Uma inscrição não pode ser confirmada quando o evento estiver lotado ou indisponível.

Operações conflitantes são tratadas por respostas HTTP controladas.

## 11. Limites de infraestrutura

| Serviço | Memória | CPU | Limite de processos |
|---|---:|---:|---:|
| MySQL | 1 GiB | 2.0 | 256 |
| FastAPI | 512 MiB | 1.5 | 128 |
| NGINX | 256 MiB | 1.0 | 128 |

Configurações adicionais:

- MySQL: máximo de 50 conexões.
- InnoDB Buffer Pool: 128 MiB.
- Pool da API: 10 conexões por worker.
- Timeout de bloqueios InnoDB: 5 segundos.
- Limite NGINX por IP: 30 requisições por segundo.
- Limite de corpo HTTP: 32 KiB.

## 12. Resultados dos testes

Testes realizados durante o desenvolvimento e a validação final em dezembro de 2026.

| Teste | Resultado |
|---|---|
| SQL Injection em campo textual | Entrada tratada como dado |
| Inscrições duplicadas | Controladas |
| Cinco solicitações para a última vaga | Uma confirmada e quatro rejeitadas |
| Inscrição e redução simultânea de capacidade | Integridade preservada |
| Acesso sem autenticação | HTTP 401 |
| Requisição acima do tamanho permitido | HTTP 413 |
| Parâmetros inválidos | HTTP 422 |
| Banco temporariamente indisponível | HTTP 503 |
| Recuperação do banco | HTTP 200 sem reiniciar a API |
| Bloqueio de registro | HTTP 503 em 5,05 segundos |
| Recuperação após liberar bloqueio | HTTP 200 em 0,04 segundo |
| Teste de carga externo | 1000 requisições |
| Concorrência máxima do teste | 100 |
| Requisições atendidas | 75 HTTP 200 |
| Requisições limitadas | 925 HTTP 429 |
| Erros HTTP 500 no teste final | 0 |
| Falhas de conexão no teste final | 0 |
| Tempo total do teste de carga | 1,46 segundo |
| Respostas por segundo | 685,68 |
| Inconsistências detectadas ao final | 0 |
| Instalação limpa em ambiente isolado | Aprovada |
| Insomnia - Health | HTTP 200 em 82 ms |
| Insomnia - Auditoria | HTTP 200 em 74 ms |

O teste de carga comprova o comportamento do controle de requisições. As respostas HTTP 429 representam requisições limitadas, não consultas processadas pelo banco.

Os resultados correspondem aos cenários testados e não constituem uma auditoria externa independente.

### Validação complementar

| Teste | Resultado |
|---|---|
| Validação das 22 rotas | Aprovada em ambiente isolado |
| Datas fora do intervalo suportado | HTTP 422 |
| Esgotamento do pool de conexões | HTTP 503 controlado |
| Recuperação após liberação de conexão | HTTP 200 |
| Falha durante transação | Rollback aprovado |
| Encerramento antes do COMMIT | Nenhuma alteração parcial persistida |
| Carga sustentada | 1550 requisições |
| Requisições atendidas | 1007 HTTP 200 |
| Requisições limitadas | 543 HTTP 429 |
| Erros HTTP 500 durante a carga | 0 |
| Falhas de conexão durante a carga | 0 |
| Latência média em operação normal | 22,67 ms |
| Latência média durante sobrecarga | 25,11 ms |
| Latência média após recuperação | 19,98 ms |
| Inconsistências após os testes | 0 |

A carga sustentada incluiu 30 segundos de sobrecarga,
com aproximadamente 50 requisições por segundo.

A latência foi calculada sobre as respostas HTTP 200.

Os resultados demonstram estabilidade nos cenários
avaliados, sem garantir capacidade ilimitada.

### Regressão funcional definitiva

Validação realizada em 4 de dezembro de 2026:

- 38 testes HTTP aprovados.
- 22 rotas distintas verificadas.
- 8 testes unitários de validação temporal aprovados.
- Nenhum erro HTTP 500 durante a regressão.
- Zero inconsistências detectadas.
- Instalação isolada sem credenciais particulares.
- Ambiente original preservado.

As datas dos eventos devem possuir precisão de
segundos inteiros, sem frações ou fuso horário,
respeitando o intervalo de anos de 1000 a 9999.

Para reproduzir a regressão, execute na raiz do projeto:

```bash
python tests/regressao_final.py
```

O teste requer Docker, Git, Python 3.9 ou superior
e a porta local 8081 disponível.

O script cria um ambiente independente e remove
somente os recursos temporários ao final.

Os relatórios foram verificados quanto à disponibilidade.
Os testes não constituem garantia de invulnerabilidade
ou cobertura exaustiva de todos os cenários possíveis.

## 13. Rotas da API

### Sistema

| Método | Rota |
|---|---|
| GET | / |
| GET | /health |

### Participantes

| Método | Rota |
|---|---|
| POST | /participantes |
| GET | /participantes |
| PUT | /participantes/{participante_id} |
| DELETE | /participantes/{participante_id} |
| GET | /participantes/{participante_id}/inscricoes |

### Eventos

| Método | Rota |
|---|---|
| POST | /eventos |
| GET | /eventos |
| GET | /eventos/disponiveis |
| PATCH | /eventos/{evento_id}/abrir |
| PUT | /eventos/{evento_id} |
| DELETE | /eventos/{evento_id} |
| GET | /eventos/{evento_id}/participantes |

### Inscrições

| Método | Rota |
|---|---|
| POST | /inscricoes |
| PATCH | /inscricoes/{inscricao_id}/cancelar |

### Relatórios

| Método | Rota |
|---|---|
| GET | /relatorios/confirmados |
| GET | /relatorios/vagas |
| GET | /relatorios/sem-inscricoes |
| GET | /relatorios/multiplos-eventos |
| GET | /relatorios/lotados |

### Auditoria

| Método | Rota |
|---|---|
| GET | /auditoria/integridade |

Total: 22 rotas.

## 14. Collection do Insomnia

Importe o arquivo:

[EduConnect_Insomnia.json](insomnia/EduConnect_Insomnia.json)

A coleção possui as 22 requisições organizadas por categoria.

Para a instalação local de demonstração, utilize as variáveis de ambiente fornecidas na coleção.

Para testar alterações e exclusões, crie registros de teste e atualize os respectivos IDs no ambiente.

Os IDs 999999 são marcadores iniciais que devem ser substituídos pelos IDs retornados nos cadastros.

## 15. Scripts SQL

| Arquivo | Finalidade |
|---|---|
| database/01_schema.sql | Estrutura e triggers |
| database/02_dados.sql | Dados iniciais fictícios |
| database/03_consultas.sql | Consultas e relatórios |
| database/04_permissoes.sql | Privilégios do usuário da API |
| database/05_migracao_triggers.sql | Migração para bancos anteriores |
| database/06_migracao_datas.sql | Restrição do intervalo de datas em bancos anteriores |

Os scripts 01, 02 e 04 são executados automaticamente na inicialização de um volume novo.

Os scripts 05 e 06 não precisam ser executados em instalações novas.

## 16. Estrutura do projeto

```text
EduConnect/
    api/
    database/
    docs/
    insomnia/
    nginx/
    tests/
    .dockerignore
    .env.example
    .gitignore
    docker-compose.yml
    Dockerfile
    requirements.txt
    README.md
```

## 17. Encerramento

Para interromper os containers preservando os dados:

```bash
docker compose stop
```

Para iniciar novamente:

```bash
docker compose up -d
```

Não utilize docker compose down -v caso deseje preservar os dados armazenados no MySQL.

## 18. Conclusão

O EduConnect foi desenvolvido com foco em modelagem relacional, integridade referencial, controle de concorrência, segurança e resiliência.

A solução demonstra a integração entre banco de dados, API REST e infraestrutura conteinerizada.

## Documentação complementar

- [Justificativas técnicas](docs/justificativas_tecnicas.md)

# Auditoria de segurança - EduConnect

Data: 4 de dezembro de 2026.

## 1. Objetivo

Identificar vulnerabilidades conhecidas nas dependências
e imagens utilizadas pelo projeto, aplicar correções
disponíveis e registrar riscos residuais.

## 2. Ferramentas

- pip-audit
- pip check
- Trivy
- Docker Compose

O Docker Scout exigiu autenticação e foi substituído
pelo Trivy para esta auditoria.

## 3. Dependências Python

A auditoria inicial apontou 12 ocorrências,
correspondentes a seis identificadores distintos,
no pip 25.0.1.

O Dockerfile foi atualizado para utilizar pip 26.3.

Após a atualização:

- pip-audit: nenhuma vulnerabilidade conhecida reportada.
- pip check: nenhuma incompatibilidade reportada.
- API e banco de dados operacionais.

## 4. Imagens Docker

Foram consideradas vulnerabilidades de severidade
HIGH e CRITICAL.

| Imagem | Antes | Depois | Críticas restantes |
|---|---:|---:|---:|
| FastAPI / Debian | 55 | 48 | 0 |
| MySQL / Oracle Linux | 35 | 35 | 2 |
| NGINX / Alpine | 13 | 0 | 0 |
| Total | 103 | 83 | 2 |

Foram eliminados 20 apontamentos, uma redução de
aproximadamente 19,4% no relatório do Trivy.

Os números representam ocorrências por pacote,
não necessariamente vulnerabilidades distintas.

## 5. Correções aplicadas

- Atualização do pip para 26.3.
- Atualização dos pacotes Debian no Dockerfile.
- Criação de Dockerfile específico para o NGINX.
- Atualização dos pacotes Alpine.
- Reconstrução e validação dos containers.
- Preservação do volume e dos dados do MySQL.

## 6. Riscos residuais

### FastAPI

O Trivy reportou 47 ocorrências em componentes
do Debian sem versão corretiva indicada.

Também reportou uma ocorrência em setuptools 70.3.0,
CVE-2025-47273.

A investigação demonstrou que setuptools não estava
instalado como pacote importável no ambiente principal.

O nome aparecia nos metadados internos do pip,
e package_index.py não foi encontrado nas pastas
/usr/local/lib e /usr/lib.

Essas evidências indicam um possível falso positivo,
mas o apontamento foi mantido no relatório.

### MySQL

A imagem oficial mysql:8.4 apresentou 35 ocorrências:

- 33 de severidade alta.
- 2 de severidade crítica.

As ocorrências críticas foram identificadas em
certifi, utilizado pelo MySQL Shell, e na biblioteca
Go incorporada ao binário auxiliar gosu.

Identificadores:
- CVE-2025-68121.
- CVE-2026-144304.

O relatório indicou versões corretivas para os
componentes afetados. Entretanto, não foi encontrada
uma atualização da imagem oficial no momento da consulta.

A imagem foi preservada para evitar modificações
manuais não validadas em componentes do fornecedor.

A possibilidade de exploração desses apontamentos
no contexto da aplicação não foi demonstrada.

## 7. Medidas de mitigação

- Banco sem publicação de portas no host.
- API executada sem privilégios de root.
- Remoção de capacidades Linux da API.
- Sistema de arquivos da API somente para leitura.
- Autenticação nas rotas protegidas.
- Controle de requisições pelo NGINX.
- Limites de recursos e conexões.
- Consultas SQL parametrizadas.
- Privilégios mínimos no banco.

Essas medidas reduzem a exposição, mas não eliminam
automaticamente as vulnerabilidades identificadas.

## 8. Validação posterior

Após as atualizações, os containers foram reconstruídos.

- Configuração NGINX validada.
- Dependências Python compatíveis.
- Health da API e MySQL operacional.
- Auditoria de integridade sem inconsistências.
- Instalação limpa em ambiente isolado aprovada.

## 9. Limitações e conclusão

A auditoria foi realizada durante o desenvolvimento
acadêmico e não constitui certificação independente.

O projeto foi preparado para demonstração local,
não para exposição direta à internet em produção.

Recomenda-se reavaliar periodicamente as imagens
e aplicar atualizações compatíveis disponibilizadas
pelos fornecedores.

A ausência de falhas nos testes realizados não
constitui garantia de invulnerabilidade.

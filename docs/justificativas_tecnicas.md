# Justificativas Técnicas — EduConnect

## 1. Escolha do MySQL

O MySQL foi escolhido por oferecer suporte à modelagem
relacional, integridade referencial, transações,
restrições de integridade e triggers.

O mecanismo InnoDB permite controlar operações
concorrentes e realizar rollback em caso de falhas.

## 2. Entidade associativa

A tabela inscricao resolve o relacionamento muitos
para muitos entre participantes e eventos.

A restrição UNIQUE composta impede que um participante
possua múltiplos registros de inscrição no mesmo evento.

## 3. Utilização de triggers

Os triggers centralizam regras críticas no banco de dados,
reduzindo a dependência exclusiva da aplicação.

Foram implementados quatro triggers para controlar
confirmações, cancelamentos, reativações, exclusões
e alterações indevidas de identificadores.

## 4. Controle de concorrência

A utilização de SELECT FOR UPDATE permite bloquear
registros durante operações críticas.

Essa estratégia evita que duas solicitações concorrentes
confirmem inscrições para uma única vaga disponível.

## 5. Contador de inscrições

O campo confirmados foi mantido na tabela evento para
facilitar consultas de disponibilidade e controle de vagas.

Essa redundância controlada exige sincronização por
triggers e verificação periódica de integridade.

A rota de auditoria compara o contador armazenado
com a quantidade real de inscrições confirmadas.

## 6. Escolha da FastAPI

A FastAPI foi escolhida por permitir a construção de
uma API REST organizada, com validação de dados,
documentação automática e tratamento de exceções.

## 7. Escolha do NGINX

O NGINX foi utilizado como proxy reverso para adicionar
uma camada de proteção antes da aplicação.

Ele controla o volume de requisições, conexões,
tamanho dos corpos HTTP e cabeçalhos de segurança.

## 8. Prevenção de SQL Injection

As consultas utilizam parâmetros separados das
instruções SQL.

Assim, entradas fornecidas pelos usuários são
tratadas como dados, não como comandos SQL.

## 9. Princípio do menor privilégio

A API utiliza um usuário específico do MySQL,
com permissões limitadas às operações necessárias.

A aplicação não possui autorização para modificar
diretamente o contador de inscrições confirmadas.

## 10. Autenticação

As rotas de negócio exigem uma API Key.

A chave particular permanece fora do repositório.
A chave pública fornecida no projeto destina-se
exclusivamente à demonstração acadêmica local.

Esse mecanismo não substitui autenticação individual
e autorização por usuário em ambientes de produção.

## 11. Docker e isolamento

A separação entre MySQL, FastAPI e NGINX permite
organizar responsabilidades e limitar recursos.

O banco de dados não possui porta publicada no host.

A API utiliza um usuário sem privilégios de root
e sistema de arquivos somente para leitura.

## 12. Resiliência

Foram configurados timeouts, limites de conexões,
tratamento de exceções e recuperação de conexões.

Durante uma interrupção controlada do MySQL,
a API retornou HTTP 503 e recuperou o funcionamento
sem precisar reiniciar seus containers.

## 13. Validação experimental

O projeto foi submetido a testes locais de concorrência,
bloqueios, autenticação, entradas inválidas,
indisponibilidade e excesso de requisições.

No teste final, foram enviadas 1000 requisições.

- 75 respostas HTTP 200.
- 925 respostas HTTP 429.
- Nenhum erro HTTP 500.
- Nenhuma falha de conexão.
- Zero inconsistências detectadas na auditoria.

Esses resultados demonstram o funcionamento das
proteções nos cenários avaliados.

## 14. Limitações

Nenhuma API é completamente invulnerável.

O EduConnect foi desenvolvido para avaliação acadêmica
local, utilizando dados fictícios.

Uma implantação em produção exigiria autenticação
individual, HTTPS, gestão de segredos, monitoramento,
auditorias adicionais e testes mais abrangentes.

## 15. Conclusão

As tecnologias e estratégias foram escolhidas com foco
na integridade dos dados, segurança, concorrência,
resiliência e facilidade de reprodução do ambiente.


## 16. Dicionário de dados e justificativas individuais

### 16.1. Entidade PARTICIPANTE

Representa a pessoa cadastrada que pode participar
de um ou mais eventos acadêmicos.

| Atributo | Tipo | Justificativa |
|---|---|---|
| id | BIGINT UNSIGNED | Identificador numérico único, positivo e independente de informações pessoais. |
| nome | VARCHAR(150) | Armazena nomes de comprimento variável, sem desperdício de espaço fixo. |
| email | VARCHAR(254) | Permite armazenar endereços de e-mail e impedir cadastros duplicados por meio de UNIQUE. |
| criado_em | TIMESTAMP | Registra automaticamente o momento de criação do cadastro. |

### 16.2. Entidade EVENTO

Representa uma atividade acadêmica com período,
capacidade e situação de funcionamento definidos.

| Atributo | Tipo | Justificativa |
|---|---|---|
| id | BIGINT UNSIGNED | Identifica unicamente cada evento, independentemente do título. |
| titulo | VARCHAR(200) | Permite nomes de eventos com comprimento variável. |
| inicio | DATETIME | Armazena a data e o horário previstos para início. |
| fim | DATETIME | Armazena a data e o horário previstos para encerramento. |
| capacidade | INT UNSIGNED | Representa uma quantidade inteira de vagas, sem valores negativos. |
| confirmados | INT UNSIGNED | Mantém o contador de inscrições confirmadas para controle concorrente de vagas. |
| situacao | ENUM | Restringe o evento aos quatro estados definidos pelo problema. |
| criado_em | TIMESTAMP | Registra automaticamente o momento de criação do evento. |

### 16.3. Entidade INSCRICAO

Representa a associação entre participantes e eventos,
permitindo armazenar a situação e o histórico temporal
de cada vínculo.

| Atributo | Tipo | Justificativa |
|---|---|---|
| id | BIGINT UNSIGNED | Identifica individualmente cada inscrição e facilita operações da API. |
| participante_id | BIGINT UNSIGNED | Referencia o participante associado, utilizando o mesmo tipo da chave referenciada. |
| evento_id | BIGINT UNSIGNED | Referencia o evento associado, utilizando o mesmo tipo da chave referenciada. |
| situacao | ENUM | Restringe a inscrição aos estados CONFIRMADA e CANCELADA. |
| criado_em | TIMESTAMP | Registra a criação inicial da inscrição. |
| atualizado_em | TIMESTAMP | Registra automaticamente alterações no registro. |

## 17. Cardinalidades e relacionamentos

### Participante e inscrição

Um participante pode possuir zero ou várias inscrições.

Cada inscrição pertence obrigatoriamente a exatamente
um participante.

Cardinalidade: PARTICIPANTE 1:N INSCRICAO.

### Evento e inscrição

Um evento pode possuir zero ou várias inscrições.

Cada inscrição pertence obrigatoriamente a exatamente
um evento.

Cardinalidade: EVENTO 1:N INSCRICAO.

### Participante e evento

Um participante pode participar de vários eventos,
e um evento pode receber vários participantes.

O relacionamento N:N é resolvido pela entidade
associativa INSCRICAO.

A restrição UNIQUE(participante_id, evento_id)
impede duplicidade do vínculo.

Uma inscrição cancelada pode ser reativada,
reutilizando seu identificador original.

## 18. Chaves e restrições

| Restrição | Justificativa |
|---|---|
| PRIMARY KEY | Garante identificação única de cada registro. |
| AUTO_INCREMENT | Gera identificadores automaticamente. |
| FOREIGN KEY | Impede inscrições associadas a participantes ou eventos inexistentes. |
| NOT NULL | Exige o preenchimento dos atributos obrigatórios. |
| UNIQUE(email) | Impede cadastros com e-mail duplicado. |
| UNIQUE(participante_id, evento_id) | Impede múltiplos registros para o mesmo vínculo. |
| ON DELETE RESTRICT | Impede exclusões que comprometam a integridade referencial. |
| ON UPDATE RESTRICT | Impede alterações de chaves referenciadas que comprometam os vínculos. |
| CHECK nome | Exige pelo menos dois caracteres após remover espaços externos. |
| CHECK titulo | Exige pelo menos três caracteres após remover espaços externos. |
| CHECK periodo | Exige que o fim seja posterior ao início. |
| CHECK datas | Restringe os anos ao intervalo de 1000 a 9999. |
| CHECK capacidade | Exige capacidade maior que zero. |
| CHECK confirmados | Impede que o contador ultrapasse a capacidade. |
| DEFAULT confirmados | Inicializa o contador em zero. |
| DEFAULT evento.situacao | Cria eventos inicialmente como PLANEJADO. |
| DEFAULT inscricao.situacao | Define CONFIRMADA como situação inicial padrão. |
| DEFAULT CURRENT_TIMESTAMP | Registra automaticamente a criação dos registros. |
| ON UPDATE CURRENT_TIMESTAMP | Atualiza a marca temporal quando a inscrição é modificada. |

A API complementa essas restrições validando e-mails,
limites de comprimento, campos adicionais e tipos.

A capacidade máxima de 100000 é uma restrição adicional
da API, não um limite equivalente definido no SQL.

A API também exige datas sem informação de fuso horário,
compatíveis com a representação DATETIME adotada.

## 19. Normalização e contador de vagas

As entidades separam os dados de participantes,
eventos e inscrições, evitando a repetição desnecessária
de nomes, e-mails e informações dos eventos.

Cada entidade possui uma chave primária própria.

O atributo confirmados representa uma redundância
controlada, pois seu valor pode ser derivado da
quantidade de inscrições confirmadas.

A decisão de persistir esse contador foi tomada para
permitir atualizações condicionais e atômicas durante
a disputa simultânea por vagas.

A consistência é mantida por triggers, transações,
restrições e privilégios do banco.

A rota de auditoria compara o contador armazenado
com a quantidade efetiva de inscrições confirmadas.

## 20. Justificativa dos índices

### idx_evento_situacao

Auxilia consultas que filtram eventos por situação,
especialmente a busca por eventos abertos.

Seu aproveitamento depende da seletividade e do
plano de execução escolhido pelo MySQL.

### idx_inscricao_evento_situacao

Auxilia consultas por evento e situação da inscrição,
incluindo relatórios de participantes confirmados.

### Índices de unicidade

As chaves primárias e restrições UNIQUE também
fornecem índices para identificação e verificação
de registros duplicados.

## 21. Justificativa dos triggers

| Trigger | Momento | Responsabilidade |
|---|---|---|
| trg_inscricao_insert | AFTER INSERT | Incrementa o contador somente quando a inscrição confirmada foi inserida e o evento possui vagas. |
| trg_inscricao_validar | BEFORE UPDATE | Impede a alteração dos identificadores da inscrição. |
| trg_inscricao_update | AFTER UPDATE | Libera vagas em cancelamentos e controla a reativação de inscrições. |
| trg_inscricao_delete | AFTER DELETE | Libera vagas quando uma inscrição confirmada é efetivamente excluída. |

Os triggers de manutenção do contador são executados
após as operações correspondentes.

Essa estratégia evita incrementar o contador para
inserções ignoradas por restrições de duplicidade.

As atualizações condicionais impedem confirmações
em eventos indisponíveis ou lotados.

O SIGNAL SQLSTATE 45000 interrompe operações
que violam as regras implementadas.

Como as tabelas utilizam InnoDB, as alterações
dos triggers participam da transação correspondente.

## 22. Atomicidade e concorrência

O controle de concorrência combina bloqueios
SELECT FOR UPDATE, transações e atualizações
condicionais no banco de dados.

Nos testes realizados, cinco solicitações disputaram
a última vaga, com apenas uma confirmação.

Também foram simulados:

- Erro de duplicidade durante uma transação.
- Encerramento abrupto antes do COMMIT.
- Bloqueio temporário de registros.
- Alteração concorrente da capacidade do evento.

A auditoria não identificou inconsistências
ao final dos cenários avaliados.

## 23. Escolha do MySQL e InnoDB

O MySQL foi escolhido por atender à modelagem relacional
e oferecer chaves, restrições, índices e triggers.

O InnoDB oferece suporte a transações, recuperação,
integridade referencial e bloqueios de registros.

A utilização de utf8mb4 permite armazenar textos
Unicode, incluindo caracteres da língua portuguesa.

A collation utf8mb4_0900_ai_ci estabelece comparações
insensíveis a maiúsculas, minúsculas e acentos,
inclusive nas verificações de unicidade textual.

## 24. Evidências complementares

Os resultados adicionais de carga sustentada,
atomicidade e recuperação de conexões estão no README.

A análise das vulnerabilidades conhecidas, correções
aplicadas e riscos residuais está documentada em:

[Auditoria de segurança](auditoria_seguranca.md)

O modelo físico completo está disponível em:

[Script SQL](../database/01_schema.sql)


## 25. Precisão temporal

As colunas DATETIME utilizam precisão de segundos
inteiros. A API rejeita frações de segundos para
evitar divergências durante o armazenamento.

Foram aprovados oito testes de validação temporal,
incluindo limites de anos, períodos inválidos,
frações de segundos e informações de fuso horário.

A regressão funcional definitiva também confirmou
a rejeição HTTP 422 para datas com frações de segundos.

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

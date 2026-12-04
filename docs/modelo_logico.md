# Modelo Logico - EduConnect

```mermaid
erDiagram
    PARTICIPANTE ||--o{ INSCRICAO : realiza
    EVENTO ||--o{ INSCRICAO : recebe

    PARTICIPANTE {
        BIGINT_UNSIGNED id PK
        VARCHAR_150 nome
        VARCHAR_254 email UK
        TIMESTAMP criado_em
    }

    EVENTO {
        BIGINT_UNSIGNED id PK
        VARCHAR_200 titulo
        DATETIME inicio
        DATETIME fim
        INT_UNSIGNED capacidade
        INT_UNSIGNED confirmados
        ENUM situacao
        TIMESTAMP criado_em
    }

    INSCRICAO {
        BIGINT_UNSIGNED id PK
        BIGINT_UNSIGNED participante_id FK
        BIGINT_UNSIGNED evento_id FK
        ENUM situacao
        TIMESTAMP criado_em
        TIMESTAMP atualizado_em
    }
```

## Restricoes complementares

- UNIQUE: participante.email
- UNIQUE composto: inscricao(participante_id, evento_id)
- FOREIGN KEY: ON DELETE RESTRICT e ON UPDATE RESTRICT
- CHECK: nome com pelo menos 2 caracteres
- CHECK: titulo com pelo menos 3 caracteres
- CHECK: fim maior que inicio
- CHECK: anos entre 1000 e 9999
- CHECK: capacidade maior que zero
- CHECK: confirmados menor ou igual a capacidade

## Situacoes do evento

PLANEJADO, ABERTO, ENCERRADO e CANCELADO.

## Situacoes da inscricao

CONFIRMADA e CANCELADA.

## Indices

- idx_evento_situacao (situacao)
- idx_inscricao_evento_situacao (evento_id, situacao)

## Triggers

- trg_inscricao_insert: controla novas confirmacoes.
- trg_inscricao_validar: impede alteracao dos identificadores.
- trg_inscricao_update: controla cancelamentos e reativacoes.
- trg_inscricao_delete: libera vagas de inscricoes excluidas.

O banco utiliza InnoDB, transacoes e bloqueios
para preservar a integridade dos registros.

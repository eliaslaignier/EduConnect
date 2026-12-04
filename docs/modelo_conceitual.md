# Modelo Conceitual - EduConnect

```mermaid
erDiagram
    PARTICIPANTE ||--o{ INSCRICAO : realiza
    EVENTO ||--o{ INSCRICAO : recebe
```

O relacionamento entre PARTICIPANTE e EVENTO
e muitos para muitos (N:N).

INSCRICAO representa a entidade associativa.

Cada inscricao pertence obrigatoriamente a
um participante e a um evento.

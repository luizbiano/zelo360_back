# Sprint 01 — Hardening

Importações: pré-validação e transação única, rollback em falha; erros com linha e coluna quando identificáveis. Importações concorrentes serializadas por advisory lock. Cadastros manuais mantêm commit padrão.

Recuperação: limite de 10 solicitações por endereço de origem por hora, hash HMAC da origem, além do intervalo por conta. Em produção validar configuração de proxy confiável.

Instalação: migração 0004 garante perfis antes das permissões. Migração 0008 cria controle de tentativas.

Validação pendente: pytest, build frontend, instalação isolada com volume novo, teste de rollback e limite de recuperação. Não apagar volume de homologação.

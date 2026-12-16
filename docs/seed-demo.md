# Massa de homologação local

Após migrations e inicialização normal, execute no terminal interativo:

    docker compose exec api python -m app.seed.demo_data --confirm-local --price-catalog

Informe uma senha exclusiva para testes (12–128 caracteres). Não use em produção.
Sem --price-catalog, os preços existentes não são alterados. Com a opção, somente serviços ativos do seed original com preço zero recebem valores fictícios.

Contas: demo.admin01@zelo360.example; demo.gestor01–02; demo.atendente01–03; demo.tecnico01–07; demo.estoque01–02 (todos com @zelo360.example). Senha informada na primeira execução. Perfis e permissões existentes são preservados. Nenhum e-mail é enviado.

30 clientes, 60 endereços, 12 fornecedores, 80 produtos, 100 OSs (35 abertas, 50 em avaliação, 15 canceladas). Apenas estados já implementados. Sem estoque físico, orçamentos ou execução fictícia antecipada. Datas retroativas para aging, prioridades e prazos variados.

Transação única, identificadores estáveis, sem exclusão ou reset. Reexecução não duplica registros intactos. Não renomeie marcadores DEMO-OS; registros demo excluídos em cadastros causam rollback em vez de reativação automática. Não é um restaurador de dados editados. Numeração usa sequência oficial. Execute exclusivamente no banco local de testes.

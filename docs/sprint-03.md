# Sprint 03 — Estoque e materiais

## Bloco 01 — Fundação do estoque

- Migration `0016_estoque_foundation`, sobre `0015_os_liberacao`, sem recriar ou preencher tabelas anteriores.
- Almoxarifado com código único; localização com código único dentro do almoxarifado.
- Parametrização por produto (cadastro existente) e almoxarifado, com mínimo obrigatório (zero permitido) e máximo opcional.
- Um produto pode ocupar múltiplas localizações no mesmo almoxarifado. O vínculo inicia com saldo físico e reservado zero.
- Quantidades com três casas decimais; custo médio por produto/almoxarifado com seis casas. Custo separado do preço de venda.
- Saldo disponível = físico - reservado. Restrições no banco impedem valores negativos, reservas superiores ao físico e localização em almoxarifado diferente.
- Nenhum endpoint modifica diretamente quantidade ou custo. Movimentação, custo ponderado e reserva serão executados nos próximos blocos.
- Exclusão lógica com auditoria; vínculos ativos impedem exclusão de cadastro pai. Posições com saldo não podem ser desvinculadas. Produtos parametrizados não podem ser excluídos do catálogo. Códigos de almoxarifados/localizações excluídos permanecem reservados; parâmetros e posições excluídos podem ser recadastrados, recuperando o identificador original.
- A matriz possui módulos Almoxarifados, Localizações, Parâmetros e Saldos. Administrador e gestor administram os cadastros; estoque consulta, inclui e edita; técnico consulta; atendente não tem acesso por padrão. Saldos são exclusivamente de consulta.
- Não existe saldo inicial artificial nesta entrega; os registros existentes não sofrem qualquer atualização. O próximo bloco introduzirá entradas auditáveis e a massa de demonstração operacional.

## Homologação

Após atualizar ambos os repositórios da branch da sprint, executar build/recriação da API e `alembic current` (esperado `0016_estoque_foundation`), testes pytest e build frontend. Criar dois almoxarifados, localizações com códigos iguais em almoxarifados diferentes, parametrizar o mesmo produto nos dois com limites diferentes e vincular uma ou mais localizações a cada parâmetro. Conferir saldos zerados, bloqueios, filtros, permissões e regressão da OS.

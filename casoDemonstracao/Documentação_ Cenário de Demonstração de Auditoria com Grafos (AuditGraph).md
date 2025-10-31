# Documentação: Cenário de Demonstração de Auditoria com Grafos (AuditGraph)

## 1. Cenário de Fraude: "O Fornecedor Fantasma e o Desvio de Recursos"

Este cenário foi criado para demonstrar o poder da visualização de grafos (como proposto pelo **AuditGraph**) na identificação de fraudes complexas que envolvem a interconexão de múltiplas bases de dados.

### 1.1. A História

Uma empresa está sendo auditada devido a um aumento inexplicável nas despesas de "Serviços de Consultoria de TI". O Gerente de Compras, **Sr. Ricardo Silva (ID: EMP007)**, implementou um esquema de desvio de recursos:

1.  **Criação do Fantasma:** Ele cadastrou um fornecedor fictício, a **Tech Solutions Alpha (ID: VEN999)**, utilizando uma conta bancária pessoal (ou de um laranja) **(Conta: 1234567890)**.
2.  **Pagamentos Inflacionados:** O Sr. Ricardo aprova pagamentos recorrentes para a **Tech Solutions Alpha**, mantendo os valores ligeiramente abaixo de um limite de alçada (`R$ 10.000,00`) para evitar a necessidade de aprovação de níveis superiores.
3.  **Encobrimento:** Para mascarar o padrão de recorrência, ele acessa o sistema de aprovação de faturas em **horários não usuais** (entre 23h e 5h) para manipular datas e garantir a aprovação.

A fraude é invisível em relatórios tradicionais, mas a conexão das bases de dados revela o esquema.

## 2. Modelo de Grafo para Descoberta da Fraude

O AuditGraph deve ser capaz de modelar as seguintes entidades (Nós) e relações (Arestas) para expor a fraude:

| Entidade (Nó) | Base de Dados de Origem | Relação (Aresta) | Entidade Conectada (Nó) |
| :--- | :--- | :--- | :--- |
| **FUNCIONÁRIO** | `cadastro_funcionarios.csv` | `POSSUI_CONTA_PESSOAL` | **CONTA_BANCÁRIA** |
| **CONTA_BANCÁRIA** | `cadastro_funcionarios.csv` / `cadastro_fornecedores.csv` | `RECEBE_COMO_BENEFICIÁRIO` | **FORNECEDOR** |
| **FORNECEDOR** | `cadastro_fornecedores.csv` | `RECEBEU_PAGAMENTO_EM` | **TRANSAÇÃO** |
| **TRANSAÇÃO** | `transacoes_pagamento.csv` | `APROVADA_POR` | **FUNCIONÁRIO** |
| **FUNCIONÁRIO** | `cadastro_funcionarios.csv` | `REGISTROU_LOG_DE` | **LOG_DE_ACESSO** |
| **LOG_DE_ACESSO** | `logs_acesso_aprovacao.csv` | `RELACIONADO_A` | **TRANSAÇÃO** (via `related_invoice_id`) |

**A Descoberta:** O grafo mostrará um caminho crítico: **FUNCIONÁRIO (EMP007)** -> **CONTA_BANCÁRIA (1234567890)** -> **FORNECEDOR (VEN999)** -> **TRANSAÇÕES SUSPEITAS** -> **LOGS DE ACESSO NOTURNOS**.

## 3. Estrutura das Bases de Dados Sintéticas

As bases de dados foram geradas com dados sintéticos (cerca de 1000 transações, 100 fornecedores, 20 funcionários e 1500 logs) para simular um ambiente real onde a fraude está "escondida" entre dados legítimos.

### 3.1. `cadastro_funcionarios.csv`

| Campo | Descrição | Ponto de Fraude |
| :--- | :--- | :--- |
| `employee_id` | ID único do funcionário. | **EMP007** (Ricardo Silva) é o fraudador. |
| `employee_name` | Nome do funcionário. | Ricardo Silva. |
| `department` | Departamento. | Compras. |
| `is_approver` | Se possui alçada de aprovação (True/False). | True para o fraudador. |
| `personal_bank_account` | Conta bancária pessoal. | **1234567890** (Chave de conexão 1). |

### 3.2. `cadastro_fornecedores.csv`

| Campo | Descrição | Ponto de Fraude |
| :--- | :--- | :--- |
| `vendor_id` | ID único do fornecedor. | **VEN999** (Tech Solutions Alpha) é o fornecedor fantasma. |
| `vendor_name` | Nome do fornecedor. | Tech Solutions Alpha. |
| `segment` | Segmento de atuação. | Consultoria de TI. |
| `cnpj` | CNPJ do fornecedor. | CNPJ gerado aleatoriamente. |
| `bank_account` | Conta bancária de destino dos pagamentos. | **1234567890** (Chave de conexão 2: mesma conta do EMP007). |

### 3.3. `transacoes_pagamento.csv`

| Campo | Descrição | Ponto de Fraude |
| :--- | :--- | :--- |
| `transaction_id` | ID único da transação. | |
| `date_time` | Data e hora da transação. | |
| `invoice_id` | ID da fatura. | |
| `vendor_id` | Fornecedor pago. | **VEN999** aparece em cerca de 50 transações. |
| `amount` | Valor do pagamento. | Transações para **VEN999** estão entre R$ 8.000,00 e R$ 9.999,99 (abaixo do limite de R$ 10.000,00). |
| `status` | Status da transação. | Aprovado. |
| `approver_employee_id` | Funcionário que aprovou. | Transações para **VEN999** foram aprovadas por **EMP007** (Chave de conexão 3). |

### 3.4. `logs_acesso_aprovacao.csv`

| Campo | Descrição | Ponto de Fraude |
| :--- | :--- | :--- |
| `log_id` | ID único do log. | |
| `date_time` | Data e hora do acesso/ação. | Logs de **EMP007** relacionados a aprovações de faturas (via `related_invoice_id`) ocorreram em **horários noturnos/madrugada** (23h às 5h). |
| `employee_id` | Funcionário que realizou a ação. | Logs fraudulentos estão ligados a **EMP007** (Chave de conexão 4). |
| `action` | Ação realizada (e.g., Aprovação\_Fatura). | |
| `system_module` | Módulo do sistema acessado. | |
| `related_invoice_id` | Fatura relacionada à ação (se aplicável). | Logs fraudulentos apontam para as faturas da **VEN999** (Chave de conexão 5). |

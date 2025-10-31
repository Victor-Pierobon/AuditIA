# AuditIA - Copiloto para Auditores

## Visão Geral
Software funcional de auditoria baseado em IA Generativa com banco de dados de grafos (Neo4j) e análise inteligente via Gemini. Transforma grandes volumes de dados em insights relevantes através de visualização interativa e agentes inteligentes.

## 🚨 Caso de Demonstração: "O Fornecedor Fantasma"
O sistema detecta automaticamente o esquema de fraude do funcionário **Ricardo Silva (EMP007)** que:
- Criou fornecedor fictício **Tech Solutions Alpha (VEN999)**
- Usa sua conta pessoal (1234567890) como beneficiária
- Aprova pagamentos em horários suspeitos (madrugada)
- Mantém valores abaixo de R$ 10.000 para evitar alçadas superiores

## 🚀 Funcionalidades Implementadas
- **Banco de Dados de Grafos**: Neo4j para relacionamentos complexos
- **IA Generativa**: Integração com Google Gemini para análises
- **Upload Real**: Processamento de arquivos CSV
- **API REST**: Backend Flask funcional
- **Interface Responsiva**: Dashboard interativo

## Conceitos Principais

### 🔍 AuditGraph
Ferramenta de visualização que transforma dados relacionais em grafos interativos para descobrir conexões e anomalias ocultas.

### 🤖 Agente Anti-Caos
Agente de IA que garante que todos os dados carregados sejam limpos, padronizados e íntegros.

### 📊 Agente Analista de Risco
Agente de IA que transforma dados em dashboards dinâmicos, insights preditivos e alertas.

## Módulos do Protótipo

### Módulo 1: Dashboard ("Cockpit do Auditor")
- **Descrição**: Tela inicial após o login
- **Componentes**:
  - Barra de navegação superior
  - Seção "Alertas Críticos" com feed de insights
  - Seção "Auditorias Ativas" com cards de progresso
  - Botão principal "Iniciar Nova Auditoria"

### Módulo 2: Ingestão de Dados (Agente Anti-Caos)
- **Descrição**: Interface para upload e validação de dados
- **Componentes**:
  - Área de upload drag-and-drop
  - Barra de progresso de processamento
  - Relatório de validação com estatísticas
  - Botão de confirmação para análise

### Módulo 3: AuditGraph (Tela Principal de Análise)
- **Descrição**: Visualização interativa dos dados como grafo
- **Componentes**:
  - Canvas principal de visualização (70% da tela)
  - Painel de filtros lateral esquerdo
  - Painel de informações contextual
  - Controles de zoom e navegação

### Módulo 4: Painel de Análise (Agente Analista de Risco)
- **Descrição**: Feed de alertas e chatbot integrado
- **Componentes**:
  - Feed de alertas e insights
  - Chatbot copiloto para consultas
  - Abas para alternar entre funcionalidades

## Fluxo de Uso

1. **Login** → Acesso ao Dashboard
2. **Início** → Clique em "Iniciar Nova Auditoria"
3. **Ingestão** → Upload de arquivos de dados
4. **Validação** → Processamento pelo Agente Anti-Caos
5. **Análise** → Visualização no AuditGraph
6. **Descoberta** → Alertas do Agente Analista de Risco
7. **Interação** → Investigação através do grafo interativo
8. **Investigação** → Análise detalhada de padrões

## Dados Simulados

O protótipo simula o processamento de transações financeiras com os seguintes campos:
- `TRX_ID`: Identificador da transação
- `cliente_id`: Identificador do cliente
- `valor_transacao`: Valor da transação
- `tipo_transacao`: PIX, TED, DOC, Câmbio
- `risco_transacao`: Alto, Médio, Baixo
- `status_transacao`: Suspeita, Aprovada, Pendente

## Tecnologias Utilizadas

- **Backend**: Python Flask
- **Banco de Dados**: Neo4j (Grafos)
- **IA**: Google Gemini API
- **Frontend**: HTML5, CSS3, JavaScript
- **Dependências**: neo4j-driver, google-generativeai

## Como Executar

### Instalação Rápida
```bash
python setup.py
```

### Instalação Manual
1. **Instalar dependências**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Configurar Neo4j**:
   - Instalar Neo4j Desktop ou usar Docker:
   ```bash
   docker run -p 7474:7474 -p 7687:7687 -e NEO4J_AUTH=neo4j/password neo4j:latest
   ```

3. **Configurar Gemini**:
   - Obter API key em: https://makersuite.google.com/app/apikey
   - Editar arquivo `.env` com sua chave

4. **Executar aplicação**:
   ```bash
   python app.py
   ```

5. **Acessar**: http://localhost:5000

## Funcionalidades Interativas

### Dashboard
- Visualização de alertas críticos em tempo real
- Cards de auditorias ativas com progresso
- Navegação para nova auditoria

### Ingestão de Dados
- Upload por drag-and-drop ou seleção de arquivos
- Simulação de processamento com barra de progresso
- Relatório de validação com estatísticas

### AuditGraph
- Visualização de nós (clientes e bancos) e arestas (transações)
- Filtros por tipo, risco e status
- Painel de informações contextual
- Destaque de elementos ao clicar

### Painel de Análise
- Feed de alertas com diferentes níveis de risco
- Chatbot para consultas em linguagem natural
- Integração com visualização do grafo

## Responsividade

O protótipo é totalmente responsivo, adaptando-se a diferentes tamanhos de tela:
- Desktop: Layout completo com todos os painéis
- Tablet: Layout adaptado com painéis redimensionados
- Mobile: Layout em coluna única com navegação otimizada

## Funcionalidades Principais

### 🤖 Agente Anti-Caos
- Upload e validação de arquivos CSV
- Limpeza automática de dados
- Detecção de duplicatas e inconsistências

### 📊 Agente Analista de Risco
- Análise de padrões com Gemini
- Detecção de transações suspeitas
- Chat inteligente para consultas

### 🔍 AuditGraph
- Visualização de relacionamentos em grafo
- Consultas Cypher no Neo4j
- Análise de conexões entre entidades

## Estrutura do Projeto
```
prototipoAuditoria/
├── app.py              # Backend Flask
├── requirements.txt    # Dependências Python
├── .env               # Configurações
├── setup.py           # Script de instalação
├── sample_data.csv    # Dados de exemplo
├── templates/
│   └── dashboard.html # Interface principal
└── static/
    ├── app.js         # JavaScript funcional
    └── styles.css     # Estilos
```

## API Endpoints
- `GET /api/alertas` - Lista alertas de risco
- `POST /api/upload` - Upload de dados CSV
- `GET /api/grafo` - Dados do grafo
- `GET /api/cliente/<id>` - Informações do cliente
- `POST /api/analyze` - Análise com IA
- `POST /api/chat` - Chat com agente

## Próximos Passos
1. Visualização 3D do grafo
2. Algoritmos de detecção de anomalias
3. Relatórios exportáveis
4. Integração com mais fontes de dados
5. Dashboard de métricas avançadas
// Dados simulados para o protótipo
const mockData = {
    clients: {
        'CLI_000018': {
            id: 'CLI_000018',
            nome: 'Maria Santos',
            idade: 45,
            genero: 'Feminino',
            cidade: 'São Paulo',
            transactions: ['TRX_00000001', 'TRX_00000015', 'TRX_00000032']
        },
        'CLI_000012': {
            id: 'CLI_000012',
            nome: 'João Silva',
            idade: 52,
            genero: 'Masculino',
            cidade: 'Rio de Janeiro',
            transactions: ['TRX_00000002', 'TRX_00000008', 'TRX_00000014', 'TRX_00000082']
        },
        'CLI_000010': {
            id: 'CLI_000010',
            nome: 'Ana Costa',
            idade: 38,
            genero: 'Feminino',
            cidade: 'Brasília',
            transactions: ['TRX_00000003', 'TRX_00000019', 'TRX_00000083']
        }
    },
    transactions: {
        'TRX_00000082': {
            id: 'TRX_00000082',
            cliente_id: 'CLI_000012',
            valor: 10000,
            moeda: 'USD',
            tipo: 'Câmbio',
            status: 'Suspeita',
            risco: 'Alto',
            data: '2024-01-15',
            local: 'Tokyo'
        },
        'TRX_00000083': {
            id: 'TRX_00000083',
            cliente_id: 'CLI_000010',
            valor: 5000,
            moeda: 'BRL',
            tipo: 'PIX',
            status: 'Pendente',
            risco: 'Médio',
            data: '2024-01-15'
        }
    }
};

// Controle de módulos
function showModule(moduleId) {
    document.querySelectorAll('.module').forEach(module => {
        module.classList.remove('active');
    });
    document.getElementById(moduleId).classList.add('active');
}

// Controle de abas
function showTab(tabId) {
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    document.querySelectorAll('.tab-content').forEach(content => {
        content.classList.remove('active');
    });
    
    event.target.classList.add('active');
    document.getElementById(tabId + 'Tab').classList.add('active');
}

// Seleção de nós no grafo
function selectNode(element) {
    // Remove seleção anterior
    document.querySelectorAll('.node').forEach(node => {
        node.classList.remove('selected');
    });
    
    // Adiciona seleção atual
    element.classList.add('selected');
    
    const nodeId = element.getAttribute('data-id');
    showNodeInfo(nodeId);
}

// Exibir informações do nó
function showNodeInfo(nodeId) {
    const nodeInfo = document.getElementById('nodeInfo');
    const defaultInfo = document.getElementById('defaultInfo');
    const nodeTitle = document.getElementById('nodeTitle');
    const nodeDetails = document.getElementById('nodeDetails');
    const transactionsList = document.getElementById('transactionsList');
    
    defaultInfo.style.display = 'none';
    nodeInfo.style.display = 'block';
    
    if (mockData.clients[nodeId]) {
        const client = mockData.clients[nodeId];
        nodeTitle.textContent = `Cliente: ${client.nome}`;
        
        nodeDetails.innerHTML = `
            <div class="detail-item"><strong>ID:</strong> ${client.id}</div>
            <div class="detail-item"><strong>Idade:</strong> ${client.idade} anos</div>
            <div class="detail-item"><strong>Gênero:</strong> ${client.genero}</div>
            <div class="detail-item"><strong>Cidade:</strong> ${client.cidade}</div>
        `;
        
        // Lista de transações
        let transactionsHtml = '';
        client.transactions.forEach(txId => {
            const tx = mockData.transactions[txId];
            if (tx) {
                transactionsHtml += `
                    <div class="transaction-item">
                        <strong>${tx.id}</strong> - ${tx.tipo}<br>
                        Valor: ${tx.valor} ${tx.moeda} | Status: ${tx.status} | Risco: ${tx.risco}
                    </div>
                `;
            } else {
                transactionsHtml += `
                    <div class="transaction-item">
                        <strong>${txId}</strong> - PIX<br>
                        Valor: R$ 1.500,00 | Status: Aprovada | Risco: Baixo
                    </div>
                `;
            }
        });
        
        transactionsList.innerHTML = transactionsHtml;
    } else if (nodeId === 'BANK_001') {
        nodeTitle.textContent = 'Banco Global Tech';
        nodeDetails.innerHTML = `
            <div class="detail-item"><strong>Código:</strong> 001</div>
            <div class="detail-item"><strong>Tipo:</strong> Banco Múltiplo</div>
            <div class="detail-item"><strong>País:</strong> Brasil</div>
        `;
        transactionsList.innerHTML = '<p>Clique em uma transação para ver detalhes</p>';
    }
}

// Destacar transação específica
function highlightTransaction(transactionId) {
    // Destacar a aresta correspondente
    const edges = document.querySelectorAll('.edge');
    edges.forEach(edge => {
        if (edge.getAttribute('data-transaction') === transactionId) {
            edge.style.strokeWidth = '6';
            edge.style.stroke = '#e74c3c';
            
            // Destacar nós conectados
            if (transactionId === 'TRX_00000082') {
                const clientNode = document.querySelector('[data-id="CLI_000012"]');
                if (clientNode) {
                    selectNode(clientNode);
                }
            }
        }
    });
}

// Event Listeners
document.addEventListener('DOMContentLoaded', function() {
    // Botão iniciar auditoria
    const startAuditBtn = document.getElementById('startAudit');
    if (startAuditBtn) {
        startAuditBtn.addEventListener('click', function() {
            showModule('ingestion');
        });
    }
    
    // Upload de arquivos
    const uploadArea = document.getElementById('uploadArea');
    const fileInput = document.getElementById('fileInput');
    
    if (uploadArea && fileInput) {
        uploadArea.addEventListener('click', function() {
            fileInput.click();
        });
        
        uploadArea.addEventListener('dragover', function(e) {
            e.preventDefault();
            uploadArea.style.borderColor = '#3498db';
            uploadArea.style.background = '#f8f9fa';
        });
        
        uploadArea.addEventListener('dragleave', function(e) {
            e.preventDefault();
            uploadArea.style.borderColor = '#bdc3c7';
            uploadArea.style.background = 'white';
        });
        
        uploadArea.addEventListener('drop', function(e) {
            e.preventDefault();
            uploadArea.style.borderColor = '#bdc3c7';
            uploadArea.style.background = 'white';
            
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                processFiles(files);
            }
        });
        
        fileInput.addEventListener('change', function(e) {
            if (e.target.files.length > 0) {
                processFiles(e.target.files);
            }
        });
    }
    
    // Botão confirmar análise
    const confirmBtn = document.getElementById('confirmAnalysis');
    if (confirmBtn) {
        confirmBtn.addEventListener('click', function() {
            showModule('auditgraph');
        });
    }
    
    // Chat input
    const chatInput = document.querySelector('.chat-input input');
    const chatButton = document.querySelector('.chat-input button');
    
    if (chatInput && chatButton) {
        function sendMessage() {
            const message = chatInput.value.trim();
            if (message) {
                addChatMessage(message, 'user');
                chatInput.value = '';
                
                // Simular resposta do bot
                setTimeout(() => {
                    let botResponse = 'Analisando sua solicitação...';
                    
                    if (message.toLowerCase().includes('suspeita')) {
                        botResponse = 'Encontrei 3 transações suspeitas: TRX_00000082 (Alto risco - 10.000 USD), TRX_00000045 (Médio risco - 25.000 BRL), TRX_00000067 (Alto risco - 50.000 BRL).';
                    } else if (message.toLowerCase().includes('50000') || message.toLowerCase().includes('50.000')) {
                        botResponse = 'Transações acima de R$ 50.000 com status suspeito: TRX_00000067 (Cliente CLI_000015) - R$ 75.000, TRX_00000089 (Cliente CLI_000023) - R$ 120.000.';
                    }
                    
                    addChatMessage(botResponse, 'bot');
                }, 1000);
            }
        }
        
        chatButton.addEventListener('click', sendMessage);
        chatInput.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                sendMessage();
            }
        });
    }
});

// Processar arquivos carregados
function processFiles(files) {
    const uploadSection = document.querySelector('.upload-section');
    const processingSection = document.getElementById('processingSection');
    const validationReport = document.getElementById('validationReport');
    
    uploadSection.style.display = 'none';
    processingSection.style.display = 'block';
    
    // Simular processamento
    let progress = 0;
    const progressFill = document.getElementById('progressFill');
    const processingStatus = document.getElementById('processingStatus');
    
    const statuses = [
        'Validando integridade dos dados...',
        'Detectando duplicatas...',
        'Padronizando formatos...',
        'Aplicando regras de negócio...',
        'Finalizando validação...'
    ];
    
    const interval = setInterval(() => {
        progress += 20;
        progressFill.style.width = progress + '%';
        
        if (progress <= 100) {
            processingStatus.textContent = statuses[Math.floor(progress / 20) - 1] || statuses[4];
        }
        
        if (progress >= 100) {
            clearInterval(interval);
            setTimeout(() => {
                processingSection.style.display = 'none';
                validationReport.style.display = 'block';
            }, 1000);
        }
    }, 800);
}

// Adicionar mensagem ao chat
function addChatMessage(message, sender) {
    const chatMessages = document.querySelector('.chat-messages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${sender}-message`;
    
    if (sender === 'bot') {
        messageDiv.innerHTML = `
            <i class="fas fa-robot"></i>
            <p>${message}</p>
        `;
    } else {
        messageDiv.innerHTML = `
            <p>${message}</p>
            <i class="fas fa-user"></i>
        `;
        messageDiv.style.flexDirection = 'row-reverse';
        messageDiv.style.textAlign = 'right';
    }
    
    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}
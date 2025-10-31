// Carregar alertas do backend
async function loadAlertas() {
    try {
        const response = await fetch('/api/alertas');
        const alertas = await response.json();
        
        const alertsList = document.getElementById('alertsList');
        alertsList.innerHTML = '';
        
        alertas.forEach(alerta => {
            const alertDiv = document.createElement('div');
            alertDiv.className = `alert-item ${alerta['t.risco'].toLowerCase()}-risk`;
            alertDiv.innerHTML = `
                <div class="alert-icon"><i class="fas fa-exclamation-triangle"></i></div>
                <div class="alert-content">
                    <strong>Risco ${alerta['t.risco']}</strong>
                    <p>Transação ${alerta['t.id']} - Cliente ${alerta['c.nome']} - ${alerta['t.valor']} ${alerta['t.moeda']}</p>
                    <span class="alert-time">Status: ${alerta['t.status']}</span>
                </div>
            `;
            alertsList.appendChild(alertDiv);
        });
    } catch (error) {
        console.error('Erro ao carregar alertas:', error);
        document.getElementById('alertsList').innerHTML = '<p>Erro ao carregar alertas</p>';
    }
}

// Upload de arquivos
function setupUpload() {
    const uploadArea = document.getElementById('uploadArea');
    const fileInput = document.getElementById('fileInput');
    
    uploadArea.addEventListener('click', () => fileInput.click());
    
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.style.borderColor = '#3498db';
    });
    
    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.style.borderColor = '#ddd';
        const files = e.dataTransfer.files;
        if (files.length > 0) uploadFile(files[0]);
    });
    
    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) uploadFile(e.target.files[0]);
    });
}

async function uploadFile(file) {
    const formData = new FormData();
    formData.append('file', file);
    
    const uploadStatus = document.getElementById('uploadStatus');
    const statusText = document.getElementById('statusText');
    const progressFill = document.getElementById('progressFill');
    
    uploadStatus.style.display = 'block';
    
    try {
        const response = await fetch('/api/upload', {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        
        if (result.success) {
            statusText.innerHTML = `
                <strong>Sucesso!</strong><br>
                ${result.transacoes_carregadas} transações carregadas<br>
                ${result.inconsistencias_corrigidas} inconsistências corrigidas<br>
                ${result.duplicatas_removidas} duplicatas removidas
            `;
            progressFill.style.width = '100%';
            
            // Recarregar alertas
            setTimeout(() => {
                loadAlertas();
                closeModal('uploadModal');
            }, 2000);
        } else {
            statusText.textContent = `Erro: ${result.error}`;
        }
    } catch (error) {
        statusText.textContent = `Erro: ${error.message}`;
    }
}

// Chat com IA
async function sendChatMessage() {
    const input = document.getElementById('chatInput');
    const messages = document.getElementById('chatMessages');
    const message = input.value.trim();
    
    if (!message) return;
    
    // Adicionar mensagem do usuário
    const userMsg = document.createElement('div');
    userMsg.className = 'message user-message';
    userMsg.innerHTML = `<p>${message}</p><i class="fas fa-user"></i>`;
    messages.appendChild(userMsg);
    
    input.value = '';
    
    try {
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({mensagem: message})
        });
        
        const result = await response.json();
        
        // Adicionar resposta do bot
        const botMsg = document.createElement('div');
        botMsg.className = 'message bot-message';
        botMsg.innerHTML = `<i class="fas fa-robot"></i><p>${result.resposta}</p>`;
        messages.appendChild(botMsg);
        
        messages.scrollTop = messages.scrollHeight;
    } catch (error) {
        console.error('Erro no chat:', error);
    }
}

// Análise com IA
async function runAIAnalysis() {
    const modal = document.getElementById('analysisModal');
    const content = document.getElementById('analysisContent');
    
    modal.style.display = 'block';
    content.innerHTML = '<div class="loading">Analisando dados com Gemini...</div>';
    
    try {
        const response = await fetch('/api/analyze', {method: 'POST'});
        const result = await response.json();
        
        if (result.error) {
            content.innerHTML = `<p>Erro na análise: ${result.error}</p>`;
            return;
        }
        
        content.innerHTML = `
            <div class="analysis-result">
                <h3>Análise Gemini</h3>
                <div class="analysis-stats">
                    <span class="stat">Padrões: ${result.patterns_count || 0}</span>
                    <span class="stat">Alto Risco: ${result.high_risk_alerts || 0}</span>
                </div>
                <div class="analysis-text">
                    ${result.analysis ? result.analysis.replace(/\n/g, '<br>') : 'Análise não disponível'}
                </div>
            </div>
        `;
    } catch (error) {
        content.innerHTML = `<p>Erro na análise: ${error.message}</p>`;
    }
}

// Visualização do Grafo com D3.js
async function loadGraphVisualization() {
    const container = document.getElementById('graphContent');
    container.innerHTML = '<div class="loading">Carregando grafo...</div>';
    
    try {
        const response = await fetch('/api/grafo');
        const data = await response.json();
        
        if (data.error) {
            container.innerHTML = `<p>Erro: ${data.error}</p>`;
            return;
        }
        
        createD3Graph(container, data);
        
    } catch (error) {
        container.innerHTML = `<p>Erro ao carregar grafo: ${error.message}</p>`;
    }
}

function createD3Graph(container, data) {
    container.innerHTML = '';
    
    const width = 1000;
    const height = 450;
    
    // Preparar dados
    const nodes = data.nodes.map(d => ({...d, id: d.id, name: d.nome}));
    const links = data.edges.filter(d => d.risco === 'Alto' || d.valor > 10000).slice(0, 20).map(d => ({
        source: d.source,
        target: 'BANCO_CENTRAL',
        value: d.valor,
        risk: d.risco,
        id: d.id
    }));
    
    nodes.push({id: 'BANCO_CENTRAL', name: 'Sistema Bancário', tipo: 'banco'});
    
    const svg = d3.select(container)
        .append('svg')
        .attr('width', width)
        .attr('height', height)
        .style('background', '#f8f9fa')
        .style('border-radius', '8px');
    
    const simulation = d3.forceSimulation(nodes)
        .force('link', d3.forceLink(links).id(d => d.id).distance(150))
        .force('charge', d3.forceManyBody().strength(-300))
        .force('center', d3.forceCenter(width / 2, height / 2))
        .force('collision', d3.forceCollide().radius(40));
    
    const link = svg.append('g')
        .selectAll('line')
        .data(links)
        .enter().append('line')
        .attr('stroke-width', d => d.risk === 'Alto' ? 4 : 2)
        .attr('stroke', d => d.risk === 'Alto' ? '#e74c3c' : d.risk === 'Médio' ? '#f39c12' : '#27ae60')
        .attr('opacity', 0.7);
    
    const node = svg.append('g')
        .selectAll('circle')
        .data(nodes)
        .enter().append('circle')
        .attr('r', d => d.tipo === 'banco' ? 30 : 20)
        .attr('fill', d => d.tipo === 'banco' ? '#27ae60' : '#3498db')
        .attr('stroke', d => d.tipo === 'banco' ? '#229954' : '#2980b9')
        .attr('stroke-width', 2)
        .style('cursor', 'pointer')
        .call(d3.drag()
            .on('start', dragstarted)
            .on('drag', dragged)
            .on('end', dragended))
        .on('click', function(event, d) {
            alert(`${d.name}\nID: ${d.id}`);
        });
    
    const label = svg.append('g')
        .selectAll('text')
        .data(nodes)
        .enter().append('text')
        .text(d => d.name.split(' ')[0])
        .attr('font-size', 11)
        .attr('font-weight', 'bold')
        .attr('text-anchor', 'middle')
        .attr('dy', 4)
        .attr('fill', 'white')
        .style('pointer-events', 'none');
    
    node.append('title')
        .text(d => `${d.name}\nID: ${d.id}`);
    
    link.append('title')
        .text(d => `Transação: ${d.id}\nValor: R$ ${d.value.toFixed(2)}\nRisco: ${d.risk}`);
    
    simulation.on('tick', () => {
        link
            .attr('x1', d => d.source.x)
            .attr('y1', d => d.source.y)
            .attr('x2', d => d.target.x)
            .attr('y2', d => d.target.y);
        
        node
            .attr('cx', d => d.x)
            .attr('cy', d => d.y);
        
        label
            .attr('x', d => d.x)
            .attr('y', d => d.y);
    });
    
    function dragstarted(event, d) {
        if (!event.active) simulation.alphaTarget(0.3).restart();
        d.fx = d.x;
        d.fy = d.y;
    }
    
    function dragged(event, d) {
        d.fx = event.x;
        d.fy = event.y;
    }
    
    function dragended(event, d) {
        if (!event.active) simulation.alphaTarget(0);
        d.fx = null;
        d.fy = null;
    }
    
    // Legenda
    const legend = d3.select(container)
        .append('div')
        .attr('class', 'graph-legend');
    
    const legendData = [
        {color: '#3498db', label: 'Clientes'},
        {color: '#27ae60', label: 'Sistema Bancário'},
        {color: '#e74c3c', label: 'Alto Risco'},
        {color: '#f39c12', label: 'Médio Risco'}
    ];
    
    legend.selectAll('.legend-item')
        .data(legendData)
        .enter()
        .append('div')
        .attr('class', 'legend-item')
        .html(d => `<div class="legend-color" style="background: ${d.color};"></div> ${d.label}`);
}

// Modais
function openModal(modalId) {
    document.getElementById(modalId).style.display = 'block';
}

function closeModal(modalId) {
    document.getElementById(modalId).style.display = 'none';
}

// Event listeners
document.addEventListener('DOMContentLoaded', function() {
    loadAlertas();
    setupUpload();
    
    document.getElementById('startAudit').addEventListener('click', () => openModal('uploadModal'));
    document.getElementById('analyzeBtn').addEventListener('click', runAIAnalysis);
    
    // Adicionar event listener para o botão de visualizar grafo se existir
    const viewGraphBtn = document.getElementById('viewGraph');
    if (viewGraphBtn) {
        viewGraphBtn.addEventListener('click', showGraphView);
    }
    document.getElementById('sendChat').addEventListener('click', sendChatMessage);
    document.getElementById('chatInput').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') sendChatMessage();
    });
    
    // Fechar modais
    document.querySelectorAll('.close').forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.target.closest('.modal').style.display = 'none';
        });
    });
    
    window.addEventListener('click', (e) => {
        if (e.target.classList.contains('modal')) {
            e.target.style.display = 'none';
        }
    });
});
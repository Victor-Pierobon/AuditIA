// Carregar alertas do backend
async function loadAlertas() {
    try {
        const response = await fetch('/api/alertas');
        const alertas = await response.json();
        
        const alertsSection = document.querySelector('.alerts-section');
        if (!alertsSection) return;
        
        // Limpar alertas existentes (manter apenas o cabeçalho)
        const existingAlerts = alertsSection.querySelectorAll('.alert-item');
        existingAlerts.forEach(alert => alert.remove());
        
        if (alertas.length === 0) {
            const noAlerts = document.createElement('div');
            noAlerts.className = 'alert-item';
            noAlerts.innerHTML = '<p>Nenhum alerta crítico no momento</p>';
            alertsSection.appendChild(noAlerts);
            return;
        }
        
        alertas.forEach(alerta => {
            const alertDiv = document.createElement('div');
            alertDiv.className = `alert-item high-risk`;
            alertDiv.innerHTML = `
                <div class="alert-icon"><i class="fas fa-exclamation-triangle"></i></div>
                <div class="alert-content">
                    <strong>${alerta.tipo || 'FRAUDE DETECTADA'}</strong>
                    <p>${alerta.funcionario} → ${alerta.fornecedor} (R$ ${alerta.valor_total?.toLocaleString() || 'N/A'})</p>
                    <span class="alert-time">${alerta.recomendacao || 'Ação imediata necessária'}</span>
                </div>
            `;
            alertsSection.appendChild(alertDiv);
        });
    } catch (error) {
        console.error('Erro ao carregar alertas:', error);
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


function createD3Graph(container, data, options = {}) {
    container.innerHTML = '';
    
    if (!data.nodes || data.nodes.length === 0) {
        container.innerHTML = '<p>Nenhum dado de grafo disponível</p>';
        return;
    }
    
    const width = options.width || 1200;
    const height = options.height || 700;
    
    // Preparar dados
    const nodes = data.nodes.map(d => ({
        id: d.id,
        name: d.label || d.nome || d.id,
        type: d.type || d.tipo || 'unknown',
        risco: d.risco || 'baixo',
        ...d
    }));
    
    const links = data.edges ? data.edges.map(d => ({
        source: d.from || d.source,
        target: d.to || d.target,
        label: d.label || '',
        type: d.type || 'connection',
        risco: d.risco || 'baixo',
        ...d
    })) : [];
    
    // Criar SVG com zoom
    const svg = d3.select(container)
        .append('svg')
        .attr('width', width)
        .attr('height', height)
        .style('background', 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)')
        .style('border-radius', '10px')
        .style('border', '2px solid #ddd');
    
    const g = svg.append('g');
    
    // Zoom behavior
    const zoom = d3.zoom()
        .scaleExtent([0.1, 4])
        .on('zoom', (event) => {
            g.attr('transform', event.transform);
        });
    
    svg.call(zoom);
    
    // Forças da simulação
    const simulation = d3.forceSimulation(nodes)
        .force('link', d3.forceLink(links).id(d => d.id).distance(d => {
            if (d.risco === 'critico') return 100;
            return 150;
        }))
        .force('charge', d3.forceManyBody().strength(-400))
        .force('center', d3.forceCenter(width / 2, height / 2))
        .force('collision', d3.forceCollide().radius(50));
    
    // Arestas
    const link = g.append('g')
        .selectAll('line')
        .data(links)
        .enter().append('line')
        .attr('stroke-width', d => d.risco === 'critico' ? 4 : 2)
        .attr('stroke', d => {
            if (d.risco === 'critico') return '#e74c3c';
            if (d.type === 'approval') return '#f39c12';
            if (d.type === 'payment') return '#9b59b6';
            return '#95a5a6';
        })
        .attr('opacity', 0.8)
        .style('cursor', 'pointer')
        .on('mouseover', function(event, d) {
            d3.select(this).attr('stroke-width', 6);
            showTooltip(event, `${d.label}<br>Tipo: ${d.type}`);
        })
        .on('mouseout', function(event, d) {
            d3.select(this).attr('stroke-width', d.risco === 'critico' ? 4 : 2);
            hideTooltip();
        });
    
    // Nós
    const node = g.append('g')
        .selectAll('g')
        .data(nodes)
        .enter().append('g')
        .style('cursor', 'pointer')
        .call(d3.drag()
            .on('start', dragstarted)
            .on('drag', dragged)
            .on('end', dragended))
        .on('click', function(event, d) {
            showNodeDetails(d);
        })
        .on('mouseover', function(event, d) {
            d3.select(this).select('circle').attr('r', d => getNodeRadius(d) + 5);
            showTooltip(event, `${d.name}<br>Tipo: ${d.type}<br>Risco: ${d.risco}`);
        })
        .on('mouseout', function(event, d) {
            d3.select(this).select('circle').attr('r', d => getNodeRadius(d));
            hideTooltip();
        });
    
    // Círculos dos nós
    node.append('circle')
        .attr('r', getNodeRadius)
        .attr('fill', getNodeColor)
        .attr('stroke', d => d.risco === 'critico' ? '#c0392b' : '#2c3e50')
        .attr('stroke-width', d => d.risco === 'critico' ? 3 : 2);
    
    // Labels dos nós
    node.append('text')
        .text(d => {
            const name = d.name || d.id;
            if (name.length > 12) return name.substring(0, 10) + '...';
            return name;
        })
        .attr('font-size', 11)
        .attr('font-weight', 'bold')
        .attr('text-anchor', 'middle')
        .attr('dy', 4)
        .attr('fill', 'white')
        .style('pointer-events', 'none')
        .style('text-shadow', '1px 1px 2px rgba(0,0,0,0.7)');
    
    // Simulação
    simulation.on('tick', () => {
        link
            .attr('x1', d => d.source.x)
            .attr('y1', d => d.source.y)
            .attr('x2', d => d.target.x)
            .attr('y2', d => d.target.y);
        
        node.attr('transform', d => `translate(${d.x},${d.y})`);
    });
    
    // Funções auxiliares
    function getNodeRadius(d) {
        if (d.type === 'conta_bancaria') return 20;
        if (d.risco === 'critico') return 30;
        return 25;
    }
    
    function getNodeColor(d) {
        if (d.risco === 'critico') {
            if (d.type === 'funcionario_fraudador') return '#e74c3c';
            if (d.type === 'fornecedor_fantasma') return '#e67e22';
            if (d.type === 'conta_bancaria') return '#8e44ad';
        }
        if (d.type === 'funcionario') return '#3498db';
        if (d.type === 'fornecedor') return '#2ecc71';
        if (d.type === 'conta_bancaria') return '#9b59b6';
        return '#95a5a6';
    }
    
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
    
    // Tooltip
    const tooltip = d3.select('body').append('div')
        .attr('class', 'graph-tooltip')
        .style('opacity', 0)
        .style('position', 'absolute')
        .style('background', 'rgba(0,0,0,0.8)')
        .style('color', 'white')
        .style('padding', '8px')
        .style('border-radius', '4px')
        .style('font-size', '12px')
        .style('pointer-events', 'none')
        .style('z-index', '1000');
    
    function showTooltip(event, html) {
        tooltip.transition().duration(200).style('opacity', .9);
        tooltip.html(html)
            .style('left', (event.pageX + 10) + 'px')
            .style('top', (event.pageY - 28) + 'px');
    }
    
    function hideTooltip() {
        tooltip.transition().duration(500).style('opacity', 0);
    }
    
    function showNodeDetails(d) {
        let details = `<strong>${d.name}</strong><br>`;
        details += `Tipo: ${d.type}<br>`;
        details += `Risco: ${d.risco}<br>`;
        if (d.departamento) details += `Departamento: ${d.departamento}<br>`;
        if (d.segmento) details += `Segmento: ${d.segmento}<br>`;
        if (d.conta_pessoal) details += `Conta: ${d.conta_pessoal}<br>`;
        
        alert(details.replace(/<br>/g, '\n'));
    }
    
    // Legenda
    const legend = svg.append('g')
        .attr('transform', 'translate(20, 20)');
    
    const legendData = [
        {color: '#e74c3c', label: 'Fraudador', type: 'critico'},
        {color: '#3498db', label: 'Funcionário', type: 'normal'},
        {color: '#2ecc71', label: 'Fornecedor', type: 'normal'},
        {color: '#9b59b6', label: 'Conta Bancária', type: 'normal'}
    ];
    
    const legendItem = legend.selectAll('.legend-item')
        .data(legendData)
        .enter().append('g')
        .attr('class', 'legend-item')
        .attr('transform', (d, i) => `translate(0, ${i * 25})`);
    
    legendItem.append('circle')
        .attr('r', 8)
        .attr('fill', d => d.color)
        .attr('stroke', '#2c3e50')
        .attr('stroke-width', 1);
    
    legendItem.append('text')
        .attr('x', 15)
        .attr('y', 4)
        .text(d => d.label)
        .style('font-size', '12px')
        .style('fill', 'white')
        .style('font-weight', 'bold')
        .style('text-shadow', '1px 1px 2px rgba(0,0,0,0.7)');
    
    // Controles de zoom
    const controls = svg.append('g')
        .attr('transform', `translate(${width - 100}, 20)`);
    
    controls.append('rect')
        .attr('width', 80)
        .attr('height', 80)
        .attr('fill', 'rgba(255,255,255,0.1)')
        .attr('stroke', 'white')
        .attr('rx', 5);
    
    const zoomIn = controls.append('g')
        .attr('transform', 'translate(10, 10)')
        .style('cursor', 'pointer')
        .on('click', () => svg.transition().call(zoom.scaleBy, 1.5));
    
    zoomIn.append('rect')
        .attr('width', 25)
        .attr('height', 25)
        .attr('fill', 'rgba(255,255,255,0.2)')
        .attr('stroke', 'white')
        .attr('rx', 3);
    
    zoomIn.append('text')
        .attr('x', 12.5)
        .attr('y', 17)
        .text('+')
        .attr('text-anchor', 'middle')
        .attr('fill', 'white')
        .attr('font-size', '16px')
        .attr('font-weight', 'bold');
    
    const zoomOut = controls.append('g')
        .attr('transform', 'translate(45, 10)')
        .style('cursor', 'pointer')
        .on('click', () => svg.transition().call(zoom.scaleBy, 0.7));
    
    zoomOut.append('rect')
        .attr('width', 25)
        .attr('height', 25)
        .attr('fill', 'rgba(255,255,255,0.2)')
        .attr('stroke', 'white')
        .attr('rx', 3);
    
    zoomOut.append('text')
        .attr('x', 12.5)
        .attr('y', 17)
        .text('-')
        .attr('text-anchor', 'middle')
        .attr('fill', 'white')
        .attr('font-size', '16px')
        .attr('font-weight', 'bold');
    
    const resetZoom = controls.append('g')
        .attr('transform', 'translate(10, 45)')
        .style('cursor', 'pointer')
        .on('click', () => svg.transition().call(zoom.transform, d3.zoomIdentity));
    
    resetZoom.append('rect')
        .attr('width', 60)
        .attr('height', 25)
        .attr('fill', 'rgba(255,255,255,0.2)')
        .attr('stroke', 'white')
        .attr('rx', 3);
    
    resetZoom.append('text')
        .attr('x', 30)
        .attr('y', 17)
        .text('Reset')
        .attr('text-anchor', 'middle')
        .attr('fill', 'white')
        .attr('font-size', '12px')
        .attr('font-weight', 'bold');
}

// Modais
function openModal(modalId) {
    document.getElementById(modalId).style.display = 'block';
}

function closeModal(modalId) {
    document.getElementById(modalId).style.display = 'none';
}

// Função para mostrar grafo em modal
function showGraphModal(type = 'fraud') {
    const modal = document.createElement('div');
    modal.style.cssText = `
        position: fixed; top: 0; left: 0; width: 100%; height: 100%;
        background: rgba(0,0,0,0.9); z-index: 1000; display: flex;
        align-items: center; justify-content: center;
    `;
    
    const content = document.createElement('div');
    content.style.cssText = `
        background: #2c3e50; padding: 20px; border-radius: 15px;
        width: 95%; max-width: 1400px; height: 90%; position: relative;
        box-shadow: 0 20px 40px rgba(0,0,0,0.3);
    `;
    
    const header = document.createElement('div');
    header.style.cssText = 'display: flex; justify-content: space-between; align-items: center; margin-bottom: 15px;';
    
    const title = document.createElement('h2');
    title.textContent = type === 'complete' ? 'Grafo Completo - Todas as Relações' : 'Grafo de Fraude Detectada';
    title.style.cssText = 'margin: 0; color: white; font-size: 1.5em;';
    
    const controls = document.createElement('div');
    controls.style.cssText = 'display: flex; gap: 10px;';
    
    const toggleBtn = document.createElement('button');
    toggleBtn.innerHTML = type === 'complete' ? '🔍 Apenas Fraude' : '🌐 Grafo Completo';
    toggleBtn.style.cssText = `
        background: #3498db; color: white; border: none; padding: 8px 16px;
        border-radius: 5px; cursor: pointer; font-size: 14px;
    `;
    toggleBtn.onclick = () => {
        document.body.removeChild(modal);
        showGraphModal(type === 'complete' ? 'fraud' : 'complete');
    };
    
    const closeBtn = document.createElement('button');
    closeBtn.innerHTML = '×';
    closeBtn.style.cssText = `
        background: #e74c3c; color: white; border: none;
        width: 35px; height: 35px; border-radius: 50%;
        cursor: pointer; font-size: 20px; font-weight: bold;
    `;
    closeBtn.onclick = () => document.body.removeChild(modal);
    
    controls.appendChild(toggleBtn);
    controls.appendChild(closeBtn);
    header.appendChild(title);
    header.appendChild(controls);
    
    const graphContainer = document.createElement('div');
    graphContainer.id = 'modalGraphContent';
    graphContainer.style.cssText = 'width: 100%; height: calc(100% - 80px); border-radius: 10px; overflow: hidden;';
    
    content.appendChild(header);
    content.appendChild(graphContainer);
    modal.appendChild(content);
    document.body.appendChild(modal);
    
    // Carregar grafo no modal
    loadGraphInContainer(graphContainer, type);
}

async function loadGraphInContainer(container, type = 'fraud') {
    container.innerHTML = '<div style="text-align: center; padding: 50px; color: white;">Carregando grafo...</div>';
    
    try {
        const url = type === 'complete' ? '/api/grafo?type=complete' : '/api/grafo?type=fraud';
        const response = await fetch(url);
        const data = await response.json();
        
        if (data.error) {
            container.innerHTML = `<p style="color: white;">Erro: ${data.error}</p>`;
            return;
        }
        
        const options = {
            width: container.offsetWidth || 1200,
            height: container.offsetHeight || 600
        };
        
        createD3Graph(container, data, options);
        
        // Mostrar estatísticas se disponíveis
        if (data.stats) {
            const statsDiv = document.createElement('div');
            statsDiv.style.cssText = `
                position: absolute; top: 120px; left: 20px;
                background: rgba(0,0,0,0.7); color: white; padding: 10px;
                border-radius: 5px; font-size: 12px;
            `;
            statsDiv.innerHTML = `
                <strong>Estatísticas:</strong><br>
                Funcionários: ${data.stats.total_funcionarios}<br>
                Fornecedores: ${data.stats.total_fornecedores}<br>
                Transações: ${data.stats.total_transacoes}<br>
                Suspeitos: ${data.stats.funcionarios_suspeitos + data.stats.fornecedores_suspeitos}
            `;
            container.appendChild(statsDiv);
        }
        
    } catch (error) {
        container.innerHTML = `<p style="color: white;">Erro: ${error.message}</p>`;
    }
}

// Event listeners
document.addEventListener('DOMContentLoaded', function() {
    loadAlertas();
    
    // Recarregar alertas a cada 30 segundos
    setInterval(loadAlertas, 30000);
    
    // Event listeners seguros
    const startAuditBtn = document.getElementById('startAudit');
    if (startAuditBtn) {
        startAuditBtn.addEventListener('click', () => {
            alert('Demonstração: Dados já carregados automaticamente!');
            loadAlertas();
        });
    }
    
    // Adicionar botões para visualizar grafo
    setTimeout(() => {
        const alertsSection = document.querySelector('.alerts-section');
        if (alertsSection && !document.getElementById('viewGraphBtn')) {
            const buttonContainer = document.createElement('div');
            buttonContainer.style.cssText = 'margin-top: 10px; display: flex; gap: 5px;';
            
            const fraudBtn = document.createElement('button');
            fraudBtn.id = 'viewGraphBtn';
            fraudBtn.className = 'btn-primary';
            fraudBtn.innerHTML = '<i class="fas fa-exclamation-triangle"></i> Grafo Fraude';
            fraudBtn.style.cssText = 'flex: 1; font-size: 12px;';
            fraudBtn.onclick = () => showGraphModal('fraud');
            
            const completeBtn = document.createElement('button');
            completeBtn.className = 'btn-primary';
            completeBtn.innerHTML = '<i class="fas fa-project-diagram"></i> Grafo Completo';
            completeBtn.style.cssText = 'flex: 1; font-size: 12px; background: #27ae60;';
            completeBtn.onclick = () => showGraphModal('complete');
            
            buttonContainer.appendChild(fraudBtn);
            buttonContainer.appendChild(completeBtn);
            alertsSection.appendChild(buttonContainer);
        }
    }, 2000);
});
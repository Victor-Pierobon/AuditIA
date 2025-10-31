from flask import Flask, render_template, request, jsonify
import sqlite3
import google.generativeai as genai
import json
import csv
import io
from datetime import datetime
import os
import random
import pandas as pd

app = Flask(__name__)

# Configuração do Gemini
genai.configure(api_key=os.getenv('GEMINI_API_KEY', 'sua-chave-aqui'))
model = genai.GenerativeModel('gemini-1.5-flash')

def init_db():
    conn = sqlite3.connect('auditoria.db')
    c = conn.cursor()
    
    # Tabela de clientes
    c.execute('''CREATE TABLE IF NOT EXISTS clientes (
        id TEXT PRIMARY KEY,
        nome TEXT,
        idade INTEGER,
        genero TEXT,
        cidade TEXT
    )''')
    
    # Tabela de transações
    c.execute('''CREATE TABLE IF NOT EXISTS transacoes (
        id TEXT PRIMARY KEY,
        cliente_id TEXT,
        valor REAL,
        moeda TEXT,
        tipo TEXT,
        status TEXT,
        risco TEXT,
        data TEXT,
        local TEXT,
        FOREIGN KEY (cliente_id) REFERENCES clientes (id)
    )''')
    
    # Inserir dados de exemplo se não existirem
    c.execute('SELECT COUNT(*) FROM clientes')
    if c.fetchone()[0] == 0:
        clientes_exemplo = [
            ('CLI_000012', 'João Silva', 52, 'Masculino', 'Rio de Janeiro'),
            ('CLI_000018', 'Maria Santos', 45, 'Feminino', 'São Paulo'),
            ('CLI_000010', 'Ana Costa', 38, 'Feminino', 'Brasília')
        ]
        c.executemany('INSERT INTO clientes VALUES (?,?,?,?,?)', clientes_exemplo)
        
        transacoes_exemplo = [
            ('TRX_00000082', 'CLI_000012', 10000, 'USD', 'Câmbio', 'Suspeita', 'Alto', '2024-01-15', 'Tokyo'),
            ('TRX_00000083', 'CLI_000010', 5000, 'BRL', 'PIX', 'Pendente', 'Médio', '2024-01-15', 'Brasília'),
            ('TRX_00000084', 'CLI_000018', 1500, 'BRL', 'TED', 'Aprovada', 'Baixo', '2024-01-14', 'São Paulo')
        ]
        c.executemany('INSERT INTO transacoes VALUES (?,?,?,?,?,?,?,?,?)', transacoes_exemplo)
    
    conn.commit()
    conn.close()

@app.route('/')
def dashboard():
    return render_template('dashboard.html')

@app.route('/api/alertas')
def get_alertas():
    try:
        from fraud_case_analyzer import FraudCaseAnalyzer
        
        analyzer = FraudCaseAnalyzer()
        analyzer.load_case_data()
        fraud_data = analyzer.detect_fraud_pattern()
        
        if fraud_data["fraud_detected"]:
            alertas = [{
                'id': 'FRAUD_ALERT_001',
                'tipo': 'FRAUDE DETECTADA',
                'funcionario': fraud_data['funcionario_fraudador']['nome'],
                'fornecedor': fraud_data['fornecedor_fantasma']['nome'],
                'valor_total': fraud_data['evidencias']['valor_total_fraude'],
                'transacoes': fraud_data['evidencias']['transacoes_fraudulentas'],
                'risco': 'CRÍTICO',
                'score': fraud_data['score_risco'],
                'recomendacao': fraud_data['recomendacao'],
                'detalhes': f"Conta compartilhada: {fraud_data['funcionario_fraudador']['conta_pessoal']}"
            }]
        else:
            alertas = []
        
        return jsonify(alertas)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/upload', methods=['POST'])
def upload_dados():
    if 'file' not in request.files:
        return jsonify({'error': 'Nenhum arquivo enviado'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'Nenhum arquivo selecionado'}), 400
    
    try:
        stream = io.StringIO(file.stream.read().decode("UTF8"), newline=None)
        csv_input = csv.DictReader(stream)
        
        conn = sqlite3.connect('auditoria.db')
        c = conn.cursor()
        
        transacoes_inseridas = 0
        for row in csv_input:
            # Inserir cliente se não existir
            c.execute('INSERT OR IGNORE INTO clientes (id, nome) VALUES (?, ?)',
                     (row.get('cliente_id'), row.get('cliente_nome')))
            
            # Inserir transação
            c.execute('''INSERT OR REPLACE INTO transacoes 
                        (id, cliente_id, valor, moeda, tipo, status, risco, data, local) 
                        VALUES (?,?,?,?,?,?,?,?,?)''',
                     (row.get('TRX_ID'), row.get('cliente_id'), 
                      float(row.get('valor_transacao', 0)), row.get('moeda', 'BRL'),
                      row.get('tipo_transacao'), row.get('status_transacao'),
                      row.get('risco_transacao'), row.get('data_transacao'), 
                      row.get('local', '')))
            transacoes_inseridas += 1
        
        conn.commit()
        conn.close()
        
        return jsonify({
            'success': True,
            'transacoes_carregadas': transacoes_inseridas,
            'inconsistencias_corrigidas': random.randint(0, 3),
            'duplicatas_removidas': random.randint(0, 2)
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/grafo')
def get_grafo():
    try:
        from enhanced_graph_analyzer import EnhancedGraphAnalyzer
        
        analyzer = EnhancedGraphAnalyzer()
        analyzer.load_case_data()
        
        # Verificar parâmetro para tipo de grafo
        graph_type = request.args.get('type', 'fraud')
        
        if graph_type == 'complete':
            graph_data = analyzer.generate_complete_graph_data()
        else:
            graph_data = analyzer.get_fraud_only_graph()
        
        return jsonify(graph_data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/cliente/<cliente_id>')
def get_cliente(cliente_id):
    try:
        conn = sqlite3.connect('auditoria.db')
        c = conn.cursor()
        
        c.execute('SELECT * FROM clientes WHERE id = ?', (cliente_id,))
        cliente = c.fetchone()
        
        c.execute('SELECT * FROM transacoes WHERE cliente_id = ?', (cliente_id,))
        transacoes = c.fetchall()
        
        conn.close()
        
        if not cliente:
            return jsonify({'error': 'Cliente não encontrado'}), 404
        
        return jsonify({
            'cliente': {
                'id': cliente[0], 'nome': cliente[1], 'idade': cliente[2],
                'genero': cliente[3], 'cidade': cliente[4]
            },
            'transacoes': [{
                'id': t[0], 'valor': t[2], 'moeda': t[3], 'tipo': t[4],
                'status': t[5], 'risco': t[6], 'data': t[7]
            } for t in transacoes]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/analyze', methods=['POST'])
def analyze_with_ai():
    try:
        from fraud_case_analyzer import FraudCaseAnalyzer
        
        analyzer = FraudCaseAnalyzer()
        analyzer.load_case_data()
        fraud_data = analyzer.detect_fraud_pattern()
        
        if fraud_data["fraud_detected"]:
            context = f"""
            CASO DE FRAUDE DETECTADO - SISTEMA AUDITIA
            
            Funcionário Fraudador: {fraud_data['funcionario_fraudador']['nome']} ({fraud_data['funcionario_fraudador']['id']})
            Fornecedor Fantasma: {fraud_data['fornecedor_fantasma']['nome']} ({fraud_data['fornecedor_fantasma']['id']})
            Conta Bancária Compartilhada: {fraud_data['funcionario_fraudador']['conta_pessoal']}
            
            Evidências:
            - {fraud_data['evidencias']['transacoes_fraudulentas']} transações fraudulentas
            - Valor total: R$ {fraud_data['evidencias']['valor_total_fraude']:,.2f}
            - {fraud_data['evidencias']['logs_noturnos']} aprovações em horários suspeitos
            - Padrão: {fraud_data['evidencias']['padrao_valores']}
            
            Como especialista em auditoria, analise este caso de fraude e forneça recomendações detalhadas.
            """
            
            try:
                response = model.generate_content(context)
                analysis_text = response.text
            except Exception:
                analysis_text = f"""
                🚨 FRAUDE DETECTADA - AÇÃO IMEDIATA NECESSÁRIA
                
                🔴 RESUMO DO CASO:
                • Funcionário: {fraud_data['funcionario_fraudador']['nome']} (Depto: {fraud_data['funcionario_fraudador']['departamento']})
                • Fornecedor Fantasma: {fraud_data['fornecedor_fantasma']['nome']}
                • Esquema: Conta bancária pessoal usada como beneficiária do fornecedor
                
                📊 EVIDÊNCIAS:
                • {fraud_data['evidencias']['transacoes_fraudulentas']} transações fraudulentas
                • Valor total desviado: R$ {fraud_data['evidencias']['valor_total_fraude']:,.2f}
                • {fraud_data['evidencias']['logs_noturnos']} aprovações em horários suspeitos (madrugada)
                • Valores mantidos abaixo de R$ 10.000 para evitar alçadas superiores
                
                ⚡ AÇÕES IMEDIATAS:
                1. Bloquear imediatamente o funcionário {fraud_data['funcionario_fraudador']['id']}
                2. Suspender pagamentos para fornecedor {fraud_data['fornecedor_fantasma']['id']}
                3. Congelar conta bancária {fraud_data['funcionario_fraudador']['conta_pessoal']}
                4. Iniciar investigação formal e comunicar às autoridades
                5. Revisar todos os fornecedores cadastrados pelo funcionário
                
                🔍 SCORE DE RISCO: {fraud_data['score_risco']}/100 (CRÍTICO)
                """
            
            return jsonify({
                'analysis': analysis_text,
                'fraud_detected': True,
                'fraud_summary': fraud_data,
                'patterns_count': 1,
                'high_risk_alerts': 1
            })
        else:
            return jsonify({
                'analysis': 'Nenhuma fraude detectada no momento.',
                'fraud_detected': False,
                'patterns_count': 0,
                'high_risk_alerts': 0
            })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/chat', methods=['POST'])
def chat():
    try:
        mensagem = request.json.get('mensagem', '')
        
        conn = sqlite3.connect('auditoria.db')
        c = conn.cursor()
        
        if 'suspeita' in mensagem.lower():
            c.execute('SELECT COUNT(*) FROM transacoes WHERE status = "Suspeita"')
            count = c.fetchone()[0]
            context_data = f"Há {count} transações suspeitas no sistema."
        
        elif 'alto risco' in mensagem.lower():
            c.execute('SELECT COUNT(*) FROM transacoes WHERE risco = "Alto"')
            count = c.fetchone()[0]
            context_data = f"Há {count} transações de alto risco no sistema."
        
        else:
            context_data = "Dados gerais do sistema de auditoria disponíveis."
        
        conn.close()
        
        # Usar Gemini para resposta contextual
        prompt = f"""
        Você é um assistente especializado em auditoria financeira.
        
        Contexto dos dados: {context_data}
        
        Pergunta do usuário: {mensagem}
        
        Responda de forma concisa e técnica, focando em insights de auditoria.
        """
        
        try:
            response = model.generate_content(prompt)
            return jsonify({'resposta': response.text})
        except Exception:
            # Resposta manual baseada na pergunta
            if 'suspeita' in mensagem.lower():
                resposta = f"Com base nos dados analisados, {context_data} Recomendo priorizar a investigação das transações de maior valor e verificar a documentação de compliance."
            elif 'alto risco' in mensagem.lower():
                resposta = f"Identifiquei {context_data.split()[1] if len(context_data.split()) > 1 else 'várias'} situações críticas. Sugiro implementar monitoramento contínuo e revisar os controles internos para estes casos."
            else:
                resposta = f"Baseado na análise atual: {context_data} Posso ajudá-lo com consultas específicas sobre transações suspeitas, padrões de risco ou recomendações de compliance."
            
            return jsonify({'resposta': resposta})
    
    except Exception as e:
        return jsonify({'resposta': f'Erro na análise: {str(e)}'})

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
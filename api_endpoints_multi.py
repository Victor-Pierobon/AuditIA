@app.route('/api/cross-analysis/<cliente_id>')
def cross_analysis(cliente_id):
    """Análise cruzada completa de um cliente"""
    try:
        analyzer = MultiDatabaseAnalyzer()
        analyzer.load_databases()
        
        result = analyzer.cross_reference_analysis(cliente_id)
        patterns = analyzer.detect_complex_patterns()
        
        # Filtrar padrões relacionados ao cliente
        client_patterns = [p for p in patterns if p['cliente_id'] == cliente_id]
        
        return jsonify({
            'cliente_analysis': result,
            'patterns_detected': client_patterns,
            'recommendations': generate_recommendations(result, client_patterns)
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/network-analysis')
def network_analysis():
    """Análise de rede para detectar clusters suspeitos"""
    try:
        transacoes_df = pd.read_csv('enhanced_sample_data.csv')
        
        # Detectar triangulações
        triangulations = []
        clients = transacoes_df['cliente_id'].unique()
        
        for client_a in clients:
            # Encontrar quem A transferiu para
            transfers_from_a = transacoes_df[transacoes_df['cliente_id'] == client_a]
            
            for _, transfer in transfers_from_a.iterrows():
                beneficiary_b = transfer['beneficiario_nome']
                
                # Verificar se B transferiu para alguém
                transfers_from_b = transacoes_df[transacoes_df['cliente_nome'] == beneficiary_b]
                
                for _, transfer_b in transfers_from_b.iterrows():
                    beneficiary_c = transfer_b['beneficiario_nome']
                    
                    # Verificar se C transferiu de volta para A
                    back_to_a = transacoes_df[
                        (transacoes_df['cliente_nome'] == beneficiary_c) & 
                        (transacoes_df['beneficiario_nome'] == transfer['cliente_nome'])
                    ]
                    
                    if not back_to_a.empty:
                        triangulations.append({
                            'pattern': 'TRIANGULATION',
                            'participants': [client_a, beneficiary_b, beneficiary_c],
                            'total_value': transfer['valor_transacao'] + transfer_b['valor_transacao'] + back_to_a.iloc[0]['valor_transacao'],
                            'risk_level': 'ALTO'
                        })
        
        return jsonify({
            'triangulations': triangulations,
            'network_stats': {
                'total_clients': len(clients),
                'suspicious_patterns': len(triangulations)
            }
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/compliance-dashboard')
def compliance_dashboard():
    """Dashboard consolidado de compliance"""
    try:
        compliance_df = pd.read_csv('compliance_alerts.csv')
        listas_df = pd.read_csv('listas_restritivas.csv')
        kyc_df = pd.read_csv('clientes_kyc.csv')
        
        # Estatísticas gerais
        stats = {
            'alertas_ativos': len(compliance_df[compliance_df['status_alerta'] == 'Ativo']),
            'alertas_criticos': len(compliance_df[compliance_df['status_alerta'] == 'Crítico']),
            'clientes_pep': len(kyc_df[kyc_df['pep'] == True]),
            'entidades_sancionadas': len(listas_df[listas_df['status_ativo'] == True]),
            'score_medio_risco': compliance_df['score_risco'].mean()
        }
        
        # Top alertas por tipo
        alertas_por_tipo = compliance_df.groupby('tipo_alerta').size().to_dict()
        
        # Clientes de maior risco
        high_risk_clients = compliance_df[
            compliance_df['score_risco'] > 80
        ].merge(kyc_df, on='cliente_id')[['cliente_id', 'nome_completo', 'score_risco', 'tipo_alerta']]
        
        return jsonify({
            'statistics': stats,
            'alerts_by_type': alertas_por_tipo,
            'high_risk_clients': high_risk_clients.to_dict('records')
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def generate_recommendations(analysis, patterns):
    """Gera recomendações baseadas na análise"""
    recommendations = []
    
    if analysis['score_risco_final'] > 80:
        recommendations.append("AÇÃO IMEDIATA: Bloquear transações e iniciar investigação")
    
    if analysis['em_lista_restritiva']:
        recommendations.append("CRÍTICO: Cliente em lista restritiva - Reportar às autoridades")
    
    if analysis['alertas_ativos'] > 2:
        recommendations.append("MONITORAMENTO: Múltiplos alertas ativos - Revisão de compliance")
    
    for pattern in patterns:
        if pattern['tipo'] == 'PEP_SUSPEITO':
            recommendations.append("PEP: Verificar declaração de bens e origem dos recursos")
        elif pattern['tipo'] == 'INCOMPATIBILIDADE_RENDA':
            recommendations.append("RENDA: Solicitar comprovação de origem dos recursos")
    
    return recommendations
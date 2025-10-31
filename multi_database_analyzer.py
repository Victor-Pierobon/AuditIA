import pandas as pd
import json
from datetime import datetime

class MultiDatabaseAnalyzer:
    def __init__(self):
        self.transacoes = None
        self.clientes_kyc = None
        self.compliance_alerts = None
        self.listas_restritivas = None
        self.dados_comportamentais = None
    
    def load_databases(self):
        """Carrega todas as bases de dados"""
        self.transacoes = pd.read_csv('enhanced_sample_data.csv')
        self.clientes_kyc = pd.read_csv('clientes_kyc.csv')
        self.compliance_alerts = pd.read_csv('compliance_alerts.csv')
        self.listas_restritivas = pd.read_csv('listas_restritivas.csv')
        self.dados_comportamentais = pd.read_csv('dados_comportamentais.csv')
    
    def cross_reference_analysis(self, cliente_id):
        """Análise cruzada de um cliente específico"""
        
        # 1. Dados transacionais
        transacoes_cliente = self.transacoes[self.transacoes['cliente_id'] == cliente_id]
        
        # 2. Dados KYC
        kyc_cliente = self.clientes_kyc[self.clientes_kyc['cliente_id'] == cliente_id]
        
        # 3. Alertas de compliance
        alertas_cliente = self.compliance_alerts[self.compliance_alerts['cliente_id'] == cliente_id]
        
        # 4. Verificação em listas restritivas
        if not kyc_cliente.empty:
            cpf_cnpj = kyc_cliente.iloc[0]['cpf_cnpj']
            nome = kyc_cliente.iloc[0]['nome_completo']
            
            lista_cpf = self.listas_restritivas[self.listas_restritivas['cpf_cnpj'] == cpf_cnpj]
            lista_nome = self.listas_restritivas[self.listas_restritivas['nome_entidade'].str.contains(nome.split()[0], na=False)]
        
        # 5. Dados comportamentais
        comportamento_cliente = self.dados_comportamentais[self.dados_comportamentais['cliente_id'] == cliente_id]
        
        return {
            'cliente_id': cliente_id,
            'transacoes': len(transacoes_cliente),
            'valor_total': transacoes_cliente['valor_transacao'].sum() if not transacoes_cliente.empty else 0,
            'alertas_ativos': len(alertas_cliente[alertas_cliente['status_alerta'] == 'Ativo']),
            'em_lista_restritiva': not lista_cpf.empty or not lista_nome.empty,
            'acessos_suspeitos': len(comportamento_cliente[comportamento_cliente['tipo_evento'].str.contains('Suspeito|Atípico', na=False)]),
            'score_risco_final': self.calculate_risk_score(transacoes_cliente, kyc_cliente, alertas_cliente, comportamento_cliente)
        }
    
    def calculate_risk_score(self, transacoes, kyc, alertas, comportamento):
        """Calcula score de risco baseado em múltiplas fontes"""
        score = 0
        
        # Transações suspeitas
        if not transacoes.empty:
            suspeitas = len(transacoes[transacoes['status_transacao'] == 'Suspeita'])
            score += suspeitas * 15
        
        # KYC
        if not kyc.empty and kyc.iloc[0]['pep']:
            score += 25
        
        # Alertas ativos
        if not alertas.empty:
            score += len(alertas[alertas['status_alerta'] == 'Ativo']) * 20
        
        # Comportamento suspeito
        if not comportamento.empty:
            suspeitos = len(comportamento[comportamento['tipo_evento'].str.contains('Suspeito|Atípico', na=False)])
            score += suspeitos * 10
        
        return min(score, 100)  # Máximo 100
    
    def detect_complex_patterns(self):
        """Detecta padrões complexos cruzando bases"""
        patterns = []
        
        # Padrão 1: PEP com transações suspeitas
        peps = self.clientes_kyc[self.clientes_kyc['pep'] == True]['cliente_id']
        for pep_id in peps:
            transacoes_pep = self.transacoes[
                (self.transacoes['cliente_id'] == pep_id) & 
                (self.transacoes['status_transacao'] == 'Suspeita')
            ]
            if not transacoes_pep.empty:
                patterns.append({
                    'tipo': 'PEP_SUSPEITO',
                    'cliente_id': pep_id,
                    'detalhes': f'{len(transacoes_pep)} transações suspeitas'
                })
        
        # Padrão 2: Incompatibilidade renda vs transações
        for _, cliente in self.clientes_kyc.iterrows():
            transacoes_cliente = self.transacoes[self.transacoes['cliente_id'] == cliente['cliente_id']]
            if not transacoes_cliente.empty:
                total_movimentado = transacoes_cliente['valor_transacao'].sum()
                renda_anual = cliente['renda_declarada']
                
                if total_movimentado > renda_anual * 2:  # Movimentou mais que 2x a renda
                    patterns.append({
                        'tipo': 'INCOMPATIBILIDADE_RENDA',
                        'cliente_id': cliente['cliente_id'],
                        'detalhes': f'Movimentou R${total_movimentado:,.2f} vs renda R${renda_anual:,.2f}'
                    })
        
        return patterns

# Exemplo de uso
analyzer = MultiDatabaseAnalyzer()
print("Sistema de análise multi-base configurado")
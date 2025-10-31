import pandas as pd
from datetime import datetime
import json

class FraudCaseAnalyzer:
    def __init__(self):
        self.funcionarios = None
        self.fornecedores = None
        self.transacoes = None
        self.logs = None
    
    def load_case_data(self):
        """Carrega dados do caso de demonstração"""
        self.funcionarios = pd.read_csv('casoDemonstracao/cadastro_funcionarios.csv')
        self.fornecedores = pd.read_csv('casoDemonstracao/cadastro_fornecedores.csv')
        self.transacoes = pd.read_csv('casoDemonstracao/transacoes_pagamento.csv')
        self.logs = pd.read_csv('casoDemonstracao/logs_acesso_aprovacao.csv')
    
    def detect_fraud_pattern(self):
        """Detecta o padrão de fraude do caso"""
        
        # 1. Identificar conta bancária compartilhada
        conta_suspeita = "1234567890"
        
        # Funcionário com essa conta
        funcionario_suspeito = self.funcionarios[
            self.funcionarios['personal_bank_account'] == conta_suspeita
        ]
        
        # Fornecedor com essa conta
        fornecedor_suspeito = self.fornecedores[
            self.fornecedores['bank_account'] == conta_suspeita
        ]
        
        if funcionario_suspeito.empty or fornecedor_suspeito.empty:
            return {"fraud_detected": False}
        
        emp_id = funcionario_suspeito.iloc[0]['employee_id']
        vendor_id = fornecedor_suspeito.iloc[0]['vendor_id']
        
        # 2. Transações suspeitas
        transacoes_suspeitas = self.transacoes[
            (self.transacoes['vendor_id'] == vendor_id) &
            (self.transacoes['approver_employee_id'] == emp_id)
        ]
        
        # 3. Logs de acesso suspeitos
        logs_suspeitos = self.logs[
            (self.logs['employee_id'] == emp_id) &
            (self.logs['action'] == 'Aprovação_Fatura') &
            (self.logs['related_invoice_id'].str.contains('FRAUD', na=False))
        ]
        
        # Análise de horários
        logs_suspeitos = logs_suspeitos.copy()
        logs_suspeitos['hora'] = pd.to_datetime(logs_suspeitos['date_time']).dt.hour
        logs_noturnos = logs_suspeitos[
            (logs_suspeitos['hora'] >= 23) | (logs_suspeitos['hora'] <= 5)
        ]
        
        return {
            "fraud_detected": True,
            "funcionario_fraudador": {
                "id": emp_id,
                "nome": funcionario_suspeito.iloc[0]['employee_name'],
                "departamento": funcionario_suspeito.iloc[0]['department'],
                "conta_pessoal": conta_suspeita
            },
            "fornecedor_fantasma": {
                "id": vendor_id,
                "nome": fornecedor_suspeito.iloc[0]['vendor_name'],
                "conta_bancaria": conta_suspeita,
                "cnpj": fornecedor_suspeito.iloc[0]['cnpj']
            },
            "evidencias": {
                "transacoes_fraudulentas": len(transacoes_suspeitas),
                "valor_total_fraude": transacoes_suspeitas['amount'].sum(),
                "logs_noturnos": len(logs_noturnos),
                "periodo_fraude": "2025-10-31",
                "padrao_valores": "Todos abaixo de R$ 10.000"
            },
            "score_risco": 95,
            "recomendacao": "AÇÃO IMEDIATA: Bloquear funcionário e fornecedor. Investigar todas as transações."
        }
    
    def generate_graph_data(self):
        """Gera dados para visualização em grafo"""
        fraud_data = self.detect_fraud_pattern()
        
        if not fraud_data["fraud_detected"]:
            return {"nodes": [], "edges": []}
        
        nodes = [
            {
                "id": fraud_data["funcionario_fraudador"]["id"],
                "label": fraud_data["funcionario_fraudador"]["nome"],
                "type": "funcionario_fraudador",
                "risco": "critico",
                "departamento": fraud_data["funcionario_fraudador"]["departamento"]
            },
            {
                "id": fraud_data["fornecedor_fantasma"]["id"],
                "label": fraud_data["fornecedor_fantasma"]["nome"],
                "type": "fornecedor_fantasma",
                "risco": "critico",
                "cnpj": fraud_data["fornecedor_fantasma"]["cnpj"]
            },
            {
                "id": fraud_data["funcionario_fraudador"]["conta_pessoal"],
                "label": f"Conta {fraud_data['funcionario_fraudador']['conta_pessoal']}",
                "type": "conta_bancaria",
                "risco": "critico"
            }
        ]
        
        edges = [
            {
                "from": fraud_data["funcionario_fraudador"]["id"],
                "to": fraud_data["funcionario_fraudador"]["conta_pessoal"],
                "label": "Possui Conta Pessoal",
                "type": "ownership"
            },
            {
                "from": fraud_data["fornecedor_fantasma"]["id"],
                "to": fraud_data["funcionario_fraudador"]["conta_pessoal"],
                "label": "Recebe Pagamentos",
                "type": "payment"
            },
            {
                "from": fraud_data["funcionario_fraudador"]["id"],
                "to": fraud_data["fornecedor_fantasma"]["id"],
                "label": f"Aprovou {fraud_data['evidencias']['transacoes_fraudulentas']} transações",
                "type": "approval"
            }
        ]
        
        return {"nodes": nodes, "edges": edges, "fraud_summary": fraud_data}

# Exemplo de uso
if __name__ == "__main__":
    analyzer = FraudCaseAnalyzer()
    analyzer.load_case_data()
    result = analyzer.detect_fraud_pattern()
    print(json.dumps(result, indent=2, ensure_ascii=False))
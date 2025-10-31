import pandas as pd
from fraud_case_analyzer import FraudCaseAnalyzer

class EnhancedGraphAnalyzer(FraudCaseAnalyzer):
    def __init__(self):
        super().__init__()
    
    def generate_complete_graph_data(self):
        """Gera dados completos do grafo com todas as relações"""
        
        nodes = []
        edges = []
        
        # 1. Nós de Funcionários
        for _, funcionario in self.funcionarios.iterrows():
            is_fraudster = funcionario['personal_bank_account'] == "1234567890"
            nodes.append({
                "id": funcionario['employee_id'],
                "label": funcionario['employee_name'],
                "type": "funcionario_fraudador" if is_fraudster else "funcionario",
                "risco": "critico" if is_fraudster else "baixo",
                "departamento": funcionario['department'],
                "conta_pessoal": funcionario['personal_bank_account']
            })
        
        # 2. Nós de Fornecedores
        for _, fornecedor in self.fornecedores.iterrows():
            is_phantom = fornecedor['vendor_id'] == "VEN999"
            nodes.append({
                "id": fornecedor['vendor_id'],
                "label": fornecedor['vendor_name'],
                "type": "fornecedor_fantasma" if is_phantom else "fornecedor",
                "risco": "critico" if is_phantom else "baixo",
                "segmento": fornecedor['segment'],
                "conta_bancaria": fornecedor['bank_account']
            })
        
        # 3. Nós de Contas Bancárias (únicas)
        contas_unicas = set()
        for _, funcionario in self.funcionarios.iterrows():
            contas_unicas.add(funcionario['personal_bank_account'])
        for _, fornecedor in self.fornecedores.iterrows():
            contas_unicas.add(fornecedor['bank_account'])
        
        for conta in contas_unicas:
            is_suspicious = conta == "1234567890"
            nodes.append({
                "id": f"CONTA_{conta}",
                "label": f"Conta {conta[:8]}...",
                "type": "conta_bancaria",
                "risco": "critico" if is_suspicious else "baixo",
                "numero_conta": conta
            })
        
        # 4. Arestas - Funcionário possui conta
        for _, funcionario in self.funcionarios.iterrows():
            edges.append({
                "from": funcionario['employee_id'],
                "to": f"CONTA_{funcionario['personal_bank_account']}",
                "label": "Possui Conta",
                "type": "ownership",
                "risco": "critico" if funcionario['personal_bank_account'] == "1234567890" else "baixo"
            })
        
        # 5. Arestas - Fornecedor recebe em conta
        for _, fornecedor in self.fornecedores.iterrows():
            edges.append({
                "from": f"CONTA_{fornecedor['bank_account']}",
                "to": fornecedor['vendor_id'],
                "label": "Recebe Pagamentos",
                "type": "payment",
                "risco": "critico" if fornecedor['bank_account'] == "1234567890" else "baixo"
            })
        
        # 6. Arestas - Aprovações de transações
        transacoes_sample = self.transacoes.sample(min(100, len(self.transacoes)))
        for _, transacao in transacoes_sample.iterrows():
            is_fraud = "FRAUD" in str(transacao['invoice_id'])
            edges.append({
                "from": transacao['approver_employee_id'],
                "to": transacao['vendor_id'],
                "label": f"Aprovou R$ {transacao['amount']:,.0f}",
                "type": "approval",
                "risco": "critico" if is_fraud else "baixo",
                "valor": transacao['amount'],
                "data": transacao['date_time']
            })
        
        return {
            "nodes": nodes,
            "edges": edges,
            "stats": {
                "total_funcionarios": len(self.funcionarios),
                "total_fornecedores": len(self.fornecedores),
                "total_transacoes": len(self.transacoes),
                "funcionarios_suspeitos": len([f for _, f in self.funcionarios.iterrows() if f['personal_bank_account'] == "1234567890"]),
                "fornecedores_suspeitos": len([f for _, f in self.fornecedores.iterrows() if f['bank_account'] == "1234567890"])
            }
        }
    
    def get_fraud_only_graph(self):
        """Retorna apenas os nós e arestas relacionados à fraude"""
        fraud_data = self.detect_fraud_pattern()
        
        if not fraud_data["fraud_detected"]:
            return {"nodes": [], "edges": []}
        
        return self.generate_graph_data()
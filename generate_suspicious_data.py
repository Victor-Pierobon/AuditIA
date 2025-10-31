import csv
import random
from datetime import datetime, timedelta

def generate_suspicious_patterns():
    """Gera padrões suspeitos para análise de grafos"""
    
    transactions = []
    trx_id = 1
    
    # 1. LAVAGEM CIRCULAR
    circular_clients = [
        ("CLI_C01", "Empresa Alpha", "ACC_C01"),
        ("CLI_C02", "Empresa Beta", "ACC_C02"), 
        ("CLI_C03", "Empresa Gamma", "ACC_C03")
    ]
    
    base_value = 500000
    for i in range(3):
        current = circular_clients[i]
        next_client = circular_clients[(i + 1) % 3]
        
        transactions.append({
            'TRX_ID': f'TRX_{trx_id:05d}',
            'cliente_id': current[0],
            'cliente_nome': current[1],
            'conta_origem': current[2],
            'conta_destino': next_client[2],
            'beneficiario_nome': next_client[1],
            'valor_transacao': base_value - (i * 10000),
            'tipo_transacao': 'TED',
            'status_transacao': 'Suspeita',
            'risco_transacao': 'Alto'
        })
        trx_id += 1
    
    # 2. ESTRUTURAÇÃO (SMURFING)
    smurf_base = datetime(2024, 1, 15, 14, 0, 0)
    for i in range(8):
        transactions.append({
            'TRX_ID': f'TRX_{trx_id:05d}',
            'cliente_id': 'CLI_SMURF',
            'cliente_nome': 'Estruturador Silva',
            'conta_origem': 'ACC_SMURF',
            'conta_destino': f'ACC_DEST_{i:02d}',
            'beneficiario_nome': f'Beneficiario_{i:02d}',
            'valor_transacao': random.randint(8000, 9900),
            'tipo_transacao': 'PIX',
            'status_transacao': 'Suspeita',
            'risco_transacao': 'Alto',
            'data_transacao': (smurf_base + timedelta(minutes=i*3)).strftime('%Y-%m-%d'),
            'hora_transacao': (smurf_base + timedelta(minutes=i*3)).strftime('%H:%M:%S')
        })
        trx_id += 1
    
    # 3. CONCENTRAÇÃO SUSPEITA
    collectors = ['Coletor_A', 'Coletor_B', 'Coletor_C']
    for collector in collectors:
        for i in range(5):
            transactions.append({
                'TRX_ID': f'TRX_{trx_id:05d}',
                'cliente_id': f'CLI_FEED_{collector}_{i:02d}',
                'cliente_nome': f'Alimentador_{collector}_{i:02d}',
                'conta_origem': f'ACC_FEED_{collector}_{i:02d}',
                'conta_destino': f'ACC_{collector}',
                'beneficiario_nome': collector,
                'valor_transacao': random.randint(15000, 25000),
                'tipo_transacao': random.choice(['PIX', 'TED', 'DOC']),
                'status_transacao': 'Suspeita',
                'risco_transacao': 'Alto'
            })
            trx_id += 1
    
    return transactions

# Gerar e salvar
suspicious_data = generate_suspicious_patterns()
print(f"Gerados {len(suspicious_data)} padrões suspeitos")
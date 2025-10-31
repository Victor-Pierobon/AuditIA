import sqlite3
import random
from datetime import datetime, timedelta

def create_demo_database():
    conn = sqlite3.connect('auditoria.db')
    c = conn.cursor()
    
    # Limpar tabelas existentes
    c.execute('DROP TABLE IF EXISTS transacoes')
    c.execute('DROP TABLE IF EXISTS clientes')
    
    # Criar tabelas
    c.execute('''CREATE TABLE clientes (
        id TEXT PRIMARY KEY,
        nome TEXT,
        idade INTEGER,
        genero TEXT,
        cidade TEXT,
        cpf TEXT,
        renda REAL
    )''')
    
    c.execute('''CREATE TABLE transacoes (
        id TEXT PRIMARY KEY,
        cliente_id TEXT,
        valor REAL,
        moeda TEXT,
        tipo TEXT,
        status TEXT,
        risco TEXT,
        data TEXT,
        local TEXT,
        banco_destino TEXT,
        FOREIGN KEY (cliente_id) REFERENCES clientes (id)
    )''')
    
    # Dados de clientes
    clientes = [
        ('CLI_000001', 'João Silva', 52, 'Masculino', 'Rio de Janeiro', '123.456.789-01', 15000),
        ('CLI_000002', 'Maria Santos', 45, 'Feminino', 'São Paulo', '234.567.890-12', 8500),
        ('CLI_000003', 'Ana Costa', 38, 'Feminino', 'Brasília', '345.678.901-23', 12000),
        ('CLI_000004', 'Carlos Oliveira', 29, 'Masculino', 'Belo Horizonte', '456.789.012-34', 6500),
        ('CLI_000005', 'Fernanda Lima', 41, 'Feminino', 'Porto Alegre', '567.890.123-45', 18000),
        ('CLI_000006', 'Roberto Santos', 35, 'Masculino', 'Salvador', '678.901.234-56', 9200),
        ('CLI_000007', 'Patricia Rocha', 48, 'Feminino', 'Fortaleza', '789.012.345-67', 11500),
        ('CLI_000008', 'Eduardo Mendes', 33, 'Masculino', 'Curitiba', '890.123.456-78', 7800),
        ('CLI_000009', 'Juliana Alves', 27, 'Feminino', 'Recife', '901.234.567-89', 5900),
        ('CLI_000010', 'Ricardo Pereira', 44, 'Masculino', 'Manaus', '012.345.678-90', 13200),
        ('CLI_000011', 'Camila Ferreira', 36, 'Feminino', 'Goiânia', '123.456.789-02', 9800),
        ('CLI_000012', 'Bruno Cardoso', 31, 'Masculino', 'Vitória', '234.567.890-13', 16500),
        ('CLI_000013', 'Larissa Souza', 42, 'Feminino', 'Florianópolis', '345.678.901-24', 14200),
        ('CLI_000014', 'Thiago Barbosa', 39, 'Masculino', 'Campo Grande', '456.789.012-35', 10500),
        ('CLI_000015', 'Vanessa Dias', 26, 'Feminino', 'João Pessoa', '567.890.123-46', 7200)
    ]
    
    c.executemany('INSERT INTO clientes VALUES (?,?,?,?,?,?,?)', clientes)
    
    # Gerar transações realistas
    tipos_transacao = ['PIX', 'TED', 'DOC', 'Câmbio', 'Boleto']
    status_transacao = ['Aprovada', 'Suspeita', 'Pendente', 'Cancelada']
    risco_transacao = ['Baixo', 'Médio', 'Alto']
    bancos = ['Banco do Brasil', 'Itaú', 'Bradesco', 'Santander', 'Caixa', 'Nubank', 'Inter']
    cidades = ['São Paulo', 'Rio de Janeiro', 'Brasília', 'Salvador', 'Fortaleza', 'Belo Horizonte']
    
    transacoes = []
    
    # Gerar 200 transações
    for i in range(1, 201):
        trx_id = f'TRX_{i:06d}'
        cliente_id = random.choice([c[0] for c in clientes])
        
        # Valores mais realistas baseados no tipo
        tipo = random.choice(tipos_transacao)
        if tipo == 'PIX':
            valor = random.uniform(10, 5000)
        elif tipo == 'Câmbio':
            valor = random.uniform(1000, 50000)
        elif tipo == 'TED':
            valor = random.uniform(100, 20000)
        else:
            valor = random.uniform(50, 10000)
        
        # Status e risco correlacionados
        if valor > 30000:
            status = random.choices(['Suspeita', 'Pendente', 'Aprovada'], weights=[0.6, 0.3, 0.1])[0]
            risco = random.choices(['Alto', 'Médio', 'Baixo'], weights=[0.7, 0.2, 0.1])[0]
        elif valor > 10000:
            status = random.choices(['Suspeita', 'Pendente', 'Aprovada'], weights=[0.3, 0.4, 0.3])[0]
            risco = random.choices(['Alto', 'Médio', 'Baixo'], weights=[0.3, 0.5, 0.2])[0]
        else:
            status = random.choices(['Aprovada', 'Suspeita', 'Pendente'], weights=[0.7, 0.2, 0.1])[0]
            risco = random.choices(['Baixo', 'Médio', 'Alto'], weights=[0.6, 0.3, 0.1])[0]
        
        # Data nos últimos 30 dias
        data_base = datetime.now() - timedelta(days=random.randint(0, 30))
        data = data_base.strftime('%Y-%m-%d')
        
        local = random.choice(cidades)
        banco_destino = random.choice(bancos)
        moeda = 'USD' if tipo == 'Câmbio' else 'BRL'
        
        transacoes.append((
            trx_id, cliente_id, round(valor, 2), moeda, tipo, 
            status, risco, data, local, banco_destino
        ))
    
    c.executemany('INSERT INTO transacoes VALUES (?,?,?,?,?,?,?,?,?,?)', transacoes)
    
    # Criar algumas transações específicas suspeitas para demonstração
    transacoes_suspeitas = [
        ('TRX_DEMO_001', 'CLI_000001', 75000, 'USD', 'Câmbio', 'Suspeita', 'Alto', '2024-01-15', 'Miami', 'Banco Offshore'),
        ('TRX_DEMO_002', 'CLI_000001', 45000, 'BRL', 'TED', 'Suspeita', 'Alto', '2024-01-16', 'São Paulo', 'Conta Anônima'),
        ('TRX_DEMO_003', 'CLI_000005', 120000, 'USD', 'Câmbio', 'Suspeita', 'Alto', '2024-01-17', 'Cayman Islands', 'Banco Internacional'),
        ('TRX_DEMO_004', 'CLI_000012', 35000, 'BRL', 'PIX', 'Suspeita', 'Alto', '2024-01-18', 'Rio de Janeiro', 'Conta Suspeita')
    ]
    
    c.executemany('INSERT INTO transacoes VALUES (?,?,?,?,?,?,?,?,?,?)', transacoes_suspeitas)
    
    conn.commit()
    conn.close()
    
    print("Banco de dados de demonstracao criado com sucesso!")
    print(f"{len(clientes)} clientes inseridos")
    print(f"{len(transacoes) + len(transacoes_suspeitas)} transacoes inseridas")
    print("Transacoes suspeitas especiais adicionadas para demonstracao")

if __name__ == "__main__":
    create_demo_database()
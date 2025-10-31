import subprocess
import sys
import os

def install_requirements():
    """Instala as dependências Python"""
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])

def setup_database():
    """Configuração do banco SQLite"""
    print("""
    BANCO DE DADOS:
    
    ✓ SQLite será criado automaticamente (auditoria.db)
    ✓ Não requer instalação adicional
    """)

def setup_gemini():
    """Instruções para configurar Gemini"""
    print("""
    CONFIGURAÇÃO DO GEMINI:
    
    1. Acesse: https://makersuite.google.com/app/apikey
    2. Crie uma API key
    3. Edite o arquivo .env e substitua 'sua-chave-gemini-aqui' pela sua chave
    """)

if __name__ == "__main__":
    print("=== SETUP AUDITIA ===")
    
    print("1. Instalando dependências Python...")
    install_requirements()
    
    print("2. Configuração do Banco:")
    setup_database()
    
    print("3. Configuração do Gemini:")
    setup_gemini()
    
    print("""
    PARA EXECUTAR:
    1. Configure Gemini conforme instruções acima
    2. Execute: python app.py
    3. Acesse: http://localhost:5000
    
    ✓ Banco SQLite será criado automaticamente
    """)
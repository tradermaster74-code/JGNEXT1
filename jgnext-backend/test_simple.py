"""
Teste simples do banco de dados
"""
import sqlite3
import psutil
import os

def test_database():
    db_path = 'monitoring.db'
    
    try:
        # Criar banco se não existir
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Criar tabela simples
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS test_agents (
                id INTEGER PRIMARY KEY,
                name TEXT,
                status TEXT,
                performance REAL
            )
        ''')
        
        # Inserir dados de teste
        test_data = [
            ('Gabriel Silva', 'ativo', 95.5),
            ('Luna Salles', 'ativo', 92.1),
            ('Diego Martins', 'ativo', 91.3)
        ]
        
        cursor.execute('DELETE FROM test_agents')  # Limpar dados antigos
        
        for name, status, perf in test_data:
            cursor.execute('INSERT INTO test_agents (name, status, performance) VALUES (?, ?, ?)', 
                         (name, status, perf))
        
        conn.commit()
        
        # Testar leitura
        cursor.execute('SELECT * FROM test_agents')
        agents = cursor.fetchall()
        
        print("✅ Banco funcionando!")
        print(f"📊 Agentes encontrados: {len(agents)}")
        for agent in agents:
            print(f"  - {agent[1]}: {agent[2]} ({agent[3]}%)")
        
        # Testar métricas do sistema
        cpu = psutil.cpu_percent(interval=0.1)
        memory = psutil.virtual_memory().percent
        
        print(f"🖥️ CPU: {cpu}%")
        print(f"💾 Memória: {memory}%")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Erro: {e}")
        return False

if __name__ == '__main__':
    test_database()

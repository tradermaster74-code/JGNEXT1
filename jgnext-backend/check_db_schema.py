import sqlite3

def check_tables():
    conn = sqlite3.connect('cockpit_monitoring.db')
    cursor = conn.cursor()
    
    # Lista todas as tabelas
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    
    print("Tabelas disponíveis:")
    for table in tables:
        print(f"- {table[0]}")
        
        # Para cada tabela, obter informações sobre sua estrutura
        try:
            cursor.execute(f"PRAGMA table_info({table[0]});")
            columns = cursor.fetchall()
            print(f"  Colunas:")
            for col in columns:
                print(f"    {col[1]} ({col[2]})")
        except:
            print(f"  Não foi possível obter informações sobre as colunas")
        
        print()
    
    conn.close()

if __name__ == "__main__":
    check_tables()

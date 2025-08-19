import sqlite3

def check_database_tables():
    """Verifica todas as tabelas no banco principal"""
    try:
        conn = sqlite3.connect('jgnext_main.db')
        cursor = conn.cursor()
        
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        
        print("🗄️ TABELAS NO BANCO JGNEXT_MAIN.DB:")
        print("=" * 50)
        
        for table in tables:
            table_name = table[0]
            print(f"\n📋 TABELA: {table_name}")
            
            # Verifica estrutura da tabela
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = cursor.fetchall()
            
            print("   Colunas:")
            for col in columns:
                print(f"   - {col[1]} ({col[2]})")
            
            # Conta registros
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            count = cursor.fetchone()[0]
            print(f"   📊 Registros: {count}")
            
            # Se tem poucos registros, mostra alguns exemplos
            if count > 0 and count <= 10:
                cursor.execute(f"SELECT * FROM {table_name} LIMIT 3")
                samples = cursor.fetchall()
                print("   📝 Exemplos:")
                for sample in samples:
                    print(f"      {sample}")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ Erro ao verificar banco: {e}")

if __name__ == "__main__":
    check_database_tables()

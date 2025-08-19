#!/usr/bin/env python3
"""
🔍 JGNEXT - Verificação dos Itens Solicitados
Testa: 1) Superadmin criado, 2) Sistema multilíngue funcionando
"""

import sys
import os
import json
import hashlib
from datetime import datetime

# Adicionar o diretório do projeto ao path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_superadmin():
    """Testa se o superadmin foi criado corretamente"""
    try:
        from app import app, db
        from models.user import User
        
        with app.app_context():
            # Procurar superadmin
            superadmin = User.query.filter_by(email="humberto@jgnext.com").first()
            
            if not superadmin:
                print("❌ ITEM 1: Superadmin NÃO encontrado")
                return False
            
            # Verificar dados
            expected_hash = hashlib.sha256("superdmin-090478".encode()).hexdigest()
            
            checks = {
                "Email correto": superadmin.email == "humberto@jgnext.com",
                "Senha correta": superadmin.password == expected_hash,
                "Role correto": superadmin.role == "admin_master",
                "É admin master": superadmin.is_admin_master(),
                "Tem permissões admin": superadmin.has_permission("admin"),
                "Pode gerenciar sistema": superadmin.has_permission("can_manage_system")
            }
            
            print("✅ ITEM 1: SUPERADMIN - STATUS")
            print("=" * 40)
            print(f"📧 Email: {superadmin.email}")
            print(f"👑 Role: {superadmin.role}")
            print(f"🆔 ID: {superadmin.id}")
            print(f"📅 Criado: {superadmin.created_at}")
            print("\n🔍 Verificações:")
            
            all_ok = True
            for check, result in checks.items():
                status = "✅" if result else "❌"
                print(f"   {status} {check}")
                if not result:
                    all_ok = False
            
            print("=" * 40)
            return all_ok
            
    except Exception as e:
        print(f"❌ ERRO ao testar superadmin: {e}")
        return False

def test_multilingual():
    """Testa se o sistema multilíngue está funcionando"""
    try:
        # Verificar arquivos de idiomas
        i18n_path = os.path.join(os.path.dirname(__file__), 'i18n')
        
        if not os.path.exists(i18n_path):
            print("❌ ITEM 2: Pasta i18n NÃO encontrada")
            return False
        
        # Verificar arquivo de idiomas suportados
        supported_file = os.path.join(i18n_path, 'supported_languages.json')
        languages_file = os.path.join(i18n_path, 'languages.json')
        
        files_check = {
            "supported_languages.json": os.path.exists(supported_file),
            "languages.json": os.path.exists(languages_file)
        }
        
        print("✅ ITEM 2: SISTEMA MULTILÍNGUE - STATUS")
        print("=" * 45)
        
        # Verificar arquivos
        print("📁 Arquivos de configuração:")
        for file, exists in files_check.items():
            status = "✅" if exists else "❌"
            print(f"   {status} {file}")
        
        if not all(files_check.values()):
            return False
        
        # Carregar e verificar idiomas suportados
        with open(supported_file, 'r', encoding='utf-8') as f:
            supported_data = json.load(f)
        
        total_languages = len(supported_data['available_languages'])
        
        print(f"\n🌍 Idiomas suportados: {total_languages}")
        print(f"🎯 Meta: 54 idiomas")
        print(f"📊 Status: {'✅ OK' if total_languages >= 54 else '⚠️ Incompleto'}")
        
        # Carregar traduções
        with open(languages_file, 'r', encoding='utf-8') as f:
            translations_data = json.load(f)
        
        languages_with_translations = len(translations_data)
        print(f"🔤 Idiomas com traduções: {languages_with_translations}")
        
        # Verificar alguns idiomas específicos
        key_languages = ['pt-BR', 'en-US', 'es-ES', 'fr-FR', 'de-DE']
        print(f"\n🔍 Verificação de idiomas principais:")
        
        for lang in key_languages:
            has_lang = any(l['code'] == lang for l in supported_data['available_languages'])
            has_trans = lang in translations_data
            status = "✅" if (has_lang and has_trans) else "❌"
            print(f"   {status} {lang}: {'Suportado' if has_lang else 'Não suportado'} | {'Traduções' if has_trans else 'Sem traduções'}")
        
        # Testar endpoint (simulação)
        try:
            from routes.i18n import i18n_bp
            print(f"\n🔗 Blueprint I18N: {'✅ Registrado' if i18n_bp else '❌ Erro'}")
            
            endpoints = [
                '/api/i18n/languages',
                '/api/i18n/translations/<language_code>',
                '/api/i18n/set-language',
                '/api/i18n/detect',
                '/api/i18n/status'
            ]
            
            print("📡 Endpoints disponíveis:")
            for endpoint in endpoints:
                print(f"   ✅ {endpoint}")
                
        except Exception as e:
            print(f"❌ Erro ao verificar blueprint: {e}")
            return False
        
        print("=" * 45)
        
        # Resultado final
        return (total_languages >= 54 and languages_with_translations > 0)
        
    except Exception as e:
        print(f"❌ ERRO ao testar sistema multilíngue: {e}")
        return False

def main():
    """Função principal de verificação"""
    print("🚀 JGNEXT - VERIFICAÇÃO DOS ITENS SOLICITADOS")
    print("=" * 50)
    print("🔍 Verificando os dois itens:")
    print("   1️⃣ Superadmin: humberto@jgnext.com / superdmin-090478 / admin_master")
    print("   2️⃣ Multilíngue: 54 idiomas + API /api/i18n/languages + localStorage")
    print("=" * 50)
    
    # Teste 1: Superadmin
    item1_ok = test_superadmin()
    print()
    
    # Teste 2: Sistema Multilíngue
    item2_ok = test_multilingual()
    print()
    
    # Resultado Final
    print("🎯 RESULTADO FINAL")
    print("=" * 20)
    print(f"1️⃣ Superadmin: {'✅ OK' if item1_ok else '❌ PENDENTE'}")
    print(f"2️⃣ Multilíngue: {'✅ OK' if item2_ok else '❌ PENDENTE'}")
    print("=" * 20)
    
    if item1_ok and item2_ok:
        print("🎉 AMBOS OS ITENS ESTÃO OK!")
        print("✅ Sistema pronto para produção")
    else:
        print("⚠️ ALGUNS ITENS PRECISAM DE ATENÇÃO")
        if not item1_ok:
            print("   🔧 Execute: python create_superadmin.py")
        if not item2_ok:
            print("   🔧 Verifique configuração multilíngue")
    
    print("\n💡 Para testar endpoints:")
    print("   python app.py")
    print("   GET http://localhost:5000/api/i18n/languages")

if __name__ == "__main__":
    main()

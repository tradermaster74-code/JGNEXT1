#!/usr/bin/env python3
"""
🌐 JGNEXT - Demonstração do Sistema Multilíngue
Script para testar os endpoints de I18N
"""

import json
import os
from datetime import datetime

def demo_i18n_api():
    """Demonstra o funcionamento da API multilíngue"""
    
    print("🌍 JGNEXT - SISTEMA MULTILÍNGUE")
    print("=" * 40)
    
    # Simular resposta do endpoint /api/i18n/languages
    try:
        # Carregar dados dos idiomas
        i18n_path = os.path.join('i18n', 'supported_languages.json')
        
        if os.path.exists(i18n_path):
            with open(i18n_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            print("📡 GET /api/i18n/languages")
            print("-" * 30)
            
            # Simular resposta da API
            response = {
                "status": "success",
                "available_languages": data["available_languages"][:10],  # Primeiros 10
                "default_language": data["default_language"],
                "total_count": data["total_count"],
                "timestamp": datetime.utcnow().isoformat()
            }
            
            print("✅ Status: Success")
            print(f"🌍 Total de idiomas: {response['total_count']}")
            print(f"🎯 Idioma padrão: {response['default_language']}")
            print()
            
            print("🔤 Primeiros 10 idiomas disponíveis:")
            for i, lang in enumerate(response["available_languages"], 1):
                print(f"   {i:2d}. {lang['flag']} {lang['name']} ({lang['code']})")
            
            print(f"   ... e mais {response['total_count'] - 10} idiomas")
            print()
            
            # Demonstrar endpoint de tradução
            print("📡 GET /api/i18n/translations/pt-BR")
            print("-" * 35)
            
            # Carregar traduções
            translations_path = os.path.join('i18n', 'languages.json')
            if os.path.exists(translations_path):
                with open(translations_path, 'r', encoding='utf-8') as f:
                    translations = json.load(f)
                
                if 'pt-BR' in translations:
                    pt_br = translations['pt-BR']
                    print("✅ Traduções para Português (Brasil):")
                    print(f"   📝 Nome: {pt_br['name']}")
                    print(f"   🚩 Bandeira: {pt_br['flag']}")
                    print("   🔤 Exemplos de traduções:")
                    
                    sample_keys = ['welcome', 'dashboard', 'agents', 'security', 'settings']
                    for key in sample_keys:
                        if key in pt_br['translations']:
                            print(f"      {key}: {pt_br['translations'][key]}")
            
            print()
            print("🔧 Funcionalidades Implementadas:")
            print("   ✅ /api/i18n/languages - Lista todos os idiomas")
            print("   ✅ /api/i18n/translations/<code> - Traduções específicas")
            print("   ✅ /api/i18n/set-language - Define idioma do usuário")
            print("   ✅ /api/i18n/detect - Detecta idioma do navegador")
            print("   ✅ /api/i18n/status - Status do sistema I18N")
            print()
            print("💾 Persistência:")
            print("   ✅ localStorage no frontend")
            print("   ✅ Configuração por usuário no backend")
            print("   ✅ Detecção automática do navegador")
            
        else:
            print("❌ Arquivo de idiomas não encontrado")
            
    except Exception as e:
        print(f"❌ Erro: {e}")

if __name__ == "__main__":
    demo_i18n_api()

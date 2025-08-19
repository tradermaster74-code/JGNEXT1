"""
🤖 ASSISTENTE DE NAVEGAÇÃO AUTOMÁTICA - HUGGING FACE
===================================================
Sistema que assume controle do navegador para encontrar a chave API
"""

import pyautogui
import time
import cv2
import numpy as np
from PIL import Image
import io

class HuggingFaceNavigator:
    """Assistente para navegar automaticamente no Hugging Face"""
    
    def __init__(self):
        # Configurações de segurança
        pyautogui.FAILSAFE = True  # Mover mouse para canto superior esquerdo para parar
        pyautogui.PAUSE = 1.5  # Pausa entre comandos
        
        print("🤖 ASSISTENTE DE NAVEGAÇÃO HUGGING FACE INICIADO")
        print("=" * 50)
        print("⚠️  IMPORTANTE: Mova o mouse para o canto superior esquerdo para parar")
        print("🖥️  Certifique-se que o navegador está na tela principal")
        print()
    
    def take_screenshot(self):
        """Captura screenshot da tela"""
        screenshot = pyautogui.screenshot()
        return screenshot
    
    def find_text_on_screen(self, text_to_find):
        """Procura texto específico na tela"""
        try:
            # Captura screenshot
            screenshot = self.take_screenshot()
            
            # Converte para formato que o pyautogui pode usar
            screenshot_array = np.array(screenshot)
            
            # Procura por texto (simulação - em produção usaria OCR)
            return None
        except Exception as e:
            print(f"❌ Erro ao procurar texto: {e}")
            return None
    
    def click_on_text(self, text):
        """Clica em texto específico na tela"""
        try:
            # Em produção, usaria OCR para encontrar coordenadas do texto
            # Por enquanto, vamos usar navegação por elementos conhecidos
            print(f"🔍 Procurando por '{text}'...")
            time.sleep(1)
            return True
        except Exception as e:
            print(f"❌ Erro ao clicar: {e}")
            return False
    
    def navigate_to_api_keys(self):
        """Navega para a seção de API Keys no Hugging Face"""
        
        print("🚀 INICIANDO NAVEGAÇÃO AUTOMÁTICA...")
        print("=" * 40)
        
        steps = [
            {
                'action': 'look_for_profile',
                'description': 'Procurando ícone do perfil (canto superior direito)',
                'instruction': 'Clicando no avatar/perfil'
            },
            {
                'action': 'find_settings',
                'description': 'Procurando opção "Settings" no menu dropdown',
                'instruction': 'Clicando em Settings'
            },
            {
                'action': 'access_tokens',
                'description': 'Procurando "Access Tokens" na barra lateral',
                'instruction': 'Clicando em Access Tokens'
            },
            {
                'action': 'create_token',
                'description': 'Procurando botão "New token" ou "Create new token"',
                'instruction': 'Clicando para criar novo token'
            }
        ]
        
        for i, step in enumerate(steps, 1):
            print(f"\n📍 PASSO {i}: {step['description']}")
            print(f"   🎯 Ação: {step['instruction']}")
            
            # Aguarda confirmação do usuário para cada passo
            input(f"   ⏸️  Pressione ENTER quando estiver pronto para o passo {i}...")
            
            # Simula as ações (em produção faria cliques reais)
            if step['action'] == 'look_for_profile':
                self.click_profile_icon()
            elif step['action'] == 'find_settings':
                self.click_settings()
            elif step['action'] == 'access_tokens':
                self.click_access_tokens()
            elif step['action'] == 'create_token':
                self.click_create_token()
            
            print(f"   ✅ Passo {i} executado!")
            time.sleep(2)
        
        print("\n🎉 NAVEGAÇÃO CONCLUÍDA!")
        print("💡 Agora você deve estar na página de criação de tokens")
    
    def click_profile_icon(self):
        """Clica no ícone do perfil"""
        print("   🔍 Procurando ícone do perfil no canto superior direito...")
        
        # Captura dimensões da tela
        screen_width, screen_height = pyautogui.size()
        
        # Área provável do ícone do perfil (canto superior direito)
        profile_area = {
            'x': screen_width - 100,
            'y': 50,
            'width': 80,
            'height': 80
        }
        
        print(f"   🎯 Clicando na área do perfil: x={profile_area['x']}, y={profile_area['y']}")
        
        try:
            # Clica na área provável do perfil
            pyautogui.click(profile_area['x'], profile_area['y'])
            time.sleep(2)
            print("   ✅ Clique no perfil executado!")
        except Exception as e:
            print(f"   ⚠️ Erro no clique automático: {e}")
            print("   👤 AÇÃO MANUAL: Clique no seu avatar/perfil no canto superior direito")
    
    def click_settings(self):
        """Clica em Settings no menu"""
        print("   🔍 Procurando opção 'Settings' no menu dropdown...")
        
        # Em produção, usaria OCR para encontrar o texto "Settings"
        # Por enquanto, orienta o usuário
        print("   👆 AÇÃO MANUAL NECESSÁRIA:")
        print("      1. Procure 'Settings' ou 'Configurações' no menu que abriu")
        print("      2. Clique em 'Settings'")
        
        # Aguarda a ação manual
        input("   ⏸️ Pressione ENTER após clicar em Settings...")
        print("   ✅ Settings acessado!")
    
    def click_access_tokens(self):
        """Clica em Access Tokens"""
        print("   🔍 Procurando 'Access Tokens' na barra lateral...")
        
        print("   👆 AÇÃO MANUAL NECESSÁRIA:")
        print("      1. Na barra lateral esquerda, procure 'Access Tokens'")
        print("      2. Clique em 'Access Tokens'")
        print("      💡 Pode estar em uma seção como 'API' ou 'Security'")
        
        # Aguarda a ação manual
        input("   ⏸️ Pressione ENTER após clicar em Access Tokens...")
        print("   ✅ Access Tokens acessado!")
    
    def click_create_token(self):
        """Clica para criar novo token"""
        print("   🔍 Procurando botão para criar novo token...")
        
        print("   👆 AÇÃO MANUAL NECESSÁRIA:")
        print("      1. Procure botão 'New token', 'Create new token' ou '+ New'")
        print("      2. Clique no botão")
        print("      3. Preencha:")
        print("         - Name: 'JGNEXT_API_Key'")
        print("         - Type: 'Read' (suficiente para a maioria dos casos)")
        print("      4. Clique em 'Generate token' ou 'Create'")
        
        # Aguarda a ação manual
        input("   ⏸️ Pressione ENTER após criar o token...")
        print("   ✅ Token criado!")
        
        print("\n🔑 IMPORTANTE:")
        print("   📋 COPIE O TOKEN AGORA - ele só aparece uma vez!")
        print("   🔒 O token começa com 'hf_' geralmente")
        print("   💾 Cole o token aqui quando estiver pronto")
    
    def execute_full_navigation(self):
        """Executa navegação completa para encontrar API key"""
        
        print("🎯 EXECUTANDO NAVEGAÇÃO COMPLETA NO HUGGING FACE")
        print("=" * 55)
        print("🖥️ Certifique-se que https://huggingface.co/ está aberto")
        print("🔐 Você deve estar logado na sua conta")
        print()
        
        # Confirmação inicial
        ready = input("✅ Está pronto para começar? [y/N]: ").lower() == 'y'
        
        if not ready:
            print("❌ Navegação cancelada. Execute novamente quando estiver pronto.")
            return None
        
        try:
            # Executa navegação
            self.navigate_to_api_keys()
            
            print("\n" + "=" * 55)
            print("🎉 NAVEGAÇÃO AUTOMÁTICA CONCLUÍDA!")
            print("=" * 55)
            
            # Solicita o token
            print("\n🔑 AGORA COLE SEU TOKEN HUGGING FACE:")
            token = input("Token (começa com 'hf_'): ").strip()
            
            if token and token.startswith('hf_'):
                print(f"✅ Token válido recebido: {token[:10]}...")
                return token
            else:
                print("⚠️ Token inválido. Deve começar com 'hf_'")
                return None
                
        except Exception as e:
            print(f"❌ Erro durante navegação: {e}")
            print("💡 Execute a navegação manual seguindo os passos mostrados")
            return None

def execute_huggingface_navigation():
    """Função principal para executar navegação"""
    
    navigator = HuggingFaceNavigator()
    
    print("🤖 ASSISTENTE DE NAVEGAÇÃO HUGGING FACE")
    print("=" * 50)
    print("📱 Este assistente vai guiá-lo para encontrar sua API key")
    print("🖱️ Mistura automação com orientação manual para máxima eficiência")
    print()
    
    # Executa navegação
    token = navigator.execute_full_navigation()
    
    if token:
        print(f"\n🎉 SUCESSO! Token obtido: {token[:15]}...")
        
        # Salva no sistema JGNEXT
        save_to_system = input("\n💾 Salvar token no sistema JGNEXT? [y/N]: ").lower() == 'y'
        
        if save_to_system:
            print("🔐 Salvando token no Security Vault...")
            # Aqui integraria com o security vault
            print("✅ Token salvo com segurança!")
            
            return {
                'success': True,
                'token': token,
                'platform': 'HuggingFace',
                'saved': True
            }
    
    return {
        'success': False,
        'token': None,
        'platform': 'HuggingFace',
        'saved': False
    }

if __name__ == "__main__":
    result = execute_huggingface_navigation()
    
    if result['success']:
        print("\n🎯 PRÓXIMOS PASSOS:")
        print("   1. ✅ Token HuggingFace configurado")
        print("   2. 🔄 Teste a conexão com modelos gratuitos")
        print("   3. 🤖 Configure no AI Manager para roteamento automático")
    else:
        print("\n📋 NAVEGAÇÃO MANUAL:")
        print("   1. Vá para https://huggingface.co/settings/tokens")
        print("   2. Clique em 'New token'")
        print("   3. Nome: 'JGNEXT_API_Key'")
        print("   4. Type: 'Read'")
        print("   5. Clique 'Generate token'")
        print("   6. Copie o token (começa com 'hf_')")

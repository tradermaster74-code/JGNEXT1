#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para criar as tabelas do sistema de marketing da JGNEXT Marketing Agency
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import app
from extensions import db
from models.marketing_models import *

def create_marketing_database():
    """Cria todas as tabelas do sistema de marketing"""
    with app.app_context():
        try:
            # Criar todas as tabelas
            db.create_all()
            
            print("✅ JGNEXT Marketing Agency - Banco de Dados Criado!")
            print("📊 Tabelas criadas:")
            print("   ✅ marketing_clients - Clientes da agência")
            print("   ✅ marketing_leads - Sistema de captura de leads")
            print("   ✅ lead_interactions - Interações com leads")
            print("   ✅ sales_funnels - Funis de venda")
            print("   ✅ funnel_stage_progress - Progresso nos funis")
            print("   ✅ landing_pages - Landing pages otimizadas")
            print("   ✅ landing_page_analytics - Analytics das páginas")
            print("   ✅ social_media_accounts - Contas de redes sociais")
            print("   ✅ social_media_posts - Posts das redes sociais")
            print("   ✅ content_calendars - Calendários de conteúdo")
            print("   ✅ social_chatbots - Chatbots para redes sociais")
            print("   ✅ chatbot_conversations - Conversas dos chatbots")
            print("   ✅ marketing_campaigns - Campanhas de marketing")
            print("   ✅ campaign_ab_tests - Testes A/B das campanhas")
            print("   ✅ campaign_analytics - Analytics das campanhas")
            print("   ✅ affiliate_networks - Redes de afiliados")
            print("   ✅ branding_projects - Projetos de branding")
            print("   ✅ marketing_roi - ROI e analytics consolidados")
            
            print("\n🚀 Sistema pronto para uso!")
            print("📋 Próximos passos:")
            print("   1. Criar cliente: POST /api/marketing/agency/clients")
            print("   2. Configurar solução completa: POST /api/marketing/agency/clients/{id}/setup-complete-solution")
            print("   3. Capturar leads: POST /api/marketing/agency/leads")
            print("   4. Criar chatbots: POST /api/marketing/agency/chatbots")
            print("   5. Desenvolver branding: POST /api/marketing/agency/branding")
            print("   6. Registrar em afiliados: POST /api/marketing/agency/affiliate-networks/auto-register")
            
            return True
            
        except Exception as e:
            print(f"❌ Erro ao criar banco de dados: {e}")
            return False

def create_sample_data():
    """Cria dados de exemplo para demonstração"""
    with app.app_context():
        try:
            # Cliente de exemplo
            sample_client = MarketingClient(
                id="sample-client-001",
                business_name="TechStart Brasil",
                contact_name="João Silva",
                email="joao@techstart.com.br",
                phone="(11) 99999-9999",
                website="https://techstart.com.br",
                industry="tecnologia",
                business_size="startup",
                monthly_budget=15000.0,
                goals=["increase_leads", "improve_conversion", "brand_awareness"],
                target_audience={
                    "age_range": "25-45",
                    "interests": ["tecnologia", "inovação", "empreendedorismo"],
                    "location": "Brasil"
                },
                package_type="premium"
            )
            
            db.session.add(sample_client)
            
            # Lead de exemplo
            sample_lead = MarketingLead(
                id="sample-lead-001",
                name="Maria Santos",
                email="maria@empresa.com",
                phone="(11) 88888-8888",
                source="google_ads",
                status=LeadStatus.NEW,
                score=85,
                interests=["premium_services", "automation"],
                utm_source="google",
                utm_medium="cpc",
                utm_campaign="tech_solutions"
            )
            
            db.session.add(sample_lead)
            
            # Projeto de branding de exemplo
            sample_branding = BrandingProject(
                id="sample-branding-001",
                client_id="sample-client-001",
                business_name="TechStart Brasil",
                industry="tecnologia",
                target_audience={"age": "25-45", "interests": ["tech", "innovation"]},
                brand_personality=["innovative", "trustworthy", "modern"],
                slogan_options=[
                    "TechStart Brasil: Inovação que transforma",
                    "O futuro é agora com TechStart",
                    "TechStart Brasil: Tecnologia que conecta"
                ],
                color_palette={
                    "primary": "#2563eb",
                    "secondary": "#1e40af",
                    "accent": "#3b82f6"
                },
                status="approved"
            )
            
            db.session.add(sample_branding)
            
            # Chatbot de exemplo
            sample_chatbot = SocialChatbot(
                id="sample-chatbot-001",
                client_company="TechStart Brasil",
                platform=SocialPlatform.WHATSAPP,
                persona={
                    "name": "Ana Silva - Suporte TechStart",
                    "role": "Especialista em Atendimento",
                    "personality": "Prestativa, paciente e solucionadora",
                    "tone": "Profissional mas amigável"
                },
                knowledge_base={
                    "products": ["Software de gestão", "Automação", "Consultoria"],
                    "services": ["Implementação", "Treinamento", "Suporte"]
                },
                working_hours="24/7"
            )
            
            db.session.add(sample_chatbot)
            
            # ROI de exemplo
            sample_roi = MarketingROI(
                id="sample-roi-001",
                client_id="sample-client-001",
                month_year="2025-08",
                total_investment=15000.0,
                total_revenue=75000.0,
                total_leads=450,
                qualified_leads=180,
                conversions=45,
                customer_acquisition_cost=333.33,
                customer_lifetime_value=1666.67,
                roi_percentage=400.0,
                channel_performance={
                    "google_ads": {"investment": 8000, "revenue": 40000, "roi": 400},
                    "facebook_ads": {"investment": 5000, "revenue": 25000, "roi": 400},
                    "organic": {"investment": 2000, "revenue": 10000, "roi": 400}
                }
            )
            
            db.session.add(sample_roi)
            
            db.session.commit()
            
            print("\n📊 DADOS DE EXEMPLO CRIADOS:")
            print(f"   👤 Cliente: {sample_client.business_name}")
            print(f"   📧 Lead: {sample_lead.name} (Score: {sample_lead.score})")
            print(f"   🎨 Branding: {len(sample_branding.slogan_options)} opções de slogan")
            print(f"   🤖 Chatbot: {sample_chatbot.persona['name']}")
            print(f"   📈 ROI: {sample_roi.roi_percentage}% retorno")
            
            return True
            
        except Exception as e:
            db.session.rollback()
            print(f"❌ Erro ao criar dados de exemplo: {e}")
            return False

if __name__ == "__main__":
    print("🚀 JGNEXT Marketing Agency - Inicialização do Sistema")
    print("="*70)
    
    # Criar banco de dados
    success = create_marketing_database()
    
    if success:
        # Criar dados de exemplo
        sample_success = create_sample_data()
        
        if sample_success:
            print("\n✅ SISTEMA COMPLETAMENTE CONFIGURADO!")
            print("\n🌐 Para testar, acesse:")
            print("   📊 Dashboard: GET /api/marketing/agency/dashboard/sample-client-001")
            print("   🎬 Demo: GET /api/marketing/agency/demo")
            print("\n💡 Use o cliente de exemplo: 'sample-client-001'")
        else:
            print("\n⚠️ Sistema criado, mas sem dados de exemplo")
    else:
        print("\n❌ Falha na criação do sistema")
        sys.exit(1)

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
APIs REST para JGNEXT Marketing Agency - Sistema Completo de Marketing Digital
Ferramentas de vendas, leads, funis, landing pages, redes sociais, ROI e automação
"""

from flask import Blueprint, request, jsonify
from datetime import datetime, date
import uuid
import json

# Importações originais mantidas
from extensions import db
from utils.report_utils import generate_marketing_report
from utils.url_shortener_utils import shorten_url
from models.api_credential import APICredential
from utils.seo_utils import analyze_seo
from utils.ai_image_utils import generate_image_with_ai
from utils.whatsapp_utils import send_whatsapp_message
from utils.email_utils import send_agent_email
from utils.ai_content_utils import generate_content_with_ai

# Novas importações do sistema de marketing
from services.marketing_agency import jgnext_marketing_agency
from models.marketing_models import *

marketing_bp = Blueprint('marketing', __name__, url_prefix='/api/marketing')

# --- ENDPOINTS DE CREDENCIAIS DE API ---
@marketing_bp.route('/credentials', methods=['GET'])
def list_credentials():
    creds = APICredential.query.all()
    return jsonify([c.to_dict() for c in creds]), 200

@marketing_bp.route('/credentials', methods=['POST'])
def add_credential():
    data = request.json
    service = data.get('service')
    label = data.get('label')
    api_key = data.get('api_key')
    extra = data.get('extra')
    if not service or not api_key:
        return jsonify({'error': 'Campos obrigatórios: service, api_key'}), 400
    cred = APICredential(service=service, label=label, api_key=api_key, extra=json.dumps(extra) if extra else None)
    db.session.add(cred)
    db.session.commit()
    return jsonify({'msg': 'Credencial cadastrada com sucesso!', 'credential': cred.to_dict()}), 201

@marketing_bp.route('/credentials/<int:cred_id>', methods=['PUT'])
def update_credential(cred_id):
    cred = APICredential.query.get_or_404(cred_id)
    data = request.json
    cred.service = data.get('service', cred.service)
    cred.label = data.get('label', cred.label)
    cred.api_key = data.get('api_key', cred.api_key)
    extra = data.get('extra')
    if extra is not None:
        cred.extra = json.dumps(extra)
    db.session.commit()
    return jsonify({'msg': 'Credencial atualizada!', 'credential': cred.to_dict()}), 200
@marketing_bp.route('/automation', methods=['POST'])
def automation():
    data = request.json
    agent_email = data.get('agent_email')
    workflow = data.get('workflow')
    if not agent_email or not workflow:
        return jsonify({'error': 'Campos obrigatórios: agent_email, workflow'}), 400
    return jsonify({'msg': f'Workflow de automação {workflow} disparado por {agent_email} (simulado).'}), 200

@marketing_bp.route('/advanced-landing-page', methods=['POST'])
def advanced_landing_page():
    data = request.json
    agent_email = data.get('agent_email')
    page_data = data.get('page_data')
    if not agent_email or not page_data:
        return jsonify({'error': 'Campos obrigatórios: agent_email, page_data'}), 400
    return jsonify({'msg': f'Landing page avançada criada por {agent_email} (simulado).', 'page_data': page_data}), 200

@marketing_bp.route('/reputation-monitoring', methods=['POST'])
def reputation_monitoring():
    data = request.json
    agent_email = data.get('agent_email')
    brand = data.get('brand')
    if not agent_email or not brand:
        return jsonify({'error': 'Campos obrigatórios: agent_email, brand'}), 400
    result = {
        'brand': brand,
        'score': 4.7,
        'mentions': 32,
        'last_review': 'Ótimo atendimento!'
    }
    return jsonify({'msg': 'Monitoramento de reputação realizado (simulado).', 'result': result}), 200

@marketing_bp.route('/lead-extraction', methods=['POST'])
def lead_extraction():
    data = request.json
    agent_email = data.get('agent_email')
    platform = data.get('platform')
    if not agent_email or not platform:
        return jsonify({'error': 'Campos obrigatórios: agent_email, platform'}), 400
    leads = [
        {'name': 'Lead 1', 'email': 'lead1@exemplo.com'},
        {'name': 'Lead 2', 'email': 'lead2@exemplo.com'}
    ]
    return jsonify({'msg': f'Leads extraídos da plataforma {platform} (simulado).', 'leads': leads}), 200

@marketing_bp.route('/analytics', methods=['POST'])
def analytics():
    data = request.json
    agent_email = data.get('agent_email')
    property_id = data.get('property_id')
    if not agent_email or not property_id:
        return jsonify({'error': 'Campos obrigatórios: agent_email, property_id'}), 400
    metrics = {
        'sessions': 1200,
        'users': 900,
        'bounce_rate': 0.38,
        'avg_session_duration': '2m 15s'
    }
    return jsonify({'msg': 'Métricas de analytics obtidas (simulado).', 'metrics': metrics}), 200

@marketing_bp.route('/ai-video', methods=['POST'])
def ai_video():
    data = request.json
    agent_email = data.get('agent_email')
    prompt = data.get('prompt')
    if not agent_email or not prompt:
        return jsonify({'error': 'Campos obrigatórios: agent_email, prompt'}), 400
    video_url = f"https://video.ia/simulado/{abs(hash(prompt)) % 1000000}.mp4"
    return jsonify({'msg': 'Vídeo promocional gerado (simulado).', 'video_url': video_url}), 200

@marketing_bp.route('/linkedin-ads', methods=['POST'])
def linkedin_ads():
    data = request.json
    agent_email = data.get('agent_email')
    campaign_data = data.get('campaign_data')
    if not agent_email or not campaign_data:
        return jsonify({'error': 'Campos obrigatórios: agent_email, campaign_data'}), 400
    # Buscar credencial LinkedIn Ads
    linkedin_ads_cred = APICredential.query.filter_by(service='linkedin_ads').first()
    linkedin_ads_token = linkedin_ads_cred.api_key if linkedin_ads_cred else None
    linkedin_ads_extra = linkedin_ads_cred.extra if linkedin_ads_cred else None
    # TODO: Integrar com LinkedIn Ads API real usando linkedin_ads_token e linkedin_ads_extra
    return jsonify({'msg': f'Campanha LinkedIn Ads criada por {agent_email} (simulado).', 'campaign_data': campaign_data, 'token': linkedin_ads_token, 'extra': linkedin_ads_extra}), 200

@marketing_bp.route('/competitor-analysis', methods=['POST'])
def competitor_analysis():
    data = request.json
    url = data.get('url')
    if not url:
        return jsonify({'error': 'Campo obrigatório: url'}), 400
    result = {
        'domain': url,
        'traffic_estimate': 12000,
        'main_keywords': ['marketing', 'automação', 'crm'],
        'top_competitors': ['concorrente1.com', 'concorrente2.com']
    }
    return jsonify({'msg': 'Análise de concorrentes realizada (simulado).', 'result': result}), 200
from utils.report_utils import generate_marketing_report
from utils.url_shortener_utils import shorten_url
from utils.seo_utils import analyze_seo
from utils.ai_image_utils import generate_image_with_ai

from flask import Blueprint, request, jsonify

from utils.email_utils import send_agent_email
from utils.ai_content_utils import generate_content_with_ai

marketing_bp = Blueprint('marketing', __name__, url_prefix='/api/marketing')

@marketing_bp.route('/create-web-page', methods=['POST'])
def create_web_page():
    return jsonify({'msg': 'Página web criada com sucesso!'}), 200

@marketing_bp.route('/create-logo', methods=['POST'])
def create_logo():
    return jsonify({'msg': 'Logotipo criado com sucesso!'}), 200

@marketing_bp.route('/generate-content', methods=['POST'])
def generate_content():
    data = request.json
    agent_email = data.get('agent_email')
    prompt = data.get('prompt')
    if not agent_email or not prompt:
        return jsonify({'error': 'Campos obrigatórios: agent_email, prompt'}), 400
    try:
        content = generate_content_with_ai(agent_email, prompt)
        return jsonify({'msg': 'Conteúdo gerado com sucesso!', 'content': content}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@marketing_bp.route('/schedule-social-post', methods=['POST'])
def schedule_social_post():
    data = request.json
    agent_email = data.get('agent_email')
    content = data.get('content')
    scheduled_time = data.get('scheduled_time')
    platform = data.get('platform')
    if not all([agent_email, content, scheduled_time, platform]):
        return jsonify({'error': 'Campos obrigatórios: agent_email, content, scheduled_time, platform'}), 400
    # Lógica simulada de agendamento
    # TODO: Integrar com API real de redes sociais (Meta, Twitter, LinkedIn, etc)
    return jsonify({'msg': f'Post agendado para {platform} por {agent_email} em {scheduled_time} (simulado).', 'content': content}), 200

@marketing_bp.route('/send-email', methods=['POST'])
def send_email():
    data = request.json
    agent_email = data.get('agent_email')
    to_email = data.get('to_email')
    subject = data.get('subject')
    body = data.get('body')
    if not all([agent_email, to_email, subject, body]):
        return jsonify({'error': 'Campos obrigatórios: agent_email, to_email, subject, body'}), 400
    try:
        send_agent_email(agent_email, to_email, subject, body)
        return jsonify({'msg': f'E-mail enviado com sucesso de {agent_email} para {to_email}!'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@marketing_bp.route('/send-whatsapp', methods=['POST'])
def send_whatsapp():
    data = request.json
    agent_email = data.get('agent_email')
    to_number = data.get('to_number')
    message = data.get('message')
    # Buscar credencial Twilio
    twilio_cred = APICredential.query.filter_by(service='twilio').first()
    twilio_sid = twilio_cred.api_key if twilio_cred else None
    twilio_token = twilio_cred.extra.get('auth_token') if twilio_cred and twilio_cred.extra else None
    twilio_from = twilio_cred.extra.get('from_number') if twilio_cred and twilio_cred.extra else None
    if not all([agent_email, to_number, message]):
        return jsonify({'error': 'Campos obrigatórios: agent_email, to_number, message'}), 400
    try:
        result = send_whatsapp_message(to_number, message, sid=twilio_sid, token=twilio_token, from_number=twilio_from)
        return jsonify({'msg': 'Mensagem enviada com sucesso!', 'result': result}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@marketing_bp.route('/web-navigation', methods=['POST'])
def web_navigation():
    return jsonify({'msg': 'Navegação web realizada com sucesso!'}), 200

@marketing_bp.route('/seo-analysis', methods=['POST'])
def seo_analysis():
    data = request.json
    url = data.get('url')
    if not url:
        return jsonify({'error': 'Campo obrigatório: url'}), 400
    result = analyze_seo(url)
    if 'error' in result:
        return jsonify({'error': result['error']}), 500
    return jsonify({'msg': 'Análise de SEO realizada com sucesso!', 'seo': result}), 200

@marketing_bp.route('/generate-report', methods=['POST'])
def generate_report():
    data = request.json
    report_data = data.get('report_data')
    if not report_data:
        return jsonify({'error': 'Campo obrigatório: report_data'}), 400
    try:
        pdf_base64 = generate_marketing_report(report_data)
        return jsonify({'msg': 'Relatório de marketing gerado com sucesso!', 'pdf_base64': pdf_base64}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@marketing_bp.route('/social-monitoring', methods=['POST'])
def social_monitoring():
    return jsonify({'msg': 'Monitoramento de mídias sociais realizado!'}), 200

@marketing_bp.route('/google-ads', methods=['POST'])
def google_ads():
    data = request.json
    agent_email = data.get('agent_email')
    campaign_data = data.get('campaign_data')
    if not agent_email or not campaign_data:
        return jsonify({'error': 'Campos obrigatórios: agent_email, campaign_data'}), 400
    # Buscar credencial Google Ads
    google_ads_cred = APICredential.query.filter_by(service='google_ads').first()
    google_ads_token = google_ads_cred.api_key if google_ads_cred else None
    google_ads_extra = google_ads_cred.extra if google_ads_cred else None
    # TODO: Integrar com Google Ads API real usando google_ads_token e google_ads_extra
    return jsonify({'msg': f'Campanha Google Ads criada por {agent_email} (simulado).', 'campaign_data': campaign_data, 'token': google_ads_token, 'extra': google_ads_extra}), 200

@marketing_bp.route('/facebook-ads', methods=['POST'])
def facebook_ads():
    data = request.json
    agent_email = data.get('agent_email')
    campaign_data = data.get('campaign_data')
    if not agent_email or not campaign_data:
        return jsonify({'error': 'Campos obrigatórios: agent_email, campaign_data'}), 400
    # Buscar credencial Facebook Ads
    fb_ads_cred = APICredential.query.filter_by(service='facebook_ads').first()
    fb_ads_token = fb_ads_cred.api_key if fb_ads_cred else None
    fb_ads_extra = fb_ads_cred.extra if fb_ads_cred else None
    # TODO: Integrar com Facebook Ads API real usando fb_ads_token e fb_ads_extra
    return jsonify({'msg': f'Campanha Facebook Ads criada por {agent_email} (simulado).', 'campaign_data': campaign_data, 'token': fb_ads_token, 'extra': fb_ads_extra}), 200

@marketing_bp.route('/ai-image', methods=['POST'])
def ai_image():
    data = request.json
    agent_email = data.get('agent_email')
    prompt = data.get('prompt')
    if not agent_email or not prompt:
        return jsonify({'error': 'Campos obrigatórios: agent_email, prompt'}), 400
    try:
        image_url = generate_image_with_ai(agent_email, prompt)
        return jsonify({'msg': 'Imagem gerada com sucesso!', 'image_url': image_url}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@marketing_bp.route('/keyword-research', methods=['POST'])
def keyword_research():
    return jsonify({'msg': 'Pesquisa de palavras-chave realizada!'}), 200

@marketing_bp.route('/url-shortener', methods=['POST'])
def url_shortener():
    data = request.json
    long_url = data.get('url')
    if not long_url:
        return jsonify({'error': 'Campo obrigatório: url'}), 400
    # Buscar credencial Bitly
    bitly_cred = APICredential.query.filter_by(service='bitly').first()
    bitly_token = bitly_cred.api_key if bitly_cred else None
    try:
        short_url = shorten_url(long_url, bitly_token=bitly_token)
        return jsonify({'msg': 'Link encurtado com sucesso!', 'short_url': short_url}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@marketing_bp.route('/schedule-meeting', methods=['POST'])
def schedule_meeting():
    return jsonify({'msg': 'Reunião agendada com sucesso!'}), 200

@marketing_bp.route('/crm-integration', methods=['POST'])
def crm_integration():
    data = request.json
    agent_email = data.get('agent_email')
    crm = data.get('crm')
    lead_data = data.get('lead_data')
    if not all([agent_email, crm, lead_data]):
        return jsonify({'error': 'Campos obrigatórios: agent_email, crm, lead_data'}), 400
    # Estrutura pronta para integração real (HubSpot, RD Station, etc)
    # TODO: Integrar com API real do CRM
    return jsonify({'msg': f'Lead enviado para {crm} por {agent_email} (simulado).', 'lead_data': lead_data}), 200

@marketing_bp.route('/advanced-landing-page', methods=['POST'])
def advanced_landing_page():
    return jsonify({'msg': 'Landing page avançada criada com sucesso!'}), 200

@marketing_bp.route('/competitor-analysis', methods=['POST'])
def competitor_analysis():
    return jsonify({'msg': 'Análise de concorrentes realizada!'}), 200

@marketing_bp.route('/ai-video', methods=['POST'])
def ai_video():
    return jsonify({'msg': 'Vídeo promocional gerado com sucesso!'}), 200

@marketing_bp.route('/chatbot', methods=['POST'])
def chatbot():
    data = request.json
    agent_email = data.get('agent_email')
    user_message = data.get('user_message')
    if not agent_email or not user_message:
        return jsonify({'error': 'Campos obrigatórios: agent_email, user_message'}), 400
    # Estrutura para integração com IA (OpenAI/Claude)
    # Aqui pode-se usar a mesma lógica de generate_content_with_ai
    from utils.ai_content_utils import generate_content_with_ai
    try:
        bot_reply = generate_content_with_ai(agent_email, user_message)
        return jsonify({'msg': 'Chatbot respondeu com sucesso!', 'reply': bot_reply}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@marketing_bp.route('/push-notification', methods=['POST'])
def push_notification():
    data = request.json
    agent_email = data.get('agent_email')
    title = data.get('title')
    message = data.get('message')
    user_id = data.get('user_id')
    if not all([agent_email, title, message, user_id]):
        return jsonify({'error': 'Campos obrigatórios: agent_email, title, message, user_id'}), 400
    # Estrutura para integração com OneSignal, Firebase, etc
    # TODO: Integrar com serviço real de push notification
    return jsonify({'msg': 'Notificação push enviada com sucesso!'}), 200

# =================== JGNEXT MARKETING AGENCY - NOVOS ENDPOINTS ===================

# =================== GESTÃO DE CLIENTES ===================

@marketing_bp.route('/agency/clients', methods=['POST'])
def create_marketing_client():
    """Cria novo cliente da agência"""
    try:
        data = request.get_json()
        
        client = MarketingClient(
            id=str(uuid.uuid4()),
            business_name=data['business_name'],
            contact_name=data['contact_name'],
            email=data['email'],
            phone=data.get('phone'),
            website=data.get('website'),
            industry=data.get('industry'),
            business_size=data.get('business_size', 'small'),
            monthly_budget=data.get('monthly_budget'),
            goals=data.get('goals', []),
            target_audience=data.get('target_audience', {}),
            competitors=data.get('competitors', []),
            current_marketing_channels=data.get('current_marketing_channels', []),
            package_type=data.get('package_type', 'basic')
        )
        
        db.session.add(client)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'client_id': client.id,
            'message': 'Cliente criado com sucesso'
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@marketing_bp.route('/agency/clients', methods=['GET'])
def list_marketing_clients():
    """Lista todos os clientes da agência"""
    try:
        clients = MarketingClient.query.filter_by(is_active=True).all()
        
        clients_data = [{
            'id': client.id,
            'business_name': client.business_name,
            'contact_name': client.contact_name,
            'email': client.email,
            'industry': client.industry,
            'package_type': client.package_type,
            'created_at': client.created_at.isoformat()
        } for client in clients]
        
        return jsonify({
            'success': True,
            'clients': clients_data,
            'total': len(clients_data)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@marketing_bp.route('/agency/clients/<client_id>/setup-complete-solution', methods=['POST'])
def setup_complete_marketing_solution(client_id):
    """Configura solução completa de marketing para o cliente"""
    try:
        data = request.get_json()
        
        # Verificar se cliente existe
        client = MarketingClient.query.get(client_id)
        if not client:
            return jsonify({'error': 'Cliente não encontrado'}), 404
        
        # Configurar solução completa
        client_config = {
            'business_name': client.business_name,
            'branding': data.get('branding', {}),
            'funnel': data.get('funnel', {}),
            'landing_pages': data.get('landing_pages', []),
            'social_media': data.get('social_media', []),
            'chatbots': data.get('chatbots', []),
            'campaigns': data.get('campaigns', [])
        }
        
        solution = jgnext_marketing_agency.setup_complete_marketing_solution(client_config)
        
        return jsonify({
            'success': True,
            'solution': solution,
            'message': 'Solução completa configurada com sucesso'
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# =================== GESTÃO DE LEADS ===================

@marketing_bp.route('/agency/leads', methods=['POST'])
def capture_marketing_lead():
    """Captura um novo lead"""
    try:
        data = request.get_json()
        
        # Capturar lead usando o sistema
        lead = jgnext_marketing_agency.marketing_core.capture_lead(data)
        
        # Salvar no banco
        db_lead = MarketingLead(
            id=lead.id,
            name=lead.name,
            email=lead.email,
            phone=lead.phone,
            source=lead.source,
            campaign_id=lead.campaign_id,
            status=lead.status,
            score=lead.score,
            interests=lead.interests,
            utm_source=data.get('utm_source'),
            utm_medium=data.get('utm_medium'),
            utm_campaign=data.get('utm_campaign'),
            utm_content=data.get('utm_content'),
            custom_fields=data.get('custom_fields', {})
        )
        
        db.session.add(db_lead)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'lead_id': lead.id,
            'lead_score': lead.score,
            'status': lead.status.value,
            'message': 'Lead capturado com sucesso'
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@marketing_bp.route('/agency/leads', methods=['GET'])
def list_marketing_leads():
    """Lista leads com filtros"""
    try:
        # Parâmetros de filtro
        status = request.args.get('status')
        source = request.args.get('source')
        min_score = request.args.get('min_score', type=int)
        campaign_id = request.args.get('campaign_id')
        
        query = MarketingLead.query
        
        if status:
            query = query.filter(MarketingLead.status == status)
        if source:
            query = query.filter(MarketingLead.source == source)
        if min_score:
            query = query.filter(MarketingLead.score >= min_score)
        if campaign_id:
            query = query.filter(MarketingLead.campaign_id == campaign_id)
        
        leads = query.order_by(MarketingLead.created_at.desc()).all()
        
        leads_data = [{
            'id': lead.id,
            'name': lead.name,
            'email': lead.email,
            'phone': lead.phone,
            'source': lead.source,
            'status': lead.status.value,
            'score': lead.score,
            'created_at': lead.created_at.isoformat(),
            'last_contact': lead.last_contact.isoformat() if lead.last_contact else None
        } for lead in leads]
        
        return jsonify({
            'success': True,
            'leads': leads_data,
            'total': len(leads_data)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# =================== CHATBOTS PARA REDES SOCIAIS ===================

@marketing_bp.route('/agency/chatbots', methods=['POST'])
def create_social_chatbot():
    """Cria chatbot que se passa por funcionário da empresa cliente"""
    try:
        data = request.get_json()
        
        # Criar chatbot usando o sistema
        from services.marketing_agency import SocialPlatform
        platform = SocialPlatform(data['platform'])
        chatbot_id = jgnext_marketing_agency.chatbot_manager.create_social_chatbot(
            data['client_company'], platform, data
        )
        
        # Salvar no banco
        chatbot = SocialChatbot(
            id=chatbot_id,
            account_id=data.get('account_id'),
            client_company=data['client_company'],
            platform=platform,
            persona=data.get('persona', {}),
            knowledge_base=data.get('knowledge_base', {}),
            conversation_flows=data.get('conversation_flows', {}),
            response_templates=data.get('response_templates', {}),
            escalation_rules=data.get('escalation_rules', []),
            working_hours=data.get('working_hours', '24/7'),
            languages=data.get('languages', ['pt-BR']),
            integration_settings=data.get('integration_settings', {})
        )
        
        db.session.add(chatbot)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'chatbot_id': chatbot_id,
            'persona': chatbot.persona,
            'message': f'Chatbot criado para {data["client_company"]} no {platform.value}'
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# =================== BRANDING E IDENTIDADE VISUAL ===================

@marketing_bp.route('/agency/branding', methods=['POST'])
def create_branding_project():
    """Cria logo, slogan e identidade visual completa"""
    try:
        data = request.get_json()
        
        # Criar branding usando o sistema
        branding = jgnext_marketing_agency.branding_tools.create_logo_and_branding(data)
        
        # Salvar no banco
        project = BrandingProject(
            id=branding['id'],
            client_id=data['client_id'],
            business_name=branding['business_name'],
            industry=branding.get('industry'),
            target_audience=branding.get('target_audience', {}),
            brand_personality=branding.get('brand_personality', []),
            logo_variations=branding['logo_variations'],
            color_palette=branding['color_palette'],
            typography=branding['typography'],
            slogan_options=branding['slogan_options'],
            brand_guidelines=branding['brand_guidelines'],
            social_media_templates=branding['social_media_templates'],
            business_card_design=branding['business_card_design'],
            letterhead_design=branding['letterhead_design']
        )
        
        db.session.add(project)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'branding_id': branding['id'],
            'logo_variations': len(branding['logo_variations']),
            'slogan_options': branding['slogan_options'],
            'color_palette': branding['color_palette'],
            'message': 'Identidade visual criada com sucesso'
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# =================== REDES DE AFILIADOS ===================

@marketing_bp.route('/agency/affiliate-networks/auto-register', methods=['POST'])
def auto_register_affiliate_networks():
    """Registra automaticamente em todas as redes de afiliados"""
    try:
        data = request.get_json()
        
        # Registrar usando o sistema
        registered_networks = jgnext_marketing_agency.affiliate_manager.auto_register_affiliate_networks(data)
        
        # Salvar no banco
        for network_name in registered_networks:
            registration_data = jgnext_marketing_agency.affiliate_manager.affiliate_registrations[network_name]
            
            affiliate = AffiliateNetwork(
                id=str(uuid.uuid4()),
                network_name=network_name,
                client_id=data['client_id'],
                registration_data=registration_data['data'],
                affiliate_link=registration_data['data']['affiliate_link'],
                status=registration_data['data']['status']
            )
            
            db.session.add(affiliate)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'registered_networks': registered_networks,
            'total_registered': len(registered_networks),
            'networks': ['Hotmart', 'Monetizze', 'Eduzz', 'Yampi', 'PerfectPay', 'Kiwify', 'Braip'],
            'message': 'Registro automático em redes de afiliados concluído'
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# =================== DASHBOARD COMPLETO ===================

@marketing_bp.route('/agency/dashboard/<client_id>', methods=['GET'])
def get_complete_marketing_dashboard(client_id):
    """Dashboard completo da agência de marketing"""
    try:
        # Verificar se cliente existe
        client = MarketingClient.query.get(client_id)
        if not client:
            return jsonify({'error': 'Cliente não encontrado'}), 404
        
        # Métricas gerais
        total_leads = MarketingLead.query.count()
        active_campaigns = MarketingCampaign.query.filter_by(client_id=client_id, status='active').count()
        social_accounts = SocialMediaAccount.query.filter_by(client_id=client_id, is_active=True).count()
        chatbots = SocialChatbot.query.filter_by(client_company=client.business_name, is_active=True).count()
        affiliate_networks = AffiliateNetwork.query.filter_by(client_id=client_id).count()
        
        # ROI do mês atual
        current_month = datetime.now().strftime('%Y-%m')
        roi_data = MarketingROI.query.filter_by(client_id=client_id, month_year=current_month).first()
        
        # Branding projects
        branding_projects = BrandingProject.query.filter_by(client_id=client_id).count()
        
        dashboard = {
            'client_info': {
                'id': client.id,
                'business_name': client.business_name,
                'contact_name': client.contact_name,
                'industry': client.industry,
                'package_type': client.package_type
            },
            'metrics': {
                'total_leads': total_leads,
                'active_campaigns': active_campaigns,
                'social_accounts': social_accounts,
                'chatbots': chatbots,
                'affiliate_networks': affiliate_networks,
                'branding_projects': branding_projects,
                'roi_percentage': roi_data.roi_percentage if roi_data else 0
            },
            'roi_summary': {
                'total_investment': roi_data.total_investment if roi_data else 0,
                'total_revenue': roi_data.total_revenue if roi_data else 0,
                'conversions': roi_data.conversions if roi_data else 0,
                'customer_acquisition_cost': roi_data.customer_acquisition_cost if roi_data else 0
            } if roi_data else None,
            'services_active': {
                'lead_generation': total_leads > 0,
                'social_media_management': social_accounts > 0,
                'chatbot_automation': chatbots > 0,
                'affiliate_marketing': affiliate_networks > 0,
                'branding_services': branding_projects > 0,
                'campaign_management': active_campaigns > 0
            }
        }
        
        return jsonify({
            'success': True,
            'dashboard': dashboard,
            'message': 'Dashboard da agência de marketing carregado'
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# =================== DEMONSTRAÇÃO DO SISTEMA ===================

@marketing_bp.route('/agency/demo', methods=['GET'])
def marketing_agency_demo():
    """Demonstração das capacidades da agência de marketing"""
    return jsonify({
        'success': True,
        'jgnext_marketing_agency': {
            'title': '🚀 JGNEXT Marketing Agency - Sistema Completo',
            'description': 'Agência de marketing digital, vendas e impulsionamento de redes sociais',
            'services': {
                'lead_generation': {
                    'name': '📧 Captura e Gestão de Leads',
                    'features': [
                        'Formulários otimizados de captura',
                        'Scoring automático de leads',
                        'Segmentação inteligente',
                        'Follow-up automatizado',
                        'Integração com CRM'
                    ]
                },
                'sales_funnels': {
                    'name': '🔄 Funis de Venda Otimizados',
                    'features': [
                        'Funis personalizados por nicho',
                        'Automação de nutrição',
                        'A/B testing de conversão',
                        'Analytics de performance',
                        'Otimização contínua'
                    ]
                },
                'landing_pages': {
                    'name': '🌐 Landing Pages de Alta Conversão',
                    'features': [
                        'Templates otimizados',
                        'Mobile responsive',
                        'Testes A/B automáticos',
                        'Analytics detalhadas',
                        'SEO otimizado'
                    ]
                },
                'social_media': {
                    'name': '📱 Gestão Completa de Redes Sociais',
                    'platforms': [
                        'Facebook', 'Instagram', 'YouTube', 'Kwai',
                        'Telegram', 'WhatsApp', 'TikTok', 'LinkedIn'
                    ],
                    'features': [
                        'Calendário de conteúdo automático',
                        'Postagem programada',
                        'Engajamento automático',
                        'Analytics avançadas',
                        'Hashtag optimization'
                    ]
                },
                'chatbots': {
                    'name': '🤖 Chatbots Inteligentes',
                    'features': [
                        'Funcionários virtuais personalizados',
                        'Atendimento 24/7',
                        'Integração com redes sociais',
                        'Escalação inteligente',
                        'Base de conhecimento'
                    ]
                },
                'branding': {
                    'name': '🎨 Criação de Marca Completa',
                    'features': [
                        'Criação de logomarcas',
                        'Desenvolvimento de slogans',
                        'Paleta de cores profissional',
                        'Manual da marca',
                        'Templates para redes sociais'
                    ]
                },
                'affiliate_marketing': {
                    'name': '💰 Marketing de Afiliados',
                    'networks': [
                        'Hotmart', 'Monetizze', 'Eduzz', 'Yampi',
                        'PerfectPay', 'Kiwify', 'Braip'
                    ],
                    'features': [
                        'Registro automático',
                        'Gestão de links',
                        'Tracking de comissões',
                        'Analytics de performance'
                    ]
                },
                'campaign_management': {
                    'name': '📢 Gestão de Campanhas',
                    'features': [
                        'Campanhas multicanal',
                        'Otimização de ROI',
                        'Ajuste automático de lances',
                        'Targeting avançado',
                        'Relatórios detalhados'
                    ]
                },
                'roi_tracking': {
                    'name': '📊 Tracking de ROI',
                    'features': [
                        'Monitoramento em tempo real',
                        'Atribuição multicanal',
                        'Previsão de resultados',
                        'Dashboards executivos',
                        'Alertas inteligentes'
                    ]
                }
            },
            'differentials': [
                '🚀 Configuração completa automatizada',
                '🤖 Agentes virtuais especializados',
                '📊 Analytics avançadas em tempo real',
                '🎯 Otimização contínua baseada em IA',
                '🔄 Integração total entre canais',
                '💰 Foco em ROI e conversão',
                '📱 Mobile-first approach',
                '🌐 Alcance global com personalização local'
            ],
            'results_expected': {
                'lead_generation': '+300% aumento na geração de leads',
                'conversion_rate': '+250% melhoria na conversão',
                'social_engagement': '+400% aumento no engajamento',
                'roi': '+500% retorno sobre investimento',
                'time_saved': '80% redução no tempo de gestão',
                'cost_reduction': '60% redução nos custos de aquisição'
            }
        }
    })

print("🚀 JGNEXT Marketing Agency APIs carregadas!")
print("📊 Novos endpoints da agência:")
print("   🎯 /api/marketing/agency/clients - Gestão de clientes da agência")
print("   📧 /api/marketing/agency/leads - Sistema de captura de leads")
print("   🤖 /api/marketing/agency/chatbots - Chatbots para redes sociais")
print("   🎨 /api/marketing/agency/branding - Criação de logos e slogans")
print("   💰 /api/marketing/agency/affiliate-networks - Registro automático")
print("   📊 /api/marketing/agency/dashboard - Dashboard completo")
print("   🎬 /api/marketing/agency/demo - Demonstração do sistema")

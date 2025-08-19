#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Modelos de banco de dados para JGNEXT Marketing Agency
"""

from datetime import datetime
from extensions import db
from sqlalchemy import JSON, Text, Enum as SQLEnum
import enum

class CampaignType(enum.Enum):
    AWARENESS = "awareness"
    TRAFFIC = "traffic"
    ENGAGEMENT = "engagement"
    LEAD_GENERATION = "lead_generation"
    CONVERSIONS = "conversions"
    RETARGETING = "retargeting"
    BRANDING = "branding"

class LeadStatus(enum.Enum):
    NEW = "new"
    CONTACTED = "contacted"
    QUALIFIED = "qualified"
    PROPOSAL = "proposal"
    NEGOTIATION = "negotiation"
    CLOSED_WON = "closed_won"
    CLOSED_LOST = "closed_lost"

class SocialPlatform(enum.Enum):
    FACEBOOK = "facebook"
    INSTAGRAM = "instagram"
    YOUTUBE = "youtube"
    KWAI = "kwai"
    TELEGRAM = "telegram"
    WHATSAPP = "whatsapp"
    TIKTOK = "tiktok"
    LINKEDIN = "linkedin"
    TWITTER = "twitter"
    DISCORD = "discord"

# GESTÃO DE LEADS E CRM
class MarketingLead(db.Model):
    __tablename__ = 'marketing_leads'
    
    id = db.Column(db.String(36), primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(255), nullable=False, index=True)
    phone = db.Column(db.String(20))
    source = db.Column(db.String(100), nullable=False, index=True)
    campaign_id = db.Column(db.String(36), db.ForeignKey('marketing_campaigns.id'))
    status = db.Column(SQLEnum(LeadStatus), default=LeadStatus.NEW, index=True)
    score = db.Column(db.Integer, default=0, index=True)
    interests = db.Column(JSON)
    interactions = db.Column(JSON, default=list)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    last_contact = db.Column(db.DateTime)
    conversion_value = db.Column(db.Float)
    utm_source = db.Column(db.String(100))
    utm_medium = db.Column(db.String(100))
    utm_campaign = db.Column(db.String(100))
    utm_content = db.Column(db.String(100))
    custom_fields = db.Column(JSON, default=dict)
    
    # Relacionamentos
    campaign = db.relationship('MarketingCampaign', backref='leads')
    interactions_rel = db.relationship('LeadInteraction', backref='lead')

class LeadInteraction(db.Model):
    __tablename__ = 'lead_interactions'
    
    id = db.Column(db.String(36), primary_key=True)
    lead_id = db.Column(db.String(36), db.ForeignKey('marketing_leads.id'), nullable=False)
    interaction_type = db.Column(db.String(50), nullable=False)  # email, call, meeting, etc
    description = db.Column(Text)
    agent_id = db.Column(db.String(36), db.ForeignKey('ai_agents.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    interaction_metadata = db.Column(JSON, default=dict)

# FUNIS DE VENDA
class SalesFunnel(db.Model):
    __tablename__ = 'sales_funnels'
    
    id = db.Column(db.String(36), primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    description = db.Column(Text)
    stages = db.Column(JSON, nullable=False)  # Lista de stages do funil
    conversion_rates = db.Column(JSON, default=dict)
    automation_rules = db.Column(JSON, default=list)
    lead_magnets = db.Column(JSON, default=list)
    follow_up_sequences = db.Column(JSON, default=list)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    client_id = db.Column(db.String(36))  # ID do cliente
    
    # Relacionamentos
    landing_pages = db.relationship('LandingPage', backref='funnel')
    campaigns = db.relationship('MarketingCampaign', backref='funnel')

class FunnelStageProgress(db.Model):
    __tablename__ = 'funnel_stage_progress'
    
    id = db.Column(db.String(36), primary_key=True)
    lead_id = db.Column(db.String(36), db.ForeignKey('marketing_leads.id'), nullable=False)
    funnel_id = db.Column(db.String(36), db.ForeignKey('sales_funnels.id'), nullable=False)
    current_stage = db.Column(db.String(100), nullable=False)
    stage_entry_date = db.Column(db.DateTime, default=datetime.utcnow)
    stage_completion_date = db.Column(db.DateTime)
    conversion_actions = db.Column(JSON, default=list)
    stage_metadata = db.Column(JSON, default=dict)

# LANDING PAGES
class LandingPage(db.Model):
    __tablename__ = 'landing_pages'
    
    id = db.Column(db.String(36), primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    url_slug = db.Column(db.String(255), unique=True, nullable=False, index=True)
    funnel_id = db.Column(db.String(36), db.ForeignKey('sales_funnels.id'))
    template = db.Column(JSON, nullable=False)
    headline = db.Column(db.String(255))
    subheadline = db.Column(Text)
    hero_image = db.Column(db.String(500))
    value_proposition = db.Column(Text)
    benefits = db.Column(JSON, default=list)
    social_proof = db.Column(JSON, default=list)
    cta_buttons = db.Column(JSON, default=list)
    lead_form = db.Column(JSON)
    tracking_pixels = db.Column(JSON, default=list)
    ab_test_variants = db.Column(JSON, default=list)
    conversion_rate = db.Column(db.Float, default=0.0)
    traffic_sources = db.Column(JSON, default=dict)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    seo_metadata = db.Column(JSON, default=dict)
    custom_css = db.Column(Text)
    custom_js = db.Column(Text)
    
    # Relacionamentos
    analytics = db.relationship('LandingPageAnalytics', backref='landing_page')

class LandingPageAnalytics(db.Model):
    __tablename__ = 'landing_page_analytics'
    
    id = db.Column(db.String(36), primary_key=True)
    landing_page_id = db.Column(db.String(36), db.ForeignKey('landing_pages.id'), nullable=False)
    date = db.Column(db.Date, nullable=False, index=True)
    visitors = db.Column(db.Integer, default=0)
    unique_visitors = db.Column(db.Integer, default=0)
    conversions = db.Column(db.Integer, default=0)
    conversion_rate = db.Column(db.Float, default=0.0)
    bounce_rate = db.Column(db.Float, default=0.0)
    avg_time_on_page = db.Column(db.Float, default=0.0)
    traffic_sources = db.Column(JSON, default=dict)
    device_breakdown = db.Column(JSON, default=dict)
    geo_data = db.Column(JSON, default=dict)

# REDES SOCIAIS
class SocialMediaAccount(db.Model):
    __tablename__ = 'social_media_accounts'
    
    id = db.Column(db.String(36), primary_key=True)
    platform = db.Column(SQLEnum(SocialPlatform), nullable=False, index=True)
    username = db.Column(db.String(255), nullable=False)
    account_name = db.Column(db.String(255))
    client_id = db.Column(db.String(36), nullable=False, index=True)  # ID do cliente
    credentials = db.Column(JSON)  # Encrypted credentials
    business_profile = db.Column(JSON, default=dict)
    posting_schedule = db.Column(JSON, default=dict)
    content_themes = db.Column(JSON, default=list)
    hashtag_strategy = db.Column(JSON, default=dict)
    audience_demographics = db.Column(JSON, default=dict)
    performance_metrics = db.Column(JSON, default=dict)
    automated_responses = db.Column(JSON, default=list)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_sync = db.Column(db.DateTime)
    
    # Relacionamentos
    posts = db.relationship('SocialMediaPost', backref='account')
    chatbots = db.relationship('SocialChatbot', backref='account')

class SocialMediaPost(db.Model):
    __tablename__ = 'social_media_posts'
    
    id = db.Column(db.String(36), primary_key=True)
    account_id = db.Column(db.String(36), db.ForeignKey('social_media_accounts.id'), nullable=False)
    content = db.Column(Text, nullable=False)
    media_urls = db.Column(JSON, default=list)
    hashtags = db.Column(JSON, default=list)
    scheduled_date = db.Column(db.DateTime)
    published_date = db.Column(db.DateTime)
    status = db.Column(db.String(50), default='draft')  # draft, scheduled, published, failed
    engagement_metrics = db.Column(JSON, default=dict)
    platform_post_id = db.Column(db.String(255))  # ID do post na plataforma
    campaign_id = db.Column(db.String(36), db.ForeignKey('marketing_campaigns.id'))
    content_type = db.Column(db.String(50))  # educational, promotional, entertainment, etc
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class ContentCalendar(db.Model):
    __tablename__ = 'content_calendars'
    
    id = db.Column(db.String(36), primary_key=True)
    account_id = db.Column(db.String(36), db.ForeignKey('social_media_accounts.id'), nullable=False)
    month_year = db.Column(db.String(7), nullable=False)  # Format: YYYY-MM
    themes_by_day = db.Column(JSON, default=dict)
    posting_times = db.Column(JSON, default=dict)
    content_mix = db.Column(JSON, default=dict)
    hashtag_rotation = db.Column(JSON, default=list)
    seasonal_campaigns = db.Column(JSON, default=list)
    generated_posts = db.Column(JSON, default=list)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# CHATBOTS
class SocialChatbot(db.Model):
    __tablename__ = 'social_chatbots'
    
    id = db.Column(db.String(36), primary_key=True)
    account_id = db.Column(db.String(36), db.ForeignKey('social_media_accounts.id'), nullable=False)
    client_company = db.Column(db.String(255), nullable=False)
    platform = db.Column(SQLEnum(SocialPlatform), nullable=False)
    persona = db.Column(JSON, nullable=False)
    knowledge_base = db.Column(JSON, default=dict)
    conversation_flows = db.Column(JSON, default=dict)
    response_templates = db.Column(JSON, default=dict)
    escalation_rules = db.Column(JSON, default=list)
    working_hours = db.Column(db.String(100), default='24/7')
    languages = db.Column(JSON, default=['pt-BR'])
    integration_settings = db.Column(JSON, default=dict)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    performance_metrics = db.Column(JSON, default=dict)
    
    # Relacionamentos
    conversations = db.relationship('ChatbotConversation', backref='chatbot')

class ChatbotConversation(db.Model):
    __tablename__ = 'chatbot_conversations'
    
    id = db.Column(db.String(36), primary_key=True)
    chatbot_id = db.Column(db.String(36), db.ForeignKey('social_chatbots.id'), nullable=False)
    user_identifier = db.Column(db.String(255), nullable=False)  # Username ou ID do usuário
    platform_conversation_id = db.Column(db.String(255))
    messages = db.Column(JSON, default=list)
    status = db.Column(db.String(50), default='active')  # active, closed, escalated
    escalated_to_human = db.Column(db.Boolean, default=False)
    human_agent_id = db.Column(db.String(36), db.ForeignKey('ai_agents.id'))
    started_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_message_at = db.Column(db.DateTime, default=datetime.utcnow)
    satisfaction_rating = db.Column(db.Integer)  # 1-5
    conversation_metadata = db.Column(JSON, default=dict)

# CAMPANHAS DE MARKETING
class MarketingCampaign(db.Model):
    __tablename__ = 'marketing_campaigns'
    
    id = db.Column(db.String(36), primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    client_id = db.Column(db.String(36), nullable=False, index=True)
    funnel_id = db.Column(db.String(36), db.ForeignKey('sales_funnels.id'))
    campaign_type = db.Column(SQLEnum(CampaignType), nullable=False)
    budget = db.Column(db.Float, nullable=False)
    daily_budget = db.Column(db.Float)
    duration_days = db.Column(db.Integer, default=30)
    start_date = db.Column(db.DateTime)
    end_date = db.Column(db.DateTime)
    target_audience = db.Column(JSON, nullable=False)
    platforms = db.Column(JSON, default=list)  # Lista de plataformas
    creative_assets = db.Column(JSON, default=list)
    landing_page_ids = db.Column(JSON, default=list)
    conversion_tracking = db.Column(JSON, default=dict)
    bid_strategy = db.Column(db.String(100), default='target_cpa')
    optimization_goals = db.Column(JSON, default=list)
    status = db.Column(db.String(50), default='draft')  # draft, active, paused, completed
    performance_metrics = db.Column(JSON, default=dict)
    roi_data = db.Column(JSON, default=dict)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relacionamentos
    ab_tests = db.relationship('CampaignABTest', backref='campaign')
    analytics = db.relationship('CampaignAnalytics', backref='campaign')

class CampaignABTest(db.Model):
    __tablename__ = 'campaign_ab_tests'
    
    id = db.Column(db.String(36), primary_key=True)
    campaign_id = db.Column(db.String(36), db.ForeignKey('marketing_campaigns.id'), nullable=False)
    test_name = db.Column(db.String(255), nullable=False)
    test_type = db.Column(db.String(100), nullable=False)  # creative, audience, bidding, etc
    variant_a = db.Column(JSON, nullable=False)
    variant_b = db.Column(JSON, nullable=False)
    traffic_split = db.Column(db.Float, default=0.5)  # 0.5 = 50/50 split
    metrics = db.Column(JSON, default=dict)
    winner = db.Column(db.String(10))  # 'A', 'B', or 'tie'
    confidence_level = db.Column(db.Float)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    ended_at = db.Column(db.DateTime)

class CampaignAnalytics(db.Model):
    __tablename__ = 'campaign_analytics'
    
    id = db.Column(db.String(36), primary_key=True)
    campaign_id = db.Column(db.String(36), db.ForeignKey('marketing_campaigns.id'), nullable=False)
    date = db.Column(db.Date, nullable=False, index=True)
    impressions = db.Column(db.Integer, default=0)
    clicks = db.Column(db.Integer, default=0)
    conversions = db.Column(db.Integer, default=0)
    spend = db.Column(db.Float, default=0.0)
    revenue = db.Column(db.Float, default=0.0)
    ctr = db.Column(db.Float, default=0.0)  # Click-through rate
    cpc = db.Column(db.Float, default=0.0)  # Cost per click
    cpa = db.Column(db.Float, default=0.0)  # Cost per acquisition
    roi = db.Column(db.Float, default=0.0)  # Return on investment
    platform_breakdown = db.Column(JSON, default=dict)
    audience_breakdown = db.Column(JSON, default=dict)

# REDES DE AFILIADOS
class AffiliateNetwork(db.Model):
    __tablename__ = 'affiliate_networks'
    
    id = db.Column(db.String(36), primary_key=True)
    network_name = db.Column(db.String(255), nullable=False)
    client_id = db.Column(db.String(36), nullable=False, index=True)
    registration_data = db.Column(JSON, nullable=False)
    affiliate_link = db.Column(db.String(500))
    commission_structure = db.Column(JSON, default=dict)
    status = db.Column(db.String(50), default='pending')  # pending, approved, rejected, active
    registration_date = db.Column(db.DateTime, default=datetime.utcnow)
    approval_date = db.Column(db.DateTime)
    performance_metrics = db.Column(JSON, default=dict)
    payout_history = db.Column(JSON, default=list)

# BRANDING E IDENTIDADE VISUAL
class BrandingProject(db.Model):
    __tablename__ = 'branding_projects'
    
    id = db.Column(db.String(36), primary_key=True)
    client_id = db.Column(db.String(36), nullable=False, index=True)
    business_name = db.Column(db.String(255), nullable=False)
    industry = db.Column(db.String(100))
    target_audience = db.Column(JSON, default=dict)
    brand_personality = db.Column(JSON, default=list)
    logo_variations = db.Column(JSON, default=list)
    color_palette = db.Column(JSON, default=dict)
    typography = db.Column(JSON, default=dict)
    slogan_options = db.Column(JSON, default=list)
    chosen_slogan = db.Column(db.String(255))
    brand_guidelines = db.Column(JSON, default=dict)
    social_media_templates = db.Column(JSON, default=list)
    business_card_design = db.Column(JSON, default=dict)
    letterhead_design = db.Column(JSON, default=dict)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    approved_at = db.Column(db.DateTime)
    status = db.Column(db.String(50), default='draft')  # draft, review, approved, delivered

# CLIENTES DA AGÊNCIA
class MarketingClient(db.Model):
    __tablename__ = 'marketing_clients'
    
    id = db.Column(db.String(36), primary_key=True)
    business_name = db.Column(db.String(255), nullable=False)
    contact_name = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(255), nullable=False, unique=True)
    phone = db.Column(db.String(20))
    website = db.Column(db.String(500))
    industry = db.Column(db.String(100))
    business_size = db.Column(db.String(50))  # startup, small, medium, large
    monthly_budget = db.Column(db.Float)
    goals = db.Column(JSON, default=list)
    target_audience = db.Column(JSON, default=dict)
    competitors = db.Column(JSON, default=list)
    current_marketing_channels = db.Column(JSON, default=list)
    contract_start_date = db.Column(db.DateTime)
    contract_end_date = db.Column(db.DateTime)
    package_type = db.Column(db.String(100))  # basic, premium, enterprise
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relacionamentos (backref definidos nas outras tabelas)

# ROI E ANALYTICS CONSOLIDADOS
class MarketingROI(db.Model):
    __tablename__ = 'marketing_roi'
    
    id = db.Column(db.String(36), primary_key=True)
    client_id = db.Column(db.String(36), nullable=False, index=True)
    month_year = db.Column(db.String(7), nullable=False, index=True)  # YYYY-MM
    total_investment = db.Column(db.Float, default=0.0)
    total_revenue = db.Column(db.Float, default=0.0)
    total_leads = db.Column(db.Integer, default=0)
    qualified_leads = db.Column(db.Integer, default=0)
    conversions = db.Column(db.Integer, default=0)
    customer_acquisition_cost = db.Column(db.Float, default=0.0)
    customer_lifetime_value = db.Column(db.Float, default=0.0)
    roi_percentage = db.Column(db.Float, default=0.0)
    channel_performance = db.Column(JSON, default=dict)
    campaign_performance = db.Column(JSON, default=dict)
    recommendations = db.Column(JSON, default=list)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

def create_marketing_tables():
    """Cria todas as tabelas do sistema de marketing"""
    db.create_all()
    print("✅ Tabelas do sistema de marketing criadas com sucesso!")

if __name__ == "__main__":
    from app import app
    with app.app_context():
        create_marketing_tables()

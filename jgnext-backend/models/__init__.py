# Exporta o objeto db para uso em outros módulos
from extensions import db
from .user import User
from .plan import Plan
from .agent import AIAgent, AgentActivity, SystemMetrics
from .credit import Credit
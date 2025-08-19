# -*- coding: utf-8 -*-
"""
SECURITY MIDDLEWARE - JGNEXT
============================
Middleware de segurança que protege todas as rotas automaticamente
"""

from flask import request, jsonify, g
from functools import wraps
from security_fortress import JGNEXTSecurityFortress
from realtime_monitoring import SecurityMetricsCollector
import time
import json

class SecurityMiddleware:
    """Middleware de segurança para Flask"""
    
    def __init__(self, app=None):
        self.app = app
        self.security_fortress = JGNEXTSecurityFortress()
        self.metrics_collector = SecurityMetricsCollector()
        
        # Rotas que não precisam de verificação de segurança
        self.excluded_routes = [
            '/static/',
            '/api/security/status',
            '/favicon.ico'
        ]
        
        if app is not None:
            self.init_app(app)
    
    def init_app(self, app):
        """Inicializa middleware com a aplicação Flask"""
        self.app = app
        
        # Registrar before_request handler
        app.before_request(self.before_request)
        
        # Registrar after_request handler
        app.after_request(self.after_request)
        
        # Registrar errorhandler para erros de segurança
        app.errorhandler(403)(self.security_error_handler)
        app.errorhandler(429)(self.rate_limit_error_handler)
        
        print("🛡️ Security Middleware ativado")
    
    def before_request(self):
        """Executado antes de cada request"""
        
        # Verificar se rota deve ser ignorada
        if self._should_exclude_route(request.path):
            return None
        
        # Marcar tempo de início
        g.request_start_time = time.time()
        
        # 1. Verificação de IP
        client_ip = self._get_client_ip()
        
        # Verificar se IP está bloqueado
        if self.security_fortress.network_security.is_ip_blocked(client_ip):
            self._log_security_event("blocked_ip_access", client_ip, "high")
            return jsonify({
                "error": "Access denied",
                "code": "IP_BLOCKED"
            }), 403
        
        # Verificar rate limiting
        if self.security_fortress.network_security.is_rate_limited(client_ip):
            self._log_security_event("rate_limit_exceeded", client_ip, "medium")
            return jsonify({
                "error": "Rate limit exceeded",
                "code": "RATE_LIMITED"
            }), 429
        
        # Verificar geo-blocking
        if self.security_fortress.network_security.is_geo_blocked(client_ip):
            self._log_security_event("geo_blocked_access", client_ip, "medium")
            return jsonify({
                "error": "Access denied from your location",
                "code": "GEO_BLOCKED"
            }), 403
        
        # 2. Verificação de Headers suspeitos
        if self._check_suspicious_headers():
            self._log_security_event("suspicious_headers", client_ip, "medium")
            return jsonify({
                "error": "Suspicious request headers",
                "code": "INVALID_HEADERS"
            }), 403
        
        # 3. Sanitização de entrada para requests com dados
        if request.method in ['POST', 'PUT', 'PATCH']:
            if not self._sanitize_request_data():
                self._log_security_event("malicious_input_detected", client_ip, "high")
                return jsonify({
                    "error": "Malicious input detected",
                    "code": "MALICIOUS_INPUT"
                }), 403
        
        # 4. Verificação de tamanho do request
        if self._check_request_size():
            self._log_security_event("oversized_request", client_ip, "medium")
            return jsonify({
                "error": "Request too large",
                "code": "REQUEST_TOO_LARGE"
            }), 413
        
        # 5. Incrementar contador de requests
        self.security_fortress.network_security._increment_request_count(client_ip)
        
        # Armazenar informações no contexto
        g.client_ip = client_ip
        g.security_passed = True
        
        return None
    
    def after_request(self, response):
        """Executado após cada request"""
        
        if self._should_exclude_route(request.path):
            return response
        
        # Calcular tempo de resposta
        if hasattr(g, 'request_start_time'):
            response_time = time.time() - g.request_start_time
            response.headers['X-Response-Time'] = f"{response_time:.3f}s"
        
        # Adicionar headers de segurança
        self._add_security_headers(response)
        
        # Log da requisição
        if hasattr(g, 'client_ip'):
            self._log_request(g.client_ip, response.status_code, response_time if 'response_time' in locals() else 0)
        
        return response
    
    def _should_exclude_route(self, path):
        """Verifica se rota deve ser excluída da verificação"""
        for excluded in self.excluded_routes:
            if path.startswith(excluded):
                return True
        return False
    
    def _get_client_ip(self):
        """Obtém IP real do cliente"""
        # Verificar headers de proxy
        if request.headers.get('X-Forwarded-For'):
            return request.headers.get('X-Forwarded-For').split(',')[0].strip()
        elif request.headers.get('X-Real-IP'):
            return request.headers.get('X-Real-IP')
        else:
            return request.remote_addr
    
    def _check_suspicious_headers(self):
        """Verifica headers suspeitos"""
        suspicious_patterns = [
            'sqlmap',
            'nmap',
            'nikto',
            'burp',
            'owasp',
            'inject',
            'xss',
            'script'
        ]
        
        for header_name, header_value in request.headers:
            header_value_lower = str(header_value).lower()
            for pattern in suspicious_patterns:
                if pattern in header_value_lower:
                    return True
        
        return False
    
    def _sanitize_request_data(self):
        """Sanitiza dados da requisição"""
        try:
            # Verificar Content-Type
            content_type = request.content_type or ''
            
            if 'application/json' in content_type:
                # Verificar JSON
                if request.data:
                    try:
                        json_data = request.get_json()
                        if json_data:
                            sanitized = self._sanitize_json_data(json_data)
                            # Se dados foram alterados significativamente, é suspeito
                            if self._is_significantly_different(json_data, sanitized):
                                return False
                    except:
                        # JSON malformado
                        return False
            
            elif 'application/x-www-form-urlencoded' in content_type:
                # Verificar form data
                for key, value in request.form.items():
                    sanitized = self.security_fortress.input_sanitizer.sanitize_input(value, 'form')
                    if sanitized != value:
                        # Input foi sanitizado = possível ataque
                        return False
            
            elif 'multipart/form-data' in content_type:
                # Verificar upload de arquivos
                for file_key in request.files:
                    file = request.files[file_key]
                    if file and file.filename:
                        # Verificar arquivo
                        scan_result = self.security_fortress.file_scanner.scan_uploaded_file(file)
                        if not scan_result['is_safe']:
                            return False
            
            return True
            
        except Exception as e:
            # Em caso de erro, bloquear por segurança
            return False
    
    def _sanitize_json_data(self, data):
        """Sanitiza dados JSON recursivamente"""
        if isinstance(data, dict):
            return {k: self._sanitize_json_data(v) for k, v in data.items()}
        elif isinstance(data, list):
            return [self._sanitize_json_data(item) for item in data]
        elif isinstance(data, str):
            return self.security_fortress.input_sanitizer.sanitize_input(data, 'json')
        else:
            return data
    
    def _is_significantly_different(self, original, sanitized):
        """Verifica se sanitização alterou significativamente os dados"""
        try:
            original_str = json.dumps(original, sort_keys=True)
            sanitized_str = json.dumps(sanitized, sort_keys=True)
            
            # Se diferença for maior que 10%, consideramos suspeito
            diff_ratio = abs(len(original_str) - len(sanitized_str)) / len(original_str)
            return diff_ratio > 0.1
            
        except:
            return True
    
    def _check_request_size(self):
        """Verifica tamanho da requisição"""
        max_size = 10 * 1024 * 1024  # 10MB
        
        content_length = request.content_length
        if content_length and content_length > max_size:
            return True
        
        return False
    
    def _add_security_headers(self, response):
        """Adiciona headers de segurança"""
        security_headers = {
            'X-Content-Type-Options': 'nosniff',
            'X-Frame-Options': 'DENY',
            'X-XSS-Protection': '1; mode=block',
            'Strict-Transport-Security': 'max-age=31536000; includeSubDomains',
            'Content-Security-Policy': "default-src 'self'; script-src 'self' 'unsafe-inline' 'unsafe-eval'; style-src 'self' 'unsafe-inline';",
            'Referrer-Policy': 'strict-origin-when-cross-origin',
            'Permissions-Policy': 'geolocation=(), microphone=(), camera=()',
            'X-Powered-By': 'JGNEXT-Security'
        }
        
        for header, value in security_headers.items():
            response.headers[header] = value
    
    def _log_security_event(self, event_type, ip, severity):
        """Log de evento de segurança"""
        try:
            details = {
                "url": request.url,
                "method": request.method,
                "user_agent": request.headers.get('User-Agent', ''),
                "headers": dict(request.headers)
            }
            
            self.metrics_collector.record_security_event(
                event_type, ip, severity, details
            )
        except:
            pass
    
    def _log_request(self, ip, status_code, response_time):
        """Log de requisição normal"""
        try:
            if status_code >= 400:
                severity = "high" if status_code >= 500 else "medium"
                self.metrics_collector.record_security_event(
                    "http_error",
                    ip,
                    severity,
                    {
                        "status_code": status_code,
                        "url": request.url,
                        "response_time": response_time
                    }
                )
        except:
            pass
    
    def security_error_handler(self, error):
        """Handler para erros de segurança 403"""
        return jsonify({
            "error": "Security violation detected",
            "message": "Your request has been blocked for security reasons",
            "timestamp": time.time(),
            "request_id": request.headers.get('X-Request-ID', 'unknown')
        }), 403
    
    def rate_limit_error_handler(self, error):
        """Handler para erros de rate limit 429"""
        return jsonify({
            "error": "Rate limit exceeded",
            "message": "Too many requests. Please try again later",
            "retry_after": 60,
            "timestamp": time.time()
        }), 429

def require_security_level(level='medium'):
    """Decorator para exigir nível específico de segurança"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not hasattr(g, 'security_passed') or not g.security_passed:
                return jsonify({
                    "error": "Security verification required",
                    "code": "SECURITY_REQUIRED"
                }), 403
            
            # Verificações adicionais baseadas no nível
            if level == 'high':
                # Exigir autenticação adicional para nível alto
                auth_header = request.headers.get('Authorization')
                if not auth_header or not auth_header.startswith('Bearer '):
                    return jsonify({
                        "error": "High security level requires authentication",
                        "code": "AUTH_REQUIRED"
                    }), 401
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

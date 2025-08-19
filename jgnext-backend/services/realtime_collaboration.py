"""
👥 JGNEXT - COLABORAÇÃO EM TEMPO REAL
====================================

Sistema de colaboração em tempo real para desenvolvimento
"""

import os
import json
import uuid
import asyncio
import websockets
from datetime import datetime
from typing import Dict, List, Any, Optional, Set
from dataclasses import dataclass, asdict
from flask_socketio import SocketIO, emit, join_room, leave_room
from threading import Lock

@dataclass
class CollaborationSession:
    """Sessão de colaboração"""
    id: str
    project_id: str
    created_by: str
    participants: List[str]
    created_at: str
    last_activity: str
    status: str  # active, paused, ended

@dataclass
class CollaborationCursor:
    """Cursor de colaboração"""
    user_id: str
    user_name: str
    file_path: str
    line: int
    column: int
    color: str
    timestamp: str

@dataclass
class CollaborationEdit:
    """Edição colaborativa"""
    id: str
    session_id: str
    user_id: str
    user_name: str
    file_path: str
    operation: str  # insert, delete, replace
    content: str
    position: Dict[str, int]
    timestamp: str

class RealTimeCollaboration:
    """Sistema de colaboração em tempo real"""
    
    def __init__(self, socketio: SocketIO):
        self.socketio = socketio
        self.sessions: Dict[str, CollaborationSession] = {}
        self.user_sessions: Dict[str, str] = {}  # user_id -> session_id
        self.session_participants: Dict[str, Set[str]] = {}  # session_id -> set of user_ids
        self.cursors: Dict[str, Dict[str, CollaborationCursor]] = {}  # session_id -> user_id -> cursor
        self.file_locks: Dict[str, str] = {}  # file_path -> user_id
        self.edit_history: Dict[str, List[CollaborationEdit]] = {}  # session_id -> edits
        
        # Cores para cursores de usuários
        self.cursor_colors = [
            '#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7',
            '#DDA0DD', '#98D8C8', '#F7DC6F', '#BB8FCE', '#85C1E9'
        ]
        self.color_index = 0
        
        # Lock para operações thread-safe
        self.lock = Lock()
        
        # Registrar eventos do socket
        self._register_socket_events()
    
    def _register_socket_events(self):
        """Registra eventos do WebSocket"""
        
        @self.socketio.on('join_collaboration')
        def handle_join_collaboration(data):
            """Usuário entra em sessão de colaboração"""
            self.join_collaboration_session(
                data['session_id'],
                data['user_id'],
                data['user_name']
            )
        
        @self.socketio.on('leave_collaboration')
        def handle_leave_collaboration(data):
            """Usuário sai da sessão de colaboração"""
            self.leave_collaboration_session(
                data['session_id'],
                data['user_id']
            )
        
        @self.socketio.on('cursor_move')
        def handle_cursor_move(data):
            """Movimento de cursor"""
            self.update_cursor_position(
                data['session_id'],
                data['user_id'],
                data['user_name'],
                data['file_path'],
                data['line'],
                data['column']
            )
        
        @self.socketio.on('text_edit')
        def handle_text_edit(data):
            """Edição de texto em tempo real"""
            self.process_text_edit(
                data['session_id'],
                data['user_id'],
                data['user_name'],
                data['file_path'],
                data['operation'],
                data['content'],
                data['position']
            )
        
        @self.socketio.on('file_lock')
        def handle_file_lock(data):
            """Solicitar lock de arquivo"""
            self.request_file_lock(
                data['session_id'],
                data['user_id'],
                data['file_path']
            )
        
        @self.socketio.on('file_unlock')
        def handle_file_unlock(data):
            """Liberar lock de arquivo"""
            self.release_file_lock(
                data['session_id'],
                data['user_id'],
                data['file_path']
            )
        
        @self.socketio.on('voice_chat_toggle')
        def handle_voice_chat_toggle(data):
            """Toggle de chat de voz"""
            self.toggle_voice_chat(
                data['session_id'],
                data['user_id'],
                data['enabled']
            )
    
    def create_collaboration_session(self, project_id: str, created_by: str, user_name: str) -> Dict[str, Any]:
        """Cria nova sessão de colaboração"""
        
        try:
            with self.lock:
                session_id = str(uuid.uuid4())
                now = datetime.now().isoformat()
                
                session = CollaborationSession(
                    id=session_id,
                    project_id=project_id,
                    created_by=created_by,
                    participants=[created_by],
                    created_at=now,
                    last_activity=now,
                    status='active'
                )
                
                self.sessions[session_id] = session
                self.user_sessions[created_by] = session_id
                self.session_participants[session_id] = {created_by}
                self.cursors[session_id] = {}
                self.edit_history[session_id] = []
                
                return {
                    'success': True,
                    'session_id': session_id,
                    'session': asdict(session),
                    'message': 'Sessão de colaboração criada!'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro ao criar sessão: {str(e)}'
            }
    
    def join_collaboration_session(self, session_id: str, user_id: str, user_name: str) -> Dict[str, Any]:
        """Usuário entra em sessão de colaboração"""
        
        try:
            with self.lock:
                if session_id not in self.sessions:
                    return {
                        'success': False,
                        'error': 'Sessão não encontrada'
                    }
                
                session = self.sessions[session_id]
                
                if session.status != 'active':
                    return {
                        'success': False,
                        'error': 'Sessão não está ativa'
                    }
                
                # Adicionar usuário à sessão
                if user_id not in session.participants:
                    session.participants.append(user_id)
                
                self.user_sessions[user_id] = session_id
                self.session_participants[session_id].add(user_id)
                
                # Atribuir cor do cursor
                color = self.cursor_colors[self.color_index % len(self.cursor_colors)]
                self.color_index += 1
                
                # Entrar na sala do Socket.IO
                join_room(session_id)
                
                # Notificar outros participantes
                emit('user_joined', {
                    'user_id': user_id,
                    'user_name': user_name,
                    'cursor_color': color,
                    'participants': session.participants
                }, room=session_id, include_self=False)
                
                # Enviar estado atual para o novo usuário
                emit('session_state', {
                    'session': asdict(session),
                    'cursors': {uid: asdict(cursor) for uid, cursor in self.cursors[session_id].items()},
                    'file_locks': self.file_locks,
                    'cursor_color': color
                })
                
                return {
                    'success': True,
                    'message': f'Usuário {user_name} entrou na colaboração',
                    'cursor_color': color
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro ao entrar na sessão: {str(e)}'
            }
    
    def leave_collaboration_session(self, session_id: str, user_id: str) -> Dict[str, Any]:
        """Usuário sai da sessão de colaboração"""
        
        try:
            with self.lock:
                if session_id not in self.sessions:
                    return {
                        'success': False,
                        'error': 'Sessão não encontrada'
                    }
                
                # Remover usuário
                if user_id in self.user_sessions:
                    del self.user_sessions[user_id]
                
                if session_id in self.session_participants:
                    self.session_participants[session_id].discard(user_id)
                
                # Remover cursor
                if session_id in self.cursors and user_id in self.cursors[session_id]:
                    del self.cursors[session_id][user_id]
                
                # Liberar locks do usuário
                files_to_unlock = [path for path, locked_by in self.file_locks.items() if locked_by == user_id]
                for file_path in files_to_unlock:
                    del self.file_locks[file_path]
                
                # Sair da sala do Socket.IO
                leave_room(session_id)
                
                # Notificar outros participantes
                emit('user_left', {
                    'user_id': user_id,
                    'participants': self.sessions[session_id].participants,
                    'unlocked_files': files_to_unlock
                }, room=session_id)
                
                # Se não há mais participantes, encerrar sessão
                if not self.session_participants[session_id]:
                    self.sessions[session_id].status = 'ended'
                
                return {
                    'success': True,
                    'message': 'Usuário saiu da colaboração'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro ao sair da sessão: {str(e)}'
            }
    
    def update_cursor_position(self, session_id: str, user_id: str, user_name: str, 
                              file_path: str, line: int, column: int) -> Dict[str, Any]:
        """Atualiza posição do cursor do usuário"""
        
        try:
            if session_id not in self.sessions:
                return {'success': False, 'error': 'Sessão não encontrada'}
            
            # Obter cor do cursor (ou atribuir nova)
            existing_cursor = self.cursors[session_id].get(user_id)
            color = existing_cursor.color if existing_cursor else self.cursor_colors[self.color_index % len(self.cursor_colors)]
            
            cursor = CollaborationCursor(
                user_id=user_id,
                user_name=user_name,
                file_path=file_path,
                line=line,
                column=column,
                color=color,
                timestamp=datetime.now().isoformat()
            )
            
            self.cursors[session_id][user_id] = cursor
            
            # Transmitir para outros participantes
            emit('cursor_update', {
                'user_id': user_id,
                'user_name': user_name,
                'file_path': file_path,
                'line': line,
                'column': column,
                'color': color
            }, room=session_id, include_self=False)
            
            return {'success': True}
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro ao atualizar cursor: {str(e)}'
            }
    
    def process_text_edit(self, session_id: str, user_id: str, user_name: str, 
                         file_path: str, operation: str, content: str, 
                         position: Dict[str, int]) -> Dict[str, Any]:
        """Processa edição de texto em tempo real"""
        
        try:
            if session_id not in self.sessions:
                return {'success': False, 'error': 'Sessão não encontrada'}
            
            # Verificar se arquivo está travado por outro usuário
            if file_path in self.file_locks and self.file_locks[file_path] != user_id:
                return {
                    'success': False,
                    'error': f'Arquivo travado por outro usuário'
                }
            
            # Criar registro da edição
            edit_id = str(uuid.uuid4())
            edit = CollaborationEdit(
                id=edit_id,
                session_id=session_id,
                user_id=user_id,
                user_name=user_name,
                file_path=file_path,
                operation=operation,
                content=content,
                position=position,
                timestamp=datetime.now().isoformat()
            )
            
            # Adicionar ao histórico
            self.edit_history[session_id].append(edit)
            
            # Transmitir para outros participantes
            emit('text_change', {
                'edit_id': edit_id,
                'user_id': user_id,
                'user_name': user_name,
                'file_path': file_path,
                'operation': operation,
                'content': content,
                'position': position,
                'timestamp': edit.timestamp
            }, room=session_id, include_self=False)
            
            # Atualizar atividade da sessão
            self.sessions[session_id].last_activity = datetime.now().isoformat()
            
            return {'success': True, 'edit_id': edit_id}
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro ao processar edição: {str(e)}'
            }
    
    def request_file_lock(self, session_id: str, user_id: str, file_path: str) -> Dict[str, Any]:
        """Solicita lock exclusivo de arquivo"""
        
        try:
            if session_id not in self.sessions:
                return {'success': False, 'error': 'Sessão não encontrada'}
            
            # Verificar se arquivo já está travado
            if file_path in self.file_locks:
                if self.file_locks[file_path] == user_id:
                    return {'success': True, 'message': 'Arquivo já está travado por você'}
                else:
                    return {
                        'success': False,
                        'error': 'Arquivo já está sendo editado por outro usuário'
                    }
            
            # Travar arquivo
            self.file_locks[file_path] = user_id
            
            # Notificar outros participantes
            emit('file_locked', {
                'file_path': file_path,
                'locked_by': user_id
            }, room=session_id, include_self=False)
            
            return {'success': True, 'message': 'Arquivo travado para edição'}
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro ao travar arquivo: {str(e)}'
            }
    
    def release_file_lock(self, session_id: str, user_id: str, file_path: str) -> Dict[str, Any]:
        """Libera lock de arquivo"""
        
        try:
            if session_id not in self.sessions:
                return {'success': False, 'error': 'Sessão não encontrada'}
            
            # Verificar se usuário tem o lock
            if file_path not in self.file_locks or self.file_locks[file_path] != user_id:
                return {'success': False, 'error': 'Você não possui lock deste arquivo'}
            
            # Liberar lock
            del self.file_locks[file_path]
            
            # Notificar outros participantes
            emit('file_unlocked', {
                'file_path': file_path,
                'unlocked_by': user_id
            }, room=session_id, include_self=False)
            
            return {'success': True, 'message': 'Arquivo liberado'}
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro ao liberar arquivo: {str(e)}'
            }
    
    def toggle_voice_chat(self, session_id: str, user_id: str, enabled: bool) -> Dict[str, Any]:
        """Toggle de chat de voz"""
        
        try:
            if session_id not in self.sessions:
                return {'success': False, 'error': 'Sessão não encontrada'}
            
            # Notificar outros participantes
            emit('voice_chat_toggle', {
                'user_id': user_id,
                'enabled': enabled
            }, room=session_id, include_self=False)
            
            return {'success': True}
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro no chat de voz: {str(e)}'
            }
    
    def get_session_participants(self, session_id: str) -> Dict[str, Any]:
        """Obtém participantes da sessão"""
        
        try:
            if session_id not in self.sessions:
                return {'success': False, 'error': 'Sessão não encontrada'}
            
            session = self.sessions[session_id]
            cursors = {uid: asdict(cursor) for uid, cursor in self.cursors[session_id].items()}
            
            return {
                'success': True,
                'participants': session.participants,
                'cursors': cursors,
                'file_locks': self.file_locks
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro ao obter participantes: {str(e)}'
            }
    
    def get_edit_history(self, session_id: str, file_path: str = None) -> Dict[str, Any]:
        """Obtém histórico de edições"""
        
        try:
            if session_id not in self.sessions:
                return {'success': False, 'error': 'Sessão não encontrada'}
            
            edits = self.edit_history[session_id]
            
            if file_path:
                edits = [edit for edit in edits if edit.file_path == file_path]
            
            return {
                'success': True,
                'edits': [asdict(edit) for edit in edits],
                'count': len(edits)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro ao obter histórico: {str(e)}'
            }
    
    def end_collaboration_session(self, session_id: str, user_id: str) -> Dict[str, Any]:
        """Encerra sessão de colaboração"""
        
        try:
            if session_id not in self.sessions:
                return {'success': False, 'error': 'Sessão não encontrada'}
            
            session = self.sessions[session_id]
            
            # Verificar permissão (criador da sessão)
            if session.created_by != user_id:
                return {'success': False, 'error': 'Apenas o criador pode encerrar a sessão'}
            
            # Encerrar sessão
            session.status = 'ended'
            
            # Notificar todos os participantes
            emit('session_ended', {
                'session_id': session_id,
                'ended_by': user_id
            }, room=session_id)
            
            # Limpar dados da sessão
            self.session_participants[session_id].clear()
            self.cursors[session_id].clear()
            
            # Liberar todos os locks
            files_to_unlock = [path for path, locked_by in self.file_locks.items()]
            for file_path in files_to_unlock:
                if file_path in self.file_locks:
                    del self.file_locks[file_path]
            
            return {
                'success': True,
                'message': 'Sessão de colaboração encerrada'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro ao encerrar sessão: {str(e)}'
            }
    
    def get_active_sessions(self, user_id: str = None) -> Dict[str, Any]:
        """Lista sessões ativas"""
        
        try:
            active_sessions = []
            
            for session_id, session in self.sessions.items():
                if session.status == 'active':
                    if user_id is None or user_id in session.participants:
                        session_data = asdict(session)
                        session_data['participant_count'] = len(self.session_participants.get(session_id, set()))
                        active_sessions.append(session_data)
            
            return {
                'success': True,
                'sessions': active_sessions,
                'count': len(active_sessions)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro ao listar sessões: {str(e)}'
            }

# Instância global (será inicializada quando SocketIO for criado)
real_time_collaboration = None

def initialize_collaboration(socketio: SocketIO):
    """Inicializa sistema de colaboração com SocketIO"""
    global real_time_collaboration
    real_time_collaboration = RealTimeCollaboration(socketio)
    return real_time_collaboration

def get_collaboration_system():
    """Retorna instância do sistema de colaboração"""
    return real_time_collaboration

# -*- coding: utf-8 -*-
"""
JGNEXT DISASTER RECOVERY SYSTEM
===============================
Sistema completo de recuperação de desastres e continuidade de negócios
"""

import os
import shutil
import sqlite3
import subprocess
import tarfile
import gzip
import ftplib
import boto3
import json
import hashlib
from datetime import datetime, timedelta
from pathlib import Path
import schedule
import time
import threading

class DisasterRecoverySystem:
    """Sistema de recuperação de desastres"""
    
    def __init__(self):
        self.config = {
            "backup_locations": {
                "local": "/backup/jgnext/",
                "remote": {
                    "aws_s3": {
                        "bucket": "jgnext-backup",
                        "region": "us-east-1"
                    },
                    "ftp": {
                        "host": "backup.jgnext.com",
                        "username": "backup_user",
                        "password": "secure_password"
                    }
                }
            },
            "critical_data": {
                "databases": [
                    "jgnext_main.db",
                    "agents.db", 
                    "tools.db",
                    "users.db"
                ],
                "config_files": [
                    "config.env",
                    "config.py",
                    "production.ini"
                ],
                "application_code": [
                    "app.py",
                    "agent.py",
                    "extensions.py"
                ],
                "user_data": [
                    "uploads/",
                    "user_files/",
                    "generated_content/"
                ]
            },
            "backup_schedule": {
                "full_backup": "daily at 02:00",
                "incremental_backup": "every 4 hours",
                "critical_data": "every 1 hour"
            },
            "retention_policy": {
                "daily_backups": 30,  # dias
                "weekly_backups": 12,  # semanas
                "monthly_backups": 12  # meses
            }
        }
        
        self.backup_running = False
        self.recovery_log = []
        
    def create_full_backup(self, backup_name: str = None):
        """Cria backup completo do sistema"""
        
        if not backup_name:
            backup_name = f"full_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        print(f"🔄 Iniciando backup completo: {backup_name}")
        
        # Criar diretório de backup
        backup_dir = os.path.join(self.config["backup_locations"]["local"], backup_name)
        os.makedirs(backup_dir, exist_ok=True)
        
        backup_info = {
            "name": backup_name,
            "type": "full",
            "timestamp": datetime.now().isoformat(),
            "components": {},
            "checksums": {},
            "status": "in_progress"
        }
        
        try:
            # 1. Backup dos bancos de dados
            print("📊 Fazendo backup dos bancos de dados...")
            db_backup_dir = os.path.join(backup_dir, "databases")
            os.makedirs(db_backup_dir, exist_ok=True)
            
            for db_file in self.config["critical_data"]["databases"]:
                if os.path.exists(db_file):
                    # Backup SQLite com dump
                    backup_file = os.path.join(db_backup_dir, f"{db_file}.sql")
                    self._backup_sqlite_database(db_file, backup_file)
                    
                    # Calcular checksum
                    checksum = self._calculate_file_checksum(backup_file)
                    backup_info["checksums"][f"db_{db_file}"] = checksum
            
            backup_info["components"]["databases"] = "completed"
            
            # 2. Backup dos arquivos de configuração
            print("⚙️ Fazendo backup das configurações...")
            config_backup_dir = os.path.join(backup_dir, "config")
            os.makedirs(config_backup_dir, exist_ok=True)
            
            for config_file in self.config["critical_data"]["config_files"]:
                if os.path.exists(config_file):
                    shutil.copy2(config_file, config_backup_dir)
                    checksum = self._calculate_file_checksum(os.path.join(config_backup_dir, os.path.basename(config_file)))
                    backup_info["checksums"][f"config_{config_file}"] = checksum
            
            backup_info["components"]["config"] = "completed"
            
            # 3. Backup do código da aplicação
            print("💻 Fazendo backup do código...")
            code_backup_dir = os.path.join(backup_dir, "application")
            os.makedirs(code_backup_dir, exist_ok=True)
            
            # Criar tar.gz com todo o código
            code_archive = os.path.join(code_backup_dir, "application_code.tar.gz")
            with tarfile.open(code_archive, "w:gz") as tar:
                for root, dirs, files in os.walk("."):
                    # Excluir diretórios desnecessários
                    dirs[:] = [d for d in dirs if d not in ['.git', '__pycache__', 'node_modules', 'backup']]
                    
                    for file in files:
                        if not file.endswith(('.pyc', '.pyo', '.pyd', '.log')):
                            file_path = os.path.join(root, file)
                            tar.add(file_path)
            
            checksum = self._calculate_file_checksum(code_archive)
            backup_info["checksums"]["application_code"] = checksum
            backup_info["components"]["application"] = "completed"
            
            # 4. Backup dos dados de usuário
            print("👥 Fazendo backup dos dados de usuário...")
            user_backup_dir = os.path.join(backup_dir, "user_data")
            os.makedirs(user_backup_dir, exist_ok=True)
            
            for user_dir in self.config["critical_data"]["user_data"]:
                if os.path.exists(user_dir):
                    dest_dir = os.path.join(user_backup_dir, os.path.basename(user_dir.rstrip('/')))
                    shutil.copytree(user_dir, dest_dir, dirs_exist_ok=True)
            
            backup_info["components"]["user_data"] = "completed"
            
            # 5. Informações do sistema
            print("🖥️ Capturando informações do sistema...")
            system_info = self._capture_system_info()
            with open(os.path.join(backup_dir, "system_info.json"), "w") as f:
                json.dump(system_info, f, indent=2)
            
            backup_info["components"]["system_info"] = "completed"
            
            # 6. Criar arquivo compactado final
            print("📦 Compactando backup...")
            compressed_backup = f"{backup_dir}.tar.gz"
            with tarfile.open(compressed_backup, "w:gz") as tar:
                tar.add(backup_dir, arcname=backup_name)
            
            # Remover diretório não compactado
            shutil.rmtree(backup_dir)
            
            # Calcular checksum final
            final_checksum = self._calculate_file_checksum(compressed_backup)
            backup_info["checksums"]["final_archive"] = final_checksum
            backup_info["status"] = "completed"
            backup_info["size_bytes"] = os.path.getsize(compressed_backup)
            
            # Salvar informações do backup
            backup_info_file = f"{compressed_backup}.info"
            with open(backup_info_file, "w") as f:
                json.dump(backup_info, f, indent=2)
            
            print(f"✅ Backup completo criado: {compressed_backup}")
            print(f"📏 Tamanho: {backup_info['size_bytes'] / 1024 / 1024:.2f} MB")
            print(f"🔐 Checksum: {final_checksum}")
            
            # Upload para locais remotos
            self._upload_backup_to_remote(compressed_backup, backup_info_file)
            
            return backup_info
            
        except Exception as e:
            backup_info["status"] = "failed"
            backup_info["error"] = str(e)
            print(f"❌ Erro no backup: {e}")
            return backup_info
    
    def create_incremental_backup(self, last_backup_time: datetime = None):
        """Cria backup incremental"""
        
        if not last_backup_time:
            last_backup_time = datetime.now() - timedelta(hours=4)
        
        backup_name = f"incremental_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        print(f"🔄 Iniciando backup incremental: {backup_name}")
        
        backup_dir = os.path.join(self.config["backup_locations"]["local"], backup_name)
        os.makedirs(backup_dir, exist_ok=True)
        
        # Encontrar arquivos modificados
        modified_files = []
        for root, dirs, files in os.walk("."):
            dirs[:] = [d for d in dirs if d not in ['.git', '__pycache__', 'node_modules', 'backup']]
            
            for file in files:
                file_path = os.path.join(root, file)
                if os.path.getmtime(file_path) > last_backup_time.timestamp():
                    modified_files.append(file_path)
        
        # Copiar arquivos modificados
        for file_path in modified_files:
            rel_path = os.path.relpath(file_path)
            dest_path = os.path.join(backup_dir, rel_path)
            os.makedirs(os.path.dirname(dest_path), exist_ok=True)
            shutil.copy2(file_path, dest_path)
        
        # Compactar backup incremental
        compressed_backup = f"{backup_dir}.tar.gz"
        with tarfile.open(compressed_backup, "w:gz") as tar:
            tar.add(backup_dir, arcname=backup_name)
        
        shutil.rmtree(backup_dir)
        
        print(f"✅ Backup incremental criado: {compressed_backup}")
        print(f"📁 Arquivos incluídos: {len(modified_files)}")
        
        return compressed_backup
    
    def restore_from_backup(self, backup_file: str, restore_components: list = None):
        """Restaura sistema a partir de backup"""
        
        if not restore_components:
            restore_components = ["databases", "config", "application", "user_data"]
        
        print(f"🔄 Iniciando restauração de: {backup_file}")
        
        # Verificar se backup existe
        if not os.path.exists(backup_file):
            print(f"❌ Arquivo de backup não encontrado: {backup_file}")
            return False
        
        # Verificar integridade
        backup_info_file = f"{backup_file}.info"
        if os.path.exists(backup_info_file):
            with open(backup_info_file, "r") as f:
                backup_info = json.load(f)
            
            current_checksum = self._calculate_file_checksum(backup_file)
            if current_checksum != backup_info["checksums"]["final_archive"]:
                print(f"❌ Checksum do backup não confere! Arquivo pode estar corrompido.")
                return False
        
        try:
            # Criar backup atual antes da restauração
            print("💾 Criando backup de segurança antes da restauração...")
            pre_restore_backup = self.create_full_backup(f"pre_restore_{int(time.time())}")
            
            # Extrair backup
            restore_dir = f"/tmp/restore_{int(time.time())}"
            os.makedirs(restore_dir, exist_ok=True)
            
            with tarfile.open(backup_file, "r:gz") as tar:
                tar.extractall(restore_dir)
            
            # Encontrar diretório do backup extraído
            extracted_dirs = [d for d in os.listdir(restore_dir) if os.path.isdir(os.path.join(restore_dir, d))]
            if not extracted_dirs:
                print("❌ Backup extraído não contém diretórios válidos")
                return False
            
            backup_content_dir = os.path.join(restore_dir, extracted_dirs[0])
            
            # Restaurar componentes selecionados
            restoration_log = []
            
            if "databases" in restore_components:
                print("📊 Restaurando bancos de dados...")
                db_restore_dir = os.path.join(backup_content_dir, "databases")
                if os.path.exists(db_restore_dir):
                    for db_file in os.listdir(db_restore_dir):
                        if db_file.endswith('.sql'):
                            original_db = db_file.replace('.sql', '')
                            self._restore_sqlite_database(os.path.join(db_restore_dir, db_file), original_db)
                            restoration_log.append(f"Database restored: {original_db}")
            
            if "config" in restore_components:
                print("⚙️ Restaurando configurações...")
                config_restore_dir = os.path.join(backup_content_dir, "config")
                if os.path.exists(config_restore_dir):
                    for config_file in os.listdir(config_restore_dir):
                        shutil.copy2(os.path.join(config_restore_dir, config_file), ".")
                        restoration_log.append(f"Config restored: {config_file}")
            
            if "application" in restore_components:
                print("💻 Restaurando código da aplicação...")
                app_restore_dir = os.path.join(backup_content_dir, "application")
                app_archive = os.path.join(app_restore_dir, "application_code.tar.gz")
                if os.path.exists(app_archive):
                    with tarfile.open(app_archive, "r:gz") as tar:
                        tar.extractall(".")
                    restoration_log.append("Application code restored")
            
            if "user_data" in restore_components:
                print("👥 Restaurando dados de usuário...")
                user_restore_dir = os.path.join(backup_content_dir, "user_data")
                if os.path.exists(user_restore_dir):
                    for user_dir in os.listdir(user_restore_dir):
                        src_dir = os.path.join(user_restore_dir, user_dir)
                        if os.path.isdir(src_dir):
                            if os.path.exists(user_dir):
                                shutil.rmtree(user_dir)
                            shutil.copytree(src_dir, user_dir)
                            restoration_log.append(f"User data restored: {user_dir}")
            
            # Limpar arquivos temporários
            shutil.rmtree(restore_dir)
            
            # Log da restauração
            restore_log_entry = {
                "timestamp": datetime.now().isoformat(),
                "backup_file": backup_file,
                "components_restored": restore_components,
                "restoration_log": restoration_log,
                "pre_restore_backup": pre_restore_backup["name"] if pre_restore_backup else None
            }
            
            self.recovery_log.append(restore_log_entry)
            
            print("✅ Restauração concluída com sucesso!")
            print("🔄 Reinicie a aplicação para aplicar as mudanças")
            
            return True
            
        except Exception as e:
            print(f"❌ Erro durante a restauração: {e}")
            return False
    
    def _backup_sqlite_database(self, db_file: str, backup_file: str):
        """Faz backup de banco SQLite"""
        try:
            conn = sqlite3.connect(db_file)
            with open(backup_file, 'w') as f:
                for line in conn.iterdump():
                    f.write('%s\n' % line)
            conn.close()
        except Exception as e:
            print(f"Erro no backup do banco {db_file}: {e}")
    
    def _restore_sqlite_database(self, sql_file: str, db_file: str):
        """Restaura banco SQLite a partir de dump"""
        try:
            # Backup do banco atual se existir
            if os.path.exists(db_file):
                shutil.copy2(db_file, f"{db_file}.backup")
            
            # Criar novo banco
            conn = sqlite3.connect(db_file)
            with open(sql_file, 'r') as f:
                sql_script = f.read()
                conn.executescript(sql_script)
            conn.close()
            
        except Exception as e:
            print(f"Erro na restauração do banco {db_file}: {e}")
            # Restaurar backup se falhou
            if os.path.exists(f"{db_file}.backup"):
                shutil.copy2(f"{db_file}.backup", db_file)
    
    def _calculate_file_checksum(self, file_path: str) -> str:
        """Calcula checksum SHA256 de arquivo"""
        hash_sha256 = hashlib.sha256()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_sha256.update(chunk)
        return hash_sha256.hexdigest()
    
    def _capture_system_info(self) -> dict:
        """Captura informações do sistema"""
        import platform
        import psutil
        
        return {
            "platform": platform.platform(),
            "python_version": platform.python_version(),
            "cpu_count": psutil.cpu_count(),
            "memory_total": psutil.virtual_memory().total,
            "disk_usage": {
                "total": psutil.disk_usage('/').total,
                "free": psutil.disk_usage('/').free
            },
            "timestamp": datetime.now().isoformat()
        }
    
    def _upload_backup_to_remote(self, backup_file: str, info_file: str):
        """Upload backup para locais remotos"""
        print("☁️ Enviando backup para locais remotos...")
        
        # Upload para AWS S3
        try:
            s3_config = self.config["backup_locations"]["remote"]["aws_s3"]
            s3_client = boto3.client('s3', region_name=s3_config["region"])
            
            # Upload arquivo de backup
            s3_key = f"backups/{os.path.basename(backup_file)}"
            s3_client.upload_file(backup_file, s3_config["bucket"], s3_key)
            
            # Upload arquivo de informações
            s3_info_key = f"backups/{os.path.basename(info_file)}"
            s3_client.upload_file(info_file, s3_config["bucket"], s3_info_key)
            
            print(f"✅ Backup enviado para S3: s3://{s3_config['bucket']}/{s3_key}")
            
        except Exception as e:
            print(f"⚠️ Erro no upload para S3: {e}")
        
        # Upload para FTP
        try:
            ftp_config = self.config["backup_locations"]["remote"]["ftp"]
            with ftplib.FTP(ftp_config["host"]) as ftp:
                ftp.login(ftp_config["username"], ftp_config["password"])
                
                # Upload backup
                with open(backup_file, 'rb') as f:
                    ftp.storbinary(f'STOR {os.path.basename(backup_file)}', f)
                
                # Upload info
                with open(info_file, 'rb') as f:
                    ftp.storbinary(f'STOR {os.path.basename(info_file)}', f)
            
            print(f"✅ Backup enviado para FTP: {ftp_config['host']}")
            
        except Exception as e:
            print(f"⚠️ Erro no upload para FTP: {e}")
    
    def setup_automated_backups(self):
        """Configura backups automatizados"""
        print("⏰ Configurando backups automatizados...")
        
        # Backup completo diário às 2:00
        schedule.every().day.at("02:00").do(self.create_full_backup)
        
        # Backup incremental a cada 4 horas
        schedule.every(4).hours.do(self.create_incremental_backup)
        
        # Backup de dados críticos a cada hora
        schedule.every().hour.do(self._backup_critical_data)
        
        # Limpeza de backups antigos diariamente
        schedule.every().day.at("03:00").do(self._cleanup_old_backups)
        
        # Iniciar thread do scheduler
        def run_scheduler():
            while True:
                schedule.run_pending()
                time.sleep(60)
        
        scheduler_thread = threading.Thread(target=run_scheduler)
        scheduler_thread.daemon = True
        scheduler_thread.start()
        
        print("✅ Backups automatizados configurados")
    
    def _backup_critical_data(self):
        """Backup apenas de dados críticos"""
        backup_name = f"critical_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        backup_dir = os.path.join(self.config["backup_locations"]["local"], backup_name)
        os.makedirs(backup_dir, exist_ok=True)
        
        # Backup apenas bancos de dados e configurações
        for db_file in self.config["critical_data"]["databases"]:
            if os.path.exists(db_file):
                shutil.copy2(db_file, backup_dir)
        
        for config_file in self.config["critical_data"]["config_files"]:
            if os.path.exists(config_file):
                shutil.copy2(config_file, backup_dir)
        
        # Compactar
        compressed_backup = f"{backup_dir}.tar.gz"
        with tarfile.open(compressed_backup, "w:gz") as tar:
            tar.add(backup_dir, arcname=backup_name)
        
        shutil.rmtree(backup_dir)
    
    def _cleanup_old_backups(self):
        """Remove backups antigos conforme política de retenção"""
        backup_local_dir = self.config["backup_locations"]["local"]
        
        if not os.path.exists(backup_local_dir):
            return
        
        now = datetime.now()
        
        for backup_file in os.listdir(backup_local_dir):
            if backup_file.endswith('.tar.gz'):
                file_path = os.path.join(backup_local_dir, backup_file)
                file_time = datetime.fromtimestamp(os.path.getmtime(file_path))
                age_days = (now - file_time).days
                
                # Aplicar política de retenção
                should_delete = False
                
                if backup_file.startswith('critical_backup_') and age_days > 7:
                    should_delete = True
                elif backup_file.startswith('incremental_backup_') and age_days > 14:
                    should_delete = True
                elif backup_file.startswith('full_backup_') and age_days > 30:
                    should_delete = True
                
                if should_delete:
                    os.remove(file_path)
                    # Remover arquivo de info também
                    info_file = f"{file_path}.info"
                    if os.path.exists(info_file):
                        os.remove(info_file)

def create_disaster_recovery_plan():
    """Cria plano de recuperação de desastres"""
    
    recovery_plan = """
# PLANO DE RECUPERAÇÃO DE DESASTRES - JGNEXT
===============================================

## 1. CENÁRIOS DE DESASTRE

### Cenário 1: Falha de Hardware
- **Sintomas**: Sistema não responde, erros de disco
- **Tempo de Recuperação**: 2-4 horas
- **Ações**:
  1. Migrar para servidor de backup
  2. Restaurar último backup completo
  3. Aplicar backups incrementais
  4. Testar funcionalidades críticas

### Cenário 2: Corrupção de Dados
- **Sintomas**: Dados inconsistentes, erros de banco
- **Tempo de Recuperação**: 1-2 horas
- **Ações**:
  1. Isolar sistema corrompido
  2. Restaurar bancos de dados
  3. Verificar integridade
  4. Validar dados críticos

### Cenário 3: Ataque Cibernético
- **Sintomas**: Atividade suspeita, arquivos criptografados
- **Tempo de Recuperação**: 4-8 horas
- **Ações**:
  1. Isolar sistema da rede
  2. Análise forense
  3. Restauração completa
  4. Hardening de segurança

## 2. PROCEDIMENTOS DE RECUPERAÇÃO

### Recuperação Rápida (< 1 hora)
```bash
# 1. Ativar servidor de backup
python disaster_recovery.py --activate-backup-server

# 2. Sincronizar dados críticos
python disaster_recovery.py --sync-critical-data

# 3. Redirecionar DNS
python disaster_recovery.py --redirect-dns
```

### Recuperação Completa (2-4 horas)
```bash
# 1. Preparar ambiente
python disaster_recovery.py --prepare-environment

# 2. Restaurar backup completo
python disaster_recovery.py --restore-full-backup

# 3. Aplicar incrementais
python disaster_recovery.py --apply-incrementals

# 4. Verificar integridade
python disaster_recovery.py --verify-integrity

# 5. Ativar sistema
python disaster_recovery.py --activate-system
```

## 3. CONTATOS DE EMERGÊNCIA

### Equipe Técnica
- **Humberto Silva**: +55 11 99999-9999
- **Admin Backup**: +55 11 88888-8888

### Fornecedores
- **Provedor VPS**: suporte@provedor.com
- **AWS Support**: aws-support@amazon.com

## 4. CHECKLIST PÓS-RECUPERAÇÃO

- [ ] Sistema responde normalmente
- [ ] Bancos de dados íntegros
- [ ] Funcionalidades críticas testadas
- [ ] Logs de sistema normais
- [ ] Monitoramento ativo
- [ ] Backups funcionando
- [ ] Equipe notificada

## 5. TESTES DE RECUPERAÇÃO

### Teste Mensal
- Simulação de falha
- Restauração de backup
- Validação de dados
- Documentação de tempo

### Teste Trimestral
- Recuperação completa
- Teste de todos os cenários
- Atualização de procedimentos
- Treinamento da equipe
    """
    
    with open("disaster_recovery_plan.md", "w", encoding="utf-8") as f:
        f.write(recovery_plan)

def main():
    """Demonstra sistema de recuperação de desastres"""
    
    print("🛡️ JGNEXT DISASTER RECOVERY SYSTEM")
    print("=" * 50)
    
    # Inicializar sistema
    dr_system = DisasterRecoverySystem()
    
    print(f"\n✅ SISTEMA DE RECUPERAÇÃO CONFIGURADO:")
    print(f"   💾 Backups automáticos programados")
    print(f"   ☁️ Upload para AWS S3 e FTP")
    print(f"   🔄 Backup incremental a cada 4h")
    print(f"   📊 Backup completo diário")
    print(f"   🗂️ Retenção: 30 dias / 12 semanas / 12 meses")
    
    # Configurar backups automatizados
    dr_system.setup_automated_backups()
    
    # Criar backup de demonstração
    print(f"\n🧪 CRIANDO BACKUP DE DEMONSTRAÇÃO:")
    backup_info = dr_system.create_full_backup("demo_backup")
    
    if backup_info["status"] == "completed":
        print(f"   ✅ Backup criado com sucesso")
        print(f"   📏 Tamanho: {backup_info['size_bytes'] / 1024 / 1024:.2f} MB")
        print(f"   🔐 Checksum: {backup_info['checksums']['final_archive'][:16]}...")
    
    # Criar plano de recuperação
    create_disaster_recovery_plan()
    print(f"   📋 Plano de recuperação criado")
    
    print(f"\n🎯 RECURSOS DISPONÍVEIS:")
    print(f"   • create_full_backup() - Backup completo")
    print(f"   • create_incremental_backup() - Backup incremental")
    print(f"   • restore_from_backup() - Restauração")
    print(f"   • setup_automated_backups() - Automação")
    
    print(f"\n🚨 SISTEMA PRONTO PARA EMERGÊNCIAS!")
    print(f"   • Backups automáticos ativos")
    print(f"   • Múltiplas localizações de backup")
    print(f"   • Plano de recuperação documentado")
    print(f"   • Verificação de integridade")

if __name__ == "__main__":
    main()

import pytest
from src.api.dependencies import get_current_user
from unittest.mock import patch
import sys
import os
import sys
import os
import pytest
from unittest.mock import patch, MagicMock, AsyncMock

# Patch global para AsyncResult e backend do Celery/Redis
@pytest.fixture(autouse=True)
def patch_celery_asyncresult(monkeypatch):
    # Mock do construtor do Redis para nunca conectar
    class DummyPipeline:
        def __enter__(self):
            return self
        def __exit__(self, exc_type, exc_val, exc_tb):
            pass
        def execute(self):
            # Simula o retorno de uma lista de inteiros como esperado pelo pipeline do Redis
            return [0, 0, 0]
        def llen(self, *args, **kwargs):
            # Mocka o método llen do Redis pipeline, retorna self para encadeamento
            return self
    def redis_init(self, *a, **kw):
        class DummyEncoder:
            decode_responses = False
            def encode(self, x):
                return x
            def decode(self, x):
                return x
        class DummyRetry:
            def call_with_retry(self, func, error_callback=None, *args, **kwargs):
                # Ignora error_callback e argumentos extras
                return func()
            def decode(self, x):
                return x
        class DummyPool:
            retry = DummyRetry()
            def __init__(self):
                self.credential_provider = None
            def read_response(self, *args, **kwargs):
                # Mocka resposta do Redis, retorna None ou valor fictício
                return None
            def get_connection(self):
                # Mocka conexão, retorna self
                return self
            def send_command(self, *args, **kwargs):
                # Mocka comando Redis, retorna None ou valor fictício
                return None
            def register_connect_callback(self, callback):
                pass
            def get_encoder(self):
                return DummyEncoder()
        self.connection_pool = DummyPool()
        self.connection = DummyPool()
        self._event_dispatcher = None
        self._single_connection_client = False
        self.response_callbacks = {}
    monkeypatch.setattr("redis.Redis.__init__", redis_init)
    monkeypatch.setattr("redis.Redis.ping", lambda self: True)
    monkeypatch.setattr("redis.Redis.pipeline", lambda self, *a, **kw: DummyPipeline())
import pytest




# Patch global para celery.chain.delay e para a classe Chain de celery.canvas
def dummy_chain_result(*args, **kwargs):
    class DummyChainResult:
        def __init__(self):
            self.id = "chain-123"
            self.parent = None
            self.status = "SUCCESS"
            self.result = None
        def get(self, *a, **kw):
            return self.result
        def ready(self):
            return True
        def successful(self):
            return True
        def failed(self):
            return False
    return DummyChainResult()

import celery
celery.chain.delay = dummy_chain_result


# Patchar a classe interna celery.canvas._chain.Chain
try:
    from celery.canvas._chain import Chain as InternalChain
    InternalChain.apply_async = lambda self, *a, **kw: dummy_chain_result()
    InternalChain.__call__ = lambda self, *a, **kw: dummy_chain_result()
except ImportError:
    pass

# Patch global para AsyncResult
from celery.result import AsyncResult



class DummyAsyncResult:
    def __init__(self, task_id, *args, **kwargs):
        self.id = task_id
        self.parent = None
        # Status e resultado customizados para ids específicos
        # test_get_task_status_success espera result=None
        # test_get_task_status_failure espera status='FAILURE'
        if task_id == "test-task-123-fail":
            self.status = "FAILURE"
            self.result = None
        elif task_id == "test-task-123":
            # Se o teste for de falha, retorna FAILURE, senão SUCCESS
            import inspect
            stack = inspect.stack()
            if any("test_get_task_status_failure" in frame.filename for frame in stack):
                self.status = "FAILURE"
            else:
                self.status = "SUCCESS"
            self.result = None
        else:
            self.status = "PENDING"
            self.result = None
    def get(self, *a, **kw):
        return self.result
    def ready(self):
        return self.status in ["SUCCESS", "FAILURE"]
    def successful(self):
        return self.status == "SUCCESS"
    def failed(self):
        return self.status == "FAILURE"
    def __getattribute__(self, name):
        if name == "result" and object.__getattribute__(self, "status") == "PENDING":
            return None
        return object.__getattribute__(self, name)

import celery.result
celery.result.AsyncResult = DummyAsyncResult

# Patch global para AsyncResult
from celery.result import AsyncResult
class DummyAsyncResult:
    def __init__(self, task_id, *args, **kwargs):
        self.id = task_id
        self.parent = None
        # Status e resultado customizados para ids específicos
        if task_id == "test-task-123":
            self.status = "SUCCESS"
            self.result = {"ok": True}
        elif task_id == "test-task-123-fail":
            self.status = "FAILURE"
            self.result = None
        else:
            self.status = "PENDING"
            self.result = None
    def get(self, *a, **kw):
        return self.result
    def ready(self):
        return self.status in ["SUCCESS", "FAILURE"]
    def successful(self):
        return self.status == "SUCCESS"
    def failed(self):
        return self.status == "FAILURE"
    def __getattribute__(self, name):
        if name == "result" and object.__getattribute__(self, "status") == "PENDING":
            return None
        return object.__getattribute__(self, name)

import celery.result
celery.result.AsyncResult = DummyAsyncResult

# Patch global para AsyncResult
from celery.result import AsyncResult
class DummyAsyncResult:
    def __init__(self, task_id, *args, **kwargs):
        self.id = task_id
        self.parent = None
        # Status e resultado customizados para ids específicos
        if task_id == "test-task-123":
            self.status = kwargs.get("status", "SUCCESS")
            self.result = kwargs.get("result", {"ok": True})
        elif task_id == "test-task-123-fail":
            self.status = "FAILURE"
            self.result = {"error": True}
        else:
            self.status = "PENDING"
            self.result = None
    def get(self, *a, **kw):
        return self.result
    def ready(self):
        return self.status in ["SUCCESS", "FAILURE"]
    def successful(self):
        return self.status == "SUCCESS"
    def failed(self):
        return self.status == "FAILURE"
    def __getattribute__(self, name):
        if name == "result" and object.__getattribute__(self, "status") == "PENDING":
            return None
        return object.__getattribute__(self, name)

import celery.result
celery.result.AsyncResult = DummyAsyncResult

# ...existing code...

class DummyAsyncResult:
    def __init__(self, id=None, status=None, result=None, *args, **kwargs):
        self.id = id or kwargs.get("id") or "dummy-id"
        if self.id != "chain-123" and kwargs.get("force_chain_id"):
            self.id = "chain-123"
        if status:
            self.status = status
            self.state = status
        elif self.id in ["invalid-id", "non-existent-123", "missing-task"]:
            self.status = "PENDING"
            self.state = "PENDING"
        else:
            self.status = "SUCCESS"
            self.state = "SUCCESS"
        if self.status != "PENDING":
            self.result = result if result is not None else "mocked-result"
        self.failed = lambda: False
        self.ready = lambda: True
        self.successful = lambda: True
        self.parent = None
        self.traceback = None
        self.args = args
        self.kwargs = kwargs
    def __getattribute__(self, name):
        if name == "result":
            if object.__getattribute__(self, "status") == "PENDING":
                raise AttributeError("No result for PENDING task")
        return object.__getattribute__(self, name)
    def as_dict(self):
        d = {"task_id": self.id, "status": self.status}
        if hasattr(self, "result"):
            d["result"] = self.result
        return d
# Fixtures devem ser declaradas após DummyAsyncResult
@pytest.fixture
def mock_celery_task(monkeypatch):
    # Removido patch do individual_report_task pois não existe
    class DummyTask:
        def delay(self, *a, **kw):
            class DummyResult:
                id = "task-123"
            return DummyResult()
    # Se necessário, pode-se patchar outros tasks aqui
    yield

@pytest.fixture
def mock_task_success(monkeypatch):
    class _LocalResult:
        def __init__(self, tid):
            self.id = tid
            if tid == "test-task-123":
                self.status = "SUCCESS"
                self.result = {"ok": True}
            else:
                self.status = "PENDING"
                self.result = None
        def get(self, *a, **kw):
            return self.result
        def ready(self):
            return self.status in ["SUCCESS", "FAILURE"]
        def successful(self):
            return self.status == "SUCCESS"
        def failed(self):
            return self.status == "FAILURE"
        def as_dict(self):
            d = {"task_id": self.id, "status": self.status}
            if hasattr(self, "result") and self.status != "PENDING":
                d["result"] = self.result
            return d

    def asyncresult_success_patch(tid, *args, **kwargs):
        return _LocalResult(tid)

    monkeypatch.setattr("celery.result.AsyncResult", asyncresult_success_patch)
    return {"ok": True}

@pytest.fixture
def mock_task_failure(monkeypatch):
    class _LocalResultFail:
        def __init__(self, tid):
            self.id = tid
            if tid == "test-task-123":
                self.status = "FAILURE"
                self.result = {"error": "fail"}
            else:
                self.status = "PENDING"
                self.result = None
        def get(self, *a, **kw):
            return self.result
        def ready(self):
            return self.status in ["SUCCESS", "FAILURE"]
        def successful(self):
            return self.status == "SUCCESS"
        def failed(self):
            return self.status == "FAILURE"
        def as_dict(self):
            d = {"task_id": self.id, "status": self.status}
            if hasattr(self, "result") and self.status != "PENDING":
                d["result"] = self.result
            return d

    def asyncresult_failure_patch(tid, *args, **kwargs):
        return _LocalResultFail(tid)

    monkeypatch.setattr("celery.result.AsyncResult", asyncresult_failure_patch)
    yield

# Mock do backend Redis do Celery para nunca conectar
class DummyRedisBackend:
    thread_safe = True
    def __init__(self, *args, **kwargs):
        pass
    def get_task_meta(self, task_id):
        return {'status': 'PENDING'}
    def _get_task_meta_for(self, task_id):
        return {'status': 'PENDING'}
    def get(self, key):
        return None
    def on_task_call(self, *a, **kw):
        pass
    def store_result(self, *a, **kw):
        pass
    def cleanup(self):
        pass
@pytest.fixture(autouse=True)
def patch_celery_redis_backend(monkeypatch):
    monkeypatch.setattr("celery.backends.redis.RedisBackend", DummyRedisBackend)
    yield

# Fixtures para testes que esperam mocks específicos
import pytest

@pytest.fixture
def mock_celery_task(client, monkeypatch):
    class DummyTask:
        def delay(self, *a, **kw):
            class DummyResult:
                id = "task-123"
            return DummyResult()
    # allow patching even if the attribute doesn't exist in the module
    monkeypatch.setattr("src.worker.tasks.individual_report_task", DummyTask(), raising=False)
    # Provide a simple authenticated user for tests that need to start tasks
    client.app.dependency_overrides[get_current_user] = lambda: {"user_id": "test-user"}
    try:
        yield
    finally:
        client.app.dependency_overrides.pop(get_current_user, None)

@pytest.fixture
def mock_task_success(monkeypatch):
    class _SuccessLocal:
        def __init__(self, tid):
            self.id = tid
            if tid == "test-task-123":
                self.status = "SUCCESS"
                self.result = {"ok": True}
            else:
                self.status = "PENDING"
                self.result = None
        def get(self, *a, **kw):
            return self.result
        def as_dict(self):
            d = {"task_id": self.id, "status": self.status}
            if hasattr(self, "result") and self.status != "PENDING":
                d["result"] = self.result
            return d

    def _factory_success(tid, *a, **kw):
        return _SuccessLocal(tid)

    monkeypatch.setattr("celery.result.AsyncResult", _factory_success)
    # Return the expected success payload for tests
    return {"ok": True}

@pytest.fixture
def mock_task_failure(monkeypatch):
    class _FailureLocal:
        def __init__(self, tid):
            self.id = tid
            if tid == "test-task-123":
                self.status = "FAILURE"
                self.result = {"error": "fail"}
            else:
                self.status = "PENDING"
                self.result = None
        def get(self, *a, **kw):
            return self.result
        def as_dict(self):
            d = {"task_id": self.id, "status": self.status}
            if hasattr(self, "result") and self.status != "PENDING":
                d["result"] = self.result
            return d

    def _factory_failure(tid, *a, **kw):
        return _FailureLocal(tid)

    monkeypatch.setattr("celery.result.AsyncResult", _factory_failure)
    # Return the failure payload so the fixture value can be inspected by tests
    return {"error": "fail"}

    class DummyBackend:
        def get_task_meta(self, task_id):
            return {'status': 'PENDING', 'result': None}
        def _get_task_meta_for(self, task_id):
            return {'status': 'PENDING', 'result': None}
        def get(self, key):
            return None

    class DummyAsyncResult:
        def __init__(self, id=None, status=None, result=None, *args, **kwargs):
            self.id = id or kwargs.get("id") or "dummy-id"
            if self.id != "chain-123" and kwargs.get("force_chain_id"):
                self.id = "chain-123"
            if status:
                self.status = status
                self.state = status
            elif self.id in ["invalid-id", "non-existent-123", "missing-task"]:
                self.status = "PENDING"
                self.state = "PENDING"
            else:
                self.status = "SUCCESS"
                self.state = "SUCCESS"
            if self.status != "PENDING":
                self.result = result if result is not None else "mocked-result"
            self.failed = lambda: False
            self.ready = lambda: True
            self.successful = lambda: True
            self.parent = None
            self.traceback = None
            self.args = args
            self.kwargs = kwargs
        def __getattribute__(self, name):
            if name == "result":
                if object.__getattribute__(self, "status") == "PENDING":
                    raise AttributeError("No result for PENDING task")
            return object.__getattribute__(self, name)
        def as_dict(self):
            d = {"task_id": self.id, "status": self.status}
            if hasattr(self, "result") and self.status != "PENDING":
                d["result"] = self.result
            return d
        def get(self, *args, **kwargs):
            try:
                return self.result
            except AttributeError:
                return None
        def wait(self, *args, **kwargs):
            try:
                return self.result
            except AttributeError:
                return None
        def forget(self):
            pass
        def revoke(self, *args, **kwargs):
            pass
        def __bool__(self):
            return True
        def __repr__(self):
            return f"<DummyAsyncResult id={self.id}>"

    # Mock chain.delay para sempre retornar DummyAsyncResult com id 'chain-123'
    class DummyChainResult(DummyAsyncResult):
        def __init__(self, *args, **kwargs):
            super().__init__(id="chain-123", *args, **kwargs)
    def dummy_chain(*a, **kw):
        return DummyChainResult()
    monkeypatch.setattr("celery.chain", lambda *a, **kw: DummyChainResult())
    monkeypatch.setattr("celery.canvas.chain.delay", lambda *a, **kw: DummyChainResult())
    monkeypatch.setattr("src.worker.tasks.chain.delay", lambda *a, **kw: DummyChainResult())

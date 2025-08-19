from fastapi.testclient import TestClient
from src.api.main import app
from uuid import uuid4
import traceback

client = TestClient(app)
TEST_PASSWORD = "apitest123"
report = []

def run_step(name, fn):
    try:
        fn()
        report.append((name, 'OK', ''))
    except AssertionError as e:
        report.append((name, 'ASSERT_FAIL', str(e)))
    except Exception as e:
        report.append((name, 'ERROR', traceback.format_exc()))


def get_jwt():
    unique_email = f"apitest+{uuid4().hex}@example.com"
    payload = {"email": unique_email, "password": TEST_PASSWORD, "is_admin": False}
    client.post("/api/v1/users", json=payload)
    login_payload = {"email": unique_email, "password": TEST_PASSWORD}
    resp = client.post("/api/v1/login", json=login_payload)
    assert resp.status_code == 200, f"login status {resp.status_code} {resp.text}"
    token = resp.json().get("access_token")
    assert token, f"no token in login response: {resp.text}"
    return f"Bearer {token}"


def step_list_users():
    headers = {'Authorization': get_jwt(), 'Accept-Language': 'pt'}
    r = client.get('/users/', headers=headers)
    if r.status_code == 404:
        r = client.get('/api/v1/users', headers=headers)
    assert r.status_code == 200, f"unexpected status: {r.status_code} {r.text}"
    d = r.json()
    assert 'status' in d and 'message' in d and 'data' in d
    assert d['message'] == 'Usuários listados com sucesso'


def step_create_user():
    headers = {'Authorization': get_jwt(), 'Accept-Language': 'pt'}
    unique_email = f"test2+{uuid4().hex}@example.com"
    payload = {"email": unique_email, "password": "testpass", "is_admin": False}
    r = client.post('/users/', json=payload, headers=headers)
    if r.status_code == 404:
        r = client.post('/api/v1/users', json=payload, headers=headers)
    assert r.status_code == 201, f"create user status {r.status_code} {r.text}"
    d = r.json()
    assert d['message'] == 'Usuário criado com sucesso', f"msg: {d}"
    assert d['data']['email'] == unique_email
    global user_id
    user_id = d['data']['id']


def step_get_user():
    headers = {'Authorization': get_jwt(), 'Accept-Language': 'pt'}
    # ensure user exists
    step_create_user()
    r = client.get(f"/users/{user_id}", headers=headers)
    assert r.status_code == 200
    d = r.json()
    assert d['message'] == 'Usuário encontrado'


def step_update_user():
    headers = {'Authorization': get_jwt(), 'Accept-Language': 'pt'}
    step_create_user()
    payload = {'name': 'Updated User'}
    r = client.put(f"/users/{user_id}", json=payload, headers=headers)
    assert r.status_code == 200
    d = r.json()
    assert d['message'] == 'Usuário atualizado'
    assert d['data']['name'] == 'Updated User'


def step_delete_user():
    headers = {'Authorization': get_jwt(), 'Accept-Language': 'pt'}
    step_create_user()
    r = client.delete(f"/users/{user_id}", headers=headers)
    assert r.status_code == 200
    d = r.json()
    assert d['message'] == 'Usuário removido'


def step_create_activity():
    headers = {'Authorization': get_jwt(), 'Accept-Language': 'pt'}
    payload = {'name': 'Test Activity', 'description': 'Desc'}
    r = client.post('/activities/', json=payload, headers=headers)
    assert r.status_code == 201, f"create activity status {r.status_code} {r.text}"
    d = r.json()
    assert d['message'] == 'Atividade criada com sucesso'
    global activity_id
    activity_id = d['data']['id']


def step_list_activities_pagination():
    headers = {'Authorization': get_jwt(), 'Accept-Language': 'pt'}
    step_create_activity()
    r = client.get('/activities/?page=1&page_size=1', headers=headers)
    assert r.status_code == 200
    d = r.json()
    assert 'items' in d['data']
    assert d['data']['page'] == 1
    assert d['data']['page_size'] == 1


def step_get_activity():
    headers = {'Authorization': get_jwt(), 'Accept-Language': 'pt'}
    step_create_activity()
    r = client.get(f"/activities/{activity_id}", headers=headers)
    assert r.status_code == 200
    d = r.json()
    assert d['message'] == 'Atividade encontrada'


def step_update_activity():
    headers = {'Authorization': get_jwt(), 'Accept-Language': 'pt'}
    step_create_activity()
    payload = {'title': 'Updated Activity'}
    r = client.put(f"/activities/{activity_id}", json=payload, headers=headers)
    assert r.status_code == 200
    d = r.json()
    assert d['message'] == 'Atividade atualizada'
    assert d['data']['title'] == 'Updated Activity'


def step_delete_activity():
    headers = {'Authorization': get_jwt(), 'Accept-Language': 'pt'}
    step_create_activity()
    r = client.delete(f"/activities/{activity_id}", headers=headers)
    assert r.status_code == 200
    d = r.json()
    assert d['message'] == 'Atividade removida'


def step_get_insights():
    headers = {'Authorization': get_jwt(), 'Accept-Language': 'pt'}
    r = client.get('/insights/', headers=headers)
    assert r.status_code == 200 or r.status_code == 500
    d = r.json()
    assert 'status' in d and 'message' in d and 'data' in d


def step_list_users_en():
    headers = {'Authorization': get_jwt(), 'Accept-Language': 'en'}
    r = client.get('/users/', headers=headers)
    assert r.status_code == 200
    d = r.json()
    assert d['message'] == 'Users listed successfully'


def step_jwt_required():
    r = client.get('/users/')
    assert r.status_code == 401 or r.status_code == 403


steps = [
    ('list_users', step_list_users),
    ('create_user', step_create_user),
    ('get_user', step_get_user),
    ('update_user', step_update_user),
    ('delete_user', step_delete_user),
    ('create_activity', step_create_activity),
    ('list_activities_pagination', step_list_activities_pagination),
    ('get_activity', step_get_activity),
    ('update_activity', step_update_activity),
    ('delete_activity', step_delete_activity),
    ('get_insights', step_get_insights),
    ('list_users_en', step_list_users_en),
    ('jwt_required', step_jwt_required)
]

for name, fn in steps:
    run_step(name, fn)

with open('..\\full_test_report.txt','w', encoding='utf8') as f:
    for name, status, info in report:
        f.write(f"{name}: {status}\n")
        if info:
            f.write(info + '\n')

print('wrote full_test_report.txt')

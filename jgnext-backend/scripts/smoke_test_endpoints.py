from fastapi.testclient import TestClient
from src.api.main import app
client = TestClient(app)

print('POST /api/v1/users')
resp = client.post('/api/v1/users', json={'email':'smoke+test@example.com','password':'smoke','is_admin':False})
print(resp.status_code, resp.text)

print('POST /api/v1/login')
resp2 = client.post('/api/v1/login', json={'email':'smoke+test@example.com','password':'smoke'})
print(resp2.status_code, resp2.text)

print('GET /users/')
# attempt without auth
r3 = client.get('/users/')
print(r3.status_code, r3.text)

print('GET /api/v1/users (with auth if available)')
if resp2.status_code == 200:
    token = resp2.json().get('access_token')
    headers = {'Authorization': f'Bearer {token}'}
    r4 = client.get('/api/v1/users', headers=headers)
    print(r4.status_code, r4.text)
else:
    print('login failed')

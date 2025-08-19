from fastapi.testclient import TestClient
from src.api.main import app
import json

client = TestClient(app)
outs = []

def log(k,v):
    outs.append(f"== {k} ==\n{v}\n")

# Create user
unique = 'apitest_smoke@example.com'
resp = client.post('/api/v1/users', json={'email': unique, 'password': 'smoke', 'is_admin': False})
log('POST /api/v1/users', f'{resp.status_code} {resp.text}')

# Login
resp2 = client.post('/api/v1/login', json={'email': unique, 'password': 'smoke'})
log('POST /api/v1/login', f'{resp2.status_code} {resp2.text}')

# Try get users without auth
r = client.get('/users/')
log('GET /users/ (no auth)', f'{r.status_code} {r.text}')

# Try get users with auth if we have token
if resp2.status_code == 200:
    token = resp2.json().get('access_token')
    h = {'Authorization': f'Bearer {token}', 'Accept-Language': 'pt'}
    r2 = client.get('/api/v1/users', headers=h)
    log('GET /api/v1/users (with auth)', f'{r2.status_code} {r2.text}')

# write file in root
with open('..\\test_smoke_output.txt','w',encoding='utf8') as f:
    f.write('\n'.join(outs))
print('done')

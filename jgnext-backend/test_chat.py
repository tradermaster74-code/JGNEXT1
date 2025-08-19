import requests
url = "http://localhost:5001/api/chat"
data = {"agent": "gabriel", "message": "Teste de integração"}
response = requests.post(url, json=data)
print(response.text)
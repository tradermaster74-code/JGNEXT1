import requests

data = {
    "price_id": "price_1Rqvq7II8Ayy97R8hEGDGFXA",
    "success_url": "https://seusite.com/sucesso",
    "cancel_url": "https://seusite.com/cancelado"
}

response = requests.post("http://127.0.0.1:5000/api/create-checkout-session", json=data)
print("Status code:", response.status_code)
print("Conteúdo bruto:", response.text)
try:
    print("JSON:", response.json())
except Exception as e:
    print("Erro ao converter para JSON:", e)
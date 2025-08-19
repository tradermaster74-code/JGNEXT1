import requests

data = {
    "price_id": "price_1Rqvq7II8Ayy97R8hEGDGFXA",  # Use o ID do plano desejado
    "success_url": "https://seusite.com/sucesso",
    "cancel_url": "https://seusite.com/cancelado"
}

response = requests.post("http://127.0.0.1:5000/api/create-checkout-session", json=data)
print(response.json())
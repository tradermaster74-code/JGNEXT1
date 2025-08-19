def send_whatsapp_message(to_number, message, sid=None, token=None, from_number=None):
    # Integração real com Twilio pode ser implementada aqui
    # Por enquanto, retorna simulado
    return {
        'to': to_number,
        'message': message,
        'sid': sid,
        'token': token,
        'from_number': from_number,
        'status': 'simulado'
    }

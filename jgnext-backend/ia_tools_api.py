from flask import Flask, request, jsonify, send_file
import stripe
import openai
import anthropic
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from reportlab.pdfgen import canvas
import io

app = Flask(__name__)

# ====== CHAVES E CREDENCIAIS ======
stripe.api_key = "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"
openai.api_key = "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"
anthropic_api_key = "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"

# ====== AGENTES E CONFIGURAÇÕES DE E-MAIL ======
AGENTS = {
    # Zoho Mail (5 primeiros)
    "luna.salles@jgnext.com": {
        "host": "smtp.zoho.com",
        "port": 587,
        "user": "luna.salles@jgnext.com",
        "pass": "Luna2025*"
    },
    "diego.martins@jgnext.com": {
        "host": "smtp.zoho.com",
        "port": 587,
        "user": "diego.martins@jgnext.com",
        "pass": "Diego2025*"
    },
    "valen.torres@jgnext.com": {
        "host": "smtp.zoho.com",
        "port": 587,
        "user": "valen.torres@jgnext.com",
        "pass": "Valen2025*"
    },
    "iris.mendel@jgnext.com": {
        "host": "smtp.zoho.com",
        "port": 587,
        "user": "iris.mendel@jgnext.com",
        "pass": "Iris2025*"
    },
    "humberto@jgnext.com": {
        "host": "smtp.zoho.com",
        "port": 587,
        "user": "humberto@jgnext.com",
        "pass": "Lolipe00*"
    },
    # Hostinger (2 últimos)
    "gabriel.silva@jgnext.com": {
        "host": "smtp.hostinger.com",
        "port": 587,
        "user": "gabriel.silva@jgnext.com",
        "pass": "Lolipe00*"
    },
    "contato@jgnext.com": {
        "host": "smtp.hostinger.com",
        "port": 587,
        "user": "contato@jgnext.com",
        "pass": "Lolipe00*"
    }
}

# ====== STRIPE ======
@app.route('/api/stripe/create-invoice', methods=['POST'])
def create_invoice():
    data = request.json
    customer = stripe.Customer.create(email=data['email'])
    stripe.InvoiceItem.create(
        customer=customer.id,
        amount=int(data['amount'] * 100),
        currency="brl",
        description=data.get('description', 'Serviço')
    )
    invoice = stripe.Invoice.create(customer=customer.id)
    invoice = stripe.Invoice.finalize_invoice(invoice.id)
    return jsonify({"status": "success", "invoice_url": invoice.hosted_invoice_url})

@app.route('/api/stripe/create-account', methods=['POST'])
def create_account():
    data = request.json
    account = stripe.Account.create(
        type="express",
        country=data.get("country", "BR"),
        email=data["email"]
    )
    return jsonify({"status": "success", "account_id": account.id, "details_url": account.details_submitted})

# ====== OPENAI ======
@app.route('/api/genai/text', methods=['POST'])
def genai_text():
    data = request.json
    prompt = data.get("prompt", "Diga olá!")
    response = openai.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}]
    )
    return jsonify({"status": "success", "output": response.choices[0].message.content})

@app.route('/api/genai/image', methods=['POST'])
def genai_image():
    data = request.json
    prompt = data.get("prompt", "Gere uma imagem criativa")
    response = openai.images.generate(
        model="dall-e-3",
        prompt=prompt,
        n=1,
        size="1024x1024"
    )
    return jsonify({"status": "success", "image_url": response.data[0].url})

# ====== CLAUDE (ANTHROPIC) ======
@app.route('/api/claude/text', methods=['POST'])
def claude_text():
    data = request.json
    prompt = data.get("prompt", "Diga olá!")
    client = anthropic.Anthropic(api_key=anthropic_api_key)
    response = client.messages.create(
        model="claude-3-5-sonnet-20241022",
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}]
    )
    return jsonify({"status": "success", "output": response.content[0].text})

# ====== E-MAIL (SMTP) ======
@app.route('/api/email/send', methods=['POST'])
def send_email():
    data = request.json
    agent_email = data.get('from')
    agent = AGENTS.get(agent_email)
    if not agent:
        return jsonify({"status": "error", "message": "Agente não encontrado"}), 404
    msg = MIMEMultipart()
    msg['From'] = agent['user']
    msg['To'] = data['to']
    msg['Subject'] = data.get('subject', 'Assunto')
    msg.attach(MIMEText(data.get('body', ''), 'plain'))
    try:
        server = smtplib.SMTP(agent['host'], agent['port'])
        server.starttls()
        server.login(agent['user'], agent['pass'])
        server.sendmail(agent['user'], data['to'], msg.as_string())
        server.quit()
        return jsonify({"status": "success", "message": "E-mail enviado!"})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

# ====== GERAÇÃO DE PDF ======
@app.route('/api/pdf/generate', methods=['POST'])
def generate_pdf():
    data = request.json
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer)
    c.drawString(100, 750, data.get('text', 'PDF gerado pela IA!'))
    c.save()
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name="documento.pdf", mimetype='application/pdf')

# ====== EXEMPLO DE AGENTE (ENDPOINT PARA EXECUTAR AÇÃO DE AGENTE) ======
@app.route('/api/agent/<agent_name>/action', methods=['POST'])
def agent_action(agent_name):
    data = request.json
    agent_email = data.get('from')
    agent = AGENTS.get(agent_email)
    tenant_name = data.get("tenant_name") or data.get("cliente") or "Cliente"
    if agent_name == "marketing":
        prompt = data.get("prompt", "Crie um texto de marketing")
        contexto = f"Você é um funcionário do cliente {tenant_name}. Responda sempre como parte da equipe {tenant_name}, de forma profissional e personalizada."
        full_prompt = f"{contexto}\nUsuário: {prompt}"
        response = openai.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "system", "content": contexto}, {"role": "user", "content": prompt}]
        )
        return jsonify({"status": "success", "output": response.choices[0].message.content})
    elif agent_name == "financeiro":
        customer = stripe.Customer.create(email=data['email'])
        stripe.InvoiceItem.create(
            customer=customer.id,
            amount=int(data['amount'] * 100),
            currency="brl",
            description=data.get('description', 'Serviço')
        )
        invoice = stripe.Invoice.create(customer=customer.id)
        invoice = stripe.Invoice.finalize_invoice(invoice.id)
        return jsonify({"status": "success", "invoice_url": invoice.hosted_invoice_url})
    elif agent_name == "suporte":
        if not agent:
            return jsonify({"status": "error", "message": "Agente não encontrado"}), 404
        msg = MIMEMultipart()
        msg['From'] = agent['user']
        msg['To'] = data['to']
        msg['Subject'] = data.get('subject', 'Suporte')
        msg.attach(MIMEText(data.get('body', ''), 'plain'))
        try:
            server = smtplib.SMTP(agent['host'], agent['port'])
            server.starttls()
            server.login(agent['user'], agent['pass'])
            server.sendmail(agent['user'], data['to'], msg.as_string())
            server.quit()
            return jsonify({"status": "success", "message": "E-mail enviado pelo agente suporte!"})
        except Exception as e:
            return jsonify({"status": "error", "message": str(e)}), 500
    else:
        return jsonify({"status": "error", "message": "Agente não encontrado"}), 404

if __name__ == "__main__":
    app.run(port=5200, debug=True)
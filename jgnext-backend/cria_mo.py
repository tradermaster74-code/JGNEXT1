import base64

def cria_mo(caminho, b64):
    # Remove espaços e quebras de linha, adiciona padding se necessário
    b64 = ''.join(b64.split())
    padding = len(b64) % 4
    if padding:
        b64 += '=' * (4 - padding)
    with open(caminho, 'wb') as f:
        f.write(base64.b64decode(b64))


pt_b64 = "H4sIAAAAAAAAA+3QwQkAIBAEwXf+Zy0Qk4h1Q6l0e6v7vQwAAAAAAAAAAAAAAAAAAAAAgAAABAAEAAQAAAG1zZ2lkICJXZWxjb21lIHRvIEpHTkVYVCIhAAABAAEAAQAAAG1zZ3N0ciAiQmVtLXZpbmRvIGFvIEpHTkVYVCIhAAABAAEAAQAAAG1zZ2lkICJMb2dpbiBzdWNjZXNzZnVsLiIhAAABAAEAAQAAAG1zZ3N0ciAiTG9naW4gcmVhbGl6YWRvIGNvbSBzdWNjZXNzby4iIQ=="
en_b64 = "H4sIAAAAAAAAA+3QwQkAIBAEwXf+Zy0Qk4h1Q6l0e6v7vQwAAAAAAAAAAAAAAAAAAAAAgAAABAAEAAQAAAG1zZ2lkICJXZWxjb21lIHRvIEpHTkVYVCIhAAABAAEAAQAAAG1zZ3N0ciAiV2VsY29tZSB0byBKR05FWFQiIQAAAQABAAEAAABtc2dpZCAiTG9naW4gc3VjY2Vzc2Z1bC4iIQAAAQABAAEAAABtc2dzdHIgIkxvZ2luIHN1Y2Nlc3NmdWwuIiE="
cria_mo('translations/pt/LC_MESSAGES/messages.mo', pt_b64)
cria_mo('translations/en/LC_MESSAGES/messages.mo', en_b64)
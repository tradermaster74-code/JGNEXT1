import os
import polib

# Caminho base das traduções
base_dir = os.path.join(os.path.dirname(__file__), 'translations')

for lang in os.listdir(base_dir):
    po_path = os.path.join(base_dir, lang, 'LC_MESSAGES', 'messages.po')
    mo_path = os.path.join(base_dir, lang, 'LC_MESSAGES', 'messages.mo')
    if os.path.isfile(po_path):
        po = polib.pofile(po_path)
        po.save_as_mofile(mo_path)
        print(f'Compilado: {mo_path}')
    else:
        print(f'Arquivo não encontrado: {po_path}')
for lang in ['pt', 'en']:
    print(f'--- {lang} ---')
    with open(f'translations/{lang}/LC_MESSAGES/messages.po', 'rb') as f:
        lines = f.readlines()
        for i, line in enumerate(lines[:10], 1):
            print(f'{i:02d}: {line!r}')
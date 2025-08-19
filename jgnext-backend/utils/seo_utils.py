import requests
from bs4 import BeautifulSoup

def analyze_seo(url):
    """
    Faz análise básica de SEO: título, meta description, h1, quantidade de palavras, links internos/externos.
    """
    try:
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        html = resp.text
        soup = BeautifulSoup(html, 'html.parser')
        title = soup.title.string if soup.title else ''
        meta_desc = ''
        meta = soup.find('meta', attrs={'name': 'description'})
        if meta and meta.get('content'):
            meta_desc = meta['content']
        h1 = soup.h1.string if soup.h1 else ''
        word_count = len(soup.get_text().split())
        links = soup.find_all('a')
        internal_links = [a['href'] for a in links if a.has_attr('href') and a['href'].startswith('/')]
        external_links = [a['href'] for a in links if a.has_attr('href') and a['href'].startswith('http')]
        return {
            'title': title,
            'meta_description': meta_desc,
            'h1': h1,
            'word_count': word_count,
            'internal_links': len(internal_links),
            'external_links': len(external_links)
        }
    except Exception as e:
        return {'error': str(e)}

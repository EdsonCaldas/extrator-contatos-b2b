import re
import requests
from bs4 import BeautifulSoup
import pandas as pd

# 1. FUNÇÕES DE LIMPEZA COM REGEX
def extrair_email(texto_raw: str) -> str:
    """Procura e isola um formato de e-mail dentro do texto sujo."""
    if not texto_raw:
        return "N/A"
    padrao = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    match = re.search(padrao, texto_raw)
    return match.group(0).lower() if match else "N/A"

def limpar_telefone(texto_raw: str) -> str:
    """Extrai apenas os números do telefone e formata com DDD."""
    if not texto_raw:
        return "N/A"
    digitos = re.sub(r'\D', '', texto_raw)
    if len(digitos) == 11:
        return f"({digitos[:2]}) {digitos[2]} {digitos[3:7]}-{digitos[7:]}"
    elif len(digitos) == 10:
        return f"({digitos[:2]}) {digitos[2:6]}-{digitos[6:]}"
    return digitos if digitos else "N/A"

# 2. RASPAGEM DE DADOS
def raspar_diretorio(url: str):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }
    
    print(f"[*] Conectando em: {url}")
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"[-] Erro ao acessar o site: {e}")
        return []

    soup = BeautifulSoup(response.text, 'html.parser')
    empresas_extraidas = []

    # Procura blocos de cards no site
    cards = soup.select('.company-card, .card-empresa, .directory-item, article')

    for card in cards:
        nome_elem = card.select_one('.company-name, .nome, h2, h3')
        nome = nome_elem.get_text(strip=True) if nome_elem else "Desconhecido"

        texto_card = card.get_text()
        email_limpo = extrair_email(texto_card)
        telefone_limpo = limpar_telefone(texto_card)

        empresas_extraidas.append({
            "Empresa": nome,
            "E-mail": email_limpo,
            "Telefone": telefone_limpo
        })

    return empresas_extraidas

# 3. EXPORTAÇÃO DE RELATÓRIO LIMPO
def salvar_relatorio(dados, nome_base="relatorio_leads_b2b"):
    if not dados:
        print("[-] Nenhum dado foi encontrado para salvar.")
        return

    df = pd.DataFrame(dados)
    df.drop_duplicates(subset=["Empresa"], keep="first", inplace=True)

    arquivo_csv = f"{nome_base}.csv"
    arquivo_xlsx = f"{nome_base}.xlsx"

    df.to_csv(arquivo_csv, index=False, encoding='utf-8-sig')
    df.to_excel(arquivo_xlsx, index=False)

    print(f"\n[+] Sucesso! Relatório gerado com {len(df)} empresas.")
    print(f" 📄 Arquivo Excel: {arquivo_xlsx}")
    print(f" 📄 Arquivo CSV: {arquivo_csv}")

# EXECUÇÃO DO SCRIPT
if __name__ == "__main__":
    # URL de testes pública
    url_teste = "https://quotes.toscrape.com/" 
    
    print("--- INICIANDO EXTRATOR DE CONTATOS B2B ---")
    resultados = raspar_diretorio(url_teste)
    salvar_relatorio(resultados)
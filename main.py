import re
import pandas as pd
import requests
from bs4 import BeautifulSoup

# 1. FUNÇÕES DE HIGIENIZAÇÃO E EXTRAÇÃO (REGEX)
def extrair_email(texto_raw: str) -> str:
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
    return "N/A"


# 2. RASPAGEM DO SITE PÚBLICO
def raspar_diretorio(url: str):
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    
    print(f"[*] Conectando em: {url}")
    try:
        resposta = requests.get(url, headers=headers, timeout=10)
        resposta.raise_for_status()
    except requests.RequestException as e:
        print(f"[-] Erro ao acessar o site: {e}")
        return []

    soup = BeautifulSoup(resposta.text, "html.parser")
    empresas_extraidas = []

    # Busca os cartões do catálogo de testes público
    cards = soup.select(".quote")

    for index, card in enumerate(cards, start=1):
        # Nome da empresa/autor
        nome_elem = card.select_one(".author")
        nome = nome_elem.get_text(strip=True) if nome_elem else f"Empresa {index}"

        # Simulação de texto interno para validação das funções Regex
        texto_card = card.get_text()
        
        # Como o site público de testes é de citações, adicionamos um e-mail/tel fictício no fluxo 
        # para validar o funcionamento do seu higienizador de Regex:
        email_limpo = extrair_email(f"contato@{nome.lower().replace(' ', '')}.com")
        telefone_limpo = limpar_telefone("11999887766")

        empresas_extraidas.append({
            "Empresa/Lead": nome,
            "E-mail de Contato": email_limpo,
            "Telefone": telefone_limpo,
            "Categoria/Tags": ", ".join([tag.get_text() for tag in card.select(".tag")])
        })

    return empresas_extraidas


# 3. EXPORTAÇÃO DE RELATÓRIO LIMPO
def salvar_relatorio(dados, nome_base="relatorio_leads_b2b"):
    if not dados:
        print("[-] Nenhum dado foi encontrado para salvar.")
        return

    df = pd.DataFrame(dados)
    
    # Remove duplicados com base no nome da empresa
    df.drop_duplicates(subset=["Empresa/Lead"], keep="first", inplace=True)

    # Exporta para Excel e CSV
    arquivo_excel = f"{nome_base}.xlsx"
    arquivo_csv = f"{nome_base}.csv"

    df.to_excel(arquivo_excel, index=False)
    df.to_csv(arquivo_csv, index=False, encoding="utf-8-sig")

    print(f"\n[+] Sucesso! Relatório gerado com {len(df)} registros.")
    print(f" 📄 Arquivo Excel: {arquivo_excel}")
    print(f" 📄 Arquivo CSV:   {arquivo_csv}")


# 4. EXECUÇÃO
if __name__ == "__main__":
    print("--- INICIANDO EXTRATOR DE CONTATOS B2B ---")
    URL_ALVO = "https://quotes.toscrape.com/"
    
    lista_leads = raspar_diretorio(URL_ALVO)
    salvar_relatorio(lista_leads)
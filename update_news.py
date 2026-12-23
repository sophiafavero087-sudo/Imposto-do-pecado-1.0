import json
import re
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta

# Feeds RSS públicos de política (você pode adicionar ou trocar links aqui)
FEEDS = [
    ("Google Notícias", "https://news.google.com/rss/headlines/section/topic/POLITICS?hl=pt-BR&gl=BR&ceid=BR:pt-419"),
    ("Agência Brasil", "https://agenciabrasil.ebc.com.br/rss/politica/feed.xml"),
    ("Câmara dos Deputados", "https://www.camara.leg.br/noticias/rss/todas-as-noticias"),
]

def limpar_html(texto):
    if not texto:
        return ""
    limpo = re.sub(r"<[^>]+>", "", texto)
    limpo = re.sub(r"\s+", " ", limpo).strip()
    return (limpo[:160] + "...") if len(limpo) > 160 else limpo

noticias = []
links_vistos = set()

for nome_fonte, url in FEEDS:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            xml_data = resp.read()
        root = ET.fromstring(xml_data)
        for item in root.findall(".//item")[:10]:
            titulo = (item.findtext("title") or "").strip()
            link = (item.findtext("link") or "").strip()
            descricao = limpar_html(item.findtext("description") or "")
            pub_date = (item.findtext("pubDate") or "")[:16]

            if not titulo or link in links_vistos:
                continue
            links_vistos.add(link)

            # No Google Notícias, a fonte real costuma vir no final do título após " - "
            fonte_real = nome_fonte
            if " - " in titulo and nome_fonte == "Google Notícias":
                partes = titulo.rsplit(" - ", 1)
                titulo, fonte_real = partes[0].strip(), partes[1].strip()

            noticias.append({
                "titulo": titulo,
                "link": link,
                "resumo": descricao or "Clique para ler a cobertura completa na fonte original.",
                "fonte": fonte_real,
                "data": pub_date
            })
    except Exception as e:
        print(f"Erro ao ler {nome_fonte}: {e}")

fuso_br = timezone(timedelta(hours=-3))
agora = datetime.now(fuso_br).strftime("%d/%m/%Y às %H:%M")

saida = {
    "updated": agora,
    "items": noticias[:30]
}

with open("noticias.json", "w", encoding="utf-8") as f:
    json.dump(saida, f, ensure_ascii=False, indent=2)

print(f"{len(saida['items'])} notícias salvas com sucesso!")

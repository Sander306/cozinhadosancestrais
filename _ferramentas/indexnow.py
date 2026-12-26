#!/usr/bin/env python3
"""Avisa Bing, Yandex e outros buscadores (protocolo IndexNow) que páginas foram criadas ou mudaram.

Uso, depois que o site já estiver publicado:
  python _ferramentas/indexnow.py /receitas/slug-novo/ [/outra/url/ ...]
  python _ferramentas/indexnow.py --tudo        (todas as URLs do sitemap.xml)
  python _ferramentas/indexnow.py --recentes    (receitas que entraram no ar nas últimas 12 horas)
O Google não usa IndexNow: para ele, o sitemap.xml enviado no Search Console basta.
"""
import json
import re
import sys
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
HOST = "cozinhadosancestrais.com.br"
CHAVE = "d2534b94994bb7ea4579babc4879a594"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if "--recentes" in sys.argv:
        from datetime import datetime, timedelta, timezone
        agora = datetime.now(timezone(timedelta(hours=-3)))
        de, ate = (agora - timedelta(hours=12)).strftime("%Y-%m-%dT%H:%M"), agora.strftime("%Y-%m-%dT%H:%M")
        urls = []
        for arq in (RAIZ / "_conteudo" / "receitas").glob("*.json"):
            r = json.loads(arq.read_text(encoding="utf-8"))
            quando = f'{r["data"]}T{r.get("hora", "07:00")}'
            if de < quando <= ate:
                urls.append(f"https://{HOST}/receitas/{r.get('slug', arq.stem)}/")
        if urls:
            urls += [f"https://{HOST}/", f"https://{HOST}/livros/", f"https://{HOST}/sitemap.xml"]
        else:
            print("Nenhuma receita nova nas últimas 12 horas.")
            return 0
    elif "--tudo" in sys.argv:
        urls = re.findall(r"<loc>(.*?)</loc>", (RAIZ / "sitemap.xml").read_text(encoding="utf-8"))
    else:
        urls = [f"https://{HOST}{u}" for u in sys.argv[1:] if u.startswith("/")]
    if not urls:
        print(__doc__)
        return 2
    corpo = json.dumps({"host": HOST, "key": CHAVE, "keyLocation": f"https://{HOST}/{CHAVE}.txt",
                        "urlList": urls}).encode()
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=corpo,
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    with urllib.request.urlopen(req, timeout=30) as r:
        print(f"IndexNow: {r.status} para {len(urls)} URL(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

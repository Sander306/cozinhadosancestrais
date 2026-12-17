#!/usr/bin/env python3
"""Gera o blog de receitas (/receitas), as páginas institucionais, o sitemap.xml e o robots.txt.

Rode na raiz do repositório:  python _ferramentas/gerar_blog.py
Só usa a biblioteca padrão do Python.

Entrada:
  _conteudo/config.json                  site, e-books (links Hotmart), categorias, AdSense
  _conteudo/receitas/<slug>.json         uma receita por arquivo (veja o modelo em _conteudo/MODELO-RECEITA.md)
  _conteudo/paginas/<slug>.html          páginas institucionais; 1ª linha: <!-- titulo: ... | descricao: ... -->

Saída (versionada no Git e servida pelo GitHub Pages):
  receitas/index.html, receitas/pagina/N/, receitas/categoria/<cat>/, receitas/<slug>/index.html
  <pagina>/index.html, sitemap.xml, robots.txt

Receita com "data" no futuro não é publicada (fica agendada até o dia).
Pastas com "_" na frente não são servidas pelo GitHub Pages.
"""
import json
import re
import shutil
import sys
from datetime import date, datetime, timedelta, timezone
from html import escape
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CONTEUDO = RAIZ / "_conteudo"
CFG = json.loads((CONTEUDO / "config.json").read_text(encoding="utf-8"))
SITE = CFG["site"].rstrip("/")
BRASILIA = timezone(timedelta(hours=-3))   # o Brasil não tem mais horário de verão
AGORA = datetime.now(BRASILIA)
HOJE = AGORA.date()
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto",
         "setembro", "outubro", "novembro", "dezembro"]


# ---------- utilidades ----------

def fmt(texto):
    """Escapa o texto e aceita **negrito**, *itálico* e [texto](/link-interno)."""
    t = escape(texto, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<!\*)\*(?!\*)(.+?)\*", r"<em>\1</em>", t)
    t = re.sub(r"\[(.+?)\]\((/[^)\s]*)\)", r'<a href="\2">\1</a>', t)
    return t


def paragrafos(lista):
    return "\n".join(f"<p>{fmt(p)}</p>" for p in lista)


def data_extenso(iso):
    d = date.fromisoformat(iso)
    return f"{d.day} de {MESES[d.month - 1]} de {d.year}"


def minutos(n):
    if n < 60:
        return f"{n} min"
    h, m = divmod(n, 60)
    return f"{h} h {m} min" if m else f"{h} h"


def iso_duracao(n):
    return f"PT{n}M"


def gravar(caminho_url, html):
    """caminho_url: '/receitas/x/' -> RAIZ/receitas/x/index.html"""
    destino = RAIZ / caminho_url.strip("/") / "index.html" if caminho_url != "/" else RAIZ / "index.html"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(html, encoding="utf-8")


def json_ld(obj):
    return ('<script type="application/ld+json">'
            + json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")
            + "</script>")


# ---------- moldura comum ----------

def head(titulo, descricao, url, imagem=None, tipo="website", extra="", loja=False, publicado=None, robots="index, follow, max-image-preview:large"):
    """loja=True: páginas que a página de vendas linka (privacidade, termos). Sem links para o blog."""
    img = imagem or "/assets/og-padrao.jpg"
    ads = ""
    if CFG.get("adsense_client"):
        ads = (f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={CFG["adsense_client"]}" '
               'crossorigin="anonymous"></script>')
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{escape(titulo)}</title>
<meta name="description" content="{escape(descricao)}">
<link rel="canonical" href="{SITE}{url}">
<meta name="robots" content="{robots}">
<link rel="alternate" type="application/rss+xml" title="Receitas da Cozinha dos Ancestrais" href="{SITE}/receitas/feed.xml">
<meta property="og:type" content="{tipo}">
<meta property="og:site_name" content="{escape(CFG['nome'])}">
<meta property="og:title" content="{escape(titulo)}">
<meta property="og:description" content="{escape(descricao)}">
<meta property="og:url" content="{SITE}{url}">
<meta property="og:image" content="{SITE}{img}">
<meta property="og:image:width" content="{'1200' if imagem else '1200'}">
<meta property="og:image:height" content="{'750' if imagem else '630'}">
{f'<meta property="article:published_time" content="{publicado}">' if publicado else ''}
<meta property="og:locale" content="pt_BR">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#223829">
<link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22><text y=%22.9em%22 font-size=%2290%22>🌿</text></svg>">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Merriweather:wght@400;700;900&family=Plus+Jakarta+Sans:wght@400;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/blog.css">
<script src="/assets/rastreamento-config.js"></script>
<script src="/assets/rastreamento.js" defer></script>
{ads}
{extra}
</head>
<body>
<a class="pular" href="#principal">Pular para o conteúdo</a>
<header class="topo">
  <div class="topo-interno">
    <a class="marca" href="/">
      <span class="marca-icone" aria-hidden="true">🌿</span>
      <span><span class="marca-nome">Cozinha dos Ancestrais</span><span class="marca-sub">Saúde real &amp; sabedoria antiga</span></span>
    </a>
    <nav class="menu" aria-label="Menu principal">
      {MENU_LOJA if loja else f'''<a href="/receitas/"{' aria-current="page"' if url.startswith('/receitas') else ''}>Receitas</a>
      <a href="/sobre/"{' aria-current="page"' if url == '/sobre/' else ''}>Sobre</a>
      <a href="/contato/"{' aria-current="page"' if url == '/contato/' else ''}>Contato</a>
      <a class="botao-livros" href="/#catalogo">📚 Nossos livros</a>'''}
    </nav>
  </div>
</header>
<main id="principal">
"""


MENU_LOJA = '<a class="botao-livros" href="/#catalogo">📚 Ver os livros</a>'


def rodape(loja=False):
    cats = "".join(f'<li><a href="/receitas/categoria/{c}/">{escape(n)}</a></li>'
                   for c, n in CFG["categorias"].items())
    cookies = ""
    if CFG.get("adsense_client"):
        cookies = """<div class="cookies" id="cookies" role="dialog" aria-label="Aviso de cookies">
  Usamos cookies para mostrar anúncios e medir as visitas, conforme a nossa <a href="/politica-de-privacidade/">Política de Privacidade</a>.
  <div class="acoes"><button class="botao" id="cookies-ok">Entendi</button></div>
</div>
<script>
(function(){var c=document.getElementById('cookies');if(!localStorage.getItem('cookies-ok')){c.style.display='block';}
document.getElementById('cookies-ok').onclick=function(){localStorage.setItem('cookies-ok','1');c.style.display='none';};})();
</script>"""
    if loja:
        return f"""</main>
<footer class="rodape">
  <div class="rodape-interno">
    <div>
      <h3>Cozinha dos Ancestrais</h3>
      <small>Contato: {escape(CFG['email'])}</small>
    </div>
    <div>
      <ul>
        <li><a href="/#catalogo">Nossos e-books</a></li>
        <li><a href="/politica-de-privacidade/">Política de Privacidade</a></li>
        <li><a href="/termos-de-uso/">Termos de Uso e aviso de saúde</a></li>
      </ul>
      <small>© {HOJE.year} Cozinha dos Ancestrais.</small>
    </div>
  </div>
</footer>
</body>
</html>
"""
    return f"""</main>
<footer class="rodape">
  <div class="rodape-interno">
    <div>
      <h3>Cozinha dos Ancestrais</h3>
      <p>Receitas tradicionais brasileiras, com a história de cada prato e o jeito de fazer das nossas avós.</p>
      <small>Contato: {escape(CFG['email'])}</small>
    </div>
    <div>
      <h3>Receitas</h3>
      <ul>{cats}</ul>
    </div>
    <div>
      <h3>Institucional</h3>
      <ul>
        <li><a href="/sobre/">Sobre nós</a></li>
        <li><a href="/contato/">Contato</a></li>
        <li><a href="/politica-de-privacidade/">Política de Privacidade</a></li>
        <li><a href="/termos-de-uso/">Termos de Uso e aviso de saúde</a></li>
        <li><a href="/#catalogo">Nossos e-books</a></li>
      </ul>
      <small>© {HOJE.year} Cozinha dos Ancestrais. As receitas e textos têm caráter informativo e não substituem orientação médica ou de nutricionista.</small>
    </div>
  </div>
</footer>
{cookies}
</body>
</html>
"""


def anuncio():
    # blocos manuais só depois da aprovação, com o ID do bloco ("adsense_slot" em config.json);
    # até lá, só o código do AdSense no <head> (verificação e anúncios automáticos)
    if not (CFG.get("adsense_client") and CFG.get("adsense_slot")):
        return ""
    return ('<div class="anuncio"><ins class="adsbygoogle" style="display:block" '
            f'data-ad-client="{CFG["adsense_client"]}" data-ad-slot="{CFG["adsense_slot"]}" data-ad-format="auto" data-full-width-responsive="true"></ins>'
            '<script>(adsbygoogle=window.adsbygoogle||[]).push({});</script></div>')


# ---------- receitas ----------

def carregar_receitas():
    agora = AGORA.strftime("%Y-%m-%dT%H:%M")
    receitas, agendadas = [], []
    for arq in sorted((CONTEUDO / "receitas").glob("*.json")):
        r = json.loads(arq.read_text(encoding="utf-8"))
        r.setdefault("slug", arq.stem)
        faltando = [c for c in ("titulo", "descricao", "data", "categoria", "ingredientes", "modo_preparo") if not r.get(c)]
        if faltando:
            sys.exit(f"ERRO em {arq.name}: faltam os campos {faltando}")
        if r["categoria"] not in CFG["categorias"]:
            sys.exit(f"ERRO em {arq.name}: categoria '{r['categoria']}' não existe em config.json")
        if r.get("ebook") and r["ebook"] not in CFG["ebooks"]:
            sys.exit(f"ERRO em {arq.name}: ebook '{r['ebook']}' não existe em config.json")
        r.setdefault("hora", "07:00")
        (agendadas if f'{r["data"]}T{r["hora"]}' > agora else receitas).append(r)
    receitas.sort(key=lambda r: (r["data"], r["hora"], r["slug"]), reverse=True)
    agendadas.sort(key=lambda r: (r["data"], r["hora"]))
    return receitas, agendadas


def url_receita(r):
    return f"/receitas/{r['slug']}/"


def imagem_receita(r):
    """Caminho público da foto principal, se o arquivo existir."""
    if r.get("imagem") and (RAIZ / r["imagem"].lstrip("/")).exists():
        return r["imagem"]
    return None


def foto(r, classe):
    img = imagem_receita(r)
    if img:
        return (f'<div class="{classe}"><img src="{img}" alt="{escape(r.get("imagem_alt", r["titulo"]))}" '
                f'width="1200" height="750" loading="{"eager" if classe == "foto-principal" else "lazy"}"></div>')
    return f'<div class="{classe}"><div class="foto-vazia" aria-hidden="true">{r.get("emoji", "🍲")}</div></div>'


def card(r, nivel="h2"):
    return f"""<a class="card" href="{url_receita(r)}">
  {foto(r, "card-foto")}
  <div class="card-corpo">
    <span class="card-cat">{escape(CFG['categorias'][r['categoria']])}</span>
    <{nivel}>{escape(r['titulo_curto'] if r.get('titulo_curto') else r['titulo'])}</{nivel}>
    <p>{escape(r['descricao'])}</p>
  </div>
</a>"""


def schema_receita(r):
    img = imagem_receita(r)
    obj = {
        "@context": "https://schema.org",
        "@type": "Recipe",
        "name": r["titulo"],
        "description": r["descricao"],
        "datePublished": r["data"],
        "author": {"@type": "Organization", "name": CFG["autor"], "url": SITE + "/sobre/"},
        "recipeCategory": CFG["categorias"][r["categoria"]],
        "recipeCuisine": r.get("cozinha", "Brasileira"),
        "keywords": ", ".join(r.get("tags", [])),
        "recipeYield": r.get("rendimento", ""),
        "recipeIngredient": [i for g in r["ingredientes"] for i in g["itens"]],
        "recipeInstructions": [
            {"@type": "HowToStep", "name": p.get("titulo", f"Passo {n}"), "text": re.sub(r"\*", "", p["texto"]),
             "url": f"{SITE}{url_receita(r)}#passo-{n}"}
            for n, p in enumerate(r["modo_preparo"], 1)
        ],
    }
    if img:
        obj["image"] = [SITE + img]
    if r.get("tempo_preparo_min") is not None:
        obj["prepTime"] = iso_duracao(r["tempo_preparo_min"])
    if r.get("tempo_cozimento_min") is not None:
        obj["cookTime"] = iso_duracao(r["tempo_cozimento_min"])
        obj["totalTime"] = iso_duracao(r.get("tempo_preparo_min", 0) + r["tempo_cozimento_min"])
    v = r.get("video")
    if v and v.get("youtube_id"):
        obj["video"] = {
            "@type": "VideoObject", "name": r["titulo"], "description": r["descricao"],
            "thumbnailUrl": [f"https://i.ytimg.com/vi/{v['youtube_id']}/hqdefault.jpg"],
            "contentUrl": f"https://www.youtube.com/watch?v={v['youtube_id']}",
            "embedUrl": f"https://www.youtube.com/embed/{v['youtube_id']}",
            "uploadDate": v.get("data", r["data"]),
        }
    return obj


def schema_site():
    return {"@context": "https://schema.org", "@graph": [
        {"@type": "Organization", "@id": SITE + "/#org", "name": CFG["nome"], "url": SITE + "/",
         "logo": SITE + "/assets/og-padrao.jpg", "email": CFG["email"]},
        {"@type": "WebSite", "@id": SITE + "/#site", "name": CFG["nome"], "url": SITE + "/",
         "inLanguage": "pt-BR", "publisher": {"@id": SITE + "/#org"}},
        {"@type": "Blog", "name": "Receitas da Cozinha dos Ancestrais", "url": SITE + "/receitas/",
         "inLanguage": "pt-BR", "publisher": {"@id": SITE + "/#org"}}]}


def schema_trilha(itens):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": n, "name": nome, "item": SITE + url}
                                for n, (nome, url) in enumerate(itens, 1)]}


def bloco_ebook(chave, origem=None):
    if not chave:
        chave = "colecao"
    e = CFG["ebooks"][chave]
    if origem and e.get("total"):
        outras = e["total"] - 1
        gancho = (f'<p><strong>Esta é a receita nº {origem["numero"]} do e-book {escape(e["titulo"])}.</strong> '
                  f'Gostou? Lá estão outras {outras} receitas como esta, organizadas por objetivo, '
                  'com ingredientes de feira e letras grandes para ler no celular ou imprimir.</p>')
        selo = "Receita do nosso e-book"
    else:
        gancho = f"<p>{escape(e['texto'])}</p>"
        selo = "E-book da Cozinha dos Ancestrais"
    preco = (f'<p class="preco">De <s>{e["preco_de"]}</s> por <strong>{e["preco"]}</strong></p>'
             if e.get("preco") else '<p class="preco">De <s>R$ 29,90</s> por <strong>R$ 9,90</strong></p>')
    return f"""<aside class="chamada-livro">
  <span class="selo">{selo}</span>
  <h2 id="livro">{escape(e['titulo'])}</h2>
  {gancho}
  {preco}
  <a class="botao" href="{e['url']}" rel="nofollow sponsored">Quero este livro</a>
  <a class="botao botao-claro" href="/#catalogo">Ver todos os livros</a>
</aside>"""


def secao_lista(titulo, itens, ancora=None):
    if not itens:
        return ""
    lis = "".join(f"<li>{fmt(i)}</li>" for i in itens)
    id_ = f' id="{ancora}"' if ancora else ""
    return f"<h2{id_}>{escape(titulo)}</h2>\n<ul class=\"lista\">{lis}</ul>"


def pagina_receita(r, todas):
    url = url_receita(r)
    cat_nome = CFG["categorias"][r["categoria"]]
    titulo_pagina = r.get("titulo_seo", r["titulo"]) + " | Cozinha dos Ancestrais"
    trilha = [("Início", "/"), ("Receitas", "/receitas/"),
              (cat_nome, f"/receitas/categoria/{r['categoria']}/"), (r["titulo"], url)]
    extra = json_ld(schema_receita(r)) + json_ld(schema_trilha(trilha))
    corpo = [head(titulo_pagina, r["descricao"], url, imagem_receita(r), "article", extra, publicado=r["data"])]
    corpo.append('<article class="conteudo">')
    corpo.append(f'<nav class="trilha" aria-label="Você está em"><a href="/">Início</a> › <a href="/receitas/">Receitas</a> › '
                 f'<a href="/receitas/categoria/{r["categoria"]}/">{escape(cat_nome)}</a></nav>')
    corpo.append(f"<h1>{escape(r['titulo'])}</h1>")
    corpo.append(f'<p class="lead">{fmt(r["descricao"])}</p>')
    atualizado = f' · atualizado em {data_extenso(r["atualizado"])}' if r.get("atualizado") else ""
    corpo.append(f'<div class="meta-post"><span>Por <strong>{escape(r.get("autor", CFG["autor"]))}</strong></span>'
                 f'<span>Publicado em <time datetime="{r["data"]}">{data_extenso(r["data"])}</time>{atualizado}</span></div>')
    if r.get("origem") and r.get("ebook") in CFG["ebooks"]:
        corpo.append(f'<p class="caixa" style="margin:.4rem 0 1rem">📖 Receita nº {r["origem"]["numero"]} do e-book '
                     f'<a href="#livro"><strong>{escape(CFG["ebooks"][r["ebook"]]["titulo"])}</strong></a>, '
                     'explicada passo a passo e com o que dizem os estudos.</p>')
    corpo.append(f'<figure style="margin:0">{foto(r, "foto-principal")}'
                 + (f'<figcaption>{escape(r["legenda_imagem"])}</figcaption>' if r.get("legenda_imagem") else "")
                 + "</figure>")

    resumo = []
    if r.get("tempo_preparo_min") is not None:
        resumo.append(("Preparo", minutos(r["tempo_preparo_min"])))
    if r.get("tempo_cozimento_min") is not None:
        resumo.append(("Cozimento", minutos(r["tempo_cozimento_min"])))
    if r.get("rendimento"):
        resumo.append(("Rende", r["rendimento"]))
    if r.get("dificuldade"):
        resumo.append(("Dificuldade", r["dificuldade"]))
    corpo.append('<div class="resumo">' + "".join(f"<div><span>{a}</span><strong>{escape(b)}</strong></div>" for a, b in resumo) + "</div>")
    corpo.append('<div class="acoes"><a class="botao" href="#receita">⬇ Ir direto para a receita</a>'
                 '<button class="botao botao-claro" onclick="window.print()">🖨 Imprimir</button></div>')

    corpo.append(paragrafos(r.get("introducao", [])))

    for sec in r.get("secoes", []):
        corpo.append(f"<h2>{escape(sec['titulo'])}</h2>")
        corpo.append(paragrafos(sec.get("paragrafos", [])))
        if sec.get("itens"):
            corpo.append('<ul class="lista">' + "".join(f"<li>{fmt(i)}</li>" for i in sec["itens"]) + "</ul>")

    corpo.append(anuncio())

    # Cartão da receita
    corpo.append('<section class="cartao-receita" id="receita" aria-labelledby="titulo-receita">')
    corpo.append(f'<h2 id="titulo-receita">Receita: {escape(r.get("titulo_curto", r["titulo"]))}</h2>')
    corpo.append("<h3>Ingredientes</h3>")
    n = 0
    for g in r["ingredientes"]:
        if g.get("grupo"):
            corpo.append(f"<p><strong>{escape(g['grupo'])}</strong></p>")
        corpo.append('<ul class="ingredientes">')
        for item in g["itens"]:
            n += 1
            corpo.append(f'<li><label><input type="checkbox" id="ing-{n}"><span>{fmt(item)}</span></label></li>')
        corpo.append("</ul>")
    corpo.append("<h3>Modo de preparo</h3>")
    corpo.append('<ol class="passos">')
    for i, p in enumerate(r["modo_preparo"], 1):
        img = ""
        if p.get("imagem") and (RAIZ / p["imagem"].lstrip("/")).exists():
            img = f'<img src="{p["imagem"]}" alt="{escape(p.get("titulo", ""))}" loading="lazy" width="1200" height="750">'
        tit = f"<strong>{escape(p['titulo'])}</strong>" if p.get("titulo") else ""
        corpo.append(f'<li id="passo-{i}">{tit}{fmt(p["texto"])}{img}</li>')
    corpo.append("</ol>")
    if r.get("rendimento_nota"):
        corpo.append(f'<p class="fontes">{fmt(r["rendimento_nota"])}</p>')
    corpo.append("</section>")

    v = r.get("video")
    if v and v.get("youtube_id"):
        corpo.append("<h2>Veja o vídeo da receita</h2>")
        corpo.append(f'<div class="video"><iframe src="https://www.youtube-nocookie.com/embed/{v["youtube_id"]}" '
                     f'title="Vídeo: {escape(r["titulo"])}" loading="lazy" allowfullscreen '
                     'allow="accelerometer; encrypted-media; gyroscope; picture-in-picture"></iframe></div>')
    elif v and v.get("arquivo") and (RAIZ / v["arquivo"].lstrip("/")).exists():
        corpo.append("<h2>Veja o vídeo da receita</h2>")
        poster = f' poster="{imagem_receita(r)}"' if imagem_receita(r) else ""
        corpo.append(f'<div class="video"><video controls preload="none"{poster} src="{v["arquivo"]}"></video></div>')

    corpo.append(secao_lista("Dicas para acertar", r.get("dicas", []), "dicas"))
    corpo.append(secao_lista("Substituições e variações", r.get("substituicoes", [])))
    if r.get("erros_comuns"):
        corpo.append("<h2>Erros comuns (e como evitar)</h2>")
        corpo.append('<div class="caixa caixa-alerta"><ul class="lista">'
                     + "".join(f"<li>{fmt(i)}</li>" for i in r["erros_comuns"]) + "</ul></div>")
    if r.get("conservacao"):
        corpo.append("<h2>Como guardar</h2>")
        corpo.append(paragrafos(r["conservacao"] if isinstance(r["conservacao"], list) else [r["conservacao"]]))

    corpo.append(bloco_ebook(r.get("ebook"), r.get("origem")))

    if r.get("faq"):
        corpo.append('<h2>Perguntas frequentes</h2><div class="faq">')
        for q in r["faq"]:
            corpo.append(f"<details><summary>{escape(q['pergunta'])}</summary><p>{fmt(q['resposta'])}</p></details>")
        corpo.append("</div>")

    corpo.append(anuncio())

    if r.get("fontes"):
        corpo.append('<h2>Fontes consultadas</h2><ul class="lista fontes">'
                     + "".join(f"<li>{fmt(f)}</li>" for f in r["fontes"]) + "</ul>")

    corpo.append('<p class="aviso-saude">As informações desta página têm caráter informativo e culinário. '
                 'Elas não substituem a orientação de médico ou nutricionista, principalmente para quem tem alguma doença, '
                 'alergia ou faz dieta específica. <a href="/termos-de-uso/">Saiba mais</a>.</p>')

    rel = [x for x in todas if x["slug"] != r["slug"] and x["categoria"] == r["categoria"]]
    rel += [x for x in todas if x["slug"] != r["slug"] and x not in rel]
    if rel:
        corpo.append('<section class="relacionadas"><h2>Mais receitas para você</h2><div class="grade">'
                     + "".join(card(x, "h3") for x in rel[:3]) + "</div></section>")
    corpo.append("</article>")
    corpo.append(rodape())
    return "\n".join(c for c in corpo if c)


def menu_categorias(atual=None):
    links = [f'<a href="/receitas/"{" aria-current=\"page\"" if atual is None else ""}>Todas</a>']
    for c, nome in CFG["categorias"].items():
        links.append(f'<a href="/receitas/categoria/{c}/"{" aria-current=\"page\"" if atual == c else ""}>{escape(nome)}</a>')
    return '<nav class="categorias" aria-label="Categorias">' + "".join(links) + "</nav>"


def paginas_lista(receitas, base, titulo, descricao, intro, cat=None):
    """Gera base, base/pagina/2/, ... e devolve as URLs geradas."""
    pp = CFG.get("por_pagina", 24)
    total = max(1, -(-len(receitas) // pp))
    urls = []
    for n in range(1, total + 1):
        url = base if n == 1 else f"{base}pagina/{n}/"
        fatia = receitas[(n - 1) * pp:n * pp]
        tit = titulo if n == 1 else f"{titulo} — página {n}"
        trilha = [("Início", "/"), ("Receitas", "/receitas/")]
        if cat:
            trilha.append((CFG["categorias"][cat], base))
        extra = json_ld(schema_trilha(trilha))
        if n == 1 and not cat:
            extra += json_ld(schema_site())
        robots = "noindex, follow" if not fatia else "index, follow, max-image-preview:large"
        h = [head(tit + " | Cozinha dos Ancestrais", descricao, url, extra=extra, robots=robots)]
        h.append('<div class="conteudo-largo">')
        h.append(f'<div class="cabeca-lista"><h1>{escape(titulo)}</h1><p>{fmt(intro)}</p></div>')
        h.append(menu_categorias(cat))
        if fatia:
            h.append('<div class="grade">' + "".join(card(r) for r in fatia) + "</div>")
        else:
            h.append('<p style="text-align:center">As primeiras receitas desta categoria chegam em breve.</p>')
        if total > 1:
            nav = []
            for k in range(1, total + 1):
                u = base if k == 1 else f"{base}pagina/{k}/"
                nav.append(f"<span>{k}</span>" if k == n else f'<a href="{u}">{k}</a>')
            h.append('<nav class="paginacao" aria-label="Páginas">' + "".join(nav) + "</nav>")
        h.append(anuncio())
        h.append(bloco_ebook("colecao"))
        h.append("</div>")
        h.append(rodape())
        gravar(url, "\n".join(x for x in h if x))
        urls.append(url)
    return urls


# ---------- páginas institucionais ----------

def paginas_institucionais():
    urls = []
    for arq in sorted((CONTEUDO / "paginas").glob("*.html")):
        texto = arq.read_text(encoding="utf-8")
        m = re.match(r"<!--\s*(.*?)\s*-->\s*", texto, re.S)
        meta = {}
        if m:
            for parte in m.group(1).split("|"):
                if ":" in parte:
                    k, v = parte.split(":", 1)
                    meta[k.strip()] = v.strip()
            texto = texto[m.end():]
        texto = texto.replace("{{email}}", escape(CFG["email"])).replace("{{data}}", data_extenso(CFG.get("data_politicas", HOJE.isoformat())))
        url = f"/{arq.stem}/"
        loja = meta.get("modo") == "loja"
        html = (head(f"{meta.get('titulo', arq.stem)} | Cozinha dos Ancestrais", meta.get("descricao", ""), url, loja=loja)
                + f'<article class="conteudo"><h1>{escape(meta.get("titulo", arq.stem))}</h1>\n{texto}\n</article>'
                + rodape(loja))
        gravar(url, html)
        urls.append(url)
    return urls


# ---------- sitemap e robots ----------

def sitemap(entradas):
    linhas = ['<?xml version="1.0" encoding="UTF-8"?>',
              '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">']
    for e in entradas:
        url, mod = e[0], e[1]
        img = e[2] if len(e) > 2 and e[2] else None
        linhas.append(f"  <url><loc>{SITE}{url}</loc>" + (f"<lastmod>{mod}</lastmod>" if mod else "")
                      + (f"<image:image><image:loc>{SITE}{img}</image:loc></image:image>" if img else "") + "</url>")
    linhas.append("</urlset>")
    (RAIZ / "sitemap.xml").write_text("\n".join(linhas) + "\n", encoding="utf-8")
    (RAIZ / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")


def feed(receitas):
    from email.utils import format_datetime
    itens = []
    for r in receitas[:30]:
        quando = format_datetime(datetime.fromisoformat(f'{r["data"]}T{r["hora"]}:00-03:00'))
        img = imagem_receita(r)
        enc = f'<enclosure url="{SITE}{img}" type="image/jpeg" length="0"/>' if img else ""
        itens.append(f"""  <item>
    <title>{escape(r['titulo'])}</title>
    <link>{SITE}{url_receita(r)}</link>
    <guid isPermaLink="true">{SITE}{url_receita(r)}</guid>
    <pubDate>{quando}</pubDate>
    <category>{escape(CFG['categorias'][r['categoria']])}</category>
    <description>{escape(r['descricao'])}</description>
    {enc}
  </item>""")
    agora = format_datetime(datetime.now(timezone.utc))
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
<channel>
  <title>Receitas da Cozinha dos Ancestrais</title>
  <link>{SITE}/receitas/</link>
  <atom:link href="{SITE}/receitas/feed.xml" rel="self" type="application/rss+xml"/>
  <description>Receitas tradicionais brasileiras, com a história de cada prato.</description>
  <language>pt-BR</language>
  <lastBuildDate>{agora}</lastBuildDate>
{chr(10).join(itens)}
</channel>
</rss>
"""
    (RAIZ / "receitas" / "feed.xml").write_text(xml, encoding="utf-8")


def pagina_404(receitas):
    html = (head("Página não encontrada | Cozinha dos Ancestrais", "Esta página não existe mais.", "/404.html",
                 robots="noindex, follow")
            + '<div class="conteudo-largo"><div class="cabeca-lista"><h1>Ops, esta página não foi encontrada</h1>'
            + '<p>O endereço pode ter mudado. Que tal uma destas receitas?</p>'
            + '<div class="acoes" style="justify-content:center"><a class="botao" href="/receitas/">Ver todas as receitas</a></div></div>'
            + '<div class="grade">' + "".join(card(r, "h2") for r in receitas[:6]) + "</div></div>"
            + rodape())
    (RAIZ / "404.html").write_text(html, encoding="utf-8")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    receitas, agendadas = carregar_receitas()

    # Recria só o que é gerado (as fotos em /receitas/img ficam).
    pasta = RAIZ / "receitas"
    if pasta.exists():
        for item in pasta.iterdir():
            if item.name != "img":
                shutil.rmtree(item) if item.is_dir() else item.unlink()

    entradas = [("/", None)]
    for r in receitas:
        gravar(url_receita(r), pagina_receita(r, receitas))
        entradas.append((url_receita(r), r.get("atualizado", r["data"]), imagem_receita(r)))
    for u in paginas_lista(receitas, "/receitas/", "Receitas da Cozinha dos Ancestrais",
                           "Receitas tradicionais brasileiras com a história de cada prato, passo a passo, dicas e vídeo.",
                           "Uma receita nova por dia: pratos de família, ingredientes de feira e a história por trás de cada um."):
        entradas.append((u, None))
    for c, nome in CFG["categorias"].items():
        da_cat = [r for r in receitas if r["categoria"] == c]
        urls = paginas_lista(da_cat, f"/receitas/categoria/{c}/", nome,
                             f"Receitas tradicionais de {nome.lower()}, com história, passo a passo e dicas.",
                             f"Receitas de {nome.lower()} do jeito que se fazia antigamente.", c)
        if da_cat:  # categoria vazia não entra no sitemap
            entradas += [(u, None) for u in urls]
    entradas += [(u, None) for u in paginas_institucionais()]
    sitemap(entradas)
    feed(receitas)
    pagina_404(receitas)

    print(f"{len(receitas)} receita(s) publicada(s), {len(agendadas)} agendada(s).")
    for r in agendadas:
        print(f"  agendada: {r['data']} {r['hora']}  {r['slug']}")
    sem_foto = [r["slug"] for r in receitas if not imagem_receita(r)]
    if sem_foto:
        print(f"AVISO: sem foto principal: {', '.join(sem_foto)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

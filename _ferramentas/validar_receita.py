#!/usr/bin/env python3
"""Confere se uma receita está pronta para publicar.

Uso, na raiz do repositório:
  python _ferramentas/validar_receita.py <slug> [<slug> ...]
  python _ferramentas/validar_receita.py --agendadas      (todas com data no futuro)

Erros (bloqueiam): campos obrigatórios, texto curto, promessa de cura, foto ausente, horário repetido,
link externo, ebook ou categoria que não existem. Avisos: pontos para revisar.
Saída 0 = tudo certo; 1 = há erros.
"""
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CONTEUDO = RAIZ / "_conteudo"
CFG = json.loads((CONTEUDO / "config.json").read_text(encoding="utf-8"))

# Promessas de saúde que o Google e o AdSense punem (e que não podemos afirmar).
PROIBIDAS = [r"\bcura[mrs]?\b", r"\bcurar\b", r"\bmilagr", r"\btrata[r]? (?:a |o |as |os )?(?:doen|press|diabet|colest|anemi|gastrit|reflux|ins[oô]ni|ansied|depress|c[aâ]ncer)", r"\bcomprovad[oa]s?\b",
             r"\belimina\b", r"\bdesintoxica", r"\bemagrec", r"\bqueima gordura", r"\bprevine\b", r"\bprevenir\b",
             r"\bcombate\b", r"\bdetox\b", r"(?<!não )\bsubstitui o rem[eé]dio"]


def texto_total(r):
    partes = [r["titulo"], r["descricao"]] + r.get("introducao", [])
    for s in r.get("secoes", []):
        partes += [s["titulo"]] + s.get("paragrafos", []) + s.get("itens", [])
    for g in r["ingredientes"]:
        partes += g["itens"]
    partes += [p.get("titulo", "") + " " + p["texto"] for p in r["modo_preparo"]]
    partes += r.get("dicas", []) + r.get("substituicoes", []) + r.get("erros_comuns", [])
    c = r.get("conservacao", [])
    partes += c if isinstance(c, list) else [c]
    for q in r.get("faq", []):
        partes += [q["pergunta"], q["resposta"]]
    return "\n".join(partes)


def validar(arq, todas):
    erros, avisos = [], []
    r = json.loads(arq.read_text(encoding="utf-8"))
    slug = r.get("slug", arq.stem)
    if slug != arq.stem:
        erros.append(f"slug '{slug}' diferente do nome do arquivo")
    for c in ("titulo", "descricao", "data", "hora", "categoria", "ebook", "imagem", "imagem_alt", "introducao",
              "secoes", "ingredientes", "modo_preparo", "dicas", "erros_comuns", "conservacao", "faq", "fontes"):
        if not r.get(c):
            erros.append(f"falta o campo '{c}'")
    if r.get("categoria") not in CFG["categorias"]:
        erros.append(f"categoria inválida: {r.get('categoria')}")
    if r.get("ebook") not in CFG["ebooks"]:
        erros.append(f"ebook inválido: {r.get('ebook')}")
    if r.get("hora") and r["hora"] not in CFG.get("horarios", []):
        avisos.append(f"hora {r['hora']} fora dos horários padrão {CFG.get('horarios')}")
    try:
        datetime.strptime(f'{r.get("data")}T{r.get("hora", "07:00")}', "%Y-%m-%dT%H:%M")
    except ValueError:
        erros.append("data/hora em formato errado (AAAA-MM-DD e HH:MM)")
    if r.get("imagem") and not (RAIZ / r["imagem"].lstrip("/")).exists():
        erros.append(f"foto não encontrada: {r['imagem']}")
    if not 130 <= len(r.get("descricao", "")) <= 165:
        avisos.append(f"descrição com {len(r.get('descricao', ''))} caracteres (ideal 140–160)")
    if len(r.get("titulo_seo", r.get("titulo", ""))) > 65:
        avisos.append("titulo_seo com mais de 65 caracteres: o Google corta")

    try:
        texto = texto_total(r)
    except (KeyError, TypeError) as e:
        erros.append(f"estrutura inválida: {e}")
        return slug, erros, avisos
    palavras = len(re.findall(r"\w+", texto))
    if palavras < 900:
        erros.append(f"só {palavras} palavras (mínimo 900)")
    if len(r.get("faq", [])) < 3:
        erros.append("FAQ com menos de 3 perguntas")
    if len(r.get("modo_preparo", [])) < 3:
        erros.append("modo de preparo com menos de 3 passos")
    baixo = texto.lower()
    for padrao in PROIBIDAS:
        m = re.search(padrao, baixo)
        if m:
            trecho = baixo[max(0, m.start() - 40):m.end() + 40].replace("\n", " ")
            erros.append(f"promessa de saúde proibida '{m.group(0)}': …{trecho}…")
    if re.search(r"https?://", texto + " ".join(r.get("fontes", []))):
        erros.append("link externo no texto ou nas fontes (cite só pelo nome)")

    if r.get("origem"):
        o = r["origem"]
        if not (isinstance(o, dict) and o.get("numero") and r.get("ebook") in CFG["ebooks"]):
            erros.append("origem precisa de {numero} e o campo ebook")
        if not any("ciência" in sec.get("titulo", "").lower() for sec in r.get("secoes", [])):
            erros.append("receita de e-book precisa da seção 'O que a ciência diz'")
        if len(r.get("fontes", [])) < 2:
            erros.append("receita de e-book precisa de pelo menos 2 fontes")
    momento = f'{r.get("data")}T{r.get("hora", "07:00")}'
    iguais = [o for o, m in todas.items() if m == momento and o != slug]
    if iguais:
        erros.append(f"mesmo horário de {', '.join(iguais)}")
    return slug, erros, avisos


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    arquivos = sorted((CONTEUDO / "receitas").glob("*.json"))
    todas = {}
    for a in arquivos:
        r = json.loads(a.read_text(encoding="utf-8"))
        todas[r.get("slug", a.stem)] = f'{r["data"]}T{r.get("hora", "07:00")}'
    if "--agendadas" in sys.argv:
        agora = datetime.now(timezone(timedelta(hours=-3))).strftime("%Y-%m-%dT%H:%M")
        alvo = [a for a in arquivos if todas.get(a.stem, "") > agora]
    else:
        alvo = [CONTEUDO / "receitas" / f"{s}.json" for s in sys.argv[1:]]
    if not alvo:
        print("Nada para validar.")
        return 0
    falhou = False
    for arq in alvo:
        if not arq.exists():
            print(f"✗ {arq.stem}: arquivo não existe")
            falhou = True
            continue
        slug, erros, avisos = validar(arq, todas)
        print(("✗ " if erros else "✓ ") + f"{slug} ({todas.get(slug)})")
        for e in erros:
            print(f"   ERRO: {e}")
        for a in avisos:
            print(f"   aviso: {a}")
        falhou |= bool(erros)
    return 1 if falhou else 0


if __name__ == "__main__":
    sys.exit(main())

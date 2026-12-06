#!/usr/bin/env python3
"""Gera a foto principal de uma receita na Cloudflare Workers AI (FLUX.1 schnell, nível gratuito).

Uso, na raiz do repositório:
  python _ferramentas/gerar_foto.py <slug> "descrição do prato em inglês" [--nome capa] [--refazer]

Salva receitas/img/<slug>/<nome>.jpg em 1200×750 (16:10), recortada do centro.
Também grava <nome>-bruta.jpg fora do site, em _brutas/<slug>/, para refazer o recorte sem pedir de novo.
A chave fica no .env (CLOUDFLARE_ACCOUNT_ID e CLOUDFLARE_API_TOKEN), achado subindo a partir desta pasta;
o valor nunca é impresso. Cada pedido é anotado em consumo-cloudflare.json ao lado do .env.
Saída 3: sem chave ou cota esgotada.
"""
import base64
import io
import json
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageEnhance

MODELO = "@cf/black-forest-labs/flux-1-schnell"
RAIZ = Path(__file__).resolve().parent.parent
ESTILO = ("professional food photography, natural window light from the side, rustic Brazilian farmhouse kitchen, "
          "wooden table, ceramic and clay dishes, linen napkin, shallow depth of field, appetizing, realistic, "
          "high detail, warm earthy colors, no text, no watermark, no people")


def achar_env():
    for pasta in [RAIZ, *RAIZ.parents]:
        if (pasta / ".env").exists():
            return pasta / ".env"
    return None


def chaves(env):
    texto = env.read_text(encoding="utf-8")
    val = {}
    for k in ("CLOUDFLARE_ACCOUNT_ID", "CLOUDFLARE_API_TOKEN"):
        m = re.search(rf"^{k}\s*=\s*(.+)$", texto, re.M)
        val[k] = m.group(1).strip().strip('"').strip("'") if m else ""
    return val["CLOUDFLARE_ACCOUNT_ID"], val["CLOUDFLARE_API_TOKEN"]


def anotar(env, registro):
    log = env.parent / "consumo-cloudflare.json"
    dados = json.loads(log.read_text(encoding="utf-8")) if log.exists() else []
    dados.append(registro)
    log.write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8")


def pedir(conta, token, prompt):
    url = f"https://api.cloudflare.com/client/v4/accounts/{conta}/ai/run/{MODELO}"
    corpo = json.dumps({"prompt": prompt, "steps": 8}).encode()
    req = urllib.request.Request(url, data=corpo, headers={"Authorization": f"Bearer {token}",
                                                           "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return base64.b64decode(json.loads(r.read())["result"]["image"])


def recortar(bruta, destino, largura=1200, altura=750):
    img = Image.open(bruta).convert("RGB")
    alvo = largura / altura
    w, h = img.size
    if w / h > alvo:
        nw = int(h * alvo)
        img = img.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
    else:
        nh = int(w / alvo)
        img = img.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
    img = img.resize((largura, altura), Image.LANCZOS)
    img = ImageEnhance.Sharpness(img).enhance(1.15)
    destino.parent.mkdir(parents=True, exist_ok=True)
    img.save(destino, "JPEG", quality=82, optimize=True, progressive=True)


def gerar(slug, descricao, nome="capa", refazer=False, largura=1200, altura=750):
    brutas = RAIZ / "_brutas" / slug
    brutas.mkdir(parents=True, exist_ok=True)
    bruta = brutas / f"{nome}-bruta.jpg"
    destino = RAIZ / "receitas" / "img" / slug / f"{nome}.jpg"
    if refazer or not bruta.exists():
        env = achar_env()
        conta, token = chaves(env) if env else ("", "")
        if not (conta and token):
            print("ERRO: CLOUDFLARE_ACCOUNT_ID ou CLOUDFLARE_API_TOKEN ausente no .env.")
            return 3
        prompt = f"{descricao}. {ESTILO}"
        for tentativa in range(1, 4):
            t0 = time.time()
            try:
                bruta.write_bytes(pedir(conta, token, prompt))
                resultado = "ok"
            except urllib.error.HTTPError as e:
                resultado = f"http {e.code}"
                print(e.read()[:300].decode("utf-8", "replace"))
                if e.code == 429:
                    anotar(env, {"quando": datetime.now().isoformat(timespec="seconds"), "projeto": "cozinha-dos-ancestrais",
                                 "modelo": MODELO, "figura": f"{slug}/{nome}", "tentativa": tentativa,
                                 "resultado": resultado, "segundos": round(time.time() - t0, 1)})
                    print("Cota gratuita da Cloudflare esgotada por hoje.")
                    return 3
            except (urllib.error.URLError, TimeoutError) as e:
                resultado = f"rede: {e}"
            anotar(env, {"quando": datetime.now().isoformat(timespec="seconds"), "projeto": "cozinha-dos-ancestrais",
                         "modelo": MODELO, "figura": f"{slug}/{nome}", "tentativa": tentativa,
                         "resultado": resultado, "segundos": round(time.time() - t0, 1)})
            if resultado == "ok":
                break
            time.sleep(3)
        else:
            print("ERRO: a Cloudflare não devolveu a imagem depois de 3 tentativas.")
            return 1
    recortar(bruta, destino, largura, altura)
    print(f"ok: {destino.relative_to(RAIZ)}")
    return 0


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) < 2:
        print(__doc__)
        return 2
    nome = "capa"
    if "--nome" in sys.argv:
        nome = sys.argv[sys.argv.index("--nome") + 1]
        args = [a for a in args if a != nome]
    return gerar(args[0], args[1], nome, "--refazer" in sys.argv)


if __name__ == "__main__":
    sys.exit(main())

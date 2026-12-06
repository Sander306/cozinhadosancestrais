#!/usr/bin/env python3
"""Mostra o que escrever em seguida: os próximos horários livres e as próximas receitas da pauta.

Uso, na raiz do repositório:
  python _ferramentas/planejar.py [N]          N = quantas receitas preparar (padrão 14 = 1 semana)
  python _ferramentas/planejar.py --estoque    só diz até quando há receitas agendadas

Saída em JSON: {"estoque_ate", "agendadas", "tarefas": [{"slug", "prato", "categoria", "ebook", "data", "hora"}]}
Os horários vêm de "horarios" em config.json (7h e 17h). Nunca agenda no passado.
"""
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CONTEUDO = RAIZ / "_conteudo"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    cfg = json.loads((CONTEUDO / "config.json").read_text(encoding="utf-8"))
    horarios = cfg.get("horarios", ["07:00", "17:00"])
    agora_dt = datetime.now(timezone(timedelta(hours=-3)))
    agora = agora_dt.strftime("%Y-%m-%dT%H:%M")
    folga = (agora_dt + timedelta(hours=3)).strftime("%Y-%m-%dT%H:%M")   # não agenda para daqui a menos de 3 h

    ocupados, existentes = set(), set()
    for arq in (CONTEUDO / "receitas").glob("*.json"):
        r = json.loads(arq.read_text(encoding="utf-8"))
        existentes.add(r.get("slug", arq.stem))
        ocupados.add(f'{r["data"]}T{r.get("hora", "07:00")}')
    futuros = sorted(o for o in ocupados if o > agora)
    estoque = futuros[-1] if futuros else None

    if "--estoque" in sys.argv:
        print(json.dumps({"estoque_ate": estoque, "agendadas": len(futuros)}, ensure_ascii=False))
        return 0

    n = next((int(a) for a in sys.argv[1:] if a.isdigit()), 14)
    pauta = json.loads((CONTEUDO / "pauta.json").read_text(encoding="utf-8"))["receitas"]
    pendentes = [p for p in pauta if p["slug"] not in existentes]

    # Próximos horários livres depois do último agendado (ou de agora).
    inicio = max([agora] + list(ocupados))
    dia = datetime.strptime(inicio[:10], "%Y-%m-%d")
    vagas = []
    while len(vagas) < n:
        for h in horarios:
            s = f'{dia.strftime("%Y-%m-%d")}T{h}'
            if s > inicio and s > folga and s not in ocupados:
                vagas.append(s)
        dia += timedelta(days=1)
    vagas = vagas[:n]

    tarefas = [dict(p, data=v[:10], hora=v[11:]) for p, v in zip(pendentes, vagas)]
    print(json.dumps({"estoque_ate": estoque, "agendadas": len(futuros), "pauta_restante": len(pendentes),
                      "tarefas": tarefas}, ensure_ascii=False, indent=2))
    if len(pendentes) < n:
        print(f"AVISO: a pauta só tem {len(pendentes)} receita(s) pendente(s). Acrescente mais em _conteudo/pauta.json.",
              file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())

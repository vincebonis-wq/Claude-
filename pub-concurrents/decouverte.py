#!/usr/bin/env python3
"""Découvre les annonceurs d'une niche : cherche des mots-clés dans les pubs
actives (UE) et liste les pages qui diffusent, avec leur page_id.

Usage : python3 decouverte.py "reiki" "chakras" "magnétisme" ...
"""
import json
import sys
from collections import defaultdict

sys.path.insert(0, __import__("os").path.dirname(__file__))
from collecte import API, appel  # noqa: E402


def chercher(terme, statut="ACTIVE", pays=("FR", "BE", "LU"), max_pubs=500):
    params = {
        "search_terms": terme,
        "ad_reached_countries": json.dumps(list(pays)),
        "ad_active_status": statut,
        "ad_type": "ALL",
        "fields": "page_id,page_name,ad_delivery_start_time,eu_total_reach",
        "limit": 250,
    }
    pubs, rep = [], appel(API, params)
    while True:
        pubs.extend(rep.get("data", []))
        nxt = rep.get("paging", {}).get("next")
        if not nxt or len(pubs) >= max_pubs:
            return pubs
        rep = appel(nxt)


def main():
    termes = sys.argv[1:]
    pages = defaultdict(lambda: {"nom": "", "pubs": 0, "portee": 0, "termes": set()})
    for t in termes:
        for p in chercher(t):
            e = pages[p["page_id"]]
            e["nom"] = p.get("page_name", "")
            e["pubs"] += 1
            e["portee"] += p.get("eu_total_reach") or 0
            e["termes"].add(t)
    lignes = sorted(pages.items(), key=lambda kv: -kv[1]["portee"])
    for pid, e in lignes:
        print(f"{pid}\t{e['pubs']}\t{e['portee']}\t{e['nom']}\t{', '.join(sorted(e['termes']))}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Collecte les pubs actives des concurrents via l'API Meta Ad Library
et les classe selon des indices de performance.

Usage :
    python3 collecte.py                    # utilise concurrents.json
    python3 collecte.py --pays FR,BE       # pays de diffusion (UE)

Jeton : variable META_ACCESS_TOKEN, ou injecté par le proxy de la session
(en-tête Authorization: Bearer).
"""
import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timezone
from pathlib import Path

API = "https://graph.facebook.com/v21.0/ads_archive"
FIELDS = ",".join([
    "id", "page_id", "page_name", "ad_creation_time",
    "ad_delivery_start_time", "ad_delivery_stop_time",
    "ad_creative_bodies", "ad_creative_link_titles",
    "ad_creative_link_descriptions", "ad_creative_link_captions",
    "ad_snapshot_url", "publisher_platforms", "languages",
    "eu_total_reach", "target_ages", "target_gender",
])
ICI = Path(__file__).resolve().parent


def appel(url, params=None):
    if params is not None:
        token = os.environ.get("META_ACCESS_TOKEN")
        if token:
            params["access_token"] = token
        url = f"{url}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"User-Agent": "pub-concurrents/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        corps = e.read().decode(errors="replace")
        sys.exit(f"Erreur API Meta {e.code} : {corps[:500]}")


def collecter(concurrent, pays, max_pubs):
    params = {
        "ad_reached_countries": json.dumps(pays),
        "ad_active_status": "ACTIVE",
        "ad_type": "ALL",
        "fields": FIELDS,
        "limit": 100,
    }
    ids = concurrent.get("page_ids") or ([concurrent["page_id"]] if concurrent.get("page_id") else [])
    if ids:
        params["search_page_ids"] = json.dumps([str(i) for i in ids][:10])
    elif concurrent.get("recherche"):
        params["search_terms"] = concurrent["recherche"]
    else:
        sys.exit(f"Concurrent sans page_id ni recherche : {concurrent}")

    pubs, rep = [], appel(API, params)
    while True:
        pubs.extend(rep.get("data", []))
        suivant = rep.get("paging", {}).get("next")
        if not suivant or len(pubs) >= max_pubs:
            break
        rep = appel(suivant)
    return pubs[:max_pubs]


def normaliser(texte):
    return re.sub(r"\W+", " ", (texte or "").lower()).strip()[:200]


def jours_actifs(pub, aujourd_hui):
    debut = pub.get("ad_delivery_start_time")
    if not debut:
        return 0
    d = datetime.fromisoformat(debut.replace("Z", "+00:00")).date()
    return (aujourd_hui - d).days


def classer(pubs):
    """Regroupe les variantes (même texte) et calcule un score."""
    aujourd_hui = datetime.now(timezone.utc).date()
    groupes = {}
    for p in pubs:
        texte = (p.get("ad_creative_bodies") or [""])[0]
        cle = (p.get("page_id"), normaliser(texte) or p["id"])
        groupes.setdefault(cle, []).append(p)

    resultats = []
    for variantes in groupes.values():
        jours = max(jours_actifs(v, aujourd_hui) for v in variantes)
        portee = sum(v.get("eu_total_reach") or 0 for v in variantes)
        ref = max(variantes, key=lambda v: jours_actifs(v, aujourd_hui))
        # Durée = indice principal ; variantes et portée départagent.
        score = jours + 5 * (len(variantes) - 1) + min(portee / 10000, 30)
        resultats.append({
            "score": round(score, 1),
            "jours_actifs": jours,
            "nb_variantes": len(variantes),
            "portee_ue": portee,
            "page": ref.get("page_name"),
            "page_id": ref.get("page_id"),
            "texte": (ref.get("ad_creative_bodies") or [""])[0],
            "titre": (ref.get("ad_creative_link_titles") or [""])[0],
            "description": (ref.get("ad_creative_link_descriptions") or [""])[0],
            "plateformes": ref.get("publisher_platforms"),
            "debut": ref.get("ad_delivery_start_time"),
            "apercu": ref.get("ad_snapshot_url"),
            "ids": [v["id"] for v in variantes],
        })
    return sorted(resultats, key=lambda r: r["score"], reverse=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=ICI / "concurrents.json")
    ap.add_argument("--pays", default="FR,BE,LU", help="pays UE uniquement (l'API ne couvre que l'UE)")
    ap.add_argument("--max", type=int, default=300, help="pubs max par concurrent")
    ap.add_argument("--top", type=int, default=10, help="pubs gardées par concurrent")
    args = ap.parse_args()

    pays = [p.strip().upper() for p in args.pays.split(",")]
    concurrents = json.loads(Path(args.config).read_text())["concurrents"]

    sortie = {"date": date.today().isoformat(), "pays": pays, "concurrents": []}
    for c in concurrents:
        pubs = collecter(c, pays, args.max)
        filtre = [f.lower() for f in c.get("filtre_pages", [])]
        if filtre:
            pubs = [p for p in pubs if any(f in (p.get("page_name") or "").lower() for f in filtre)]
        top = classer(pubs)[: args.top]
        print(f"{c['nom']} : {len(pubs)} pubs actives, {len(top)} retenues")
        sortie["concurrents"].append({"nom": c["nom"], "total_actives": len(pubs), "top": top})

    dossier = ICI / "donnees"
    dossier.mkdir(exist_ok=True)
    fichier = dossier / f"pubs-{sortie['date']}.json"
    fichier.write_text(json.dumps(sortie, ensure_ascii=False, indent=2))
    print(f"→ {fichier}")


if __name__ == "__main__":
    main()

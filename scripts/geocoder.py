#!/usr/bin/env python3
"""Géocode les structures (BAN via la Géoplateforme) et télécharge les contours des communes de La Réunion.

Usage : python geocoder.py <dossier projet>
Entrée  : donnees/structures_localisees.csv
Sorties : donnees/structures_geo.csv (lon, lat, précision, score) et donnees/communes_974.geojson
"""
import csv
import json
import os
import sys
import time

import requests

GEOCODE = "https://data.geopf.fr/geocodage/search"
COMMUNES = "https://geo.api.gouv.fr/departements/974/communes?format=geojson&geometry=contour"
UA = {"User-Agent": "carte-defense-animale-reunion/1.0"}


def requete(s, params):
    """GET avec quelques nouvelles tentatives : le service répond parfois lentement."""
    for essai in range(4):
        try:
            r = s.get(GEOCODE, params=params, timeout=30)
            r.raise_for_status()
            return r
        except requests.RequestException:
            if essai == 3:
                raise
            time.sleep(2 * (essai + 1))


def geocoder(s, adresse, cp, commune):
    for q in (f"{adresse} {cp} {commune}", f"{adresse} {commune}", f"{commune}"):
        r = requete(s, {"q": q, "limit": 1, "postcode": cp} if q != commune else {"q": q, "limit": 1, "type": "municipality"})
        feats = r.json().get("features", [])
        if feats:
            f = feats[0]
            p = f["properties"]
            # on refuse un résultat hors du département
            if not str(p.get("postcode", "974")).startswith("974"):
                continue
            lon, lat = f["geometry"]["coordinates"]
            return lon, lat, p.get("type", ""), round(p.get("score", 0), 2), p.get("label", "")
        time.sleep(0.1)
    return None


def main(racine):
    d = os.path.join(racine, "donnees")
    s = requests.Session()
    s.headers.update(UA)

    chemin_communes = os.path.join(d, "communes_974.geojson")
    if not os.path.exists(chemin_communes):
        r = s.get(COMMUNES, timeout=60)
        r.raise_for_status()
        with open(chemin_communes, "w", encoding="utf-8") as fh:
            json.dump(r.json(), fh, ensure_ascii=False)

    with open(os.path.join(d, "structures_localisees.csv"), encoding="utf-8") as fh:
        lignes = list(csv.DictReader(fh, delimiter=";"))

    for l in lignes:
        if l.get("requete"):  # requête corrigée à la main quand l'adresse brute est mal reconnue
            q = l["requete"]
            params = {"q": q, "limit": 1} if " " in q else {"q": q, "limit": 1, "type": "municipality"}
            f = requete(s, params).json()["features"][0]
            p = f["properties"]
            res = (*f["geometry"]["coordinates"], p.get("type", ""), round(p.get("score", 0), 2), p.get("label", ""))
        else:
            res = geocoder(s, l["adresse"], l["code_postal"], l["commune"])
        if res:
            l["lon"], l["lat"], l["precision"], l["score"], l["label_ban"] = res
        else:
            l["lon"] = l["lat"] = l["precision"] = l["score"] = l["label_ban"] = ""
        print(f'{l["precision"]:<12} {l["score"]!s:<5} {l["nom"][:45]:<45} -> {l["label_ban"]}')
        time.sleep(0.12)

    champs = list(lignes[0].keys())
    with open(os.path.join(d, "structures_geo.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=champs, delimiter=";")
        w.writeheader()
        w.writerows(lignes)

    # GeoJSON lu par la carte (index.html)
    feats = []
    for l in lignes:
        if not l["lon"]:
            continue
        props = {k: l.get(k, "") for k in ("categorie", "nom", "adresse", "code_postal", "commune", "telephone", "horaires",
                                   "email", "web", "notes", "source")}
        props["approximatif"] = l["precision"] != "housenumber" or bool(l.get("requete"))
        feats.append({"type": "Feature", "properties": props,
                      "geometry": {"type": "Point", "coordinates": [round(l["lon"], 6), round(l["lat"], 6)]}})
    with open(os.path.join(d, "structures.geojson"), "w", encoding="utf-8") as fh:
        json.dump({"type": "FeatureCollection", "features": feats}, fh, ensure_ascii=False, indent=1)
    print(f"{len(feats)} structures localisées sur {len(lignes)}")

    from construire_donnees import construire
    construire(racine)


if __name__ == "__main__":
    main(sys.argv[1])

#!/usr/bin/env python3
"""Regroupe les données de la carte dans donnees/donnees.js.

La carte lit ce fichier par une balise <script> : elle fonctionne ainsi aussi bien sur GitHub Pages
qu'en ouvrant index.html directement (file://), où le navigateur bloque les fetch().

Usage : python construire_donnees.py <dossier projet>
À relancer après toute modification de sans_adresse.json (geocoder.py l'appelle déjà à la fin).
"""
import json
import os
import sys


def construire(racine):
    d = os.path.join(racine, "donnees")

    def lire(nom):
        with open(os.path.join(d, nom), encoding="utf-8") as fh:
            return json.load(fh)

    donnees = {
        "structures": lire("structures.geojson"),
        "sansAdresse": lire("sans_adresse.json"),
        "communes": lire("communes_974.geojson"),
    }
    with open(os.path.join(d, "donnees.js"), "w", encoding="utf-8") as fh:
        fh.write("// Fichier généré par scripts/construire_donnees.py : ne pas modifier à la main.\n")
        fh.write("window.DONNEES = ")
        json.dump(donnees, fh, ensure_ascii=False, separators=(",", ":"))
        fh.write(";\n")
    print("donnees/donnees.js écrit")


if __name__ == "__main__":
    construire(sys.argv[1])

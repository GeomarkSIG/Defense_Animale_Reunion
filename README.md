# Défense animale à La Réunion

Carte interactive des structures de protection animale de La Réunion : fourrières, refuges et SPA, dispensaires,
cliniques et cabinets vétérinaires. Un calque colore les territoires des 5 intercommunalités : un clic sur une commune
affiche la campagne de stérilisation à contacter, la fourrière du secteur et les associations qui y ont leur siège. La
carte s'accompagne d'un annuaire des associations de sauvetage et relais, et des contacts utiles.

**Carte :** https://geomarksig.github.io/Defense_Animale_Reunion/ (une fois GitHub Pages activé)

> Liste non exhaustive, établie en décembre 2026. Les coordonnées peuvent changer : appelez avant de vous déplacer.
> Pour signaler une erreur ou une structure manquante, ouvrez une *issue*.

## Contenu

| Fichier | Rôle |
|---|---|
| `index.html` | La carte (Leaflet, fond Plan IGN, sans étape de compilation) |
| `donnees/structures_localisees.csv` | Structures ayant une adresse, saisies à la main (source d'origine) |
| `donnees/structures.geojson` | Les mêmes, géocodées : c'est ce que lit la carte |
| `donnees/structures_geo.csv` | Résultat détaillé du géocodage (type de correspondance, score) |
| `donnees/sans_adresse.json` | Associations sans local, relais hors île, campagnes de stérilisation, contacts utiles |
| `donnees/communes_974.geojson` | Contours des communes (geo.api.gouv.fr) |
| `scripts/geocoder.py` | Géocode le CSV avec la Base Adresse Nationale et produit le GeoJSON |
| `scripts/carte_a3.py` | Produit la carte imprimable A3 (PDF vectoriel + PNG 300 dpi) dans `sorties/` |
| `sorties/carte_A3_defense_animale_reunion.pdf` | Carte A3 paysage à imprimer : points numérotés, encarts, listes, QR code |
| `scripts/construire_donnees.py` | Regroupe toutes les données dans `donnees/donnees.js`, lu par la carte |
| `donnees/donnees.js` | Fichier généré : ne pas le modifier à la main |

## Mettre à jour

1. Modifier `donnees/structures_localisees.csv` (séparateur `;`). Si une adresse est mal reconnue, renseigner la
   colonne `requete` avec une adresse que la BAN connaît (la position est alors signalée comme approximative).
2. Relancer le géocodage : `python scripts/geocoder.py .` (il régénère aussi `donnees/donnees.js`).
3. Pour les structures sans adresse, modifier `donnees/sans_adresse.json`, puis lancer
   `python scripts/construire_donnees.py .`

Carte A3 : `python scripts/carte_a3.py .` (QR code : `python -m pip install --target .lib segno` une fois).

Aperçu local : ouvrir simplement `index.html` dans le navigateur. Les données sont embarquées dans `donnees.js` et
le fond de carte IGN accepte l'ouverture directe.

## Sources

- Préfecture de La Réunion : liste 2023 des associations de protection animale, campagnes de stérilisation (mise à jour 25/11/2025)
- Ordre national des vétérinaires : annuaire « soigner mon animal », département 974
- Intercommunalités : TCO, CINOR, CIREST, CIVIS, CASUD
- Commune du siège des associations : Répertoire national des associations via l'annuaire des entreprises (recherche-entreprises.api.gouv.fr), net1901.org. Seule la commune est affichée, pas l'adresse, car le siège est souvent un domicile.
- APPAR, Koz'Animal, DAAF de La Réunion (guide des maires sur l'errance animale)
- Géocodage : Base Adresse Nationale (Géoplateforme IGN) · Fond de carte : IGN, OpenStreetMap

Réalisation : Geomark SIG.

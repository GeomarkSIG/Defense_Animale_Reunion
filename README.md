# Zanimo 974 – La carte de la protection animale à La Réunion

**Carte interactive :** https://geomarksig.github.io/Defense_Animale_Reunion/
**Carte à imprimer (A3) :** [`sorties/carte_A3_defense_animale_reunion.pdf`](sorties/carte_A3_defense_animale_reunion.pdf)

Le projet rassemble en un seul endroit les acteurs de la protection animale de l'île :

- 6 fourrières (dont le futur centre animalier de l'Ouest) ;
- 3 refuges et SPA ;
- le dispensaire de la SPA ;
- 59 cliniques et cabinets vétérinaires ;
- 47 associations de sauvetage et relais.

Il couvre aussi les campagnes de stérilisation des 5 intercommunalités.

Il a deux usages :

- **le grand public** : savoir à qui s'adresser pour un animal perdu, errant, maltraité ou à stériliser, et s'y rendre
  (bouton « Y aller » vers Google Maps) ;
- **les décideurs publics** : visualiser la répartition des structures sur le territoire, au service d'un futur
  portail cartographique d'aide à la décision.

> Liste non exhaustive, établie en décembre 2026 à partir de sources publiques. Les coordonnées peuvent changer :
> appelez avant de vous déplacer.

## Ce que montre la carte

- **Points par catégorie** : fourrières, refuges et SPA, dispensaire, vétérinaires. Chaque fiche donne l'adresse, le
  téléphone, le mail, le site, la source et un lien d'itinéraire.
- **Territoires des intercommunalités** (CINOR, TCO, CIVIS, CIREST, CASUD) : un clic sur une commune donne
  - la campagne de stérilisation à contacter, avec ses conditions (foyers à faibles revenus), les justificatifs et la démarche ;
  - la fourrière du secteur ;
  - les associations dont le siège est dans la commune.
- **Panneau latéral** :
  - recherche et filtres ;
  - annuaire des associations sans local public ;
  - relais hors de l'île ;
  - vétérinaires à domicile et contacts utiles (DAAF, I-CAD…).
- **Carte A3** :
  - version imprimable, avec les 69 structures numérotées et 2 encarts (Saint-Denis et Saint-Pierre – Le Tampon) ;
  - les listes en légende ;
  - un QR code vers la carte interactive.

## Contribuer : ajout, correction, retrait

La carte est faite pour être tenue à jour collectivement. Une structure ou une association peut demander l'ajout, la
correction ou le **retrait** de ses informations :

- avec le [formulaire de correction](https://geomarksig.github.io/Defense_Animale_Reunion/formulaire_correction.html) ;
- par mail : **contact@geomark-sig.fr** ;
- ou en ouvrant une *issue* sur ce dépôt.

## Contenu du dépôt

| Fichier | Rôle |
|---|---|
| `index.html` | La carte (Leaflet, fond Plan IGN, sans étape de compilation, s'ouvre aussi hors ligne du serveur) |
| `donnees/structures_localisees.csv` | Structures ayant une adresse, saisies à la main (source d'origine) |
| `donnees/structures.geojson` | Les mêmes, géocodées |
| `donnees/structures_geo.csv` | Résultat détaillé du géocodage (type de correspondance, score) |
| `donnees/sans_adresse.json` | Associations, relais, campagnes de stérilisation, contacts utiles |
| `donnees/communes_974.geojson` | Contours des communes (geo.api.gouv.fr) |
| `donnees/donnees.js` | Fichier généré, lu par la carte : ne pas le modifier à la main |
| `scripts/geocoder.py` | Géocode le CSV avec la Base Adresse Nationale et régénère `donnees.js` |
| `scripts/construire_donnees.py` | Regroupe toutes les données dans `donnees/donnees.js` |
| `scripts/carte_a3.py` | Produit la carte A3 (PDF vectoriel + PNG 300 dpi) dans `sorties/` |

## Mettre à jour

1. Modifier `donnees/structures_localisees.csv` (séparateur `;`). Si une adresse est mal reconnue, renseigner la
   colonne `requete` avec une adresse que la BAN connaît. La position est alors signalée comme approximative.
2. Relancer le géocodage : `python scripts/geocoder.py .`
3. Pour les structures sans adresse, modifier `donnees/sans_adresse.json`, puis lancer `python scripts/construire_donnees.py .`
4. Carte A3 : `python scripts/carte_a3.py .`
   - Le QR code nécessite `segno`, à installer une fois avec `python -m pip install --target .lib segno`.
   - Les tuiles IGN sont mises en cache dans `.cache/`.

Aperçu local : ouvrir `index.html` dans le navigateur.

## Sources

- Préfecture de La Réunion :
  - liste 2023 des associations de protection animale ;
  - campagnes de stérilisation (mise à jour du 25/11/2025).
- Ordre national des vétérinaires : annuaire « soigner mon animal », département 974.
- Intercommunalités : TCO, CINOR, CIREST, CIVIS, CASUD (fourrières, conditions des campagnes de stérilisation).
- Communes des sièges d'associations : Répertoire national des associations (RNA), via l'annuaire des entreprises.
  Seule la commune est publiée, jamais l'adresse.
- APPAR, Koz'Animal, DAAF de La Réunion (guide des maires sur l'errance animale), La 1ère.
- Géocodage : Base Adresse Nationale.
- Fond de carte et contours : IGN – Géoplateforme.

## Licences

- **Code** : MIT (`LICENSE`).
- **Données** : Licence Ouverte 2.0.
- **Cartes et textes** : CC BY 4.0.

Le détail des licences et l'attribution des sources sont dans [`LICENCES.md`](LICENCES.md).

## Auteur

**Geomark SIG Solutions** – Robin Maume, géomaticien à La Réunion.
[geomark-sig.fr](https://geomark-sig.fr/) · contact@geomark-sig.fr · [LinkedIn](https://www.linkedin.com/company/geomark-sig/)

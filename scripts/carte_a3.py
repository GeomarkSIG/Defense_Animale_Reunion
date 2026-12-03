#!/usr/bin/env python3
"""Carte imprimable A3 (paysage) : points numérotés, encarts Nord et Sud, listes en légende, QR code.

Usage : python carte_a3.py <dossier projet>
Sorties : sorties/carte_A3_defense_animale_reunion.pdf (vectoriel, pour l'impression) et .png (300 dpi).
Le QR code utilise segno, installé dans <projet>/.lib (pip install --target .lib segno).
"""
import json
import math
import os
import sys

RACINE = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
sys.path.insert(0, os.path.join(RACINE, ".lib"))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import segno  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.collections import PatchCollection  # noqa: E402
from matplotlib.patches import Circle, Polygon, Rectangle  # noqa: E402
from matplotlib.transforms import Affine2D  # noqa: E402
from shapely.geometry import shape  # noqa: E402

URL = "https://geomarksig.github.io/Defense_Animale_Reunion/"
LARG, HAUT = 420.0, 297.0  # mm, A3 paysage
LON0, LAT0 = 55.53, -21.12
KX = 111.320 * math.cos(math.radians(LAT0))  # km par degré
KY = 110.574

MER, TERRE_BORD, ENCRE, DOUX, FILET = "#dcecf5", "#ffffff", "#1f2a33", "#5f6b76", "#c9c3b8"
CATS = [  # clé, couleur, libellé
    ("fourriere", "#d9480f", "Fourrières"),
    ("refuge", "#2b8a3e", "Refuges et SPA"),
    ("dispensaire", "#7048e8", "Dispensaire"),
    ("veterinaire", "#1c7ed6", "Vétérinaires"),
]
COUL = {k: c for k, c, _ in CATS}
EPCI_COUL = {"CINOR": "#e9d6f2", "TCO": "#fde0cc", "CIVIS": "#d6efd9", "CIREST": "#d3e4f5", "CASUD": "#f6d3df"}
EPCI_FONCE = {"CINOR": "#9c36b5", "TCO": "#e8590c", "CIVIS": "#2f9e44", "CIREST": "#1971c2", "CASUD": "#c2255c"}

ENCARTS = {  # zone dense -> encart (bornes lon/lat)
    "A": {"titre": "A · Saint-Denis – Sainte-Marie", "lon": (55.415, 55.545), "lat": (-20.922, -20.864)},
    "B": {"titre": "B · Saint-Pierre – Le Tampon", "lon": (55.398, 55.545), "lat": (-21.352, -21.258)},
}


def police():
    noms = {f.name for f in font_manager.fontManager.ttflist}
    for n in ("Segoe UI", "Calibri", "Arial"):
        if n in noms:
            return n
    return "DejaVu Sans"


def km(lon, lat):
    return (lon - LON0) * KX, (lat - LAT0) * KY


def court(nom):
    for a, b in (("Clinique vétérinaire", "Clinique"), ("Cabinet vétérinaire", "Cabinet"),
                 ("Fourrière intercommunale", "Fourrière"), ("Futur Centre animalier intercommunal Ouest", "Futur centre animalier Ouest"),
                 ("SPA de La Réunion – ", "SPA Réunion – "), ("dispensaire de stérilisation", "dispensaire"),
                 ("Refuge animalier du Tampon – association Ti Lou", "Refuge animalier Ti Lou")):
        nom = nom.replace(a, b)
    return nom


def tel1(t):
    return (t or "").split("/")[0].strip()


def charger():
    d = os.path.join(RACINE, "donnees")
    with open(os.path.join(d, "structures.geojson"), encoding="utf-8") as fh:
        geo = json.load(fh)
    with open(os.path.join(d, "sans_adresse.json"), encoding="utf-8") as fh:
        sans = json.load(fh)
    with open(os.path.join(d, "communes_974.geojson"), encoding="utf-8") as fh:
        communes = json.load(fh)
    return geo, sans, communes


def tuile_xy(lon, lat, z):
    n = 2 ** z
    x = (lon + 180) / 360 * n
    y = (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n
    return x, y


def tuile_lonlat(x, y, z):
    n = 2 ** z
    lon = x / n * 360 - 180
    lat = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y / n))))
    return lon, lat


def plan_ign(ax, z, alpha=0.6):
    """Fond Plan IGN (Géoplateforme, WMTS) assemblé en mosaïque, posé en transparence sous les territoires.

    Les tuiles sont gardées dans .cache/tuiles. Sur l'emprise de l'île, l'écart entre la projection
    Web Mercator des tuiles et le repère en km de la carte reste inférieur à 0,5 %.
    """
    import io

    import requests
    from PIL import Image

    (x0, x1), (y0, y1) = ax.get_xlim(), ax.get_ylim()
    lon0, lat0 = x0 / KX + LON0, y0 / KY + LAT0
    lon1, lat1 = x1 / KX + LON0, y1 / KY + LAT0
    tx0, ty0 = (int(v) for v in tuile_xy(lon0, lat1, z))
    tx1, ty1 = (int(v) for v in tuile_xy(lon1, lat0, z))
    mosaique = Image.new("RGB", ((tx1 - tx0 + 1) * 256, (ty1 - ty0 + 1) * 256), MER)
    cache = os.path.join(RACINE, ".cache", "tuiles", str(z))
    s = requests.Session()
    s.headers["User-Agent"] = "carte-defense-animale-reunion/1.0"
    for tx in range(tx0, tx1 + 1):
        for ty in range(ty0, ty1 + 1):
            chemin = os.path.join(cache, f"{tx}_{ty}.png")
            if not os.path.exists(chemin):
                url = ("https://data.geopf.fr/wmts?SERVICE=WMTS&REQUEST=GetTile&VERSION=1.0.0&STYLE=normal"
                       "&LAYER=GEOGRAPHICALGRIDSYSTEMS.PLANIGNV2&TILEMATRIXSET=PM&FORMAT=image/png"
                       f"&TILEMATRIX={z}&TILEROW={ty}&TILECOL={tx}")
                for essai in range(4):
                    try:
                        r = s.get(url, timeout=30)
                        r.raise_for_status()
                        break
                    except requests.RequestException:
                        if essai == 3:
                            raise
                os.makedirs(cache, exist_ok=True)
                with open(chemin, "wb") as fh:
                    fh.write(r.content)
            mosaique.paste(Image.open(chemin).convert("RGB"), ((tx - tx0) * 256, (ty - ty0) * 256))
    lon_o, lat_n = tuile_lonlat(tx0, ty0, z)
    lon_e, lat_s = tuile_lonlat(tx1 + 1, ty1 + 1, z)
    (ex0, ey0), (ex1, ey1) = km(lon_o, lat_s), km(lon_e, lat_n)
    ax.imshow(mosaique, extent=(ex0, ex1, ey0, ey1), zorder=0.5, alpha=alpha, interpolation="lanczos")
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)


def numeroter(geo):
    ordre = [k for k, _, _ in CATS]
    pts = [dict(f["properties"], lon=f["geometry"]["coordinates"][0], lat=f["geometry"]["coordinates"][1]) for f in geo["features"]]
    pts.sort(key=lambda p: (ordre.index(p["categorie"]), p["commune"], p["nom"]))
    for i, p in enumerate(pts, 1):
        p["n"] = i
        p["x"], p["y"] = km(p["lon"], p["lat"])
        p["encart"] = next((k for k, e in ENCARTS.items()
                            if e["lon"][0] <= p["lon"] <= e["lon"][1] and e["lat"][0] <= p["lat"] <= e["lat"][1]), None)
    return pts


def ecarter(pts, rayon, iterations=400):
    """Repousse les pastilles qui se chevauchent ; chaque pastille reste attirée par son point réel."""
    pos = [[p["x"], p["y"]] for p in pts]
    for _ in range(iterations):
        bouge = False
        for i in range(len(pos)):
            for j in range(i + 1, len(pos)):
                dx, dy = pos[j][0] - pos[i][0], pos[j][1] - pos[i][1]
                d = math.hypot(dx, dy)
                mini = 2 * rayon * 1.08
                if d < mini:
                    if d < 1e-9:
                        a = (i * 2.399963) % (2 * math.pi)
                        dx, dy, d = math.cos(a), math.sin(a), 1.0
                    pousse = (mini - d) / 2
                    ux, uy = dx / d, dy / d
                    pos[i][0] -= ux * pousse; pos[i][1] -= uy * pousse
                    pos[j][0] += ux * pousse; pos[j][1] += uy * pousse
                    bouge = True
        for k, p in enumerate(pts):  # rappel doux vers le point réel
            pos[k][0] += (p["x"] - pos[k][0]) * 0.02
            pos[k][1] += (p["y"] - pos[k][1]) * 0.02
        if not bouge:
            break
    return pos


def main():
    geo, sans, communes = charger()
    pts = numeroter(geo)
    epci_de = {c: s["epci"] for s in sans["sterilisation"] for c in s["communes"]}
    F = police()
    plt.rcParams["font.family"] = F

    fig = plt.figure(figsize=(LARG / 25.4, HAUT / 25.4))
    fig.patch.set_facecolor("white")
    mm = Affine2D().scale(1 / 25.4) + fig.dpi_scale_trans  # repère figure en mm, origine en bas à gauche

    def texte(x, y_haut, s, taille, couleur=ENCRE, poids="normal", ha="left", va="baseline", **kw):
        return fig.text(x, HAUT - y_haut, s, transform=mm, fontsize=taille, color=couleur, fontweight=poids,
                        ha=ha, va=va, **kw)

    def axe(x, y_haut, w, h):
        return fig.add_axes([x / LARG, (HAUT - y_haut - h) / HAUT, w / LARG, h / HAUT])

    def cadre_carte(ax, lon, lat, box_w, box_h):
        """Fixe des limites à échelle égale couvrant lon/lat dans une boîte box_w × box_h mm ; renvoie mm par km."""
        (x0, y0), (x1, y1) = km(lon[0], lat[0]), km(lon[1], lat[1])
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        echelle = min(box_w / (x1 - x0), box_h / (y1 - y0))
        demi_w, demi_h = box_w / echelle / 2, box_h / echelle / 2
        ax.set_xlim(cx - demi_w, cx + demi_w)
        ax.set_ylim(cy - demi_h, cy + demi_h)
        ax.set_aspect("equal")
        ax.set_facecolor(MER)
        ax.set_xticks([]); ax.set_yticks([])
        for s in ax.spines.values():
            s.set_color(FILET); s.set_linewidth(0.6)
        return echelle

    def fond(ax, etiquettes=True, taille_nom=6.0, obstacles=(), echelle=1.0, zoom_plan=None):
        if zoom_plan:
            plan_ign(ax, zoom_plan)
        patches, couleurs = [], []
        for f in communes["features"]:
            g = shape(f["geometry"])
            polys = [g] if g.geom_type == "Polygon" else list(g.geoms)
            for p in polys:
                patches.append(Polygon([km(x, y) for x, y in p.exterior.coords], closed=True))
                couleurs.append(EPCI_COUL[epci_de[f["properties"]["nom"]]])
        ax.add_collection(PatchCollection(patches, facecolor=couleurs, edgecolor=TERRE_BORD, linewidth=0.7, zorder=1,
                                          alpha=0.45 if zoom_plan else 1.0))
        if etiquettes:
            for f in communes["features"]:
                rp = shape(f["geometry"]).representative_point()
                x, y = km(rp.x, rp.y)
                nom = f["properties"]["nom"].upper()
                demi_l = len(nom) * taille_nom * 0.36 * 0.3528 / 2 / echelle  # demi-largeur approx. du libellé (km)
                demi_h = 3.2 / echelle
                for _ in range(6):  # décale le nom de commune s'il recouvre une pastille
                    if not any(abs(ox - x) < demi_l and abs(oy - y) < demi_h for ox, oy in obstacles):
                        break
                    y -= 2 * demi_h
                if ax.get_xlim()[0] < x < ax.get_xlim()[1] and ax.get_ylim()[0] < y < ax.get_ylim()[1]:
                    ax.text(x, y, f["properties"]["nom"].upper(), fontsize=taille_nom, color="#7d756a", ha="center",
                            va="center", zorder=2, fontweight="bold", alpha=.75)

    def pastilles(ax, liste, echelle, r_mm=1.75, taille=4.6):
        r = r_mm / echelle
        pos = ecarter(liste, r)
        for p, (px, py) in zip(liste, pos):
            if math.hypot(px - p["x"], py - p["y"]) > r * 0.9:
                ax.plot([p["x"], px], [p["y"], py], color="#444", lw=0.35, zorder=4)
                ax.add_patch(Circle((p["x"], p["y"]), r * 0.28, color="#333", zorder=4))
            ax.add_patch(Circle((px, py), r, facecolor=COUL[p["categorie"]], edgecolor="white", lw=0.6, zorder=5))
            ax.text(px, py - r * 0.04, str(p["n"]), fontsize=taille, color="white", fontweight="bold",
                    ha="center", va="center", zorder=6)

    # ---------- Bandeau de titre ----------
    texte(10, 15, "Zanimo 974", 22, poids="bold")
    texte(56, 15, "– La carte de la protection animale à La Réunion", 16, "#0b7285", "bold")
    texte(10, 22.5, "Fourrières, refuges, dispensaire et vétérinaires · campagnes de stérilisation · associations "
          "de protection animale", 9.5, DOUX)
    texte(LARG - 10, 15, "Décembre 2026", 9.5, DOUX, ha="right")
    texte(LARG - 10, 21.5, "Liste non exhaustive : appelez avant de vous déplacer", 8, DOUX, ha="right")
    fig.add_artist(Rectangle((10, HAUT - 27), LARG - 20, 0.35, transform=mm, color=FILET))

    # ---------- Carte principale ----------
    MX, MY, MW, MH = 10, 31, 212, 186
    ax = axe(MX, MY, MW, MH)
    ech = cadre_carte(ax, (55.205, 55.845), (-21.395, -20.862), MW, MH)
    hors = [p for p in pts if not p["encart"]]
    fond(ax, obstacles=[(p["x"], p["y"]) for p in hors], echelle=ech, zoom_plan=12)
    for p in pts:
        if p["encart"]:
            ax.add_patch(Circle((p["x"], p["y"]), 0.55 / ech, color=COUL[p["categorie"]], zorder=4, lw=0))
    for k, e in ENCARTS.items():
        (x0, y0), (x1, y1) = km(e["lon"][0], e["lat"][0]), km(e["lon"][1], e["lat"][1])
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec=ENCRE, lw=0.8, ls=(0, (3, 1.5)), zorder=7))
        ax.text(x0, y1 + 0.5, f"Encart {k}", fontsize=7, fontweight="bold", color=ENCRE, va="bottom", zorder=7)
    pastilles(ax, hors, ech)
    # échelle et nord
    xs, ys = ax.get_xlim()[0] + 4, ax.get_ylim()[0] + 3
    ax.plot([xs, xs + 10], [ys, ys], color=ENCRE, lw=1.4, solid_capstyle="butt", zorder=8)
    ax.text(xs + 5, ys + 0.8, "10 km", fontsize=6.5, ha="center", va="bottom", color=ENCRE, zorder=8)
    xn, yn = ax.get_xlim()[1] - 5, ax.get_ylim()[1] - 9
    ax.annotate("", xy=(xn, yn + 5), xytext=(xn, yn), arrowprops=dict(arrowstyle="-|>", color=ENCRE, lw=1.2), zorder=8)
    ax.text(xn, yn + 5.6, "N", fontsize=9, fontweight="bold", ha="center", va="bottom", color=ENCRE, zorder=8)

    # ---------- Encarts ----------
    places = {"A": (10, 221, 124, 68), "B": (138, 221, 84, 68)}
    for k, (x, y, w, h) in places.items():
        e = ENCARTS[k]
        axi = axe(x, y + 5, w, h - 5)
        ei = cadre_carte(axi, e["lon"], e["lat"], w, h - 5)
        fond(axi, taille_nom=5.5, obstacles=[(p["x"], p["y"]) for p in pts if p["encart"] == k], echelle=ei, zoom_plan=14)
        pastilles(axi, [p for p in pts if p["encart"] == k], ei)
        texte(x, y + 3.6, e["titre"], 7.5, poids="bold")
        xs = axi.get_xlim()[0] + 0.25 * (axi.get_xlim()[1] - axi.get_xlim()[0]) * 0.1
        ys = axi.get_ylim()[0] + 0.8
        axi.plot([xs + .3, xs + 1.3], [ys, ys], color=ENCRE, lw=1.2, solid_capstyle="butt", zorder=8)
        axi.text(xs + .8, ys + 0.15, "1 km", fontsize=5.5, ha="center", va="bottom", color=ENCRE, zorder=8)

    # ---------- Colonne de droite : légendes ----------
    CX, CW = 230, 180
    y = 34
    texte(CX, y, "Structures numérotées sur la carte", 10, poids="bold")
    y += 5
    xl = CX
    for k, c, lib in CATS:
        fig.add_artist(Circle((xl + 1.6, HAUT - (y - 0.95)), 1.6, transform=mm, color=c))
        n = sum(1 for p in pts if p["categorie"] == k)
        t = texte(xl + 4.2, y + 0.2, f"{lib} ({n})", 7.2)
        xl += 4.2 + len(f"{lib} ({n})") * 1.45 + 5
    y += 4.5
    col_w, lh, taille_l = CW / 2, 2.4, 5.4
    moitie = math.ceil(len(pts) / 2)
    for i, p in enumerate(pts):
        cx_ = CX + (0 if i < moitie else col_w)
        cy_ = y + (i if i < moitie else i - moitie) * lh
        fig.add_artist(Circle((cx_ + 1.25, HAUT - (cy_ + 0.98)), 1.22, transform=mm, color=COUL[p["categorie"]]))
        texte(cx_ + 1.25, cy_ + 1.0, str(p["n"]), 3.9, "white", "bold", ha="center", va="center")
        ligne = f"{court(p['nom'])} – {p['commune']}"
        if len(ligne) > 60:
            ligne = ligne[:59] + "…"
        texte(cx_ + 3.4, cy_ + 1.55, ligne, taille_l)
        texte(cx_ + col_w - 2, cy_ + 1.55, tel1(p["telephone"]), taille_l, DOUX, ha="right")
    y += moitie * lh + 3.5

    # Campagnes de stérilisation
    fig.add_artist(Rectangle((CX, HAUT - y - 0.3), CW - 2, 0.3, transform=mm, color=FILET))
    y += 4.2
    texte(CX, y, "Stérilisation à prix réduit ou gratuite : foyers à faibles revenus, 2 chiens ou chats par an", 8.2, poids="bold")
    y += 3.6
    texte(CX, y, "Contactez l'intercommunalité de votre commune (couleur de fond de la carte). Puce obligatoire : "
          "chiens > 4 mois, chats > 7 mois.", 5.8, DOUX)
    y += 3.4
    for s in sans["sterilisation"]:
        fig.add_artist(Rectangle((CX, HAUT - (y + 2.0)), 2.6, 2.6, transform=mm, color=EPCI_COUL[s["epci"]], ec=EPCI_FONCE[s["epci"]], lw=0.5))
        texte(CX + 4, y + 1.6, f"{s['epci']}  {s['telephone']}", 6.2, EPCI_FONCE[s["epci"]], "bold")
        texte(CX + 34, y + 1.6, s["resume"], 5.6)
        y += 2.8
    y += 2.2

    # Associations et relais : nom + téléphone, puis mail ou page web en entier
    fig.add_artist(Rectangle((CX, HAUT - y - 0.3), CW - 2, 0.3, transform=mm, color=FILET))
    y += 4.2
    assos = sans["associations"]
    entrees = [dict(a) for a in assos] + [dict(r, hors_ile=True) for r in sans["relais_hors_ile"]]
    texte(CX, y, f"Associations de sauvetage et relais sans local public ({len(entrees)})", 8.2, poids="bold")
    texte(CX + CW - 2, y, "(commune du siège quand elle est connue)", 5.4, DOUX, ha="right")
    y += 3.4
    ncol, aw, rang_h = 3, (CW - 2) / 3, 4.0
    par_col = math.ceil(len(entrees) / ncol)
    for i, a in enumerate(entrees):
        cx_ = CX + (i // par_col) * aw
        cy_ = y + (i % par_col) * rang_h
        nom = a["nom"].split(" – ")[0]
        suffixe = " (hors île)" if a.get("hors_ile") else (f" ({a['commune']})" if a.get("commune") else "")
        if len(nom + suffixe) <= 50:
            nom += suffixe
        texte(cx_, cy_, nom, 5.0, poids="bold")
        # 2e ligne : téléphone puis mail (ou page web), en entier
        web = (a.get("web") or "").replace("https://", "").replace("http://", "").replace("www.", "").rstrip("/")
        contact = " · ".join(x for x in (tel1(a.get("telephone")), a.get("email") or web) if x)
        if contact:
            texte(cx_, cy_ + 1.95, contact, 4.75, DOUX)
    y += par_col * rang_h + 1.0

    # Contacts utiles
    fig.add_artist(Rectangle((CX, HAUT - y - 0.3), CW - 2, 0.3, transform=mm, color=FILET))
    y += 3.8
    texte(CX, y, "Contacts utiles", 8.2, poids="bold")
    y += 3.2
    lignes = [
        "Maltraitance : DAAF de La Réunion 02 62 30 89 89 · Animal perdu ou trouvé : vérifier la puce sur i-cad.fr, groupe Facebook « Pattes en Cavale 974 »",
        "Vétérinaires à domicile : " + " · ".join(f"{v['nom']} {v['telephone']}" for v in sans["veterinaires_mobiles"]),
        "Soins solidaires : Vétérinaires Pour Tous – Île de La Réunion (sous conditions de ressources)",
    ]
    for l in lignes:
        texte(CX, y, l, 5.5)
        y += 2.6

    # Bandeau bas : QR code à droite ; Geomark, lien et sources à gauche
    print("bas du contenu (mm depuis le haut) :", round(y, 1))
    qr = segno.make(URL, error="m")
    mat = [list(r) for r in qr.matrix]
    taille_qr, n_mod = 25.0, len(mat)
    qx, qy = CX + CW - 2 - taille_qr, 8.0  # coin bas-gauche, en mm depuis le bas de la page
    m = taille_qr / n_mod
    for i, rang in enumerate(mat):
        for j, v in enumerate(rang):
            if v:
                fig.add_artist(Rectangle((qx + j * m, qy + (n_mod - 1 - i) * m), m * 1.02, m * 1.02, transform=mm, color=ENCRE, lw=0))
    haut_bande = HAUT - qy - taille_qr  # y (depuis le haut) du sommet du QR code
    lw = CW - 2 - taille_qr - 4
    gy = haut_bande
    fig.add_artist(Rectangle((CX, HAUT - gy - 11.5), lw, 11.5, transform=mm, facecolor="#eef6f7", edgecolor="#0b7285", lw=0.6))
    fig.add_artist(Rectangle((CX + 1.8, HAUT - gy - 9.8), 8, 8, transform=mm, color="#0b7285"))
    texte(CX + 5.8, gy + 7.6, "G", 12, "white", "bold", ha="center")
    texte(CX + 12.5, gy + 4.0, "Conception et réalisation : Geomark SIG Solutions", 7.4, "#0b7285", "bold")
    texte(CX + 12.5, gy + 7.0, "Robin Maume, géomaticien · geomark-sig.fr · contact@geomark-sig.fr", 6.0)
    texte(CX + 12.5, gy + 9.9, "Ajout, correction ou retrait d'une structure : contact@geomark-sig.fr", 5.4, DOUX)
    texte(CX, gy + 15.6, "Carte interactive (itinéraires, horaires, conditions de stérilisation) :", 6.6, poids="bold")
    texte(CX, gy + 19.0, URL, 6.8, EPCI_FONCE["CIREST"])
    texte(CX, gy + 22.2, "Sources : Préfecture de La Réunion, Ordre des vétérinaires, intercommunalités, RNA, BAN, IGN.", 4.9, DOUX)
    texte(CX, gy + 24.6, "Données : Licence Ouverte 2.0 · Carte : CC BY 4.0 · Emplacements parfois indicatifs.", 4.9, DOUX)

    sortie = os.path.join(RACINE, "sorties")
    os.makedirs(sortie, exist_ok=True)
    base = os.path.join(sortie, "carte_A3_defense_animale_reunion")
    fig.savefig(base + ".pdf")
    fig.savefig(base + ".png", dpi=300)
    print("écrit :", base + ".pdf", "et .png ;", len(pts), "points,", len(assos), "associations")


if __name__ == "__main__":
    main()

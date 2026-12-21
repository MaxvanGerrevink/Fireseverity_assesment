"""Approximate map of the 14 GFED basis regions, built from Natural Earth country outlines.
Approximate: GFED regions are defined on a 0.25 degree grid; here they are rebuilt from countries
with the equator / Tropic of Cancer / 55 N splits used by GFED. Replace with the GFED shapefile for publication."""
import warnings
warnings.filterwarnings("ignore")
import numpy as np
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import cartopy.crs as ccrs
from shapely.geometry import box

pc = ccrs.PlateCarree()
OCEAN, LAND, COAST = "#CFE0EA", "#ECECEC", "#4D4D4D"   # as the forest-climate domain map

GFED_REGIONS = {   # code: (name, colour, label position lon/lat)
    "BONA": ("Boreal North America",              "#00ABFE", (-105, 60)),
    "TENA": ("Temperate North America",           "#8233AF", (-100, 40)),
    "CEAM": ("Central America",                   "#14612B", (-100, 17)),
    "NHSA": ("Northern Hemisphere South America", "#94D93A", (-66, 6)),
    "SHSA": ("Southern Hemisphere South America", "#823B66", (-58, -18)),
    "EURO": ("Europe",                            "#8781E1", (12, 50)),
    "MIDE": ("Middle East",                       "#BDBDBD", (42, 28)),
    "NHAF": ("Northern Hemisphere Africa",        "#DA3879", (15, 10)),
    "SHAF": ("Southern Hemisphere Africa",        "#4ABE7A", (25, -17)),
    "BOAS": ("Boreal Asia",                       "#246198", (110, 64)),
    "CEAS": ("Central Asia",                      "#DFA4FD", (98, 42)),
    "SEAS": ("Southeast Asia",                    "#DA6CC6", (85, 21)),
    "EQAS": ("Equatorial Asia",                   "#3F9538", (120, -3)),
    "AUST": ("Australia and New Zealand",         "#FD9EF6", (135, -25)),
}

CEAM = {"Mexico", "Guatemala", "Belize", "Honduras", "El Salvador", "Nicaragua", "Costa Rica", "Panama", "Cuba",
        "Haiti", "Dominican Rep.", "Jamaica", "Bahamas", "Puerto Rico", "Trinidad and Tobago"}
MIDE_ASIA = {"Saudi Arabia", "Yemen", "Oman", "United Arab Emirates", "Qatar", "Kuwait", "Iraq", "Iran", "Syria",
             "Jordan", "Israel", "Palestine", "Lebanon", "Turkey", "Afghanistan", "Pakistan", "Cyprus", "N. Cyprus"}
CEAS = {"China", "Mongolia", "Kazakhstan", "Uzbekistan", "Turkmenistan", "Kyrgyzstan", "Tajikistan", "Japan",
        "South Korea", "North Korea", "Taiwan", "Georgia", "Armenia", "Azerbaijan"}
SEAS = {"India", "Bangladesh", "Nepal", "Bhutan", "Sri Lanka", "Myanmar", "Thailand", "Laos", "Cambodia",
        "Vietnam", "Philippines"}
EQAS = {"Indonesia", "Malaysia", "Brunei", "Papua New Guinea", "Timor-Leste", "Solomon Is."}
AUST = {"Australia", "New Zealand"}


def clip(geom, south, north):
    return geom.intersection(box(-180, south, 180, north))


def gfed_regions_from_countries():
    w = gpd.read_file(gpd.datasets.get_path("naturalearth_lowres"))
    w = w[w["name"] != "Antarctica"]
    parts = []
    for _, r in w.iterrows():
        n, c, g = r["name"], r["continent"], r["geometry"]
        if n == "Canada":
            parts.append(("BONA", g))
        elif n == "United States of America":
            parts += [("BONA", clip(g, 50, 90)), ("TENA", clip(g, 0, 50))]
        elif n == "France":                                   # French Guiana belongs to NHSA
            parts += [("EURO", clip(g, 30, 90)), ("NHSA", clip(g, -90, 30))]
        elif n == "Greenland" or c == "Europe" and n != "Russia":
            parts.append(("EURO", g))
        elif n == "Russia":
            parts += [("BOAS", clip(g, 55, 90)), ("CEAS", clip(g, -90, 55))]
        elif n in CEAM:
            parts.append(("CEAM", g))
        elif c == "South America":
            parts += [("NHSA", clip(g, 0, 90)), ("SHSA", clip(g, -90, 0))]
        elif c == "Africa":
            parts += [("MIDE", clip(g, 23.44, 90)), ("NHAF", clip(g, 0, 23.44)), ("SHAF", clip(g, -90, 0))]
        elif n in MIDE_ASIA:
            parts.append(("MIDE", g))
        elif n in CEAS:
            parts.append(("CEAS", g))
        elif n in SEAS:
            parts.append(("SEAS", g))
        elif n in EQAS:
            parts.append(("EQAS", g))
        elif n in AUST or c == "Oceania":
            parts.append(("AUST" if n in AUST else "EQAS", g))
    gdf = gpd.GeoDataFrame(parts, columns=["code", "geometry"], crs=4326)
    return gdf[~gdf.geometry.is_empty], w


def gfed_region_map(out_png):
    regions, world = gfed_regions_from_countries()
    lons = np.linspace(-180, 180, 721)
    fig = plt.figure(figsize=(10, 6.6))
    ax = fig.add_axes([0.02, 0.27, 0.96, 0.70], projection=ccrs.Robinson())
    ax.set_global()
    ax.set_facecolor(OCEAN)
    ax.add_geometries(world.geometry, crs=pc, facecolor=LAND, edgecolor="none", zorder=0)
    for code, part in regions.groupby("code"):
        ax.add_geometries(part.geometry, crs=pc, facecolor=GFED_REGIONS[code][1], edgecolor="none", zorder=2)
    ax.add_geometries(world.geometry, crs=pc, facecolor="none", edgecolor="white", linewidth=0.5, zorder=3)  # borders
    coast = world.dissolve().geometry.iloc[0]                                                      # land outline
    ax.add_geometries([coast], crs=pc, facecolor="none", edgecolor=COAST, linewidth=0.4, zorder=4)
    for lat, name in ((23.44, "Tropic of Cancer"), (0, "Equator"), (-23.44, "Tropic of Capricorn")):
        ax.plot(lons, np.full_like(lons, lat), transform=pc, color="#666666", linestyle="--", linewidth=0.5,
                alpha=0.7, zorder=4)
        ax.text(-165, lat + 2, name, transform=pc, fontsize=7, color="#666666", style="italic", zorder=4)
    for code, (name, colour, (x, y)) in GFED_REGIONS.items():
        ax.text(x, y, code, transform=pc, ha="center", va="center", fontsize=9, zorder=6,
                bbox=dict(boxstyle="square,pad=0.25", fc="white", ec="black", lw=0.6))
    order = ["BONA", "TENA", "CEAM", "NHSA", "SHSA", "EURO", "MIDE",
             "NHAF", "SHAF", "BOAS", "CEAS", "SEAS", "EQAS", "AUST"]
    handles = [mpatches.Patch(facecolor=GFED_REGIONS[c][1], edgecolor="black", linewidth=0.4,
                              label=f"{c}   {GFED_REGIONS[c][0]}") for c in order]
    fig.legend(handles=handles, loc="lower center", ncol=2, frameon=False, fontsize=9,
               bbox_to_anchor=(0.5, 0.0), handlelength=1.2, columnspacing=3)
    fig.savefig(out_png, dpi=300, bbox_inches="tight", facecolor="white")


if __name__ == "__main__":
    gfed_region_map("/home/user/Fireseverity_assesment/figures/gfed_regions_map_approx.png")
    print("saved")

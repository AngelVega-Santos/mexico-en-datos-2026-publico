"""Render official INEGI geostatistical areas from the frozen GeoJSON."""

import gzip
import json
from pathlib import Path

from matplotlib.axes import Axes
from matplotlib.collections import PatchCollection
from matplotlib.colors import Colormap, Normalize
from matplotlib.patches import PathPatch
from matplotlib.path import Path as MplPath
from shapely.geometry import Polygon, shape
from shapely.geometry.polygon import orient

from src.data import STATE_CODES


def polygon_patch(polygon: Polygon) -> PathPatch:
    """Represent an oriented polygon including its interior rings."""
    polygon = orient(polygon, sign=1.0)
    vertices, codes = [], []
    for ring in [polygon.exterior, *polygon.interiors]:
        coords = list(ring.coords)
        vertices.extend(coords)
        codes.extend(
            [MplPath.MOVETO]
            + [MplPath.LINETO] * (len(coords) - 2)
            + [MplPath.CLOSEPOLY]
        )
    return PathPatch(MplPath(vertices, codes))


def draw_map(
    axis: Axes,
    source: Path,
    values: dict[str, float],
    cmap: Colormap,
    norm: Normalize,
) -> None:
    """Join by official state code and use simplified lon/lat polygons."""
    with gzip.open(source, "rt", encoding="utf-8") as stream:
        geo = json.load(stream)
    features = geo["features"]
    codes = [feature["properties"]["cve_ent"] for feature in features]
    if sorted(codes) != STATE_CODES or set(values) != set(codes):
        raise ValueError("Las 32 claves cartográficas no coinciden")
    patches, colors = [], []
    for feature in features:
        code = feature["properties"]["cve_ent"]
        geometry = shape(feature["geometry"]).simplify(
            0.008, preserve_topology=True
        )
        polygons = (
            [geometry] if geometry.geom_type == "Polygon" else geometry.geoms
        )
        for polygon in polygons:
            patches.append(polygon_patch(polygon))
            colors.append(cmap(norm(values[code])))
    collection = PatchCollection(
        patches, facecolor=colors, edgecolor="white", linewidth=0.35
    )
    axis.add_collection(collection)
    axis.autoscale_view()
    axis.set_aspect(1.10)
    axis.axis("off")

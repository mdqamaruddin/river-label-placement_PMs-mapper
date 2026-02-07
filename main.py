import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
from shapely.geometry import Point

# Load river geometry
river_gdf = gpd.read_file("river.geojson")
river_poly = river_gdf.geometry.iloc[0]

# Use river name if available
label = river_gdf.iloc[0].get("name", "River")
font_size = 12

# --- Smart padding to keep text away from edges ---
padding = 1.5
inner_poly = river_poly.buffer(-padding)

# If river too narrow, reduce padding automatically
while inner_poly.is_empty and padding > 0.1:
    padding *= 0.5
    inner_poly = river_poly.buffer(-padding)

# --- Find best label position (widest area) ---
minx, miny, maxx, maxy = inner_poly.bounds
best_point = None
max_distance = 0

for x in np.linspace(minx, maxx, 60):
    for y in np.linspace(miny, maxy, 60):
        p = Point(x, y)
        if inner_poly.contains(p):
            dist = p.distance(river_poly.boundary)
            if dist > max_distance:
                max_distance = dist
                best_point = p

# Fallback if river too narrow everywhere
if best_point is None:
    best_point = river_poly.representative_point()
    label += " (outside)"

# ===============================
#        BEFORE IMAGE
# ===============================
fig1, ax1 = plt.subplots(figsize=(8, 6))
gpd.GeoSeries(river_poly).plot(ax=ax1, color="lightblue", edgecolor="blue")
ax1.set_title("Before: River Without Label")
ax1.axis("equal")

# ===============================
#        AFTER IMAGE
# ===============================
fig2, ax2 = plt.subplots(figsize=(8, 6))
gpd.GeoSeries(river_poly).plot(ax=ax2, color="lightblue", edgecolor="blue")

if not inner_poly.is_empty:
    gpd.GeoSeries(inner_poly).plot(ax=ax2, color="none", edgecolor="red", linestyle="--")

ax2.text(best_point.x, best_point.y, label,
         fontsize=font_size, ha='center', va='center')

ax2.set_title("After: River Label Placement")
ax2.axis("equal")

# Save images automatically
fig1.savefig("before_label.png", dpi=300, bbox_inches="tight")
fig2.savefig("after_label.png", dpi=300, bbox_inches="tight")

plt.show()
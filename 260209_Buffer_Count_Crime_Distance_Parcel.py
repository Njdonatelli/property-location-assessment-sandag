from qgis.core import (
    QgsProject, QgsSpatialIndex, QgsField, QgsFeature, 
    QgsGeometry, QgsProcessingFeedback
)
from PyQt5.QtCore import QVariant

# --- CONFIGURATION ---
POLY_NAME = '260209_Parcels'  # Name of your polygon layer in the Layer Panel
POINT_NAME = 'Crime'   # Name of your point layer in the Layer Panel
DIST = 10000.0                # Buffer distance (in layer units)
FIELD_NAME = 'pt_count'    # Name of the new field to add
# ---------------------

# Load Layers
all_layers = QgsProject.instance().mapLayers()
print("Available layers in project:")
for layer_id, layer in all_layers.items():
    print(f"  - {layer.name()} ({layer.type()})")

print(f"\nLooking for layers: POLY_NAME='{POLY_NAME}', POINT_NAME='{POINT_NAME}'")

poly_layer_list = QgsProject.instance().mapLayersByName(POLY_NAME)
if not poly_layer_list:
    raise ValueError(f"ERROR: Polygon layer '{POLY_NAME}' not found!")
poly_layer = poly_layer_list[0]

point_layer_list = QgsProject.instance().mapLayersByName(POINT_NAME)
if not point_layer_list:
    raise ValueError(f"ERROR: Point layer '{POINT_NAME}' not found!")
point_layer = point_layer_list[0]

# --- DIAGNOSTIC CHECKS ---
print(f"\nPolygon layer: {poly_layer.name()}")
print(f"  CRS: {poly_layer.crs().authid()}")
print(f"  Feature count: {poly_layer.featureCount()}")

print(f"\nPoint layer: {point_layer.name()}")
print(f"  CRS: {point_layer.crs().authid()}")
print(f"  Feature count: {point_layer.featureCount()}")

if poly_layer.crs() != point_layer.crs():
    print("\n⚠️  WARNING: Layers have different CRS! This may cause issues.")
    print(f"  Consider reprojecting {point_layer.name()} to match {poly_layer.name()}")

print(f"\nBuffer distance: {DIST} (in layer units)")
print("  Note: If CRS is geographic (EPSG:4326), distance is in degrees (~111km per degree)")
print("  If CRS is projected (e.g., EPSG:2230), distance is in feet or meters\n")
# -------------------------

# 1. Create Spatial Index for Points (CRITICAL for speed)
print("Building Spatial Index for points... (This may take a moment)")
index = QgsSpatialIndex(point_layer.getFeatures())

# 2. Add the new Count Field to Polygon Layer
if poly_layer.dataProvider().fieldNameIndex(FIELD_NAME) == -1:
    poly_layer.dataProvider().addAttributes([QgsField(FIELD_NAME, QVariant.Int)])
    poly_layer.updateFields()

field_idx = poly_layer.fields().indexFromName(FIELD_NAME)

# 3. Iterate and Count
print(f"Processing {poly_layer.featureCount()} polygons...")

updates = {}
count = 0
total = poly_layer.featureCount()

# Start editing
poly_layer.startEditing()

for poly_feat in poly_layer.getFeatures():
    # Create the buffer geometry
    poly_geom = poly_feat.geometry()
    buffer_geom = poly_geom.buffer(DIST, 5) # 5 segments
    
    # Use Index to get candidate points (fast filter)
    # intersects() returns IDs of features whose bounding box overlaps
    candidate_ids = index.intersects(buffer_geom.boundingBox())
    
    # Debug first few features
    if count < 3:
        print(f"\n  Feature {count+1}: Found {len(candidate_ids)} candidate points")
    
    real_count = 0
    # Exact check on candidates
    for pid in candidate_ids:
        point_feat = point_layer.getFeature(pid)
        if buffer_geom.contains(point_feat.geometry()):
            real_count += 1
    
    if count < 3:
        print(f"  Feature {count+1}: {real_count} points within buffer")
            
    # Update the feature's attribute
    poly_layer.changeAttributeValue(poly_feat.id(), field_idx, real_count)
    
    # Progress Bar Logic
    count += 1
    if count % 1000 == 0:
        print(f"Processed {count}/{total} ({(count/total)*100:.1f}%)")

# Commit changes
print("Committing changes...")
poly_layer.commitChanges()
print("Done!")
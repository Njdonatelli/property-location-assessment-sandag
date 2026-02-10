# Crime Buffer Count Analysis - Workflow Documentation

## Project Overview
This document outlines the development process for creating a QGIS Python script that counts crime points within a buffer distance around property parcels.

**Final Script:** [260209_Buffer_Count_Crime_Distance_Parcel.py](260209_Buffer_Count_Crime_Distance_Parcel.py)

**Purpose:** Calculate the number of crime incidents within a specified buffer distance (10,000 units) of each parcel and store the count in a new field.

---

## Development Process

### 1. Initial Script Setup
- Created a Python script to work with QGIS layers
- Designed to:
  - Load polygon layer (parcels)
  - Load point layer (crime data)
  - Create buffer around each parcel
  - Count points within buffer using spatial index for performance
  - Store count in new field on parcel layer

### 2. Issue #1: QVariant Import Error
**Problem:**
```
ImportError: cannot import name 'QVariant' from 'qgis.core'
```

**Analysis:**
- `QVariant` was moved from `qgis.core` to `PyQt5.QtCore` in newer QGIS versions (3.20+)
- Script was trying to import from both locations, with the incorrect import causing failure

**Solution:**
- Removed `QVariant` from the `qgis.core` import statement
- Kept the correct import: `from PyQt5.QtCore import QVariant`

### 3. Issue #2: All Feature Counts Return Zero
**Problem:**
- Script executed successfully
- All parcels showed 0 crime counts despite crime data being present

**Analysis & Diagnostics Added:**
- Added comprehensive diagnostic output to identify root cause:
  - Layer name verification
  - CRS (Coordinate Reference System) comparison
  - Feature counts for both layers
  - Buffer distance units explanation
  - Candidate point counts for first 3 features
  - Actual point counts within buffer for first 3 features

**Diagnostic Code Added:**
```python
# CRS comparison and warnings
if poly_layer.crs() != point_layer.crs():
    print("\n⚠️  WARNING: Layers have different CRS!")
    
# Buffer distance unit clarification
print("Note: If CRS is geographic (EPSG:4326), distance is in degrees")
print("If CRS is projected (e.g., EPSG:2230), distance is in feet or meters")
```

### 4. Issue #3: Layer Name Mismatch
**Problem:**
```
IndexError: list index out of range
ValueError: ERROR: Point layer 'Crimes' not found!
```

**Analysis:**
- Added layer enumeration to display all available layers in the QGIS project
- Discovered the actual layer name was `'Crime'` not `'Crimes'`

**Available Layers Identified:**
- 260209_Parcels
- 260209_SANDAG_CIBRS_Group_A_Public_Crime_Data
- Crime ← Correct layer name
- 260209_SANDAG_CIBRS_Group_A_Public_Crime_Data_Tracts_with_coords
- CRS candidates
- OSM Standard
- Homes

**Solution:**
- Updated configuration: `POINT_NAME = 'Crime'` (was 'Crimes')

### 5. Buffer Distance Adjustment
**Problem:**
- Initial buffer distance of 50.0 units was too small for the layer's CRS

**Solution:**
- Adjusted `DIST = 10000.0` to match the coordinate system units
- This value depends on the layer CRS:
  - For projected CRS (e.g., EPSG:2230 - CA State Plane): Distance in feet
  - For geographic CRS (EPSG:4326): Distance in degrees
  - For UTM zones: Distance in meters

---

## Final Configuration

```python
POLY_NAME = '260209_Parcels'  # Parcel polygons
POINT_NAME = 'Crime'          # Crime point data
DIST = 10000.0                # Buffer distance (in layer CRS units)
FIELD_NAME = 'pt_count'       # New field to store crime counts
```

---

## Script Features

### Performance Optimizations
1. **Spatial Index**: Creates QgsSpatialIndex on crime points for fast spatial queries
2. **Two-Stage Filtering**:
   - Stage 1: Fast bounding box intersection to get candidates
   - Stage 2: Precise geometry containment check on candidates only

### Validation & Diagnostics
1. **Layer Existence Checks**: Validates both layers exist before processing
2. **Available Layer Listing**: Shows all layers in project for troubleshooting
3. **CRS Comparison**: Warns if layers have mismatched coordinate systems
4. **Progress Reporting**: Updates every 1000 features
5. **Debug Output**: Shows detailed info for first 3 features

### Data Processing
1. Creates new integer field (`pt_count`) if it doesn't exist
2. Buffers each parcel by specified distance
3. Counts crime points within each buffer
4. Updates parcel layer with counts
5. Commits all changes to layer

---

## Key Lessons Learned

1. **API Changes**: QGIS 3.20+ moved `QVariant` from `qgis.core` to `PyQt5.QtCore`
2. **Layer Name Accuracy**: Always verify exact layer names in QGIS project
3. **CRS Awareness**: Buffer distances are in the layer's coordinate system units
4. **Diagnostic First**: Adding comprehensive diagnostics early helps identify issues quickly
5. **Error Handling**: Checking layer existence prevents cryptic IndexErrors

---

## Usage Instructions

### Prerequisites
- QGIS Desktop installed with Python support
- Two layers loaded in QGIS project:
  - Polygon layer (parcels)
  - Point layer (crimes)
- Layers should ideally be in the same CRS

### Running the Script
1. Open QGIS with your project loaded
2. Open Python Console (Plugins → Python Console)
3. Run the script:
   ```python
   exec(open('C:/Users/nicol/QGIS-Workspace/property_search/260209_Buffer_Count_Crime_Distance_Parcel.py').read())
   ```
4. Review diagnostic output to confirm correct layers and settings
5. Wait for processing to complete
6. Check the `pt_count` field in the parcels layer

### Adjusting Parameters
- **Buffer Distance**: Modify `DIST` value based on your CRS units
- **Layer Names**: Update `POLY_NAME` and `POINT_NAME` to match your layers
- **Field Name**: Change `FIELD_NAME` to customize the output field name

---

## Output

The script adds a new field `pt_count` to the parcel layer containing the count of crime incidents within the specified buffer distance of each parcel.

**Expected Console Output:**
```
Available layers in project: [list of layers]
Polygon layer: 260209_Parcels
  CRS: [CRS code]
  Feature count: [number]
Point layer: Crime
  CRS: [CRS code]
  Feature count: [number]
Building Spatial Index...
Processing [n] polygons...
  Feature 1: Found [n] candidate points
  Feature 1: [n] points within buffer
Committing changes...
Done!
```

---

## Future Enhancements

Potential improvements for future versions:
1. Add command-line argument parsing for parameters
2. Implement CRS auto-reprojection if layers don't match
3. Add option to filter crime types before counting
4. Create multiple buffer distance fields in one pass
5. Export summary statistics (min/max/average crimes per parcel)
6. Add spatial join to include nearest crime distance
7. Generate crime density heat maps

---

**Document Created:** February 10, 2026  
**Script Version:** Final (working)  
**Author:** Development workflow with GitHub Copilot

# Property Location Assessment - SANDAG

This repository contains a QGIS-based workflow for assessing property parcels against nearby crime data using buffer counts. It includes the QGIS Python script and documentation; data files are expected locally and are not tracked in Git.

## What This Does
- Buffers parcel polygons by a specified distance.
- Counts crime points inside each buffer.
- Writes the count to a new field on the parcel layer.

## Key Script
- `260209_Buffer_Count_Crime_Distance_Parcel.py`

## Data Sources
The project uses local copies of the following datasets (not stored in the repository):
- Parcel polygons (e.g., `260209_Parcels.*`)
- Crime data points (e.g., `260209_SANDAG_CIBRS_Group_A_Public_Crime_Data*`)
- Census tracts (e.g., `260209_Census_Tracts_2020.*`)
- Redfin favorites (e.g., `260209_Redfin_Favorites*`)

## How To Run In QGIS
1. Open QGIS Desktop and load the layers listed above.
2. Verify layer names in the Layer Panel:
   - `260209_Parcels` (polygon layer)
   - `Crime` (point layer)
3. Open the Python Console in QGIS.
4. Run:
   ```python
   exec(open('C:/Users/nicol/QGIS-Workspace/property_search/260209_Buffer_Count_Crime_Distance_Parcel.py').read())
   ```
5. After completion, the parcel layer will have a `pt_count` field.

## Configuration
Edit the top of `260209_Buffer_Count_Crime_Distance_Parcel.py`:
```python
POLY_NAME = '260209_Parcels'
POINT_NAME = 'Crime'
DIST = 10000.0
FIELD_NAME = 'pt_count'
```

Notes:
- `DIST` is in the units of the layer CRS.
- If the CRS is geographic (EPSG:4326), distance is in degrees.
- If the CRS is projected (e.g., EPSG:2230), distance is in feet or meters.

## Diagnostics
The script prints:
- Available layers
- CRS and feature counts
- Candidate and real counts for the first few parcels

## Workflow Notes
A full workflow summary is documented in:
- `WORKFLOW_DOCUMENTATION.md`

## License
Internal use only unless otherwise specified.

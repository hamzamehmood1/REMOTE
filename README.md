# Remote Sensing Indices Calculation

This project calculates remote sensing indices (NDVI and NDWI) from Sentinel-2 imagery of the Bahamas.

## Task 7.1: Remote Sensing Indices

Calculate and plot the following indices from Sentinel-2 imagery:
1. **NDVI** (Normalized Difference Vegetation Index)
   - Formula: NDVI = (B8A - B4) / (B8A + B4)
   - Where B8A is NIR and B4 is Red

2. **NDWI** (Normalized Difference Water Index)
   - Formula: NDWI = (B3 - B8A) / (B3 + B8A)
   - Where B3 is Green and B8A is NIR

## Sentinel-2 Product

Product ID: `S2A_MSIL2A_20241023T155521_N0511_R011_T17RRH_20241023T204649`

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Download Sentinel-2 data:
   - Option A: Download manually from [Copernicus Browser](https://dataspace.copernicus.eu/browser/)
   - Option B: Set environment variables for automatic download:
     ```bash
     export COPERNICUS_USERNAME=your_username
     export COPERNICUS_PASSWORD=your_password
     ```

3. Place the SAFE file in the `data/` directory

## Usage

Run the script:
```bash
python calculate_indices.py
```

The script will:
1. Locate or download the Sentinel-2 SAFE file
2. Extract the required bands (B3, B4, B8A)
3. Calculate NDVI and NDWI indices
4. Generate and save plots in the `output/` directory

## Output

The script generates:
- `output/remote_sensing_indices.png` - Combined plot with both indices
- `output/ndvi.png` - NDVI plot only
- `output/ndwi.png` - NDWI plot only

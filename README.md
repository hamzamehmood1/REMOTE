# Task 7.1: Remote Sensing Indices - Sentinel-2 Bahamas

This project calculates and visualizes remote sensing indices (NDVI and NDWI) from Sentinel-2 satellite imagery of the Bahamas.

## Product Information
- **Product ID**: S2A_MSIL2A_20241023T155521_N0511_R011_T17RRH_20241023T204649
- **Tile**: T17RRH
- **Date**: 2024-10-23
- **Location**: Bahamas
- **Satellite**: Sentinel-2A
- **Processing Level**: Level-2A (Bottom of Atmosphere)

## Indices Calculated

### 1. NDVI (Normalized Difference Vegetation Index)
```
NDVI = (NIR - Red) / (NIR + Red) = (B8A - B4) / (B8A + B4)
```
- **Purpose**: Measure vegetation health and density
- **Bands Used**: 
  - B8A (NIR - Near Infrared): 865nm, 20m resolution
  - B4 (Red): 665nm, 10m resolution
- **Value Range**: -1 to 1
  - 0.6 - 0.9: Dense, healthy vegetation
  - 0.2 - 0.5: Sparse vegetation
  - -0.1 - 0.2: Bare soil, rocks
  - Negative: Water, clouds, snow

### 2. NDWI (Normalized Difference Water Index)
```
NDWI = (Green - NIR) / (Green + NIR) = (B3 - B8) / (B3 + B8)
```
- **Purpose**: Identify and monitor water bodies
- **Bands Used**:
  - B3 (Green): 560nm, 10m resolution
  - B8 (NIR - Near Infrared): 842nm, 10m resolution
- **Value Range**: -1 to 1
  - 0.3 - 1.0: Water bodies
  - ~0: Vegetation, soil
  - Negative: Built-up areas, bare soil

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Download Sentinel-2 imagery:

### Option 1: Manual Download (Recommended)
1. Go to [Copernicus Browser](https://browser.dataspace.copernicus.eu/)
2. Search for: `S2A_MSIL2A_20241023T155521_N0511_R011_T17RRH_20241023T204649`
3. Download the product
4. Extract the .SAFE folder to `./data/` directory

### Option 2: Automated Download
1. Register at [Copernicus Hub](https://scihub.copernicus.eu/dhus/#/self-registration)
2. Set credentials:
```bash
export COPERNICUS_USERNAME='your_username'
export COPERNICUS_PASSWORD='your_password'
```

## Usage

Run the processing script:
```bash
python sentinel2_indices.py
```

The script will:
1. Locate the Sentinel-2 data in the `./data/` directory
2. Read the required bands (B03, B04, B8, B8A)
3. Calculate NDVI and NDWI indices
4. Generate visualization plots
5. Save results as PNG images

## Output Files

The script generates three output files:
- `ndvi_bahamas.png`: NDVI visualization
- `ndwi_bahamas.png`: NDWI visualization
- `combined_indices.png`: Side-by-side comparison of both indices

Each plot includes:
- Color-coded index visualization
- Statistics (min, max, mean, standard deviation)
- Color bar with value scale
- Product metadata

## Technical Details

### Band Processing
- Automatic resampling to match different band resolutions
- Proper handling of division by zero in index calculations
- Value clipping to valid range [-1, 1]

### Visualization
- Custom colormaps optimized for each index:
  - NDVI: Brown → Yellow → Green (vegetation gradient)
  - NDWI: Brown → White → Blue (water gradient)
- High-resolution output (300 DPI)
- Statistical summaries included in plots

## Requirements
- Python 3.7+
- numpy
- matplotlib
- rasterio
- sentinelsat
- scipy

## References
- Sentinel-2 User Handbook: [ESA Sentinel-2](https://sentinel.esa.int/web/sentinel/user-guides/sentinel-2-msi)
- NDVI: Rouse et al. (1974)
- NDWI: McFeeters (1996)

## Author
Created for Remote Sensing Task 7.1

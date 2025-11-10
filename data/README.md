# Data Directory

Place your downloaded Sentinel-2 imagery here.

## Expected Structure

After downloading and extracting, you should have:

```
data/
└── S2A_MSIL2A_20241023T155521_N0511_R011_T17RRH_20241023T204649.SAFE/
    ├── GRANULE/
    │   └── L2A_T17RRH_A048594_20241023T155521/
    │       ├── IMG_DATA/
    │       │   ├── R10m/
    │       │   │   ├── *_B02_10m.jp2  (Blue)
    │       │   │   ├── *_B03_10m.jp2  (Green) - Used for NDWI
    │       │   │   ├── *_B04_10m.jp2  (Red) - Used for NDVI
    │       │   │   └── *_B08_10m.jp2  (NIR) - Used for NDWI
    │       │   ├── R20m/
    │       │   │   ├── *_B8A_20m.jp2  (NIR Narrow) - Used for NDVI
    │       │   │   └── ...
    │       │   └── R60m/
    │       └── ...
    └── ...
```

## Download Instructions

### Method 1: Copernicus Browser (Recommended)

1. Visit: https://browser.dataspace.copernicus.eu/
2. Search for the product ID: `S2A_MSIL2A_20241023T155521_N0511_R011_T17RRH_20241023T204649`
3. Or search by:
   - Tile: T17RRH
   - Date: 2024-10-23
   - Satellite: Sentinel-2A
4. Download the complete product
5. Extract the .SAFE folder to this directory

### Method 2: Using Script

Set your Copernicus credentials:
```bash
export COPERNICUS_USERNAME='your_username'
export COPERNICUS_PASSWORD='your_password'
```

Then run:
```bash
python sentinel2_indices.py
```

The script will attempt to download the data automatically.

## Required Bands

The analysis requires these specific bands:
- **B03** (Green, 10m) - For NDWI calculation
- **B04** (Red, 10m) - For NDVI calculation
- **B08** (NIR, 10m) - For NDWI calculation
- **B8A** (NIR Narrow, 20m) - For NDVI calculation

All bands are included in the Level-2A product.

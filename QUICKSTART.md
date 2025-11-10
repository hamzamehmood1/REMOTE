# Quick Start Guide - Sentinel-2 Remote Sensing Indices

## Task 7.1: Calculate NDVI and NDWI for Bahamas

This guide will help you quickly set up and run the remote sensing analysis.

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- numpy (numerical computations)
- matplotlib (plotting)
- rasterio (reading satellite imagery)
- sentinelsat (Copernicus API)
- scipy (image resampling)

## Step 2: Download Sentinel-2 Data

### Quick Method (Manual Download)

1. **Go to Copernicus Browser**: https://browser.dataspace.copernicus.eu/

2. **Search** for:
   ```
   S2A_MSIL2A_20241023T155521_N0511_R011_T17RRH_20241023T204649
   ```

3. **Download** the product (will be a .zip file, ~1-2 GB)

4. **Extract** the .SAFE folder to the `data/` directory:
   ```bash
   # After downloading to your Downloads folder:
   unzip ~/Downloads/S2A_MSIL2A_*.zip -d ./data/
   ```

### Alternative: API Download (requires account)

If you have Copernicus credentials:
```bash
export COPERNICUS_USERNAME='your_username'
export COPERNICUS_PASSWORD='your_password'
python sentinel2_indices.py
```

## Step 3: Run the Analysis

```bash
python sentinel2_indices.py
```

The script will:
1. ✓ Find the Sentinel-2 data
2. ✓ Read bands B03, B04, B08, B8A
3. ✓ Calculate NDVI = (B8A - B4) / (B8A + B4)
4. ✓ Calculate NDWI = (B3 - B8) / (B3 + B8)
5. ✓ Generate visualizations
6. ✓ Save PNG outputs

## Step 4: View Results

Three files will be created:
- `ndvi_bahamas.png` - Vegetation index (green = healthy vegetation)
- `ndwi_bahamas.png` - Water index (blue = water bodies)
- `combined_indices.png` - Side-by-side comparison

## Expected Output

### NDVI (Normalized Difference Vegetation Index)
- **Formula**: (NIR - Red) / (NIR + Red) = (B8A - B4) / (B8A + B4)
- **Interpretation**:
  - **0.6 to 0.9** → Dense vegetation (forests, croplands)
  - **0.2 to 0.5** → Sparse vegetation (grasslands, shrubs)
  - **-0.1 to 0.2** → Bare soil, rocks, sand
  - **Negative** → Water, clouds, snow

### NDWI (Normalized Difference Water Index)
- **Formula**: (Green - NIR) / (Green + NIR) = (B3 - B8) / (B3 + B8)
- **Interpretation**:
  - **0.3 to 1.0** → Water bodies (oceans, lakes, rivers)
  - **Near 0** → Vegetation, soil
  - **Negative** → Built-up areas, bare soil

## Troubleshooting

### "No .SAFE folder found"
- Make sure you extracted the downloaded .zip file
- Check that the .SAFE folder is in the `data/` directory
- The folder name should start with `S2A_MSIL2A_`

### "Band not found"
- Ensure you downloaded a **Level-2A** product (not Level-1C)
- Check that the IMG_DATA folder contains R10m and R20m subfolders

### Import errors
```bash
pip install --upgrade -r requirements.txt
```

### Out of memory
- The Sentinel-2 tile is large (10980x10980 pixels for 10m bands)
- Close other applications
- Or modify the script to process a smaller subset

## Understanding the Bahamas Scene

**Tile T17RRH** covers part of the Bahamas:
- **Expected features**:
  - Low NDVI (mostly water and sand)
  - High NDWI over ocean areas
  - Some vegetation on islands (medium NDVI)
  - Bright blue water (high NDWI)
  - Shallow water may show interesting patterns

## Next Steps

After running the analysis:
1. Open the PNG files to view the results
2. Compare NDVI and NDWI patterns
3. Identify water bodies (high NDWI, low NDVI)
4. Identify vegetation (high NDVI, low NDWI)
5. Note any interesting features (reefs, shallow water, etc.)

## References

- **Sentinel-2 Info**: https://sentinel.esa.int/web/sentinel/missions/sentinel-2
- **Copernicus Browser**: https://browser.dataspace.copernicus.eu/
- **Band Information**: https://sentinels.copernicus.eu/web/sentinel/user-guides/sentinel-2-msi/resolutions/radiometric

---

**Need help?** Check the main README.md for more details.

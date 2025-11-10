#!/usr/bin/env python3
"""
Task 7.1: Remote Sensing Indices
Calculate NDVI and NDWI from Sentinel-2 imagery of the Bahamas
"""

import os
import zipfile
import numpy as np
import rasterio
from rasterio.warp import reproject, Resampling
import matplotlib.pyplot as plt
from pathlib import Path
from sentinelsat import SentinelAPI

# Sentinel-2 product ID
PRODUCT_ID = "S2A_MSIL2A_20241023T155521_N0511_R011_T17RRH_20241023T204649"

def download_sentinel2_data(product_id, output_dir="data"):
    """
    Download Sentinel-2 data from Copernicus Hub
    Note: Requires Copernicus Hub credentials (set via environment variables)
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(exist_ok=True)
    
    # Check if credentials are available
    username = os.getenv('COPERNICUS_USERNAME')
    password = os.getenv('COPERNICUS_PASSWORD')
    
    if not username or not password:
        print("Warning: COPERNICUS_USERNAME and COPERNICUS_PASSWORD not set.")
        print("Please set these environment variables to download data.")
        print(f"Looking for existing SAFE file: {product_id}.SAFE")
        
        # Check if SAFE directory already exists
        safe_path = output_dir / f"{product_id}.SAFE"
        if safe_path.exists():
            print(f"Found existing SAFE directory: {safe_path}")
            return safe_path
        
        # Check if zip file exists
        zip_path = output_dir / f"{product_id}.zip"
        if zip_path.exists():
            print(f"Found zip file: {zip_path}")
            print("Extracting...")
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(output_dir)
            return safe_path
        
        print("Please download the SAFE file manually from Copernicus Browser")
        print(f"Product ID: {product_id}")
        return None
    
    # Connect to Copernicus Hub
    api = SentinelAPI(username, password, 'https://apihub.copernicus.eu/apihub')
    
    # Search for the product
    products = api.query(
        producttype='S2MSI2A',
        filename=f'*{product_id}*'
    )
    
    if not products:
        print(f"Product {product_id} not found in Copernicus Hub")
        return None
    
    # Download the product
    product_uuid = list(products.keys())[0]
    print(f"Downloading product: {product_id}")
    api.download(product_uuid, directory_path=str(output_dir))
    
    # Find the downloaded file
    safe_path = output_dir / f"{product_id}.SAFE"
    zip_path = output_dir / f"{product_id}.zip"
    
    if zip_path.exists():
        print("Extracting zip file...")
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(output_dir)
    
    return safe_path if safe_path.exists() else None

def get_band_path(safe_dir, band_name):
    """Get the path to a specific Sentinel-2 band"""
    safe_path = Path(safe_dir)
    
    # Sentinel-2 L2A structure: SAFE/GRANULE/.../IMG_DATA/R10m|R20m|R60m/
    granule_dir = list(safe_path.glob("GRANULE/*"))[0]
    
    # Try different resolutions
    for resolution in ["R10m", "R20m", "R60m"]:
        img_data_dir = granule_dir / "IMG_DATA" / resolution
        if img_data_dir.exists():
            band_file = list(img_data_dir.glob(f"*_{band_name}_*.jp2"))
            if band_file:
                return band_file[0]
    
    return None

def read_band(safe_dir, band_name):
    """Read a Sentinel-2 band and return as numpy array"""
    band_path = get_band_path(safe_dir, band_name)
    
    if band_path is None:
        raise FileNotFoundError(f"Band {band_name} not found in {safe_dir}")
    
    with rasterio.open(band_path) as src:
        return src.read(1), src.meta, src.transform

def resample_to_match(reference_meta, reference_transform, data, data_transform, data_crs):
    """Resample data to match reference resolution and extent"""
    dst_crs = reference_meta['crs']
    dst_width = reference_meta['width']
    dst_height = reference_meta['height']
    
    # Create destination array
    resampled = np.zeros((dst_height, dst_width), dtype=data.dtype)
    
    reproject(
        source=data,
        destination=resampled,
        src_transform=data_transform,
        src_crs=data_crs,
        dst_transform=reference_transform,
        dst_crs=dst_crs,
        resampling=Resampling.bilinear
    )
    
    return resampled

def calculate_ndvi(safe_dir):
    """
    Calculate NDVI (Normalized Difference Vegetation Index)
    NDVI = (NIR - Red) / (NIR + Red) = (B8A - B4) / (B8A + B4)
    """
    print("Reading B8A (NIR) band...")
    nir, nir_meta, nir_transform = read_band(safe_dir, "B08A")
    
    print("Reading B4 (Red) band...")
    red, red_meta, red_transform = read_band(safe_dir, "B04")
    
    # Resample if necessary
    if nir.shape != red.shape:
        print("Resampling bands to match resolution...")
        if nir.shape[0] < red.shape[0]:  # NIR has lower resolution
            nir = resample_to_match(red_meta, red_transform, nir, nir_transform, nir_meta['crs'])
            reference_meta = red_meta
            reference_transform = red_transform
        else:  # Red has lower resolution
            red = resample_to_match(nir_meta, nir_transform, red, red_transform, red_meta['crs'])
            reference_meta = nir_meta
            reference_transform = nir_transform
    else:
        reference_meta = nir_meta
        reference_transform = nir_transform
    
    # Convert to float to avoid overflow
    nir = nir.astype(np.float32)
    red = red.astype(np.float32)
    
    # Calculate NDVI
    print("Calculating NDVI...")
    denominator = nir + red
    ndvi = np.divide(nir - red, denominator, 
                     out=np.zeros_like(nir, dtype=np.float32),
                     where=denominator != 0)
    
    # Clip values to [-1, 1] range
    ndvi = np.clip(ndvi, -1, 1)
    
    return ndvi, reference_meta, reference_transform

def calculate_ndwi(safe_dir):
    """
    Calculate NDWI (Normalized Difference Water Index)
    NDWI = (Green - NIR) / (Green + NIR) = (B3 - B8A) / (B3 + B8A)
    """
    print("Reading B3 (Green) band...")
    green, green_meta, green_transform = read_band(safe_dir, "B03")
    
    print("Reading B8A (NIR) band...")
    nir, nir_meta, nir_transform = read_band(safe_dir, "B08A")
    
    # Resample if necessary
    if green.shape != nir.shape:
        print("Resampling bands to match resolution...")
        if green.shape[0] < nir.shape[0]:  # Green has lower resolution
            green = resample_to_match(nir_meta, nir_transform, green, green_transform, green_meta['crs'])
            reference_meta = nir_meta
            reference_transform = nir_transform
        else:  # NIR has lower resolution
            nir = resample_to_match(green_meta, green_transform, nir, nir_transform, nir_meta['crs'])
            reference_meta = green_meta
            reference_transform = green_transform
    else:
        reference_meta = green_meta
        reference_transform = green_transform
    
    # Convert to float to avoid overflow
    green = green.astype(np.float32)
    nir = nir.astype(np.float32)
    
    # Calculate NDWI
    print("Calculating NDWI...")
    denominator = green + nir
    ndwi = np.divide(green - nir, denominator,
                     out=np.zeros_like(green, dtype=np.float32),
                     where=denominator != 0)
    
    # Clip values to [-1, 1] range
    ndwi = np.clip(ndwi, -1, 1)
    
    return ndwi, reference_meta, reference_transform

def plot_indices(ndvi, ndwi, output_dir="output"):
    """Plot NDVI and NDWI indices"""
    output_dir = Path(output_dir)
    output_dir.mkdir(exist_ok=True)
    
    # Create figure with two subplots
    fig, axes = plt.subplots(1, 2, figsize=(16, 8))
    
    # Plot NDVI
    im1 = axes[0].imshow(ndvi, cmap='RdYlGn', vmin=-1, vmax=1)
    axes[0].set_title('NDVI (Normalized Difference Vegetation Index)', fontsize=14, fontweight='bold')
    axes[0].axis('off')
    cbar1 = plt.colorbar(im1, ax=axes[0], fraction=0.046, pad=0.04)
    cbar1.set_label('NDVI', rotation=270, labelpad=20)
    
    # Plot NDWI
    im2 = axes[1].imshow(ndwi, cmap='Blues', vmin=-1, vmax=1)
    axes[1].set_title('NDWI (Normalized Difference Water Index)', fontsize=14, fontweight='bold')
    axes[1].axis('off')
    cbar2 = plt.colorbar(im2, ax=axes[1], fraction=0.046, pad=0.04)
    cbar2.set_label('NDWI', rotation=270, labelpad=20)
    
    plt.tight_layout()
    
    # Save figure
    output_path = output_dir / "remote_sensing_indices.png"
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"Saved plot to: {output_path}")
    
    # Also save individual plots
    fig1, ax1 = plt.subplots(figsize=(10, 10))
    im1_individual = ax1.imshow(ndvi, cmap='RdYlGn', vmin=-1, vmax=1)
    ax1.set_title('NDVI (Normalized Difference Vegetation Index)', fontsize=14, fontweight='bold')
    ax1.axis('off')
    plt.colorbar(im1_individual, ax=ax1, fraction=0.046, pad=0.04)
    plt.tight_layout()
    plt.savefig(output_dir / "ndvi.png", dpi=300, bbox_inches='tight')
    plt.close(fig1)
    
    fig2, ax2 = plt.subplots(figsize=(10, 10))
    im2_individual = ax2.imshow(ndwi, cmap='Blues', vmin=-1, vmax=1)
    ax2.set_title('NDWI (Normalized Difference Water Index)', fontsize=14, fontweight='bold')
    ax2.axis('off')
    plt.colorbar(im2_individual, ax=ax2, fraction=0.046, pad=0.04)
    plt.tight_layout()
    plt.savefig(output_dir / "ndwi.png", dpi=300, bbox_inches='tight')
    plt.close(fig2)
    
    plt.close(fig)
    
    print(f"Saved individual plots to: {output_dir}")

def main():
    """Main function"""
    product_id = PRODUCT_ID
    
    print("=" * 60)
    print("Task 7.1: Remote Sensing Indices")
    print("=" * 60)
    print(f"Product ID: {product_id}")
    print()
    
    # Download or locate SAFE file
    safe_dir = download_sentinel2_data(product_id)
    
    if safe_dir is None or not Path(safe_dir).exists():
        print("\nError: Could not find or download SAFE file.")
        print("Please ensure:")
        print("1. The SAFE file is downloaded from Copernicus Browser")
        print("2. It is placed in the 'data' directory")
        print("3. Or set COPERNICUS_USERNAME and COPERNICUS_PASSWORD environment variables")
        return
    
    print(f"\nProcessing SAFE directory: {safe_dir}\n")
    
    # Calculate indices
    try:
        ndvi, ndvi_meta, ndvi_transform = calculate_ndvi(safe_dir)
        print(f"NDVI shape: {ndvi.shape}")
        print(f"NDVI range: [{ndvi.min():.3f}, {ndvi.max():.3f}]")
        print()
        
        ndwi, ndwi_meta, ndwi_transform = calculate_ndwi(safe_dir)
        print(f"NDWI shape: {ndwi.shape}")
        print(f"NDWI range: [{ndwi.min():.3f}, {ndwi.max():.3f}]")
        print()
        
        # Plot results
        print("Generating plots...")
        plot_indices(ndvi, ndwi)
        
        print("\n" + "=" * 60)
        print("Task completed successfully!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\nError processing data: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

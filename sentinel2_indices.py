#!/usr/bin/env python3
"""
Sentinel-2 Remote Sensing Indices Calculator
Task 7.1: Calculate and plot NDVI and NDWI from Sentinel-2 imagery
"""

import os
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import rasterio
from rasterio.plot import show
import zipfile
from pathlib import Path
from sentinelsat import SentinelAPI, read_geojson, geojson_to_wkt
from datetime import datetime

# Sentinel-2 Product Information
PRODUCT_ID = "S2A_MSIL2A_20241023T155521_N0511_R011_T17RRH_20241023T204649"
TILE_ID = "T17RRH"


class Sentinel2Processor:
    """Process Sentinel-2 imagery and calculate vegetation/water indices"""
    
    def __init__(self, data_dir="./data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        self.product_path = None
        
    def download_sentinel2(self, username=None, password=None):
        """
        Download Sentinel-2 imagery from Copernicus Hub
        
        Note: Requires Copernicus Hub credentials
        Register at: https://scihub.copernicus.eu/dhus/#/self-registration
        """
        if not username or not password:
            print("=" * 70)
            print("COPERNICUS HUB CREDENTIALS REQUIRED")
            print("=" * 70)
            print("To download imagery, you need credentials from:")
            print("https://scihub.copernicus.eu/dhus/#/self-registration")
            print()
            print("Alternative: Download manually from Copernicus Browser:")
            print(f"https://browser.dataspace.copernicus.eu/")
            print(f"Search for: {PRODUCT_ID}")
            print(f"Then place the .SAFE folder in: {self.data_dir}")
            print("=" * 70)
            return False
            
        try:
            api = SentinelAPI(username, password, 'https://scihub.copernicus.eu/dhus')
            
            # Search for the specific product
            products = api.query(
                title=PRODUCT_ID + "*",
                platformname='Sentinel-2',
                processinglevel='Level-2A'
            )
            
            if not products:
                print(f"Product {PRODUCT_ID} not found")
                return False
                
            # Download the product
            print(f"Downloading {PRODUCT_ID}...")
            api.download_all(products, directory_path=str(self.data_dir))
            print("Download complete!")
            return True
            
        except Exception as e:
            print(f"Error downloading imagery: {e}")
            print("Please download manually from Copernicus Browser")
            return False
    
    def find_safe_folder(self):
        """Find the .SAFE folder in the data directory"""
        safe_folders = list(self.data_dir.glob("**/*.SAFE"))
        if not safe_folders:
            safe_folders = list(self.data_dir.glob("**/S2*"))
        
        if safe_folders:
            self.product_path = safe_folders[0]
            print(f"Found Sentinel-2 product: {self.product_path}")
            return True
        else:
            print(f"No .SAFE folder found in {self.data_dir}")
            return False
    
    def read_band(self, band_name, resolution="10m"):
        """
        Read a specific Sentinel-2 band
        
        Args:
            band_name: Band identifier (e.g., 'B04', 'B8A')
            resolution: Resolution folder (10m, 20m, or 60m)
        """
        if not self.product_path:
            if not self.find_safe_folder():
                raise FileNotFoundError("Sentinel-2 product not found")
        
        # Search for band file in IMG_DATA
        search_patterns = [
            f"**/*_{band_name}_*.jp2",
            f"**/IMG_DATA/R{resolution}/*_{band_name}_*.jp2",
            f"**/IMG_DATA/*_{band_name}_*.jp2",
        ]
        
        band_file = None
        for pattern in search_patterns:
            matches = list(self.product_path.glob(pattern))
            if matches:
                band_file = matches[0]
                break
        
        if not band_file:
            raise FileNotFoundError(f"Band {band_name} not found in {self.product_path}")
        
        print(f"Reading {band_name} from {band_file.name}")
        
        with rasterio.open(band_file) as src:
            band_data = src.read(1).astype(float)
            profile = src.profile
            
        return band_data, profile
    
    def calculate_ndvi(self):
        """
        Calculate NDVI (Normalized Difference Vegetation Index)
        NDVI = (NIR - Red) / (NIR + Red) = (B8A - B4) / (B8A + B4)
        
        Returns values between -1 and 1:
        - High values (0.6-0.9): Dense vegetation
        - Moderate values (0.2-0.5): Sparse vegetation
        - Low values (-0.1-0.2): Bare soil, rocks
        - Negative values: Water, clouds, snow
        """
        print("\n" + "=" * 70)
        print("CALCULATING NDVI (Normalized Difference Vegetation Index)")
        print("=" * 70)
        
        # Read NIR band (B8A) - 20m resolution
        nir, profile = self.read_band('B8A', '20m')
        
        # Read Red band (B04) - 10m resolution, needs resampling
        red, _ = self.read_band('B04', '10m')
        
        # Resample red band to match NIR resolution if needed
        if red.shape != nir.shape:
            print(f"Resampling B04 from {red.shape} to {nir.shape}")
            from scipy.ndimage import zoom
            zoom_factor = (nir.shape[0] / red.shape[0], nir.shape[1] / red.shape[1])
            red = zoom(red, zoom_factor, order=1)
        
        # Calculate NDVI with proper handling of division by zero
        numerator = nir - red
        denominator = nir + red
        
        # Avoid division by zero
        ndvi = np.zeros_like(numerator)
        mask = denominator != 0
        ndvi[mask] = numerator[mask] / denominator[mask]
        
        # Clip to valid range [-1, 1]
        ndvi = np.clip(ndvi, -1, 1)
        
        print(f"NDVI calculated: min={ndvi.min():.3f}, max={ndvi.max():.3f}, mean={ndvi.mean():.3f}")
        
        return ndvi, profile
    
    def calculate_ndwi(self):
        """
        Calculate NDWI (Normalized Difference Water Index)
        NDWI = (Green - NIR) / (Green + NIR) = (B3 - B8) / (B3 + B8)
        
        Returns values between -1 and 1:
        - High positive values (0.3-1.0): Water bodies
        - Near zero: Vegetation, soil
        - Negative values: Built-up areas, bare soil
        """
        print("\n" + "=" * 70)
        print("CALCULATING NDWI (Normalized Difference Water Index)")
        print("=" * 70)
        
        # Read Green band (B03) - 10m resolution
        green, profile = self.read_band('B03', '10m')
        
        # Read NIR band (B08) - 10m resolution
        nir, _ = self.read_band('B08', '10m')
        
        # Ensure same shape
        if green.shape != nir.shape:
            print(f"Resampling to match shapes")
            from scipy.ndimage import zoom
            if green.shape[0] < nir.shape[0]:
                zoom_factor = (nir.shape[0] / green.shape[0], nir.shape[1] / green.shape[1])
                green = zoom(green, zoom_factor, order=1)
            else:
                zoom_factor = (green.shape[0] / nir.shape[0], green.shape[1] / nir.shape[1])
                nir = zoom(nir, zoom_factor, order=1)
        
        # Calculate NDWI with proper handling of division by zero
        numerator = green - nir
        denominator = green + nir
        
        # Avoid division by zero
        ndwi = np.zeros_like(numerator)
        mask = denominator != 0
        ndwi[mask] = numerator[mask] / denominator[mask]
        
        # Clip to valid range [-1, 1]
        ndwi = np.clip(ndwi, -1, 1)
        
        print(f"NDWI calculated: min={ndwi.min():.3f}, max={ndwi.max():.3f}, mean={ndwi.mean():.3f}")
        
        return ndwi, profile
    
    def plot_index(self, data, title, cmap_name, output_file=None, vmin=-1, vmax=1):
        """
        Plot a remote sensing index
        
        Args:
            data: Index array
            title: Plot title
            cmap_name: Colormap name
            output_file: Optional output filename
            vmin, vmax: Value range for colormap
        """
        fig, ax = plt.subplots(figsize=(12, 10))
        
        # Create custom colormap based on index type
        if "NDVI" in title:
            # NDVI colormap: brown (low) -> yellow -> green (high)
            colors = ['#8B4513', '#D2691E', '#F4A460', '#FFFFE0', '#90EE90', '#228B22', '#006400']
            n_bins = 256
            cmap = LinearSegmentedColormap.from_list('ndvi', colors, N=n_bins)
        elif "NDWI" in title:
            # NDWI colormap: brown (low) -> white -> blue (high)
            colors = ['#8B4513', '#D2691E', '#F5DEB3', '#FFFFFF', '#87CEEB', '#4169E1', '#00008B']
            n_bins = 256
            cmap = LinearSegmentedColormap.from_list('ndwi', colors, N=n_bins)
        else:
            cmap = plt.get_cmap(cmap_name)
        
        im = ax.imshow(data, cmap=cmap, vmin=vmin, vmax=vmax)
        ax.set_title(title, fontsize=16, fontweight='bold', pad=20)
        ax.axis('off')
        
        # Add colorbar
        cbar = plt.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
        cbar.set_label('Index Value', rotation=270, labelpad=20, fontsize=12)
        
        # Add statistics text box
        stats_text = f'Min: {data.min():.3f}\nMax: {data.max():.3f}\nMean: {data.mean():.3f}\nStd: {data.std():.3f}'
        props = dict(boxstyle='round', facecolor='wheat', alpha=0.8)
        ax.text(0.02, 0.98, stats_text, transform=ax.transAxes, fontsize=10,
                verticalalignment='top', bbox=props)
        
        plt.tight_layout()
        
        if output_file:
            plt.savefig(output_file, dpi=300, bbox_inches='tight')
            print(f"Saved plot to {output_file}")
        
        plt.show()
    
    def process_and_plot(self):
        """Main processing pipeline"""
        print("\n" + "=" * 70)
        print("SENTINEL-2 REMOTE SENSING INDICES")
        print(f"Product: {PRODUCT_ID}")
        print(f"Tile: {TILE_ID}")
        print(f"Date: 2024-10-23")
        print(f"Location: Bahamas")
        print("=" * 70)
        
        # Calculate NDVI
        ndvi, profile = self.calculate_ndvi()
        self.plot_index(
            ndvi,
            f"NDVI - Normalized Difference Vegetation Index\n{TILE_ID} | 2024-10-23 | Bahamas",
            "RdYlGn",
            output_file="ndvi_bahamas.png"
        )
        
        # Calculate NDWI
        ndwi, profile = self.calculate_ndwi()
        self.plot_index(
            ndwi,
            f"NDWI - Normalized Difference Water Index\n{TILE_ID} | 2024-10-23 | Bahamas",
            "RdYlBu",
            output_file="ndwi_bahamas.png"
        )
        
        # Create combined visualization
        self.plot_combined(ndvi, ndwi)
        
        print("\n" + "=" * 70)
        print("PROCESSING COMPLETE")
        print("=" * 70)
        print("Output files:")
        print("  - ndvi_bahamas.png")
        print("  - ndwi_bahamas.png")
        print("  - combined_indices.png")
        print("=" * 70)
    
    def plot_combined(self, ndvi, ndwi):
        """Create a combined plot of both indices"""
        fig, axes = plt.subplots(1, 2, figsize=(20, 8))
        
        # NDVI plot
        colors_ndvi = ['#8B4513', '#D2691E', '#F4A460', '#FFFFE0', '#90EE90', '#228B22', '#006400']
        cmap_ndvi = LinearSegmentedColormap.from_list('ndvi', colors_ndvi, N=256)
        im1 = axes[0].imshow(ndvi, cmap=cmap_ndvi, vmin=-1, vmax=1)
        axes[0].set_title('NDVI (Vegetation Index)', fontsize=14, fontweight='bold')
        axes[0].axis('off')
        cbar1 = plt.colorbar(im1, ax=axes[0], fraction=0.046, pad=0.04)
        cbar1.set_label('NDVI Value', rotation=270, labelpad=20)
        
        # NDWI plot
        colors_ndwi = ['#8B4513', '#D2691E', '#F5DEB3', '#FFFFFF', '#87CEEB', '#4169E1', '#00008B']
        cmap_ndwi = LinearSegmentedColormap.from_list('ndwi', colors_ndwi, N=256)
        im2 = axes[1].imshow(ndwi, cmap=cmap_ndwi, vmin=-1, vmax=1)
        axes[1].set_title('NDWI (Water Index)', fontsize=14, fontweight='bold')
        axes[1].axis('off')
        cbar2 = plt.colorbar(im2, ax=axes[1], fraction=0.046, pad=0.04)
        cbar2.set_label('NDWI Value', rotation=270, labelpad=20)
        
        fig.suptitle(f'Sentinel-2 Remote Sensing Indices - Bahamas\n{TILE_ID} | 2024-10-23', 
                     fontsize=16, fontweight='bold')
        
        plt.tight_layout()
        plt.savefig('combined_indices.png', dpi=300, bbox_inches='tight')
        print(f"Saved combined plot to combined_indices.png")
        plt.show()


def main():
    """Main execution function"""
    processor = Sentinel2Processor(data_dir="./data")
    
    # Check for credentials in environment variables
    username = os.environ.get('COPERNICUS_USERNAME')
    password = os.environ.get('COPERNICUS_PASSWORD')
    
    # Try to find existing data first
    if not processor.find_safe_folder():
        print("\nNo Sentinel-2 data found locally.")
        print("\nOptions to obtain the data:")
        print("1. Download manually from Copernicus Browser:")
        print(f"   https://browser.dataspace.copernicus.eu/")
        print(f"   Search for: {PRODUCT_ID}")
        print(f"   Extract to: {processor.data_dir}/")
        print()
        print("2. Set credentials and run download:")
        print("   export COPERNICUS_USERNAME='your_username'")
        print("   export COPERNICUS_PASSWORD='your_password'")
        
        if username and password:
            processor.download_sentinel2(username, password)
            processor.find_safe_folder()
        else:
            print("\nPlease download the data manually and run again.")
            return
    
    # Process and plot indices
    processor.process_and_plot()


if __name__ == "__main__":
    main()

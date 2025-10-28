import xarray as xr
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cfeature

# === 1. Load the NetCDF file ===
file_path = "E06OCML3AD_20230805_01km_LAC_v1.0.0.nc"
ds = xr.open_dataset(file_path)

# === 2. Print variable names to inspect ===
print("Variables in the dataset:\n", list(ds.variables.keys()))

# === 3. Identify likely AOD variable ===
# Common names could be 'AOD', 'aod_550', 'aerosol_optical_depth', etc.
# Replace 'AOD' below with the actual variable name after checking
aod_var = [v for v in ds.data_vars if 'AOD' in v or 'aod' in v.lower()][0]
print(f"Using variable for AOD: {aod_var}")

# === 4. Extract lat, lon, and AOD data ===
lat = ds['latitude']
lon = ds['longitude']
aod = ds[aod_var]

# === 5. Plot the AOD data on a world map ===
plt.figure(figsize=(10, 6))
ax = plt.axes(projection=ccrs.PlateCarree())
aod_plot = plt.pcolormesh(lon, lat, aod, transform=ccrs.PlateCarree(), cmap='turbo')
plt.colorbar(aod_plot, ax=ax, orientation='vertical', label='Aerosol Optical Depth (AOD)')
ax.add_feature(cfeature.COASTLINE)
ax.add_feature(cfeature.BORDERS, linestyle=':')
ax.set_title("AOD Distribution on 3 August 2023")
plt.show()

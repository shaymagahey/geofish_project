#---------------------------------------------------------------------------
# python code to consolidate data for kuni project
# shay magahey January 2025


#--------------------------------------------------------------------------
# step zero: initialize your environment from the command line ( source activate env-name), install the following modules if not alread installed
#--------------------------------------------------------------------------
# import necessary modules
import xarray as xr
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import glob

#------------------------------------------------------------------------
# define base dirs, file name patterns

ssp245base="/glade/campaign/cesm/collections/CESM2-WACCM-SSP245/"
ssp245dirs="b.e21.BWSSP245cmip6.f09_g17.CMIP6-SSP2-4.5-WACCM.0"
#ssp_str2="/ocn/proc/tseries/month_1/"
ssp_str2='/atm/proc/tseries/month_1/'
# ---------------------------------------------------------------------------
# loop through each member and extract desired data
# ----------------------------------------------------------------------------

ssp245_f1=[]
var='TREFHT' # variable of interest
# call ssp245 files / filepaths, use glob.glob & * for pattern matching since files have slightly different names
# using glob because the dates for some files are 2035-2070 and others are 2035-2069 & this is easier than defining each separately
nums=["01","02","03","04","05","06","08","09","10"] # ensemble member numbers
for i in range(len(nums)):
    print("member=",nums[i])
    ssp245dirs="b.e21.BWSSP245cmip6.f09_g17.CMIP6-SSP2-4.5-WACCM.0"+nums[i]
    ssp_file="b.e21.BWSSP245cmip6.f09_g17.CMIP6-SSP2-4.5-WACCM.0"+nums[i]+".cam.h0."+var+".*.nc"
    files_ssp1=glob.glob(ssp245base+ssp245dirs+ssp_str2+ssp_file) # string for files, glob means there's pattern matching
    temp_data=[] 
    # there are two files per member, so use the following loop to append
    for x in range(len(files_ssp1)):
        f=files_ssp1[x]
        dsssp=xr.open_dataset(f)
        temp_ssp=dsssp[var]
        temp_data.append(temp_ssp)

    temp_thismem=xr.concat(temp_data,dim='time')
    print(files_ssp1)
    ssp245_f1.append(temp_thismem)
ssp245_all=xr.concat(ssp245_f1,dim='member')
# for temp, this was an 88 GB file, so you should save it to scratch: definitely save a file for future reference bc this takes an ETERNITY to run

path_to_your_scratch='/glade/derecho/scratch/smagahey/geofish/'
# BE CAREFUL: scratch storage is temporary. 180 days?
ssp245_all.to_netcdf(path_to_your_scratch+'control.'+var+'.allmems.nc')


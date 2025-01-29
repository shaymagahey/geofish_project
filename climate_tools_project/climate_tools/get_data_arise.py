# ---------------------------------------------------------------------------
# python code to consolidate data for kuni project
# shay magahey January 2025


#--------------------------------------------------------------------------
# step zero: initialize your environment from the command line ( source activate env-name), install the following modules if not alread installed
#--------------------------------------------------------------------------
# import necessary modules
import xarray as xr
import pandas as pd
import numpy as np
#import matplotlib.pyplot as plt
#import cartopy.crs as ccrs
import glob

# ------------------------------------------------------------------------
# define base dirs, file name patterns

arisebase="/glade/campaign/cesm/collections/ARISE-SAI-1.5/"
filestr="b.e21.BW.f09_g17.SSP245-TSMLT-GAUSS-DEFAULT.0"
nums=["01","02","03","04","05","06","08","09","10"]
str2="ocn/proc/tseries/month_1/"

# ---------------------------------------------------------------------------
# loop through each member and extract desired data
# ----------------------------------------------------------------------------

var='TEMP' # variable of interest
# call ssp245 files / filepaths, use glob.glob & * for pattern matching since files have slightly different names
# using glob because the dates for some files are 2035-2070 and others are 2035-2069 & this is easier than defining each separately
nums=["01","02","03","04","05","06","07","08","09","10"] # ensemble member numbers
arise_files=[]
arisetime=[]
for i in range(len(nums)):
    filename="b.e21.BW.f09_g17.SSP245-TSMLT-GAUSS-DEFAULT.0"+nums[i]+".pop.h."+var+".*.nc"
    files_arise=glob.glob(arisebase+filestr+nums[i]+'/'+str2+filename)
    print(files_arise)
    temp_data_arise=[]
    for x in range(len(files_arise)):
        f=files_arise[x]
        dsarise=xr.open_dataset(f)
        temp_arise=dsarise[var]
        temp_data_arise.append(temp_arise)

    temp_thismem=xr.concat(temp_data_arise,dim='time')
    arisetime.append(temp_thismem)
arise_all=xr.concat(arisetime,dim='member')
# for temp, this was an 88 GB file, so you should save it to scratch: definitely save a file for future reference bc this takes an ETERNITY to run

path_to_your_scratch='/glade/derecho/scratch/smagahey/geofish/'
# BE CAREFUL: scratch storage is temporary. 180 days?
arise_all.to_netcdf(path_to_your_scratch+'b.e21.BW.f09_g17.SSP245-TSMLT-GAUSS-DEFAULT.'+var+'.allmems.nc')


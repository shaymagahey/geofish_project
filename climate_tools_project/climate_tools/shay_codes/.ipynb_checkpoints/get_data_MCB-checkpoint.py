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

mcbbase="/glade/campaign/cgd/projects/cchen/MCB/"
mcb_dirs="b.e21.BSSP245smbb.f09_g17.MCB-050PCT.0"
#mcbstr2="ocn/proc/tseries/month_1/"
mcbstr2='atm/proc/tseries/month_1/'

# ---------------------------------------------------------------------------
# loop through each member and extract desired data
# ----------------------------------------------------------------------------



mcbnums=["01","02","03","04","05","06","07","09","10"]
# run 08 is missing so exclude that
mcb=[]
var='TREFHT'
for i in range(len(mcbnums)):
    #filename1='b.e21.BWSSP245cmip6.f09_g17.CMIP6-SSP2-4.5-WACCM.0'+nums[i]+'.pop.h.TEMP.201501-206412.nc'
    #files_arise=glob.glob(arisebase+filestr+nums[i]+'/'+str2+filename)
    mcb_file1="b.e21.BSSP245smbb.f09_g17.MCB-050PCT.0"+mcbnums[i]+".cam.h0."+var+".203501-206912.nc"
    mcbfiles=mcbbase+mcb_dirs+mcbnums[i]+'/'+mcbstr2+mcb_file1
    #strfiles2=ssp245base+ssp245dirs+nums[i]+'/'+mcbstr2+ssp_file2
    print(mcbfiles)
    #print(strfiles2)
    dsmcb=xr.open_dataset(mcbfiles)
    # for some reason this doesn't want to open, issue with time format- fine when I run it on jupyter notebook in composite_vars_lineplot so gonna stick w that
    #ds2=xr.open_dataset(strfiles2)
    tempMCB=dsmcb[var]
    #temp2=ds2['TEMP']
    mcb.append(tempMCB)


path_to_your_scratch='/glade/derecho/scratch/smagahey/geofish/'
# BE CAREFUL: scratch storage is temporary. 180 days?
MCB=xr.concat(mcb,dim='member')
MCB.to_netcdf(path_to_your_scratch+'b.e21.BSSP245smbb.f09_g17.MCB-050PCT.'+var+'.allmems.203501-206912.nc')


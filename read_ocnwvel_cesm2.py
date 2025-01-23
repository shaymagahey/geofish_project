# Read in ocean vertical velocity for CESM2 large ensemble

import os
from tqdm import tqdm
import cftime
import xarray as xr
import numpy as np
import pickle

# Define everything as a function
def read_ocnwvel_cesm2(regbox,maxd,basedir_processed_MMLEA,outfiledir):
            
        # List all files in directories associated with each model
        f=os.listdir(basedir_processed_MMLEA+'/ocn/proc/tseries/month_1/WVEL/')
                              
        sst=[]
        member=[]      
            
        # Get files for each ensemble member
        files=[h for h in f if "BHIST" in h and "smbb" in h]
        for hf in files:
            #print(hf)           
            txt=hf.split(".")
        
            # Get portion of filename corresponding to the ensemble member number
            mem=txt[4]+'.'+txt[5]
            #print(mem)

            member.append(mem)
            
        # Now get all unique ensemble members
        mems=list(set(member))
        mems=mems[0:10]
    
        # Loop over all files for a given member and a given scenario
        for thismem in mems:
            print(thismem)           
            
            f=os.listdir(basedir_processed_MMLEA+'/ocn/proc/tseries/month_1/WVEL/')
                
            # Pick out the files that go with this member
            # note: this should extract both the historical and SSP portion
            hmem=[h for h in f if thismem in h]
            print("Member files: ")
            print(hmem)
                
            for hm in hmem:  
                print(hm)
                
                # READ IN DATA
                mytos=xr.open_dataset(basedir_processed_MMLEA+'/ocn/proc/tseries/month_1/WVEL/'+hm).WVEL.squeeze()
                print(mytos)

                # Read in specified region
                if hm == hmem[0]:
                    # make lat/lon region mask
                    mask_lon = (mytos.TLONG >= regbox[2]) & (mytos.TLONG <= regbox[3])
                    mask_lat = (mytos.TLAT >= regbox[0]) & (mytos.TLAT <= regbox[1])
                    # make depth mask
                    mask_z = (mytos.z_w_top <= maxd*100)
                    # Store member id for later
                    txt=hm.split(".")   
                    print(txt[4]+'.'+txt[5])
                    member.append(txt[4]+'.'+txt[5])
                
                    hsst=mytos.where(mask_lon & mask_lat & mask_z, drop=True).squeeze()
                else:
                    tmpvar=mytos.where(mask_lon & mask_lat & mask_z, drop=True).squeeze()
                    hsst=xr.concat([hsst,tmpvar], dim="time")

            # Add concatenated ensemble-member time series to list
            sst.append(hsst)
            #print(hsst)
                
        if len(sst) > 0:             
            # Make xarray DataArrays if data actually exists
            ens_sst=xr.concat(sst,dim='member')
            # Add member information as a coordinate
            print(ens_sst)
            ens_sst=ens_sst.assign_coords({"member": mems})
                
            # Convert calendars
            resampled = ens_sst.resample(time="MS").mean()
            ens_sst['time']=resampled.indexes['time'].to_datetimeindex()    
                            
        # Save data in netCDF file for use later
        outfile=outfiledir+'ocnwvel_0-'+str(maxd)+'m_'+str(regbox[0])+'-'+str(regbox[1])+'N_'+str(regbox[2])+'-'+str(regbox[3])+'E_cesm2_mems1-9.nc'
        print(outfile)

        ens_sst.to_netcdf(path=outfile)
 
    



import cftime
import xarray as xr
import numpy as np
import pandas as pd
import glob
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import time
import numpy.ma as ma

def fb_evolution_composites(tos,fb,regbox,ninobox,times,strt,fin,strtstr,endstr,yrs):
    # composites for terms of ML HB 
    # returned values a bit off
    '''
    shay magahey ucsb
    03/06/2024
    function to get the hovmoller style data: event evolution composites
    NOT SST composites: this is for data other than SST. See basic_composites for SST
    tos: sst data
    fb: array of data you want to composite: wind, velocities, thermocline feedback, etc
    regbox: overall AOI
    ninobox: nino region for compositing, likely nino3.4
    times: times of interest
    strt,fin: start and finish years as integers (i.e. 2070,2100)
    strtstr,endstr: strings of start and end dates (i.e. '2070-01','2100-01')
    yrs: array of years as strings (annoying to create, not sure about a better way)
    returns composites with monthly evolution: December prior to event peak to december after event peak
    
    #4/15: La Nina temp tendency is all positive, which seems very wrong
    
    5/22: Evaluated this to see if it was causing my problems but unless the SST std dev threshold is wrong, it seems right
    '''

    #--------------------------------------------------
    # Use sst to find when ENSO occurs
    #--------------------------------------------------
    ens_sst=tos.sel(lat=slice(regbox[0],regbox[1]),lon=slice(regbox[2],regbox[3]),time=slice(times[0],times[1]))
    ens_n34=tos.sel(lat=slice(ninobox[0],ninobox[1]),lon=slice(ninobox[2],ninobox[3]),time=slice(times[0],times[1]))
        
    # Calculate NINO3.4 regional average
    ens_n34=ens_n34.mean(dim="lat").mean(dim="lon").squeeze()
                
    # Detrend NINO3.4 by removing the ensemble mean
    ens_n34=ens_n34-ens_n34.mean('member')
        
    # Remove climatology
    clim=ens_n34.groupby('time.month').mean()
    ens_n34=ens_n34.groupby('time.month')-clim  

    clim=ens_sst.groupby('time.month').mean()
    ens_sst=ens_sst.groupby('time.month')-clim  

    # Calculate DJF averages
    tmpdjf=ens_n34 #.resample(time='QS-DEC').mean(dim="time")
    tmpdjf=tmpdjf.where(tmpdjf.time.dt.month == 1,drop="True") # n34 sst
    ens_n34_djf=tmpdjf
    
    tmpdjf1=ens_sst #.resample(time='QS-DEC').mean(dim="time")
    tmpdjf1=tmpdjf1.where(tmpdjf1.time.dt.month == 1,drop="True") # all sst
    ens_sst_djf=tmpdjf1 # all jan SSTs   
    # tmpdjf.where isolates January, drops all other months)
    
    # Identify El Nino, La Nina years
    tmpn34std=ens_n34_djf.std('time').squeeze()  # standard dev # is mean('member') causing issues?
    msk_en=ens_n34_djf > tmpn34std # mask: where january values are greater than the standard deviation
    en_evt=ens_sst_djf.where(msk_en, drop=True).squeeze() # apply mas

    msk_ln=ens_n34_djf < -1*tmpn34std 
    ln_evt=ens_sst_djf.where(msk_ln, drop=True).squeeze() # la nina mask

    #print("msk_en=",msk_en)
    #-----------------------------------------------
    # Composites, isolate 12 months prior and after peak of ENSO event
    #-----------------------------------------------

    yrrange=np.arange(strt,fin,1)

    enyrs_per=[]

    # this loop fills in non-ENSO years with nan to maintain size of arrays

    for i in range(len(en_evt.member)):
        A=msk_en[i,:]
        fut=xr.where(A[0:30],yrrange,np.nan)
        enyrs_per.append(fut)
    ninoyrs_mem=np.stack(enyrs_per,axis=0)

    lnyrs_per=[]
    for i in range(len(ln_evt.member)):
        B=msk_ln[i,:]
        futln=xr.where(B[0:30],yrrange,np.nan)
        lnyrs_per.append(futln) 
    ninayrs_mem=np.stack(lnyrs_per,axis=0)


    # convert things to datetime because cftime is moderately useless

    time = pd.date_range(start=strtstr, periods=30, freq='AS')
    time_coord_np = np.array(time)
    yrs=yrs.rename({'dim_0':'time'})
    # Assign the time coordinate to the data array
    yrs['time'] = ('time', time_coord_np)
    yrs['time'] = np.array(yrs['time'].values, dtype='datetime64')
    dts=pd.date_range(start=strtstr,end=endstr,freq='MS')
    #print(dts)
    dts=dts[0:360]

    memEN_fb=[]
    memEN_sst=[]
    mems=np.array([0,2,3,4,5,6,7,8,10,11,12,13,14]) # this is for E3SM bc there are E3SM members missing
    for m in mems:
        thismem=xr.DataArray(ninoyrs_mem[m,:]).rename({'dim_0':'time'}) # set of yrs for this member
        thisyrsen=yrs.where(~thismem.isnull(),drop=True) # drop nans, not isnull() keeps where there are actual values
        varEN=fb[m,:] # var of interest, this member. There is no anom calculation
        sstEN=tos.isel(member=m).sel(time=slice(times[0],times[1]))
        varEN['time']=dts # change time
        varEN=varEN.convert_calendar("proleptic_gregorian",use_cftime=False) # convert time
        #sstEN['time']=dts # change time
        #sstEN=sstEN.convert_calendar("proleptic_gregorian",use_cftime=False)
        monthsEN=[]
        #sstENmonth=[]
        #rangeyrs=np.arange(1,len(thisyrs),1)
        if '1879' or '2099' in thisyrsen:
            for s in range(1,len(thisyrsen)-1): 
                #print('thisyrsen=',thisyrsen[s])
                start=np.array(thisyrsen[s].values,dtype='datetime64[M]')-np.timedelta64(24,'M')
                end=start+np.timedelta64(48,'M')
                var1=varEN.sel(time=slice(start,end)).isel(time=slice(0, 48)) # select 24 month period around peak to isolate
                monthsEN.append(var1) # append the 24 month periods
        else:
            for s in range(1,len(thisyrsen)): 
                #print('thisyrsen=',thisyrsen[s])
                start=np.array(thisyrsen[s].values,dtype='datetime64[M]')-np.timedelta64(24,'M')
                end=start+np.timedelta64(48,'M')
                var1=varEN.sel(time=slice(start,end)).isel(time=slice(0, 48)) # select 24 month period around peak to isolate
                monthsEN.append(var1) # append the 24 month periods
                
        

        # this enumerate loop is the key to getting xr.concat to stack correctly
        for i,var in enumerate(monthsEN):
            var['time'] = np.arange(48)  # Assign a consistent time coordinate
            monthsEN[i] = var
        '''
        for i,sst in enumerate(sstENmonth):
            sst['time']=np.arange(24)
            sstENmonth[i]=sst
        '''
        events_fb_en=xr.concat(monthsEN, dim='event')

        meaneventsEN_fb=events_fb_en.mean('event')

        memEN_fb.append(meaneventsEN_fb) # append for each ensemble member


    monthsmemsEN_fb=xr.concat(memEN_fb,dim='member')


    
    # does the same as the above loop but for la nina
    memLN_fb=[]
    for m in mems:

        thismem=xr.DataArray(ninayrs_mem[m,:]).rename({'dim_0':'time'}) # set of yrs for this member
        thisyrsln=yrs.where(~thismem.isnull(),drop=True) # drop nans, not isnull() keeps where there are actual values
        varLN=fb[m,:] # var of interest, this member
        #sstLN=tos.isel(member=m).sel(time=slice(times[0],times[1]))
        varLN['time']=dts # change time
        varLN=varLN.convert_calendar("proleptic_gregorian",use_cftime=False) # convert time
        #sstLN['time']=dts # change time
        #sstLN=sstLN.convert_calendar("proleptic_gregorian",use_cftime=False)
        monthsLN=[]
        #sstLNmonth=[]
        #print(thisyrsln)
        for s in range(len(thisyrsln)):
            #print('normal')
            #print("peak=",thisyrsln[s].values)
            start=np.array(thisyrsln[s].values,dtype='datetime64[M]')-np.timedelta64(24,'M')
            end=start+np.timedelta64(48,'M')
            var0=varLN.sel(time=slice(start,end)).isel(time=slice(0, 48)) # select 24 month period around peak to isolate
            monthsLN.append(var0)
                
        #print(monthsLN)       
        #print("months la nina length=",len(monthsLN))
        #print('monthsLN=',monthsLN)
        for i,var in enumerate(monthsLN):
            #print('i=',i)
            #print("var=",var)
            if len(var['time']) < 48:
                # Create an array of length 48 filled with NaNs
                new_time = xr.DataArray(np.arange(48), dims=['time'])
                new_data = xr.DataArray(np.full(48, np.nan), dims=['time'], coords={'time': new_time})

                # Reindex var to match the new time dimension and fill with NaNs where necessary
                var = var.reindex(time=new_time, fill_value=np.nan)
                monthsLN[i] = var
            else:
                # Ensure the time coordinate has a consistent length of 48
                var['time'] = np.arange(48)  # Assign a consistent time coordinate
                monthsLN[i] = var

        #print('final monthsLN=',monthsLN)
        events_fb_ln=xr.concat(monthsLN, dim='event')
        #events_sst_ln=xr.concat(sstLNmonth, dim='event')
        meaneventsLN_fb=events_fb_ln.mean('event')
        #meaneventsEN_sst=events_sst_ln.mean('event')
        memLN_fb.append(meaneventsLN_fb) # append for each ensemble member
        #memEN_sst.append(meaneventsEN_sst)

    monthsmemsLN_fb=xr.concat(memLN_fb,dim='member',coords='minimal')
    monthsmemsLN_fb=monthsmemsLN_fb.assign_coords({'time':np.arange(-24,24,1)})
    monthsmemsEN_fb=monthsmemsEN_fb.assign_coords({'time':np.arange(-24,24,1)})
    #monthsmemsEN_sst=xr.concat(memEN_sst,dim='member')
    '''
        for i,sst in enumerate(sstLNmonth):
            sst['time']=np.arange(24)
            sstLNmonth[i]=sst
    '''


    return monthsmemsEN_fb,monthsmemsLN_fb
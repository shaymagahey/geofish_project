<<<<<<< HEAD

=======
# Shay Magahey UCSB 2025
# geofish
# bunch of codes for ENSO composites
>>>>>>> 12f1e3d (lots of functional codes, see most important ones in figs_for_paper)
import cftime
import xarray as xr
import numpy as np
import pandas as pd
import glob
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import time
import numpy.ma as ma

<<<<<<< HEAD
def basic_composite(tos,regbox,ninobox,times,strt,fin,strtstr,endstr,yrs):
    '''
    shay magahey UCSB
    03/06/2024
    identifies el nino years and averages over those times, calculates composites based on htat
    tos: SST variable
    regbox: total region to consider
    ninobox: region for compositing, usually n34
    times: string with times of interest
    strt,fin: start and end times as integers (ie 2070,2100)
    strtstr,endstr: start and end times as strings with month only
    yrs: array with year strings
    returns ninocomp,ninacomp: el nino and la nina composites over regbox for each member (mem x lat x lon)
    '''
    
    ens_sst=tos.sel(lat=slice(regbox[0],regbox[1]),lon=slice(regbox[2],regbox[3]),time=slice(times[0],times[1]))
    ens_n34=tos.sel(lat=slice(ninobox[0],ninobox[1]),lon=slice(ninobox[2],ninobox[3]),time=slice(times[0],times[1]))
        
    # Calculate NINO3.4 regional average
    ens_n34=ens_n34.mean(dim="lat").mean(dim="lon").squeeze()
                
    # Detrend NINO3.4 by removing the ensemble mean
    ens_n34=ens_n34-ens_n34.mean('member')
        
    # Remove climatology
=======
# 2/14/25 Deleted all the old functions because they were chaotic and difficult
# including two new functions that are more streamlined
# first selects EN/LN years. The second then uses that output to composite ENSO events around the peak
# you can use any variable in the second function since the first function uses SST to get years

def select_events(tos,n34,regbox,strt,fin,timespi):
    # --------------------------------------------
    # Shay Magahey UCSB updated 2/14/25 for geofish project
    # tos= SST, detrended but not anomaly
    # n34 =  nino region
    # regbox= region to isolate over so you're not computing over whole globe. generally -40,40,90,300
    # strt: start year as integer
    # fin: end year as integer
    # timespi: list with strings of start/end year and month ie ['2035-01','2070-01']
    # returns the El Nino/La NIna years for each member (member by year)
    #--------------------------------------------------

    # isolate time period and nino region
    ens_n34=tos.sel(lat=slice(n34[0],n34[1]),lon=slice(n34[2],n34[3]),time=slice(timespi[0],timespi[1]))
    # isolate time period and overall region (i.e. if you were to make a map, you need mroe than n34)
    ens_sst=tos.sel(lat=slice(regbox[0],regbox[1]),lon=slice(regbox[2],regbox[3]),time=slice(timespi[0],timespi[1]))

    # calculate anomalies
    
>>>>>>> 12f1e3d (lots of functional codes, see most important ones in figs_for_paper)
    clim=ens_n34.groupby('time.month').mean()
    ens_n34=ens_n34.groupby('time.month')-clim  

    clim=ens_sst.groupby('time.month').mean()
<<<<<<< HEAD
    ens_sst=ens_sst.groupby('time.month')-clim  

    # Calculate DJF averages
    tmpdjf=ens_n34 #.resample(time='QS-DEC').mean(dim="time")
    tmpdjf=tmpdjf.where(tmpdjf.time.dt.month == 1,drop="True") # n34 sst
    ens_n34_djf=tmpdjf
    
    tmpdjf1=ens_sst #.resample(time='QS-DEC').mean(dim="time")
    tmpdjf1=tmpdjf1.where(tmpdjf1.time.dt.month == 1,drop="True") # all sst
    ens_sst_djf=tmpdjf1   
    
    # Identify El Nino, La Nina years
    tmpn34std=ens_n34_djf.std('time').mean('member').squeeze() 
    msk_en=ens_n34_djf > tmpn34std
=======
    ens_sst=ens_sst.groupby('time.month')-clim

    # Isolate quarterly average SSTs, drop all non-DJF quarters. Apply to n34
    tmpdjf=ens_n34.resample(time='QS-DEC').mean(dim="time")
    tmpdjf=tmpdjf.where(tmpdjf.time.dt.month == 12,drop="True") # n34 sst
    ens_n34_djf=tmpdjf
    
    # Isolate quarterly average SSTs, drop all non-DJF quarters. Apply to whole region
    tmpdjf1=ens_sst.resample(time='QS-DEC').mean(dim="time")
    tmpdjf1=tmpdjf1.where(tmpdjf1.time.dt.month == 12,drop="True") # all sst
    ens_sst_djf=tmpdjf1

    # Calculate standard deviation across members. Isolate what years have DJF SSTA greater than 1SD (El Nino) or less than -1SD (la nina)
    tmpn34std=ens_n34_djf.std('time').mean('member').squeeze() 
    msk_en=ens_n34_djf > 1*tmpn34std
>>>>>>> 12f1e3d (lots of functional codes, see most important ones in figs_for_paper)
    en_evt=ens_sst_djf.where(msk_en, drop=True).squeeze()

    msk_ln=ens_n34_djf < -1*tmpn34std
    ln_evt=ens_sst_djf.where(msk_ln, drop=True).squeeze()

    yrrange=np.arange(strt,fin,1)
<<<<<<< HEAD



    enyrs_per=[]

    for i in range(0,16):
        A=msk_en[i,:]
        #print(A)
        fut=ma.masked_array(yrrange,mask=~A[0:30],fill_value=-99999)
        #m=A[0:30]
        #fut=xr.where(futyrs!=np.nan,futyrs,np.nan)
        #print(fut)
        fut=fut.filled(-99999999)
        enyrs_per.append(fut)
     # this is giving the nino years!!  
    ninoyrs_mem=np.stack(enyrs_per,axis=0)
    ninoyrs_mem=np.where(ninoyrs_mem!=-99999999,ninoyrs_mem,np.nan)

    lnyrs_per=[]
    for i in range(0,16):
        B=msk_ln[i,:]
        #print(A)
        futln=ma.masked_array(yrrange,mask=~B[0:30],fill_value=-99999)
        #m=A[0:30]
        #fut=xr.where(futyrs!=np.nan,futyrs,np.nan)
        #print(fut)
        futln.astype(int)
        futln=futln.filled(-99999999)
        lnyrs_per.append(futln)
     # this is giving the nino years!!  
    ninayrs_mem=np.stack(lnyrs_per,axis=0)
    ninayrs_mem=np.where(ninayrs_mem!=-99999999,ninayrs_mem,np.nan)

    # convert things to datetime because cftime is moderately useless
    # next want to just get SSTs for years that are el nino/la nina

    
    time = pd.date_range(start=strtstr, periods=30, freq='AS')
    time_coord_np = np.array(time)
    yrs=yrs.rename({'dim_0':'time'})
    # Assign the time coordinate to the data array
    yrs['time'] = ('time', time_coord_np)
    yrs['time'] = np.array(yrs['time'].values, dtype='datetime64')
    dts=pd.date_range(start=strtstr,end=endstr,freq='MS')
    #sst['time']=dts

    mems=np.array([0,1,2,3,4,5,6,7,8,10,11,12,13,14,15])
    enlist=[]
    for m in mems:
        print('member=',m)
        thismem=xr.DataArray(ninoyrs_mem[m,:]).rename({'dim_0':'time'}) # set of yrs for this member
        thisyrsen=yrs.where(~thismem.isnull(),drop=True) # el nino yrs
        sstEN=ens_sst[m,:,:,:] # 361x10x160
        #fill_value = -999
        #arr_filled=thisyrs.where(~thisyrs.isnull(), fill_value)
        sstEN['time']=dts
        sstEN=sstEN.convert_calendar("proleptic_gregorian",use_cftime=False)
        #print(thisyrsen)
        #print(sstEN.time)
        sstENyrs=sstEN.sel(time=thisyrsen).mean('time')
        enlist.append(sstENyrs)
    ninocomp=xr.concat(enlist,dim='member')
    # ERROR: not all index values found in time: print time: probably what you were doung yesterday w format
    
    lnlist=[]
    for m in mems:
        print('member=',m)
        thismem=xr.DataArray(ninayrs_mem[m,:]).rename({'dim_0':'time'}) # set of yrs for this member
        thisyrsln=yrs.where(~thismem.isnull(),drop=True) # el nino yrs
        sstLN=ens_sst[m,:,:,:] # 361x10x160
        #fill_value = -999
        #arr_filled=thisyrs.where(~thisyrs.isnull(), fill_value)
        sstLN['time']=dts
        sstLN=sstLN.convert_calendar("proleptic_gregorian",use_cftime=False)
        sstLNyrs=sstLN.sel(time=thisyrsln).mean('time')
        lnlist.append(sstLNyrs)
    ninacomp=xr.concat(lnlist,dim='member')
    return ninocomp,ninacomp


def composite_anyvar(tos,anyvar,regbox,ninobox,times,strt,fin,strtstr,endstr,yrs):
    '''
    shay magahey UCSB
    03/06/2024
    identifies el nino years and averages over those times, calculates composites based on htat
    tos: SST variable
    anyvar: variable to be composited based on nino yrs. should alrady be detrended
    regbox: total region to consider
    ninobox: region for compositing, usually n34
    times: string with times of interest
    strt,fin: start and end times as integers (ie 2070,2100)
    strtstr,endstr: start and end times as strings with month only
    yrs: array with year strings
    returns ninocomp,ninacomp: el nino and la nina composites over regbox for each member (mem x lat x lon)
    '''
    
    ens_sst=tos.sel(lat=slice(regbox[0],regbox[1]),lon=slice(regbox[2],regbox[3]),time=slice(times[0],times[1]))
    ens_n34=tos.sel(lat=slice(ninobox[0],ninobox[1]),lon=slice(ninobox[2],ninobox[3]),time=slice(times[0],times[1]))

    anyvar=anyvar.sel(lat=slice(regbox[0],regbox[1]),lon=slice(regbox[2],regbox[3]),time=slice(times[0],times[1]))
    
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
    ens_sst_djf=tmpdjf1   
    
    # Identify El Nino, La Nina years
    tmpn34std=ens_n34_djf.std('time').mean('member').squeeze() 
    msk_en=ens_n34_djf > tmpn34std
    en_evt=ens_sst_djf.where(msk_en, drop=True).squeeze()

    msk_ln=ens_n34_djf < -1*tmpn34std
    ln_evt=ens_sst_djf.where(msk_ln, drop=True).squeeze()

    yrrange=np.arange(strt,fin,1)

    enyrs_per=[]

    for i in range(0,16):
        A=msk_en[i,:]
        #print(A)
        fut=ma.masked_array(yrrange,mask=~A[0:30],fill_value=-99999)
        #m=A[0:30]
        #fut=xr.where(futyrs!=np.nan,futyrs,np.nan)
        #print(fut)
        fut=fut.filled(-99999999)
        enyrs_per.append(fut)
     # this is giving the nino years!!  
    ninoyrs_mem=np.stack(enyrs_per,axis=0)
    ninoyrs_mem=np.where(ninoyrs_mem!=-99999999,ninoyrs_mem,np.nan)

    lnyrs_per=[]
    for i in range(0,16):
        B=msk_ln[i,:]
        #print(A)
        futln=ma.masked_array(yrrange,mask=~B[0:30],fill_value=-99999)
        #m=A[0:30]
        #fut=xr.where(futyrs!=np.nan,futyrs,np.nan)
        #print(fut)
        futln.astype(int)
        futln=futln.filled(-99999999)
        lnyrs_per.append(futln)
     # this is giving the nino years!!  
    ninayrs_mem=np.stack(lnyrs_per,axis=0)
    ninayrs_mem=np.where(ninayrs_mem!=-99999999,ninayrs_mem,np.nan)

    # convert things to datetime because cftime is moderately useless
    # next want to just get SSTs for years that are el nino/la nina

    
    time = pd.date_range(start=strtstr, periods=30, freq='AS')
    time_coord_np = np.array(time)
    yrs=yrs.rename({'dim_0':'time'})
    # Assign the time coordinate to the data array
    yrs['time'] = ('time', time_coord_np)
    yrs['time'] = np.array(yrs['time'].values, dtype='datetime64')
    dts=pd.date_range(start=strtstr,end=endstr,freq='MS')
    #sst['time']=dts

    mems=np.array([0,1,2,3,4,5,6,7,8,10,11,12,13,14,15])
    enlist=[]
    for m in mems:
        print('member=',m)
        thismem=xr.DataArray(ninoyrs_mem[m,:]).rename({'dim_0':'time'}) # set of yrs for this member
        thisyrsen=yrs.where(~thismem.isnull(),drop=True) # el nino yrs
        sstEN=anyvar[m,:,:,:] # 361x10x160
        #fill_value = -999
        #arr_filled=thisyrs.where(~thisyrs.isnull(), fill_value)
        sstEN['time']=dts
        sstEN=sstEN.convert_calendar("proleptic_gregorian",use_cftime=False)
        #print(thisyrsen)
        #print(sstEN.time)
        sstENyrs=sstEN.sel(time=thisyrsen).mean('time')
        enlist.append(sstENyrs)
    ninoany=xr.concat(enlist,dim='member')
    # ERROR: not all index values found in time: print time: probably what you were doung yesterday w format
    
    lnlist=[]
    for m in mems:
        print('member=',m)
        thismem=xr.DataArray(ninayrs_mem[m,:]).rename({'dim_0':'time'}) # set of yrs for this member
        thisyrsln=yrs.where(~thismem.isnull(),drop=True) # el nino yrs
        sstLN=anyvar[m,:,:,:] # 361x10x160
        
        sstLN['time']=dts
        sstLN=sstLN.convert_calendar("proleptic_gregorian",use_cftime=False)
        sstLNyrs=sstLN.sel(time=thisyrsln).mean('time')
        lnlist.append(sstLNyrs)
    ninaany=xr.concat(lnlist,dim='member')
    return ninoany,ninaany


def evolution_composites(tos,anyvar,nens,regbox,ninobox,times,strt,fin,strtstr,endstr,yrs):
    '''
    shay magahey ucsb
    03/06/2024
    function to get the hovmoller style data: event evolution composites
    tos: sst data
    nens: ensemble member size
    regbox: overall AOI
    ninobox: nino region for compositing (n34 probs)
    times: times of interest
    strt,fin: start and finish years as integers
    strtstr,endstr: strings of start and end dates
    yrs: array of years as strings
    returns composites with monthly evolution
    
    '''

    ens_sst=tos.sel(lat=slice(regbox[0],regbox[1]),lon=slice(regbox[2],regbox[3]),time=slice(times[0],times[1]))
    ens_n34=tos.sel(lat=slice(ninobox[0],ninobox[1]),lon=slice(ninobox[2],ninobox[3]),time=slice(times[0],times[1]))
    
    ens_var=anyvar.sel(lat=slice(regbox[0],regbox[1]),lon=slice(regbox[2],regbox[3]),time=slice(times[0],times[1]))
=======
    enyrs_per=[]
    # Filter out nans/fill values
    
    # for each member, consider which years have Nino/nina. Replace non ENSO years with NaN, ENSO years have year value
    for i in range(len(en_evt.member)):
        A=msk_en.isel(member=i).mean('lat').mean('lon')
        fut=xr.where(A[0:len(yrrange)],yrrange,np.nan)
        enyrs_per.append(fut)
    ninoyrs_mem=np.stack(enyrs_per,axis=0)
    ninoyrs_mem=xr.DataArray(ninoyrs_mem).rename({'dim_0':'member','dim_1':'time'})
    lnyrs_per=[]
    for i in range(len(ln_evt.member)):
        B=msk_ln.isel(member=i).mean('lat').mean('lon')
        futln=xr.where(B[0:len(yrrange)],yrrange,np.nan)
        lnyrs_per.append(futln) 
    ninayrs_mem=np.stack(lnyrs_per,axis=0)
    ninayrs_mem=xr.DataArray(ninayrs_mem).rename({'dim_0':'member','dim_1':'time'})

    # output is member x year
    return(ninoyrs_mem,ninayrs_mem)

def var_composites(data,yrs,ninoyrs_mem,ninayrs_mem,nmonths):
    #----------------------------------------------
    # data = variable of interest to composite. SST, wind, DIC, salinity, whatever
    # yrs: integer array of the years that correspond to the time of data
    # ninoyrs_mem: ninoyrs as returned by select_events
    # ninayrs_mem: ninayrs as returned by select_events
    # nmonths: number of months to calculate composite over. Ideally 24 or 48
    # returns EN composite, LN composite with member, time, lat, lon
    # ---------------------------------------------------
    memEN_fb=[]

    # get anomaly of input data. data should be detrended but not anomaly
    tosa=data.groupby('time.month') - data.groupby('time.month').mean()
    # loop through members, ID nino yrs for this member, drop nan years
    for m in range(len(data.member)):
        thismem=xr.DataArray(ninoyrs_mem[m,:]) #.rename({'dim_0':'time'}) # set of yrs for this member
        thisyrsen=yrs.where(~thismem.isnull(),drop=True) # drop nans, not isnull() keeps where there are actual values
        varEN=tosa.isel(member=m) # var of interest, this member
        #varEN['time']=dts # change time
        varEN=varEN.convert_calendar("proleptic_gregorian",use_cftime=False) # convert time
        monthsEN=[]
        # loop through events for this member
        for s in range(1,len(thisyrsen)): 
            #print('thisyrsen=',thisyrsen[s])
            precmonths=nmonths/2 # months before en peak
            # Nino peak= thisyrsen[s], then subtract nmonths/2 for preceding period
            start=np.array(thisyrsen[s].values,dtype='datetime64[M]')-np.timedelta64(int(precmonths),'M')
            #print('start=',start)
            end=start+np.timedelta64(nmonths,'M')
            #print('end=',end)
            var1=varEN.sel(time=slice(start,end)).isel(time=slice(0, nmonths)) 
            monthsEN.append(var1) # append the 24 month periods
            # appends each event for this member # append the 24 month periods
            # appends each event for this member
            #print(var1) # append the 24 month periods
            # appends each event for this member

        # this enumerate loop is the key to getting xr.concat to stack correctly
        for i,var in enumerate(monthsEN):
            var['time'] = np.arange(nmonths)  # Assign a consistent time coordinate
            monthsEN[i] = var

        # concatenate each event for this member
        events_fb_en=xr.concat(monthsEN, dim='event')
        # average events per member to get averate strength/evolution
        meaneventsEN_fb=events_fb_en.mean('event')
        # append event average per member
        memEN_fb.append(meaneventsEN_fb) # append for each ensemble member

    # add along ensemble members, event average evolution per member
    monthsmemsEN_fb=xr.concat(memEN_fb,dim='member',coords='minimal')


    
    # does the same as the above loop but for la nina
    memLN_fb=[]
    for m in range(len(data.member)):

        thismem=xr.DataArray(ninayrs_mem[m,:]) #.rename({'dim_0':'time'}) # set of yrs for this member
        thisyrsln=yrs.where(~thismem.isnull(),drop=True) # drop nans, not isnull() keeps where there are actual values
        varLN=tosa.isel(member=m) # var of interest, this member
        #varLN['time']=dts # change time
        varLN=varLN.convert_calendar("proleptic_gregorian",use_cftime=False) # convert time
        monthsLN=[]
        for s in range(len(thisyrsln)):
            precmonths=nmonths/2
            start=np.array(thisyrsln[s].values,dtype='datetime64[M]')-np.timedelta64(int(precmonths),'M')
            end=start+np.timedelta64(nmonths,'M')
            var0=varLN.sel(time=slice(start,end)).isel(time=slice(0, nmonths)) # select 24 month period around peak to isolate
            monthsLN.append(var0)
                
        for i,var in enumerate(monthsLN):
            if len(var['time']) < nmonths:
                # Create an array of length 48 filled with NaNs
                new_time = xr.DataArray(np.arange(nmonths), dims=['time'])
                new_data = xr.DataArray(np.full(nmonths, np.nan), dims=['time'], coords={'time': new_time})

                # Reindex var to match the new time dimension and fill with NaNs where necessary
                var = var.reindex(time=new_time, fill_value=np.nan)
                monthsLN[i] = var
            else:
                # Ensure the time coordinate has a consistent length of 48
                var['time'] = np.arange(nmonths)  # Assign a consistent time coordinate
                monthsLN[i] = var


        events_fb_ln=xr.concat(monthsLN, dim='event')
        meaneventsLN_fb=events_fb_ln.mean('event')
        memLN_fb.append(meaneventsLN_fb) # append for each ensemble member

    monthsmemsLN_fb=xr.concat(memLN_fb,dim='member',coords='minimal')
    monthsmemsLN_fb=monthsmemsLN_fb.assign_coords({'time':np.arange(int(-1*nmonths/2),int(nmonths/2),1)})
    monthsmemsEN_fb=monthsmemsEN_fb.assign_coords({'time':np.arange(int(-1*nmonths/2),int(nmonths/2),1)})
    #monthsmemsEN_sst=xr.concat(memEN_sst,dim='member')

    return monthsmemsEN_fb,monthsmemsLN_fb

# also: function for basic DJF map composites

def get_masks(tos,regbox,n34,times):
    ens_sst=tos.sel(lat=slice(regbox[0],regbox[1]),lon=slice(regbox[2],regbox[3]),time=slice(times[0],times[1]))
    ens_n34=tos.sel(lat=slice(n34[0],n34[1]),lon=slice(n34[2],n34[3]),time=slice(times[0],times[1]))
>>>>>>> 12f1e3d (lots of functional codes, see most important ones in figs_for_paper)
        
    # Calculate NINO3.4 regional average
    ens_n34=ens_n34.mean(dim="lat").mean(dim="lon").squeeze()
                
    # Detrend NINO3.4 by removing the ensemble mean
    ens_n34=ens_n34-ens_n34.mean('member')
        
    # Remove climatology
    clim=ens_n34.groupby('time.month').mean()
    ens_n34=ens_n34.groupby('time.month')-clim  
<<<<<<< HEAD

    clim=ens_sst.groupby('time.month').mean()
    ens_sst=ens_sst.groupby('time.month')-clim  

    clim=ens_var.groupby('time.month').mean()
    ens_var=ens_var.groupby('time.month')-clim  

    # Calculate DJF averages
    tmpdjf=ens_n34 #.resample(time='QS-DEC').mean(dim="time")
    tmpdjf=tmpdjf.where(tmpdjf.time.dt.month == 1,drop="True") # n34 sst # THIS IS JUST January??
    # tmpdjf = tmpdjf.assign_coords(season=("time", tmpdjf['time'].dt.season))
    # tmpdjf=tmpdjf.where(tmpdjf.groupby('time.season').mean().season == 'DJF',drop="True") # DJF n34 sst 
    ens_n34_djf=tmpdjf
    
    tmpdjf1=ens_sst #.resample(time='QS-DEC').mean(dim="time")
    tmpdjf1=tmpdjf1.where(tmpdjf1.time.dt.month == 1,drop="True") # all sst
    # tmpdjf1 = tmpdjf1.assign_coords(season=("time", tmpdjf1['time'].dt.season))
    # tmpdjf1=tmpdjf1.where(tmpdjf1.groupby('time.season').mean().season == 'DJF',drop="True") # DJF n34 sst 
    ens_sst_djf=tmpdjf1   
    
    # Identify El Nino, La Nina years
    tmpn34std=ens_n34_djf.std('time').mean('member').squeeze() 
    print('ens_n34_djf',ens_n34_djf)
    print('tmpn34std',tmpn34std)
    msk_en=ens_n34_djf > tmpn34std
    # en_evt=ens_sst_djf.where(msk_en, drop=True).squeeze()

    msk_ln=ens_n34_djf < -1*tmpn34std
    # ln_evt=ens_sst_djf.where(msk_ln, drop=True).squeeze()

    print("Masked El Nino:", msk_en)
    print("Masked La Nina:", msk_ln)
    print("Time coordinates:", ens_var.time)

    yrrange=np.arange(strt,fin,1)

    enyrs_per=[]
    print('msk_en',msk_en)
    print(yrrange)
    for i in range(0,nens):
        # print('i',i)
        A=msk_en[i,:]
        #print(A)
        # fut=ma.masked_array(yrrange,mask=~A[0:30],fill_value=-99999)
        fut=ma.masked_array(yrrange,mask=~A,fill_value=-99999)
        #m=A[0:30]
        #fut=xr.where(futyrs!=np.nan,futyrs,np.nan)
        #print(fut)
        fut=fut.filled(-99999999)
        enyrs_per.append(fut)
     # this is giving the nino years!!  
    ninoyrs_mem=np.stack(enyrs_per,axis=0)
    ninoyrs_mem=np.where(ninoyrs_mem!=-99999999,ninoyrs_mem,np.nan)

    lnyrs_per=[]
    for i in range(0,nens):
        B=msk_ln[i,:]
        #print(A)
        # futln=ma.masked_array(yrrange,mask=~B[0:30],fill_value=-99999)
        futln=ma.masked_array(yrrange,mask=~B,fill_value=-99999)
        #m=A[0:30]
        #fut=xr.where(futyrs!=np.nan,futyrs,np.nan)
        #print(fut)
        futln.astype(int)
        futln=futln.filled(-99999999)
        lnyrs_per.append(futln)
     # this is giving the nino years!!  
    ninayrs_mem=np.stack(lnyrs_per,axis=0)
    ninayrs_mem=np.where(ninayrs_mem!=-99999999,ninayrs_mem,np.nan)

    # convert things to datetime because cftime is moderately useless
    #yrs=xr.DataArray(['2070','2071','2072','2073','2074','2075','2076','2077','2078','2079','2080','2081','2082','2083','2084','2085','2086','2087','2088','2089','2090','2091','2092','2093','2094','2095','2096','2097','2098','2099'])
    time = pd.date_range(start=strtstr, periods=(fin-strt), freq='AS')
    time_coord_np = np.array(time)
    yrs=yrs.rename({'dim_0':'time'})
    # Assign the time coordinate to the data array
    yrs['time'] = ('time', time_coord_np)
    yrs['time'] = np.array(yrs['time'].values, dtype='datetime64')
    dts=pd.date_range(start=strtstr,end=endstr,freq='MS')
    
    memEN=[]
    # mems=np.array([0,2,3,4,5,6,7,8,10,11,12,13,14,15])
    for m in range(0,nens):
        print('member=',m)
        thismem=xr.DataArray(ninoyrs_mem[m,:]).rename({'dim_0':'time'}) # set of yrs for this member
        thisyrsen=yrs.where(~thismem.isnull(),drop=True)
        sstEN=ens_var[m,:,:,:]
        #fill_value = -999
        #arr_filled=thisyrs.where(~thisyrs.isnull(), fill_value)
        sstEN['time']=dts
        # sstEN=sstEN.convert_calendar("proleptic_gregorian",use_cftime=False)
        monthsEN=[]
        #rangeyrs=np.arange(1,len(thisyrs),1)
    
        for s in range(1,len(thisyrsen)-1):   
            print(s)
            # start = np.array(thisyrsen[s].values, dtype='datetime64[M]') - np.timedelta64(12, 'M')
            # end = np.array(thisyrsen[s].values, dtype='datetime64[M]') + np.timedelta64(12, 'M')
            start = thisyrsen['time'][s].values.astype('datetime64[M]') - np.timedelta64(12, 'M')
            end = thisyrsen['time'][s].values.astype('datetime64[M]') + np.timedelta64(12, 'M')
            print("start=",start)
            print("end=",end)
            sst1=sstEN.sel(time=slice(start,end))#,lat=slice(-5,5),lon=slice(120,280))
            #print("sst=",sst1) 
            monthsEN.append(sst1)
        #events=xr.concat(months,dim='mo') 
        print("monthsEN",monthsEN)
        # Check if monthsEN is empty
        if monthsEN:
            eventsEN=np.stack(np.array(monthsEN),axis=0)
            meanmonthsEN=np.nanmean(eventsEN,axis=0) # mean of empty slice?
            #print("meanmonths shape=",meanmonths.shape)
            memEN.append(meanmonthsEN)
        else:
            # Handle the empty case
            print("monthsEN is empty. Skipping stacking and mean calculation.")
            meanmonthsEN = None  # Or some other appropriate action

    monthsmemsEN=np.stack(memEN,axis=0)

    memLN=[]
    for m in range(0,nens): #mems:
        print('member=',m)
        thismem=xr.DataArray(ninayrs_mem[m,:]).rename({'dim_0':'time'}) # set of yrs for this member
        thisyrsln=yrs.where(~thismem.isnull(),drop=True)
        sstLN=ens_var[m,:,:,:]
        #fill_value = -999
        #arr_filled=thisyrs.where(~thisyrs.isnull(), fill_value)
        sstLN['time']=dts
        # sstLN=sstLN.convert_calendar("proleptic_gregorian",use_cftime=False)
        monthsLN=[]
        #rangeyrs=np.arange(1,len(thisyrs),1)
    
        for s in range(1,len(thisyrsln)-1):   
            print(s)
            # start=np.array(thisyrsln[s].values,dtype='datetime64[M]')-np.timedelta64(12,'M')
            # end=np.array(thisyrsln[s].values,dtype='datetime64[M]')+np.timedelta64(12,'M')
            start = thisyrsln['time'][s].values.astype('datetime64[M]') - np.timedelta64(12, 'M')
            end = thisyrsln['time'][s].values.astype('datetime64[M]') + np.timedelta64(12, 'M')
            print("start=",start)
            print("end=",end)
            sst2=sstLN.sel(time=slice(start,end))#,lat=slice(-5,5),lon=slice(120,280))
            #print("sst=",sst2)
            monthsLN.append(sst2)
            #print("monthsLN=",monthsLN)
        #events=xr.concat(months,dim='mo')
        eventsLN=np.stack(np.array(monthsLN),axis=0)
        meanmonthsLN=np.nanmean(eventsLN,axis=0)
        #print("meanmonths shape=",meanmonths.shape)
        memLN.append(meanmonthsLN)

    monthsmemsLN=np.stack(memLN,axis=0)

    print("NaN check on monthsmemsEN:", np.isnan(monthsmemsEN).any())
    print("NaN check on monthsmemsLN:", np.isnan(monthsmemsLN).any())

    LN_2d=np.nanmean(np.nanmean(monthsmemsLN,axis=2),axis=0)
    EN_2d=np.nanmean(np.nanmean(monthsmemsEN,axis=2),axis=0)

    return monthsmemsEN,monthsmemsLN,EN_2d,LN_2d


def evolution_composites_ocngrid_depth(tos,anyvar,nens,regbox,ninobox,times,strt,fin,strtstr,endstr,yrs):
    '''
    Chen Xing ucsb
    01/22/2025
    function to get the hovmoller style data: event evolution composites
    tos: sst data
    nens: ensemble member size
    regbox: overall AOI
    ninobox: nino region for compositing (n34 probs)
    times: times of interest
    strt,fin: start and finish years as integers
    strtstr,endstr: strings of start and end dates
    yrs: array of years as strings
    returns composites with monthly evolution
    
    '''
    # mask_lon = (tos.TLONG >= ninobox[2]) & (tos.TLONG <= ninobox[3])
    # mask_lat = (tos.TLAT >= ninobox[0]) & (tos.TLAT <= ninobox[1])

    ens_sst = tos.sel(time=slice(times[0],times[1]))
    ens_n34 = tos.sel(time=slice(times[0],times[1]))#.where(mask_lon, drop=True).mean(dim="lon").squeeze()
    ens_var=anyvar.sel(time=slice(times[0],times[1]))

    # Calculate NINO3.4 regional average
    ens_n34=ens_n34.mean(dim="nlon").squeeze() #mean(dim="lat").
                
    # Detrend NINO3.4 by removing the ensemble mean
    ens_n34=ens_n34-ens_n34.mean('member')
        
    # Remove climatology
    clim=ens_n34.groupby('time.month').mean()
    ens_n34=ens_n34.groupby('time.month')-clim  

    clim=ens_sst.groupby('time.month').mean()
    ens_sst=ens_sst.groupby('time.month')-clim  

    clim=ens_var.groupby('time.month').mean()
    ens_var=ens_var.groupby('time.month')-clim  

    # Calculate DJF averages
    tmpdjf=ens_n34 #.resample(time='QS-DEC').mean(dim="time")
    tmpdjf=tmpdjf.where(tmpdjf.time.dt.month == 1,drop="True") # n34 sst # THIS IS JUST January??
    # tmpdjf = tmpdjf.assign_coords(season=("time", tmpdjf['time'].dt.season))
    # tmpdjf=tmpdjf.where(tmpdjf.groupby('time.season').mean().season == 'DJF',drop="True") # DJF n34 sst 
    ens_n34_djf=tmpdjf
    
    tmpdjf1=ens_sst #.resample(time='QS-DEC').mean(dim="time")
    tmpdjf1=tmpdjf1.where(tmpdjf1.time.dt.month == 1,drop="True") # all sst
    # tmpdjf1 = tmpdjf1.assign_coords(season=("time", tmpdjf1['time'].dt.season))
    # tmpdjf1=tmpdjf1.where(tmpdjf1.groupby('time.season').mean().season == 'DJF',drop="True") # DJF n34 sst 
    ens_sst_djf=tmpdjf1   
    
    # Identify El Nino, La Nina years
    tmpn34std=ens_n34_djf.std('time').mean('member').squeeze() 
    print('ens_n34_djf',ens_n34_djf)
    print('tmpn34std',tmpn34std)
    msk_en=ens_n34_djf > tmpn34std
    # en_evt=ens_sst_djf.where(msk_en, drop=True).squeeze()

    msk_ln=ens_n34_djf < -1*tmpn34std
    # ln_evt=ens_sst_djf.where(msk_ln, drop=True).squeeze()

    print("Masked El Nino:", msk_en)
    print("Masked La Nina:", msk_ln)
    print("Time coordinates:", ens_var.time)

    yrrange=np.arange(strt,fin,1)

    enyrs_per=[]
    print('msk_en',msk_en)
    print(yrrange)
    for i in range(0,nens):
        # print('i',i)
        A=msk_en[i,:]
        #print(A)
        # fut=ma.masked_array(yrrange,mask=~A[0:30],fill_value=-99999)
        fut=ma.masked_array(yrrange,mask=~A,fill_value=-99999)
        #m=A[0:30]
        #fut=xr.where(futyrs!=np.nan,futyrs,np.nan)
        #print(fut)
        fut=fut.filled(-99999999)
        enyrs_per.append(fut)
     # this is giving the nino years!!  
    ninoyrs_mem=np.stack(enyrs_per,axis=0)
    ninoyrs_mem=np.where(ninoyrs_mem!=-99999999,ninoyrs_mem,np.nan)

    lnyrs_per=[]
    for i in range(0,nens):
        B=msk_ln[i,:]
        #print(A)
        # futln=ma.masked_array(yrrange,mask=~B[0:30],fill_value=-99999)
        futln=ma.masked_array(yrrange,mask=~B,fill_value=-99999)
        #m=A[0:30]
        #fut=xr.where(futyrs!=np.nan,futyrs,np.nan)
        #print(fut)
        futln.astype(int)
        futln=futln.filled(-99999999)
        lnyrs_per.append(futln)
     # this is giving the nino years!!  
    ninayrs_mem=np.stack(lnyrs_per,axis=0)
    ninayrs_mem=np.where(ninayrs_mem!=-99999999,ninayrs_mem,np.nan)

    # convert things to datetime because cftime is moderately useless
    #yrs=xr.DataArray(['2070','2071','2072','2073','2074','2075','2076','2077','2078','2079','2080','2081','2082','2083','2084','2085','2086','2087','2088','2089','2090','2091','2092','2093','2094','2095','2096','2097','2098','2099'])
    time = pd.date_range(start=strtstr, periods=(fin-strt), freq='AS')
    time_coord_np = np.array(time)
    yrs=yrs.rename({'dim_0':'time'})
    # Assign the time coordinate to the data array
    yrs['time'] = ('time', time_coord_np)
    yrs['time'] = np.array(yrs['time'].values, dtype='datetime64')
    dts=pd.date_range(start=strtstr,end=endstr,freq='MS')
    
    memEN=[]
    # mems=np.array([0,2,3,4,5,6,7,8,10,11,12,13,14,15])
    for m in range(0,nens):
        print('member=',m)
        thismem=xr.DataArray(ninoyrs_mem[m,:]).rename({'dim_0':'time'}) # set of yrs for this member
        thisyrsen=yrs.where(~thismem.isnull(),drop=True)
        sstEN=ens_var[m,:,:,:]
        #fill_value = -999
        #arr_filled=thisyrs.where(~thisyrs.isnull(), fill_value)
        sstEN['time']=dts
        # sstEN=sstEN.convert_calendar("proleptic_gregorian",use_cftime=False)
        monthsEN=[]
        #rangeyrs=np.arange(1,len(thisyrs),1)
    
        for s in range(1,len(thisyrsen)-1):   
            print(s)
            # start = np.array(thisyrsen[s].values, dtype='datetime64[M]') - np.timedelta64(12, 'M')
            # end = np.array(thisyrsen[s].values, dtype='datetime64[M]') + np.timedelta64(12, 'M')
            start = thisyrsen['time'][s].values.astype('datetime64[M]') - np.timedelta64(12, 'M')
            end = thisyrsen['time'][s].values.astype('datetime64[M]') + np.timedelta64(12, 'M')
            print("start=",start)
            print("end=",end)
            sst1=sstEN.sel(time=slice(start,end))#,lat=slice(-5,5),lon=slice(120,280))
            #print("sst=",sst1) 
            monthsEN.append(sst1)
        #events=xr.concat(months,dim='mo') 
        print("monthsEN",monthsEN)
        # Check if monthsEN is empty
        if monthsEN:
            eventsEN=np.stack(np.array(monthsEN),axis=0)
            meanmonthsEN=np.nanmean(eventsEN,axis=0) # mean of empty slice?
            #print("meanmonths shape=",meanmonths.shape)
            memEN.append(meanmonthsEN)
        else:
            # Handle the empty case
            print("monthsEN is empty. Skipping stacking and mean calculation.")
            meanmonthsEN = None  # Or some other appropriate action

    monthsmemsEN=np.stack(memEN,axis=0)

    memLN=[]
    for m in range(0,nens): #mems:
        print('member=',m)
        thismem=xr.DataArray(ninayrs_mem[m,:]).rename({'dim_0':'time'}) # set of yrs for this member
        thisyrsln=yrs.where(~thismem.isnull(),drop=True)
        sstLN=ens_var[m,:,:,:]
        #fill_value = -999
        #arr_filled=thisyrs.where(~thisyrs.isnull(), fill_value)
        sstLN['time']=dts
        # sstLN=sstLN.convert_calendar("proleptic_gregorian",use_cftime=False)
        monthsLN=[]
        #rangeyrs=np.arange(1,len(thisyrs),1)
    
        for s in range(1,len(thisyrsln)-1):   
            print(s)
            # start=np.array(thisyrsln[s].values,dtype='datetime64[M]')-np.timedelta64(12,'M')
            # end=np.array(thisyrsln[s].values,dtype='datetime64[M]')+np.timedelta64(12,'M')
            start = thisyrsln['time'][s].values.astype('datetime64[M]') - np.timedelta64(12, 'M')
            end = thisyrsln['time'][s].values.astype('datetime64[M]') + np.timedelta64(12, 'M')
            print("start=",start)
            print("end=",end)
            sst2=sstLN.sel(time=slice(start,end))#,lat=slice(-5,5),lon=slice(120,280))
            #print("sst=",sst2)
            monthsLN.append(sst2)
            #print("monthsLN=",monthsLN)
        #events=xr.concat(months,dim='mo')
        eventsLN=np.stack(np.array(monthsLN),axis=0)
        meanmonthsLN=np.nanmean(eventsLN,axis=0)
        #print("meanmonths shape=",meanmonths.shape)
        memLN.append(meanmonthsLN)

    monthsmemsLN=np.stack(memLN,axis=0)

    print("NaN check on monthsmemsEN:", np.isnan(monthsmemsEN).any())
    print("NaN check on monthsmemsLN:", np.isnan(monthsmemsLN).any())

    LN_2d=np.nanmean(np.nanmean(monthsmemsLN,axis=2),axis=0)
    EN_2d=np.nanmean(np.nanmean(monthsmemsEN,axis=2),axis=0)

    return monthsmemsEN,monthsmemsLN,EN_2d,LN_2d


=======
    clim=ens_sst.groupby('time.month').mean()
    ens_sst=ens_sst.groupby('time.month')-clim  

    # Calculate DJF averages
    tmpdjf=ens_n34.resample(time='QS-DEC').mean(dim="time")
    #print(tmpdjf)
    tmpdjf=tmpdjf.where(tmpdjf.time.dt.month == 12,drop="True")
    #print(tmpdjf)
    ens_n34_djf=tmpdjf
    #print(ens_n34_djf)
    
    tmpdjf=ens_sst.resample(time='QS-DEC').mean(dim="time") # quarterly averages
    tmpdjf=tmpdjf.where(tmpdjf.time.dt.month == 12,drop="True") # Isolates DJF quarters only
    ens_sst_djf=tmpdjf    
    
    # Identify El Nino, La Nina years
    tmpn34std=ens_n34_djf.std('time').mean('member').squeeze() # one value: overall std dev
    print('std=',tmpn34std)
    msk_en=ens_n34_djf > tmpn34std # Isolates years that are el nino years 
    en_evt=ens_sst_djf.where(msk_en, drop=True).mean('member').squeeze() 
    # average SST anomaly across times and members for years that ARE el nino years

    msk_ln=ens_n34_djf < -1*tmpn34std
    ln_evt=ens_sst_djf.where(msk_ln, drop=True).mean('member').squeeze()

    return en_evt,ln_evt
>>>>>>> 12f1e3d (lots of functional codes, see most important ones in figs_for_paper)

# Shay Magahey UCSB 2025
# geofish
# bunch of codes for ENSO composites
import cftime
import xarray as xr
import numpy as np
import pandas as pd
import glob
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import time
import numpy.ma as ma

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
    print(en_evt)
    msk_ln=ens_n34_djf < -1*tmpn34std
    ln_evt=ens_sst_djf.where(msk_ln, drop=True).squeeze()

    yrrange=np.arange(strt,fin,1)
    #print(yrrange)
    
    enyrs_per=[]

    for i in range(len(anyvar.member)):
        A=msk_en.isel(member=i)
        #print(A) # A is 34. yrrange is 35 all false rn
        fut=ma.masked_array(yrrange[0:len(A)],mask=~A,fill_value=-99999)
        #m=A[0:30]
        #fut=xr.where(futyrs!=np.nan,futyrs,np.nan)
        #print(fut)
        fut=fut.filled(-99999999)
        enyrs_per.append(fut)
     # this is giving the nino years!!  
    ninoyrs_mem=np.stack(enyrs_per,axis=0)
    #print('ninoyrs meme=',ninoyrs_mem)
    ninoyrs_mem=np.where(ninoyrs_mem!=-99999999,ninoyrs_mem,np.nan)

    lnyrs_per=[]
    for i in range(len(anyvar.member)):
        B=msk_ln.isel(member=0)
        #print(A)
        futln=ma.masked_array(yrrange[0:len(B)],mask=~B,fill_value=-99999)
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

    
    time = pd.date_range(start=strtstr, periods=35, freq='AS')
    time_coord_np = np.array(time)
    yrs=yrs.rename({'dim_0':'time'})
    # Assign the time coordinate to the data array
    yrs['time'] = ('time', time_coord_np)
    yrs['time'] = np.array(yrs['time'].values, dtype='datetime64')
    dts=pd.date_range(start=strtstr,end=endstr,freq='MS')
    #sst['time']=dts

    #mems=np.array([0,1,2,3,4,5,6,7,8,10,11,12,13,14,15])
    enlist=[]
    for m in range(len(anyvar.member)):
        print('member=',m)
        thismem=xr.DataArray(ninoyrs_mem[m,:]).rename({'dim_0':'time'}) # set of yrs for this member
        #print(thismem) # all nans sick
        yrs=yrs[0:len(thismem)]
        thisyrsen=yrs.where(~thismem.isnull(),drop=True) # el nino yrs
        #print(anyvar.time)
        sstEN=anyvar.isel(member=m) # 361x10x160
        #print(sstEN)
        #fill_value = -999
        #arr_filled=thisyrs.where(~thisyrs.isnull(), fill_value)
        sstEN['time']=dts
        sstEN=sstEN.convert_calendar("proleptic_gregorian",use_cftime=False)
        #print(thisyrsen)
        #print(sstEN.time)
        
        if '2035' in thisyrsen:
            thisyrsen=thisyrsen[1:]
            sstENyrs=sstEN.sel(time=thisyrsen).mean('time')
        else:
            print(sstEN.sel(time=thisyrsen))
            sstENyrs=sstEN.sel(time=thisyrsen).mean('time')
        enlist.append(sstENyrs)
    ninoany=xr.concat(enlist,dim='member')
    # ERROR: not all index values found in time: print time: probably what you were doung yesterday w format
    
    lnlist=[]
    for m in range(len(anyvar.member)):
        print('member=',m)
        thismem=xr.DataArray(ninayrs_mem[m,:]).rename({'dim_0':'time'}) # set of yrs for this member
        yrs=yrs[0:len(thismem)]
        thisyrsln=yrs.where(~thismem.isnull(),drop=True) # el nino yrs
        sstLN=anyvar[m,:,:,:] # 361x10x160
        
        sstLN['time']=dts
        sstLN=sstLN.convert_calendar("proleptic_gregorian",use_cftime=False)
        if '2035' in thisyrsln:
            thisyrsln=thisyrsln[1:]
            sstLNyrs=sstLN.sel(time=thisyrsln).mean('time')
        else:
            sstLNyrs=sstLN.sel(time=thisyrsln).mean('time')
        lnlist.append(sstLNyrs)
    ninaany=xr.concat(lnlist,dim='member')
    return ninoany,ninaany


def evolution_composites(var,regbox,ninobox,times,strt,fin,strtstr,endstr,yrs):
    # shows evolution over 24 month period, only for SST (var)
    '''
    shay magahey ucsb
    03/06/2024
    function to get the hovmoller style data: event evolution composites
    var: sst data
    regbox: overall AOI
    ninobox: nino region for compositing (n34 probs)
    times: times of interest
    strt,fin: start and finish years as integers
    strtstr,endstr: strings of start and end dates
    yrs: array of years as strings
    returns composites with monthly evolution
    
    '''
    # std dev is unreasonably small

    ens_sst=var.sel(lat=slice(regbox[0],regbox[1]),lon=slice(regbox[2],regbox[3]),time=slice(times[0],times[1]))
    ens_n34=var.sel(lat=slice(ninobox[0],ninobox[1]),lon=slice(ninobox[2],ninobox[3]),time=slice(times[0],times[1]))
    #print(ens_n34)
    # Calculate NINO3.4 regional average
    ens_n34=ens_n34.mean(dim="lat").mean(dim="lon").squeeze()
                
    # Detrend NINO3.4 by removing the ensemble mean
    ens_n34=ens_n34-ens_n34.mean('member')
        
    # Remove climatology
    # all of this is area averaged
    
    clim=ens_n34.groupby('time.month').mean()
    ens_n34=ens_n34.groupby('time.month')-clim  

    clim=ens_sst.groupby('time.month').mean()
    ens_sst=ens_sst.groupby('time.month')-clim  

    # Calculate DJF averages
    tmpdjf=ens_n34.resample(time='QS-DEC').mean(dim="time")
    #print('quarterly avg=',tmpdjf)
    tmpdjf=tmpdjf.where(tmpdjf.time.dt.month == 12,drop="True") # n34 sst
    ens_n34_djf=tmpdjf
    #print("only djfs",ens_n34_djf)
    
    
    tmpdjf1=ens_sst.resample(time='QS-DEC').mean(dim="time")
    tmpdjf1=tmpdjf1.where(tmpdjf1.time.dt.month == 12,drop="True") # all sst
    ens_sst_djf=tmpdjf1
    #print(ens_sst_djf.lon)
    
    # Identify El Nino, La Nina years
    
    tmpn34std=ens_n34_djf.std('time').mean('member').squeeze() 
    print('std=',tmpn34std)
    #print('n34 djf', ens_n34_djf)
    msk_en=ens_n34_djf > 1*tmpn34std
    en_evt=ens_sst_djf.where(msk_en, drop=True).squeeze()

    msk_ln=ens_n34_djf < -1*tmpn34std
    ln_evt=ens_sst_djf.where(msk_ln, drop=True).squeeze()
    print(en_evt)
    yrrange=np.arange(strt,fin,1)

    
    #---------------------------------
    # Isolate months around event peak
    #---------------------------------
    
    enyrs_per=[]
    #print(en_evt)
    for i in range(len(en_evt.member)):
        A=msk_en.isel(member=i)
        #print('A=',A)
        fut=xr.where(A[1:],yrrange[0:len(A)],np.nan)
        enyrs_per.append(fut)
        #print('fut=',fut)
    ninoyrs_mem=np.stack(enyrs_per,axis=0)

    lnyrs_per=[]
    for i in range(len(ln_evt.member)):
        B=msk_ln.isel(member=i)
        futln=xr.where(B[1:],yrrange[0:len(B)],np.nan)
        lnyrs_per.append(futln) 
    ninayrs_mem=np.stack(lnyrs_per,axis=0)


    # convert things to datetime because cftime is moderately useless

    time = pd.date_range(start=strtstr, periods=35, freq='AS')
    time_coord_np = np.array(time)
    yrs=yrs.rename({'dim_0':'time'})
    # Assign the time coordinate to the data array
    yrs['time'] = ('time', time_coord_np)
    yrs['time'] = np.array(yrs['time'].values, dtype='datetime64')
    dts=pd.date_range(start=strtstr,end=endstr,freq='MS')
    #print(dts)
    dts=dts #[0:360]

    memEN_fb=[]
    memEN_sst=[]
    mems=np.array([0,2,3,4,5,6,7,8,10,11,12,13,14]) # this is for E3SM bc there are E3SM members missing
    for m in range(len(var.member)):
        print('member=',m)
        #print(f'Processing member: {m}')
        thismem=xr.DataArray(ninoyrs_mem[m,:]).rename({'dim_0':'time'}) # set of yrs for this member
        #print(thismem)
        yr=yrs[0:len(thismem)]
        thisyrsen=yr.where(~thismem.isnull(),drop=True) # drop nans, not isnull() keeps where there are actual values
        varEN=var[m,:] # var of interest, this member
        sstEN=var.isel(member=m).sel(time=slice(times[0],times[1]))
        #varEN['time']=dts[0:419] # change time
        varEN=varEN.convert_calendar("proleptic_gregorian",use_cftime=False) # convert time
        monthsEN=[]

    
        for s in range(1,len(thisyrsen)):   
            start=np.array(thisyrsen[s].values,dtype='datetime64[M]')-np.timedelta64(12,'M') # 12 months before peak
            end=start+np.timedelta64(24,'M') # 12 months after peak
            var1=varEN.sel(time=slice(start,end)).isel(time=slice(0, 24)) # select 24 month period around peak to isolate
            print('start=',start)
            print('end=',end)
            #print(f'Event {s}: start={start}, end={end}, sst1.shape={sst1.shape}')
            monthsEN.append(var1) # append the 24 month periods

        #print("monthsEN=",monthsEN)

        # this enumerate loop is the key to getting xr.concat to stack correctly
        for i,v in enumerate(monthsEN):
            v['time'] = np.arange(24)  # Assign a consistent time coordinate
            monthsEN[i] = v

        events_fb_en=xr.concat(monthsEN, dim='event')
        meaneventsEN_fb=events_fb_en.mean('event')
        #meaneventsEN_sst=events_sst_en.mean('event')
        memEN_fb.append(meaneventsEN_fb) # append for each ensemble member
        #memEN_sst.append(meaneventsEN_sst)

    monthsmemsEN_fb=xr.concat(memEN_fb,dim='member').assign_coords({'time':np.arange(-12,12,1)})
    #monthsmemsEN_sst=xr.concat(memEN_sst,dim='member')

    
    # does the same as the above loop but for la nina
    memLN_fb=[]
    for m in range(len(var.member)):
        #print(f'Processing member: {m}')
        thismem=xr.DataArray(ninayrs_mem[m,:]).rename({'dim_0':'time'}) # set of yrs for this member
        yr=yrs[0:len(thismem)]
        thisyrsln=yr.where(~thismem.isnull(),drop=True) # drop nans, not isnull() keeps where there are actual values
        varLN=var[m,:] # var of interest, this member
        #sstLN=tos.isel(member=m).sel(time=slice(times[0],times[1]))
        #varLN['time']=dts[0:419] # change time
        varLN=varLN.convert_calendar("proleptic_gregorian",use_cftime=False) # convert time
        #sstEN['time']=dts # change time
        #sstEN=sstEN.convert_calendar("proleptic_gregorian",use_cftime=False)
        monthsLN=[]
        #sstENmonth=[]
        
        for s in range(1,len(thisyrsln)):   
            start=np.array(thisyrsln[s].values,dtype='datetime64[M]')-np.timedelta64(12,'M')
            end=start+np.timedelta64(24,'M')
            var0=varLN.sel(time=slice(start,end)).isel(time=slice(0, 24)) 
            #sst1=sstEN.sel(time=slice(start,end)).isel(time=slice(0, 24)) to get sst for testing
            #print(f'Event {s}: start={start}, end={end}, sst1.shape={sst1.shape}')
            monthsLN.append(var0) # append the 24 month periods
            #sstENmonth.append(sst1)
        #print("monthsEN=",monthsEN)
        
        for i,v in enumerate(monthsLN):
            v['time'] = np.arange(24)  # Assign a consistent time coordinate
            monthsLN[i] = v

        events_fb_ln=xr.concat(monthsLN, dim='event')
        meaneventsLN_fb=events_fb_ln.mean('event')
        #meaneventsEN_sst=events_sst_en.mean('event')
        memLN_fb.append(meaneventsEN_fb) # append for each ensemble member
        #memEN_sst.append(meaneventsEN_sst)

    monthsmemsLN_fb=xr.concat(memLN_fb,dim='member').assign_coords({'time':np.arange(-12,12,1)})
    #monthsmemsEN_sst=xr.concat(memEN_sst,dim='member')

    # EN2D and LN2d if you want to get rid of member, months
    return monthsmemsEN_fb,monthsmemsLN_fb



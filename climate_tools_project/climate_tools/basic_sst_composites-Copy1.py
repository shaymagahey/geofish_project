# -----------------------------------------------------------------
# Shay Magahey UCSB January 2025
# Code to get El Nino and La Nina composites
# -----------------------------------------------------

def basic_sst_composites(tos,n34,regbox,strt,fin,timespi):
    # tos = sst array
    # n34 =  nino region
    # regbox =  large region box (i.e. map bounds)
    # strt = period start year
    # fin = period end year
    # timespi= times
    # returns en_evt, ln_evt, which should be spatial pattern of SST composites
    # I haven't actually tested this version but it should be correct it's very basic
    ens_n34=tos.sel(lat=slice(n34[0],n34[1]),lon=slice(n34[2],n34[3]),time=slice(timespi[0],timespi[1]))

    ens_sst=tos.sel(lat=slice(regbox[0],regbox[1]),lon=slice(regbox[2],regbox[3]),time=slice(timespi[0],timespi[1]))
    #ens_n34=tos.sel(lat=slice(ninobox[0],ninobox[1]),lon=slice(ninobox[2],ninobox[3]),time=slice(times[0],times[1]))
    # print('ens_sst=',ens_sst) tjos os rogjt
    clim=ens_n34.groupby('time.month').mean()
    ens_n34=ens_n34.groupby('time.month')-clim  

    clim=ens_sst.groupby('time.month').mean()
    ens_sst=ens_sst.groupby('time.month')-clim

    tmpdjf=ens_n34.resample(time='QS-DEC').mean(dim="time")
    tmpdjf=tmpdjf.where(tmpdjf.time.dt.month == 12,drop="True") # n34 sst
    ens_n34_djf=tmpdjf

    tmpdjf1=ens_sst.resample(time='QS-DEC').mean(dim="time")
    tmpdjf1=tmpdjf1.where(tmpdjf1.time.dt.month == 12,drop="True") # all sst
    ens_sst_djf=tmpdjf1
    #print('ens_sst_djf=',ens_sst_djf) this is right

    # El Nino when n34 DJF SST is greater than 1 stnadard deviation, La Nina when less
    tmpn34std=ens_n34_djf.std('time').mean('member').mean('lat').mean('lon').squeeze() 
    print('tmpn34std=',tmpn34std)
    msk_en=ens_n34_djf > 1*tmpn34std
    print('msk_en=',msk_en) # this is the problem size
    en_evt=ens_sst_djf.where(msk_en, drop=True).squeeze()
    print('en_evt=',en_evt)

    msk_ln=ens_n34_djf < -1*tmpn34std
    ln_evt=ens_sst_djf.where(msk_ln, drop=True).squeeze()

    '''
    yrrange=np.arange(strt,fin,1)

     enyrs_per=[]
    # Filter out nans/fill values

    for i in range(len(en_evt.member)):
        A=msk_en.isel(member=i).mean('lat').mean('lon')
        fut=xr.where(A[0:30],yrrange,np.nan)
        enyrs_per.append(fut)
    ninoyrs_mem=np.stack(enyrs_per,axis=0)

    lnyrs_per=[]
    for i in range(len(ln_evt.member)):
        B=msk_ln.isel(member=i).mean('lat').mean('lon')
        futln=xr.where(B[0:30],yrrange,np.nan)
        lnyrs_per.append(futln) 
    ninayrs_mem=np.stack(lnyrs_per,axis=0)
    '''
    
    return en_evt,ln_evt





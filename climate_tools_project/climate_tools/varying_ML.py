# function to integrate over the time and space varying mixed layer depth
# Shay Magahey 2025

def mld_avg_var(mld,var,z):
    # mld = mixed layer depth input array (read from file)
    # var = variable to integrate
    # z = array of depths, increasing as you go deeper (convert to meters for cesm)
    zmask= (z < mld) # z above mixed layer i.e. z is 40, mld is 50, zmask=True, this gets integrated
    #print(zmask)
    var=var.convert_calendar("proleptic_gregorian",use_cftime=False)
    intfield=var.where(zmask, drop=True).mean('lev').squeeze()
    #print(intfield)
    intfield=xr.where(intfield!=0,intfield,np.nan)
    return intfield
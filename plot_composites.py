#-----------------------------------------------
# Shay Magahey January 2025 
# Function to plot basic 2D composite maps
# ----------------------------------------------

def plot_composites(lon,lat,data,regbox,cmap,vmin,vmax,cblabel,cbticks,plttitle):
    """
    Preliminary plots to show mean state changes in future relative to PI and PD
    data= data to plot, 2D (array) # ensst_arr
    regbox: region to plot (array)
    cmap=colormap (str)
    vmin,vmax: range for data (int)
    cblabel: colorbar label (str)
    cbticks: colorbar ticks (array)
    plttitle: plot title (str)
    figname: name.png (str)
    returns figure
    """
    
    fig = plt.figure(figsize=(15, 5))
    ax = fig.add_subplot(1,1,1,projection=ccrs.PlateCarree(central_longitude=180))
    proj = ccrs.PlateCarree(central_longitude=180)
    ax.set_extent([regbox[2], regbox[3], regbox[0], regbox[1]], crs=ccrs.PlateCarree())
    im=plt.pcolormesh(lon,lat,data,transform = ccrs.PlateCarree(),cmap=cmap,vmin=vmin,vmax=vmax)
    plt.title(plttitle,fontsize=25)
    #bounds1=np.linspace(-3,3,50)
    cbar1 = plt.colorbar(im,label=cblabel, orientation="vertical",extend = 'both',ax=ax,drawedges=False)
    cbar1.set_ticks(cbticks)
    ax.gridlines(crs=ccrs.PlateCarree(), draw_labels=True,linewidth=2, color='gray', alpha=0.5, linestyle='--')
    ax.coastlines()
    #plt.savefig(figname)
    return
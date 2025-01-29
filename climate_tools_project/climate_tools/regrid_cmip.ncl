begin
;------------------------------------------------------------------
; Shay Magahey from sometime in 2022/23, updated 2025 for kuni geofish project
; ncl script to regrid files. might help with obnoxious filesize that POP files have (100+GB)
; install ncl if you haven't, then do "module load ncl", then ncl script to run this
; ----------------------------------------------------------------------------------
Fin = addfile("/glade/derecho/scratch/smagahey/geofish/CESM2-WACCM-SSP245.SST.allmems.nc","r")
Fout = addfile("/glade/derecho/scratch/smagahey/geofish/CESM2-WACCM-SSP245.SST.regridded.allmems.nc","c")

print("files created")

loni=fspan(-180,180,320) ; adjust third number to whatever # of lons you have
lati=fspan(-90,90,384) ; adjust third number to whatever # of lats you have
fi=Fin->TEMP ; input data
lono=fspan(-180,180,360) ; third number is desired output res (360 is good)
lato=fspan(-90,90,180) ; third number is desired output res (180 is good)
ti=Fin->time


print("input data read")

;regridded = area_conserve_remap(loni,lati,fi,lono,lato,0)
;---------------------------------------------------
; ChatGPT fix for dropping names of dims
; -----------------------------------------------
; Determine the shape of the input array
dims = dimsizes(fi)  ; Get dimensions of TEMP

; Preallocate regridded array with correct dimensions
regridded = new((/dims(0), dims(1), dims(2), dimsizes(lato), dimsizes(lono)/), typeof(fi))

; Loop over non-lat/lon dimensions (assuming dims(0)=member, dims(1)=time, dims(2)=level)
do nm = 0, dims(0)-1
  do nt = 0, dims(1)-1
    do nl = 0, dims(2)-1
      regridded(nm, nt, nl, :, :) = linint2_Wrap(loni, lati, fi(nm, nt, nl, :, :), False, lono, lato, False) ;area_conserve_remap(loni, lati, fi(nm, nt, nl, :, :), lono, lato, 0)
    end do
  end do
end do
;-----------------------------------------------------
; end chatgpt fix
; ----------------------------------------------------
print("regridded")

regridded!0 = "member"
regridded!1 = "time"
regridded!2 = "lev"
regridded!3 = "lat"
regridded!4 = "lon"

regridded&time = ti      ; Attach time coordinates
regridded&lon = lono     ; Attach longitude coordinates
regridded&lat = lato     ; Attach latitude coordinates

Fout->time=Fin->time
Fout->lon=lono
Fout->lat=lato
Fout->SST=regridded ; rename SST to your var of interest
print("Done")

end

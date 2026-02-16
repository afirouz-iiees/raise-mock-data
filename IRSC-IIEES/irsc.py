import os
from obspy import read
from glob import glob
from shutil import copy
from pathlib import Path


with open("summary.log", "w") as f:
    f.write("The following files could not be read/write in mseed format:\n")
    
years = sorted(glob(os.path.join("IRSC", "*")))
for year in years:
    months = sorted(glob(os.path.join(year, "*")))
    for month in months:
        events = sorted(glob(os.path.join(month, "*")))
        for event in events:
            print("+++ Working on event", event)
            newEventPath = os.path.join("IRSC_Corrected", os.sep.join(event.split(os.sep)[1:]))
            Path(newEventPath).mkdir(parents=True, exist_ok=True)
            mseeds = glob(os.path.join(event, "*"))
            for mseed in mseeds:
                try:
                    st = read(mseed)
                except:
                    with open("summary.log", "a") as f:
                        f.write(f"{event}\n")
                        continue
                for tr in st:
                    tr.stats.network = "IR"
                    if tr.stats.location == "SP":
                        tr.stats.channel = "SH"+tr.stats.channel
                    elif tr.stats.location == "BB":
                        tr.stats.channel = "BH"+tr.stats.channel
                    tr.stats.location = ""
                    net = tr.stats.network
                    sta = tr.stats.station
                    chn = tr.stats.channel
                    stt = tr.stats.starttime.strftime("%Y%m%d_%H%M%S")
                newMseedFile = f"{net}.{sta}..{chn}.{stt}.mseed"
                newMseedFile = os.path.join(newEventPath, newMseedFile)
                try:
                    st.write(newMseedFile, format="MSEED")
                except:
                    with open("summary.log", "a") as f:
                        f.write(f"{event}\n")                    
                    

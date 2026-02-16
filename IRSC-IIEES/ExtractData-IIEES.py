#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Thu Nov 28 03:26:43 2024

@author: afirouz
"""

from bs4 import BeautifulSoup
import re
from obspy.core.event import Catalog
from obspy.core.event import Event
from obspy.core.event import Origin
from obspy.core.event import Magnitude
from obspy.core import UTCDateTime

EventList = []
EventCatalog = Catalog(resource_id="smi:Project/IIEES")

with open("IIEES-2024.html") as File:
    MySoup=BeautifulSoup(File)
    MyData=MySoup.find_all("tbody")[2].find_all("tr")

    for X in MyData[1:]:
        MyEvent = {}
        EachEvent = X.find_all("td")

        MyEvent["EventID"] = int(re.findall("\d+",EachEvent[1].contents[1]["href"])[0])
        MyEvent["Date"] = EachEvent[1].contents[1].contents[0].text
        MyEvent["Time"] = EachEvent[2].contents[1].contents[0].text
        MyEvent["Lat"] = float(EachEvent[3].contents[0].text)
        MyEvent["Long"] = float(EachEvent[4].contents[0].text)
        MyEvent["Depth"] = float(EachEvent[5].contents[0].text)
        MyEvent["Mag"] = re.findall("(?<=:).*$",EachEvent[6].contents[1].contents[0])[0]
        MyEvent["MagType"] = re.findall("^.*(?=:)",EachEvent[6].contents[1].contents[0])[0]
        MyEvent["Reference"]=EachEvent[7].contents[0].text
        
        EventResourceID = "smi:"+MyEvent["Reference"]+"/"+str(MyEvent["EventID"])
        
        EventOrigin = Origin(resource_id = EventResourceID,
                             time = UTCDateTime(str(MyEvent["Date"].replace("/","-")+"T"+MyEvent["Time"])),
                             latitude = MyEvent["Lat"],
                             longitude = MyEvent["Long"],
                             depth=MyEvent["Depth"])
        
        
        if MyEvent["MagType"]:
            EventMagnitude = Magnitude(resource_id =EventResourceID,
                                       mag = float(MyEvent["Mag"]),
                                       magnitude_type = MyEvent["MagType"])
                    
            MyQuakML=Event(resource_id= EventResourceID,
                           origins=[EventOrigin],
                           magnitudes=[EventMagnitude])
        else:
            MyQuakML=Event(resource_id= EventResourceID,
                           origins=[EventOrigin])
        
        EventCatalog.append(MyQuakML)

EventCatalog.write("IIEES-2024.xml", format="QUAKEML")
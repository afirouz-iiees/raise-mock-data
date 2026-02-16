#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Sat Nov 16 00:40:18 2024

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
EventCatalog = Catalog(smi:Project/IRSC)

with open("IRSC.html") as File:
    MyText = File.read()
    MatchGroup=re.finditer("<tr(\r\n|\r|\n|.)*?(?=(</tr|<tr|<html|</html))",MyText,re.IGNORECASE)
    
    for X in MatchGroup:
        MyEvent = {}
        MySoup = BeautifulSoup(X.group(),"html.parser")
        TableElement = MySoup.find_all(["td","th"])
        if (len(TableElement) <=10):
            continue
        
        try:
            int(TableElement[0].text)
        except:
            continue
        
        MyEvent["No"] = int(TableElement[0].text)
        MyEvent["EventID"] = int(TableElement[1].text)
        MyEvent["TimeDate"] = TableElement[2].text
        MyEvent["Lat"] = float(TableElement[3].text)
        MyEvent["Long"] = float(TableElement[4].text)
        MyEvent["Depth"] = float(TableElement[5].text)
        MyEvent["Mag"] = float(TableElement[6].text)
        EventList.append(MyEvent)
        
        EventResourceID = "smi:IRSC/"+str(MyEvent["EventID"])
        
        EventOrigin = Origin(resource_id = EventResourceID,
                             time = UTCDateTime(re.sub('\s+',"T",MyEvent["TimeDate"].replace("/","-"))))
        EventOrigin.latitude = MyEvent["Lat"]
        EventOrigin.longitude = MyEvent["Long"]
        EventOrigin.depth=MyEvent["Depth"]
        
        EventMagnitude = Magnitude()
        EventMagnitude.resource_id =EventResourceID
        EventMagnitude.mag = MyEvent["Mag"]
        
        MyQuakML=Event(resource_id= EventResourceID,
                origins=[EventOrigin],magnitudes=[EventMagnitude])
        EventCatalog.append(MyQuakML)

# print(EventList)
EventCatalog.write("IRSC.xml", format="QUAKEML")
# EventCatalog.plot(projection="local")
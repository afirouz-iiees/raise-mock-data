#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Fri Nov 29 23:35:54 2024

@author: afirouz
"""

import obspy

IIEES2004 = obspy.read_events("/home/afirouz/Documents/Seismology/Project_1/IIEES-2004.xml")
IIEES2014 = obspy.read_events("/home/afirouz/Documents/Seismology/Project_1/IIEES-2014.xml")
IIEES2024 = obspy.read_events("/home/afirouz/Documents/Seismology/Project_1/IIEES-2024.xml")

EventCat = obspy.Catalog(resource_id="smi:Project/IIEES")

EventCat.extend(IIEES2004)
EventCat.extend(IIEES2014)
EventCat.extend(IIEES2024)

EventCat.write("IIEES.xml", format="QUAKEML")
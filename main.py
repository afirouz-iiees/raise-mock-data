import uuid
import obspy.clients.fdsn
import pandas
import re

"""
This module provides Mock Data for RAISE API.
"""


def ExtractAgencyID(ResourceID, Agency):
    """
    Extract Event ID which Agency uses internally.

    Parameters:
    ResourceID (str): The string which have ID inside it.
    Agency (str): Agency name like "USGS"

    Returns:
    str: The ID.
    """
    if Agency == "USGS":
        return re.findall("eventid=([^&]+)", ResourceID)[0]
    elif Agency == "GFZ":
        return re.findall("geofon/(.*)", ResourceID)[0]
    elif Agency == "EMSC":
        return re.findall("event/(.*)", ResourceID)[0]
    elif Agency == "ISC":
        return re.findall("evid=(.*)", ResourceID)[0]
    else:
        return None


def AssignCID(Events):
    Events["Time Diff"] = Events.sort_values(["time"])["time"].diff()
    Events["Helper"] = Events.sort_values(["time"])["Time Diff"] < "00:04:00Z"

    cid = 13700409
    for index, row in Events.sort_values(["time"]).iterrows():
        if row["Helper"]:
            Events.at[index, "cid"] = cid
            cid += 1
        else:
            Events.at[index, "cid"] = cid

    Events.loc[~Events["cid"].duplicated(keep=False), "cid"] = None
    Events["cid"] = Events["cid"].astype("Int64")
    Events = Events.drop(["Helper", "Time Diff"], axis=1)
    return Events


def main():
    # We want this features about any earthquake only.
    # Define the column names and their corresponding data types
    dTypes = {
        "eid": pandas.Series(dtype="string"),
        "agency": pandas.Series(dtype="string"),
        "agency_id": pandas.Series(dtype="string"),
        "time": pandas.Series(dtype="string"),
        "longitude": pandas.Series(dtype="float64"),
        "latitude": pandas.Series(dtype="float64"),
        "depth": pandas.Series(dtype="float64"),
        "magnitude": pandas.Series(dtype="float64"),
        "magnitude_type": pandas.Series(dtype="string"),
        "cid": pandas.Series(dtype="int64"),
    }
    Events = pandas.DataFrame(dTypes)

    AgencyList = ["USGS", "EMSC", "GFZ", "ISC"]

    for Agency in AgencyList:
        client = obspy.clients.fdsn.Client(Agency)
        DownloadEvents = client.get_events(
            minmagnitude=6,
            minlatitude=25,
            maxlatitude=40,
            minlongitude=44,
            maxlongitude=64,
            starttime="2000-01-01",
            endtime="2025-01-01",
        )

        for Event in DownloadEvents:
            NewData = {
                "eid": str(uuid.uuid4()),
                "latitude": Event.origins[0].latitude,
                "longitude": Event.origins[0].longitude,
                "depth": Event.origins[0].depth / 1000,
                "time": str(Event.origins[0].time),
                "magnitude": Event.magnitudes[0].mag,
                "magnitude_type": str(Event.magnitudes[0].magnitude_type),
                "agency_id": ExtractAgencyID(str(Event.resource_id), Agency),
                "agency": Agency,
            }
            Events.loc[len(Events)] = NewData

    Events["time"] = pandas.to_datetime(Events["time"])
    Events = AssignCID(Events)
    Events.drop(columns=["cid"]).to_csv(
        "Events.csv", date_format="%Y-%m-%dT%H:%M:%S", index=False
    )
    Events[~Events["cid"].isna()][["cid", "eid"]].to_csv("Confirmed.csv", index=False)
    Events.to_pickle("Events.pkl")


if __name__ == "__main__":
    main()

import uuid
import obspy.clients.fdsn
import pandas
import re


# Define the column names
Attributes = [
    "eid",
    "agency",
    "agency_id",
    "time",
    "longitude",
    "latitude",
    "depth",
    "magnitude",
    "magnitude_type",
]
Events = pandas.DataFrame(columns=Attributes)


def ExtractAgencyID(ResourceID, Agency):
    if Agency == "USGS":
        return re.findall("eventid=([^&]+)", ResourceID)[0]
    elif Agency == "GFZ":
        return re.findall("geofon/(.*)", ResourceID)[0]
    elif Agency == "EMSC":
        return re.findall("event/(.*)", ResourceID)[0]
    elif Agency == "ISC":
        return re.findall("evid=(.*)", ResourceID)[0]
    return None


def main():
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
                "time": Event.origins[0].time,
                "magnitude": Event.magnitudes[0].mag,
                "magnitude_type": Event.magnitudes[0].magnitude_type,
                "agency_id": ExtractAgencyID(str(Event.resource_id), Agency),
                "agency": Agency,
            }
            Events.loc[len(Events)] = NewData

    print(Events)
    Events.to_csv("Earthquakes.csv")


if __name__ == "__main__":
    main()


def get_all_items():
    """Return all items."""
    return items


def get_item_by_id(item_id):
    """Return a specific item by its UUID."""
    return next((item for item in items if item["id"] == item_id), None)

import math
import requests

from django.shortcuts import render


# ============================================================
# CALCULATE DISTANCE
# ============================================================

def calculate_distance(lat1, lon1, lat2, lon2):

    earth_radius = 6371

    lat1 = math.radians(float(lat1))
    lon1 = math.radians(float(lon1))

    lat2 = math.radians(float(lat2))
    lon2 = math.radians(float(lon2))

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(dlon / 2) ** 2
    )

    c = 2 * math.atan2(
        math.sqrt(a),
        math.sqrt(1 - a)
    )

    return earth_radius * c


# ============================================================
# HOSPITAL LOCATOR
# ============================================================

def hospital_locator(request):

    hospitals = []

    location = ""

    error = None

    latitude = None
    longitude = None


    # ========================================================
    # ONLY PROCESS POST REQUEST
    # ========================================================

    if request.method == "POST":

        location = request.POST.get(
            "location",
            ""
        ).strip()

        user_latitude = request.POST.get(
            "latitude",
            ""
        ).strip()

        user_longitude = request.POST.get(
            "longitude",
            ""
        ).strip()


        # ====================================================
        # HEADERS
        # ====================================================

        headers = {
            "User-Agent":
                "AI-Healthcare-Django-App/1.0 "
                "(hospital locator)"
        }


        try:

            # =================================================
            # OPTION 1:
            # USER'S CURRENT GPS LOCATION
            # =================================================

            if user_latitude and user_longitude:

                latitude = float(
                    user_latitude
                )

                longitude = float(
                    user_longitude
                )

                location = "Your Current Location"


            # =================================================
            # OPTION 2:
            # USER ENTERED CITY / AREA
            # =================================================

            elif location:

                geocoding_url = (
                    "https://nominatim.openstreetmap.org/search"
                )

                geocoding_params = {

                    "q": location,

                    "format": "json",

                    "limit": 1
                }


                geocoding_response = requests.get(

                    geocoding_url,

                    params=geocoding_params,

                    headers=headers,

                    timeout=15
                )


                geocoding_response.raise_for_status()


                locations = (
                    geocoding_response.json()
                )


                if not locations:

                    error = (
                        "Location not found. "
                        "Please enter a valid city "
                        "or area."
                    )

                else:

                    latitude = float(
                        locations[0]["lat"]
                    )

                    longitude = float(
                        locations[0]["lon"]
                    )


            # =================================================
            # NO LOCATION
            # =================================================

            else:

                error = (
                    "Please enter a location "
                    "or use your current location."
                )


            # =================================================
            # SEARCH HOSPITALS
            # =================================================

            if (
                latitude is not None
                and longitude is not None
                and error is None
            ):

                # Search within 10 km

                radius = 10000


                # =================================================
                # OVERPASS QUERY
                # =================================================

                overpass_query = f"""
[out:json][timeout:45];

(
    node["amenity"="hospital"]
        (around:{radius},{latitude},{longitude});

    way["amenity"="hospital"]
        (around:{radius},{latitude},{longitude});

    relation["amenity"="hospital"]
        (around:{radius},{latitude},{longitude});
);

out center tags;
"""


                # =================================================
                # MULTIPLE OVERPASS SERVERS
                #
                # If one server fails, try another.
                # =================================================

                overpass_servers = [

                    "https://overpass-api.de/api/interpreter",

                    "https://overpass.kumi.systems/api/interpreter",

                    "https://overpass.private.coffee/api/interpreter"

                ]


                data = None

                last_error = None


                # =================================================
                # TRY SERVERS ONE BY ONE
                # =================================================

                for overpass_url in overpass_servers:

                    try:

                        print(
                            "Trying hospital service:",
                            overpass_url
                        )


                        response = requests.post(

                            overpass_url,

                            data=overpass_query,

                            headers=headers,

                            timeout=45
                        )


                        response.raise_for_status()


                        data = response.json()


                        print(
                            "Hospital service connected:",
                            overpass_url
                        )


                        break


                    except requests.exceptions.RequestException as e:

                        print(
                            "Hospital service failed:",
                            overpass_url,
                            repr(e)
                        )

                        last_error = e


                        continue


                # =================================================
                # ALL SERVERS FAILED
                # =================================================

                if data is None:

                    print(
                        "All hospital services failed:",
                        repr(last_error)
                    )


                    error = (
                        "Unable to connect to the "
                        "hospital search service. "
                        "Please try again in a few seconds."
                    )


                # =================================================
                # PROCESS HOSPITAL DATA
                # =================================================

                else:

                    for place in data.get(
                        "elements",
                        []
                    ):

                        tags = place.get(
                            "tags",
                            {}
                        )


                        # =========================================
                        # HOSPITAL NAME
                        # =========================================

                        name = tags.get(
                            "name",
                            "Hospital name unavailable"
                        )


                        # =========================================
                        # ADDRESS
                        # =========================================

                        address_parts = []


                        for field in [

                            "addr:housenumber",

                            "addr:street",

                            "addr:suburb",

                            "addr:city",

                            "addr:state",

                            "addr:postcode"

                        ]:

                            if tags.get(field):

                                address_parts.append(
                                    tags[field]
                                )


                        address = ", ".join(
                            address_parts
                        )


                        if not address:

                            address = (
                                "Address unavailable"
                            )


                        # =========================================
                        # PHONE
                        # =========================================

                        phone = (

                            tags.get("phone")

                            or tags.get(
                                "contact:phone"
                            )

                            or "Phone number unavailable"
                        )


                        # =========================================
                        # WEBSITE
                        # =========================================

                        website = (

                            tags.get("website")

                            or tags.get(
                                "contact:website"
                            )
                        )


                        # =========================================
                        # HOSPITAL COORDINATES
                        # =========================================

                        if (
                            "lat" in place
                            and "lon" in place
                        ):

                            hospital_lat = float(
                                place["lat"]
                            )

                            hospital_lon = float(
                                place["lon"]
                            )


                        elif "center" in place:

                            hospital_lat = float(
                                place["center"]["lat"]
                            )

                            hospital_lon = float(
                                place["center"]["lon"]
                            )

                        else:

                            continue


                        # =========================================
                        # DISTANCE
                        # =========================================

                        distance = calculate_distance(

                            latitude,

                            longitude,

                            hospital_lat,

                            hospital_lon
                        )


                        # =========================================
                        # HOSPITAL OBJECT
                        # =========================================

                        hospitals.append({

                            "name": name,

                            "address": address,

                            "phone": phone,

                            "website": website,

                            "latitude":
                                hospital_lat,

                            "longitude":
                                hospital_lon,

                            "distance":
                                round(
                                    distance,
                                    2
                                ),

                        })


                    # =================================================
                    # SORT BY DISTANCE
                    # =================================================

                    hospitals.sort(

                        key=lambda hospital:
                            hospital["distance"]
                    )


                    # =================================================
                    # SHOW ONLY 20 NEAREST
                    # =================================================

                    hospitals = hospitals[:20]


                    # =================================================
                    # NO HOSPITALS FOUND
                    # =================================================

                    if not hospitals:

                        error = (
                            "No hospitals were found "
                            "within 10 km of this location."
                        )


        # ========================================================
        # TIMEOUT ERROR
        # ========================================================

        except requests.exceptions.Timeout:

            error = (
                "The hospital search service "
                "took too long. Please try again."
            )


        # ========================================================
        # REQUEST ERROR
        # ========================================================

        except requests.exceptions.RequestException as e:

            print(
                "REQUEST ERROR:",
                repr(e)
            )

            error = (
                "Unable to connect to the "
                "hospital search service. "
                "Please try again later."
            )


        # ========================================================
        # INVALID COORDINATES
        # ========================================================

        except (ValueError, TypeError):

            error = (
                "Invalid location coordinates."
            )


        # ========================================================
        # OTHER ERROR
        # ========================================================

        except Exception as e:

            print(
                "HOSPITAL LOCATOR ERROR:",
                repr(e)
            )

            error = (
                "Something went wrong while "
                "searching for hospitals."
            )


    # ============================================================
    # RETURN HTML
    # ============================================================

    return render(

        request,

        "hospitals/hospital_locator.html",

        {

            "hospitals":
                hospitals,

            "location":
                location,

            "latitude":
                latitude,

            "longitude":
                longitude,

            "error":
                error,

        }
    )
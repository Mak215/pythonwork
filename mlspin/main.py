from mlspin_scraper import MLSPinScraper
import pandas as pd
from mls_config import settings
from time import sleep
import requests
from switch_cases import case_1, case_2, case_3, case_4

scraper = MLSPinScraper()

GOOGLE_MAPS_API_KEY = "AIzaSyBx8_m8fbQazKa550OXmpXillNrT54UE2s"


def get_coordinates_and_zip(address, city):
    """Fetches coordinates and zip code from Google Maps API."""
    try:
        full_address = f"{address}, {city}"
        url = f"https://maps.googleapis.com/maps/api/geocode/json?address={full_address}&key={GOOGLE_MAPS_API_KEY}"
        response = requests.get(url)
        data = response.json()

        if data["status"] == "OK":
            location = data["results"][0]["geometry"]["location"]
            zip_code = next(
                (
                    component["long_name"]
                    for component in data["results"][0]["address_components"]
                    if "postal_code" in component["types"]
                ),
                None,
            )
            return location["lat"], location["lng"], zip_code
        else:
            return None, None, None
    except Exception as e:
        print(f"Error fetching data from Google Maps API: {e}")
        return None, None, None


if scraper.login():
    # input_file_path = "input.xlsx"
    # df = pd.read_excel(input_file_path)

    df = pd.DataFrame([case_1])
    scraper.logger.info("Getting address data")
    data = scraper.get_address_data(df.iloc[0].to_dict())
    print(data)

    # df[settings.COLUMN_NAMES["fname"]] = df[settings.COLUMN_NAMES["fname"]].str.replace(
    #     ".", ""
    # )
    # df[settings.COLUMN_NAMES["lname"]] = df[settings.COLUMN_NAMES["lname"]].str.replace(
    #     ".", ""
    # )

    # all_data = df.to_dict("records")

    # output_format = {
    #     "Disable": [],
    #     "Case No.": [],
    #     "Case Status": [],
    #     "Case Type": [],
    #     "Party Type Full Name": [],
    #     "Party Type Firstname": [],
    #     "Party Type Lastname": [],
    #     "Plaintiff": [],
    #     "Address": [],
    #     "Unit": [],
    #     "City": [],
    #     "State": [],
    #     "Zip Code": [],
    #     "File Date": [],
    #     "Status Date": [],
    #     "Initiating Action": [],
    #     "Next Event": [],
    #     "Disposition Info": [],
    #     "Total Parties Notified": [],
    #     "Def #1 First Name": [],
    #     "Def #1 Last Name": [],
    #     "Def #2 First Name": [],
    #     "Def #2 Last Name": [],
    #     "Subject Property Address": [],
    #     "Subject Property City": [],
    #     "Subject Property State": [],
    #     "Subject Property Zipcode": [],
    #     "Map Ref": [],
    #     "Zoning": [],
    #     "EST PE": [],
    #     "EST RE": [],
    #     "Recent Mortgage Date": [],
    #     "Recent Mortgage Price": [],
    #     "Last Sale Date": [],
    #     "Last List Date": [],
    #     "Last List Price": [],
    #     "Def #1 Mailing Address": [],
    #     "Def #1 Mailing City": [],
    #     "Def #1 Mailing State": [],
    #     "Def #1 Mailing Zipcode": [],
    #     "Def Phone #1": [],
    #     "Def #2 Mailing Address": [],
    #     "Def #2 Mailing City": [],
    #     "Def #2 Mailing State": [],
    #     "Def #2 Mailing Zipcode": [],
    #     "Def Phone #2": [],
    #     "Use": [],
    #     "Style": [],
    #     "Levels": [],
    #     "Lot Size": [],
    #     "Year Built": [],
    #     "Total Area": [],
    #     "Total Rooms": [],
    #     "Total Living Area": [],
    #     "Bedrooms": [],
    #     "First Floor Area": [],
    #     "Full Baths": [],
    #     "Addl.Floor Area": [],
    #     "Half Baths": [],
    #     "Attic Area": [],
    #     "Roof Type": [],
    #     "Finished Basement": [],
    #     "Heat Type": [],
    #     "Basement": [],
    #     "Fuel Type": [],
    #     "Basement Type": [],
    #     "Exterior": [],
    #     "Attached Garage": [],
    #     "Foundation": [],
    #     "Other Garage": [],
    #     "Air Conditioned": [],
    #     "Fireplaces": [],
    #     "Condition": [],
    #     "Last Sale Price": [],
    #     "Last Sale Book": [],
    #     "Last Sale Page": [],
    #     "Tax Rate (Res)": [],
    #     "Land Value": [],
    #     "Tax Rate (Comm)": [],
    #     "Building Value": [],
    #     "Tax Rate (Ind)": [],
    #     "Misc Improvements": [],
    #     "Fiscal Year": [],
    #     "Total Value": [],
    #     "Estimated Tax": [],
    #     "Def #3 First Name": [],
    #     "Def #3 Last Name": [],
    #     "Def #3 Mailing Address": [],
    #     "Def #3 Mailing City": [],
    #     "Def #3 Mailing State": [],
    #     "Def #3 Mailing Zipcode": [],
    #     "Def Phone #3": [],
    #     "Def #4 First Name": [],
    #     "Def #4 Last Name": [],
    #     "Def #4 Mailing Address": [],
    #     "Def #4 Mailing City": [],
    #     "Def #4 Mailing State": [],
    #     "Def #4 Mailing Zipcode": [],
    #     "Def Phone #4": [],
    #     "Def #5 First Name": [],
    #     "Def #5 Last Name": [],
    #     "Def #5 Mailing Address": [],
    #     "Def #5 Mailing City": [],
    #     "Def #5 Mailing State": [],
    #     "Def #5 Mailing Zipcode": [],
    #     "Def Phone #5": [],
    #     "Latitude": [],
    #     "Longitude": [],
    #     "Zip Code from API": [],
    # }

    # for row in all_data:
    #     data = scraper.get_address_data(row)
    #     print(data)
    #     if data:
    #         scraper.logger.info(data)
    #         for d in data:
    #             # Get coordinates and zip code
    #             address = d.get("Subject Property Address")
    #             city = d.get("Subject Property City")
    #             lat, lng, zip_code = get_coordinates_and_zip(address, city)

    #             # Add coordinates and zip code to output format
    #             d["Latitude"] = lat
    #             d["Longitude"] = lng
    #             d["Zip Code from API"] = zip_code

    #             for key, val in output_format.items():
    #                 if key in d:
    #                     output_format[key].append(d.get(key))
    #                 else:
    #                     output_format[key].append("")

    # out_df = pd.DataFrame(data=output_format)
    # out_df.to_excel("Out.xlsx", index=False)
    # scraper.logout_and_close()

    pass

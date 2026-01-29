import logging
import traceback
import json
import time
import re
import requests
from urllib.parse import urlencode
from time import sleep
from parsel import Selector
import undetected_chromedriver as uc
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from http.cookiejar import CookieJar
from mls_config import (
    settings,
    DEFAULT_HEADERS,
    COUNT_REQUEST_BODY,
    RECORDS_REQUEST_BODY,
    SINGLE_RECORD_REQUEST_BODY,
)
import usaddress
from town_ids import town_ids_dict

# Suppress selenium logging
logging.getLogger("undetected_chromedriver").setLevel(logging.CRITICAL)
logging.getLogger("selenium").setLevel(logging.CRITICAL)
logging.getLogger("urllib3").setLevel(logging.CRITICAL)


class MLSPinScraper:
    logger = logging.getLogger("MLSPIN")
    logging.basicConfig(level=logging.DEBUG)

    def __init__(self, driver=None):
        self.home = "https://h3e.mlspin.com/homepage.asp"
        self.driver = driver or self.launch_driver()

    def launch_driver(self):
        """Initializes the Chrome browser driver."""
        chrome_opt = webdriver.ChromeOptions()
        # chrome_opt.add_argument("--headless")
        prefs = {
            "credentials_enable_service": False,
            "profile.password_manager_enabled": False,
        }
        chrome_opt.add_experimental_option("prefs", prefs)

        try:
            driver_path = ChromeDriverManager().install()
            driver = webdriver.Chrome(service=Service(driver_path), options=chrome_opt)
        except Exception:
            driver = uc.Chrome(options=chrome_opt)

        driver.maximize_window()
        return driver

    def check_if_exist_xpath(self, xpath):
        """Checks if an element exists by its XPath."""
        try:
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.XPATH, xpath))
            )
            return True
        except NoSuchElementException:
            return False

    def try_click(self, xpath):
        """Attempts to click an element by its XPath."""
        try:
            self.driver.find_element(By.XPATH, xpath).click()
            return True
        except Exception:
            return False

    def send_keys_by_name(self, name, text):
        """Sends keys to an input field identified by its name."""
        self.driver.find_element(By.NAME, name).send_keys(text)

    def login(self):
        """Logs into the MLSPIN website."""
        self.driver.get(settings.URLS["login"])
        self.try_click('//button[.="OK"]')
        self.send_keys_by_name("user_name", settings["username"])
        self.send_keys_by_name("pass", settings["password"])
        self.driver.find_element(By.NAME, "SavePassword").click()
        self.try_click('//button[.="Sign In"]')

        if (
            "Click Here to Continue to Pinergy".lower()
            in self.driver.page_source.lower()
        ):
            self.driver.find_element(By.XPATH, value="//center/button").click()

        is_logged_in = self.check_if_exist_xpath('//*[.="Sign Out"]')
        if is_logged_in:
            self.setup_session()
        return is_logged_in

    def setup_session(self):
        """Sets up the session with cookies and headers."""
        cookies = {
            cookie["name"]: cookie["value"] for cookie in self.driver.get_cookies()
        }
        self.driver.get(settings.URLS["search_url"])
        sleep(2)
        token = self.get_token(self.driver.page_source)
        headers = self.update_headers(token)
        self.session = requests.Session()
        self.session.cookies.update(cookies)
        self.session.headers.update(headers)

    def get_token(self, response):
        """Extracts the anti-forgery token from the response."""
        try:
            self.logger.debug("Getting token")
            token = (
                Selector(text=response)
                .xpath("/html")
                .re_first("(?:AntiForgeryTokenForAjax\s=)(.*?)(?:\;)")
                .replace("'", "")
                .strip()
            )
            return token
        except Exception:
            self.logger.error("Error in get_token")
            self.logger.error(traceback.format_exc())

    def update_headers(self, token):
        """Updates the request headers with the anti-forgery token."""
        headers = DEFAULT_HEADERS.copy()
        headers["Ajaxrequestverificationtoken"] = token
        return headers

    def modify_js_func_to_open_in_current_tab(self):
        """Modifies JavaScript function to open in the current tab."""
        replace_with = [
            (" ViewReport", ""),
            (
                "taxwin = window.open(mypage,myname,settings)",
                'taxwin = window.open(mypage,"_self")',
            ),
        ]
        func_code = self.driver.execute_script("return ViewReport.toString()")
        for replace_pair in replace_with:
            func_code = func_code.replace(*replace_pair)
        self.driver.execute_script(f"window.ViewReport = {func_code}")

    @staticmethod
    def strip_and_clean(txt):
        """Strips and cleans the input text."""
        if txt:
            txt = (
                txt.replace("\n", "")
                .replace("\r", "")
                .replace("\xa0", "")
                .strip(" :")
                .strip()
                .replace("  ", " ")
            )
            return re.sub(r"\n+|\r+", " ", txt)
        return txt

    def clean_name(self, name):
        """Cleans the name by removing periods and stripping whitespace."""
        return name.replace(".", "").strip()

    def parse_street_address(self, street_address):
        """Parses the street address into number and name."""
        if street_address:
            st_no_search = re.search("^(\d+)(.*)", street_address)
            if st_no_search:
                street_no, street_name = st_no_search.groups()
                return street_no.strip(), street_name.strip()
        return "", ""

    def logout_and_close(self):
        """Logs out and closes the browser."""
        self.driver.get(settings.URLS["logout"])
        self.driver.quit()

    def fetch(self, method, url, data):
        """Fetches data from the specified URL using the given method."""
        try:
            response = self.session.request(method, url, data=data)
            return response
        except Exception:
            self.logger.error("Error in fetch")
            self.logger.error(traceback.format_exc())

    @staticmethod
    def get_address_part(address_parts, part_name):
        """Extracts specific parts from the address."""
        part_values = [
            part[0].strip().strip(",") for part in address_parts if part[1] == part_name
        ]
        return " ".join(part_values)

    def get_parsed_address(self, address, key_prefix):
        """Parses a given address into its components."""
        address_parts = usaddress.parse(address)
        parsed_address = {
            f"{key_prefix} City": self.get_address_part(address_parts, "PlaceName"),
            f"{key_prefix} State": self.get_address_part(address_parts, "StateName"),
            f"{key_prefix} Zipcode": self.get_address_part(address_parts, "ZipCode"),
            f"{key_prefix} Unit": "",
        }

        city_state_zip = f"{parsed_address[f'{key_prefix} City']}{parsed_address[f'{key_prefix} State']}{parsed_address[f'{key_prefix} Zipcode']}"

        for adr_part in address_parts:
            adr_value = adr_part[0].strip().strip(",")
            if adr_part[1] in ["OccupancyType", "OccupancyIdentifier"]:
                parsed_address[f"{key_prefix} Unit"] += f" {adr_value}"
                address = address.replace(adr_value, "")
            if adr_part[1] != "AddressNumber" and adr_value in city_state_zip:
                address = address.replace(adr_value, "")

        parsed_address[f"{key_prefix} Unit"] = parsed_address[
            f"{key_prefix} Unit"
        ].strip()
        parsed_address[f"{key_prefix} Address"] = address.strip(" ,\n").strip()
        return parsed_address

    def scrape_data(self, args_slice, input_dict):
        """Scrapes data based on the provided arguments."""
        try:
            self.logger.debug("Getting data")
            data = []
            count_req_body = COUNT_REQUEST_BODY.copy()
            count_req_body.update({arg: self.args_mapping[arg] for arg in args_slice})

            url = "https://h3z.mlspin.com/MLS.PublicRecords/SearchResults/GetResults"
            body = self.update_body(
                args=None, body_type={"type": "records", "count_body": count_req_body}
            )
            response = self.fetch("POST", url, body)

            if response:
                exist = response.json().get("payload").get("RecordsCount")
                if exist:
                    sel = Selector(
                        text=response.json().get("payload").get("ResultsHtml").strip()
                    )
                    for tr in sel.xpath("//table/tbody/tr"):
                        property_id = tr.xpath(".//button/@data-property-id").get()
                        property_data = self.get_property(property_id)
                        property_data.update(input_dict)

                        if property_data.get("Address"):
                            address = property_data.pop("Address")
                            property_data.update(
                                self.get_parsed_address(address, "Subject Property")
                            )
                        if property_data.get("Owner Address"):
                            property_data.update(
                                self.get_parsed_address(
                                    property_data["Owner Address"], "Owner"
                                )
                            )

                        data.append(property_data)
            return list(filter(None, data))
        except Exception:
            self.logger.error("Error in scrape_data")
            self.logger.error(traceback.format_exc())

    def get_property(self, property_id):
        """Fetches property details based on the property ID."""
        try:
            self.logger.debug(f"Getting {property_id}")
            url = "https://h3z.mlspin.com/MLS.PublicRecords/Details"
            body = SINGLE_RECORD_REQUEST_BODY.copy()
            body.update({"propertyId": property_id})
            response = self.fetch("POST", url, urlencode(body))

            if response:
                sel = Selector(text=response.text.strip())
                mls_numbers = []

                for tr_elem in sel.xpath('//tr[@class="mls-pr-dtl-history-alt-row"]'):
                    mls_number = tr_elem.xpath("./td[1]/a/@data-list-no").get("")
                    list_date = tr_elem.xpath("./td[6]/text()").get("")
                    mls_numbers.append((mls_number, list_date))

                subset = {
                    "Recent Mortgage Date": self.from_key_to_value(
                        sel, "Mortgage Date"
                    ),
                    "Recent Mortgage Price": self.from_key_to_value(
                        sel, "Mortgage Amount"
                    ),
                    "Total Value": self.from_key_to_value(sel, "Total Value"),
                    "Last Sale Date": self.from_key_to_value(sel, "Last Sale Date"),
                    "Last Sale Price": self.from_key_to_value(sel, "Last Sale Price"),
                    "MLS Number": sel.xpath(
                        '(//tr[@class="mls-pr-dtl-history-alt-row"])[1]/td/a/@data-list-no'
                    ).get(),
                    "MLS Last List Date": sel.xpath(
                        '(//tr[@class="mls-pr-dtl-history-alt-row"])/td[6]/text()'
                    ).get(),
                    "mls_numbers": mls_numbers,
                }
                whole_set = self.from_key_to_value(sel)
                keys_to_remove = [
                    "Mortgage Date",
                    "Mortgage Amount",
                    "Last Sale Date",
                    "Last Sale Price",
                ]
                for key in keys_to_remove:
                    whole_set.pop(key, None)
                whole_set.update(subset)
                return whole_set
        except Exception:
            self.logger.error("Error in get_property")
            self.logger.error(traceback.format_exc())

    def from_key_to_value(self, sel, key=None):
        """Maps keys to their corresponding values in the selector."""
        try:
            all_values = {}
            for tr in sel.xpath("//div[@class='mls-pr-dtl-flex-child']"):
                local_key = tr.xpath("./*[@class='mls-pr-dtl-fld-lbl']/text()").get()
                if local_key:
                    value_elem = tr.xpath("./*[contains(@class, 'mls-pr-dtl-fld-val')]")
                    value = value_elem.xpath("normalize-space(.)").get()
                    if (key is not None) and (key.lower() in local_key.lower()):
                        return value
                    else:
                        all_values[local_key.replace(":", "")] = value
            return None if key else all_values
        except Exception:
            self.logger.error("Error in from_key_to_value")
            self.logger.error(traceback.format_exc())

    def get_address_data(self, input_dict):
        """Fetches address data based on the input dictionary."""
        print(input_dict)
        street_no, street_name = self.parse_street_address(
            input_dict.get(settings.COLUMN_NAMES["st_address"], "")
        )
        first_name = input_dict.get(settings.COLUMN_NAMES["fname"], "")
        last_name = input_dict.get(settings.COLUMN_NAMES["lname"], "")
        town_long = input_dict.get(settings.COLUMN_NAMES["town"], "")
        zipcode = input_dict.get(settings.COLUMN_NAMES["zip"], "")

        self.logger.debug(f"Scraping data for {first_name}")

        self.args_mapping = {
            "criteria[OwnerLastName]": last_name.strip(),
            "criteria[StreetName]": street_name.strip(),
            "criteria[StreetNo]": street_no.strip(),
            "criteria[TownTaxNumsOrNames][]": town_long.strip(),
            "criteria[OwnerFirstName]": first_name.strip(),
            "criteria[ZipCode]": zipcode.strip(),
        }

        args = list(self.args_mapping.keys())
        for i in range(1, len(args)):
            body = self.update_body(args[0:i], body_type={"type": "count"})
            if self.is_allowed(body, i):
                return self.scrape_data(args[0:i], input_dict)
        self.logger.info("No data found")
        return [input_dict]

    def generate_search_payload(
        self,
        first_name="",
        last_name="",
        street_no="",
        street_name="",
        street_address="",
        town_lng="",
        zipcode="",
        unit="",
    ):
        """Generates the search payload for scraping."""
        if (not (street_no or street_name)) and street_address:
            street_no, street_name = self.parse_street_address(street_address)

        town_id = town_ids_dict.get(town_lng, town_lng) if town_lng else ""

        payload = {
            "criteria[OwnerFirstName]": first_name,
            "criteria[OwnerLastName]": last_name,
            "criteria[StreetName]": street_name,
        }
        payload = COUNT_REQUEST_BODY | payload
        return payload

    def get_record_count(self, search_payload):
        """Gets the record count based on the search payload."""
        try:
            response = self.session.post(
                "https://h3z.mlspin.com/MLS.PublicRecords/SearchResults/GetResultsCount?"
                + urlencode(search_payload)
            )
            data = response.json()
            return data.get("payload", 0) if data.get("payload") else 0
        except Exception:
            self.logger.error("Error in get_record_count")
            self.logger.error(traceback.format_exc())
            return 0

    def scrape_data_v2(self, input_dict, search_payload):
        """Scrapes data using an alternative method."""
        try:
            self.logger.debug("Getting data")
            data = []
            url = "https://h3z.mlspin.com/MLS.PublicRecords/SearchResults/GetResults"
            body = self.update_body(
                args=None, body_type={"type": "records", "count_body": search_payload}
            )
            response = self.fetch("POST", url, body)

            if response:
                exist = response.json().get("payload").get("RecordsCount")
                if exist:
                    sel = Selector(
                        text=response.json().get("payload").get("ResultsHtml").strip()
                    )
                    for tr in sel.xpath("//table/tbody/tr"):
                        property_id = tr.xpath(".//button/@data-property-id").get()
                        property_data = self.get_property(property_id)
                        property_data.update(input_dict)

                        if property_data.get("Address"):
                            address = property_data.pop("Address")
                            property_data.update(
                                self.get_parsed_address(address, "Subject Property")
                            )
                        if property_data.get("Owner Address"):
                            property_data.update(
                                self.get_parsed_address(
                                    property_data["Owner Address"], "Owner"
                                )
                            )

                        data.append(property_data)
            return list(filter(None, data))
        except Exception:
            self.logger.error("Error in scrape_data_v2")
            self.logger.error(traceback.format_exc())

    def is_allowed(self, body, args_count):
        """Checks if the request is allowed based on the body and argument count."""
        try:
            self.logger.debug(f"Trying to get records count with {args_count} args")
            url = (
                "https://h3z.mlspin.com/MLS.PublicRecords/SearchResults/GetResultsCount"
            )
            response = self.fetch("POST", url, body)
            if response:
                records = response.json().get("payload", 0)
                return records in [1, args_count == 5]
        except Exception:
            self.logger.error("Error in is_allowed")
            self.logger.error(traceback.format_exc())

    def update_body(self, args, body_type):
        """Updates the request body based on the arguments and body type."""
        try:
            if body_type["type"] == "records":
                body = RECORDS_REQUEST_BODY.copy()
                body.update(body_type["count_body"])
            else:
                body = COUNT_REQUEST_BODY.copy()
                for arg in args:
                    value = self.args_mapping.get(arg)
                    body[arg] = value.strip()
            return urlencode(body)
        except Exception:
            self.logger.error("Error in update_body")
            self.logger.error(traceback.format_exc())


if __name__ == "__main__":
    scraper = MLSPinScraper()
    scraper.login()
    scraper.driver.get("https://h3z.mlspin.com/MLS.Reports/pdfViewer.aspx?mls=30513068")
    lname, fname = "Fraser,James".split(",")
    st_address = "97 Elm Street"
    town = "Holyoke"
    scraper.get_address_data(
        {
            "Party Type Firstname": fname,
            "Party Type Lastname": lname,
            "Address1": st_address,
            "City": town,
        }
    )

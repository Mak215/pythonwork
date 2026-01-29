from dynaconf import Dynaconf
import os

setting_files = ["./settings.yaml", "./.secrets.yaml"]
current_directory = os.path.dirname(os.path.realpath(__file__))
settings = Dynaconf(
    envvar_prefix="DYNACONF",
    settings_files=[os.path.join(current_directory, f) for f in setting_files],
)
# `envvar_prefix` = export envvars with `export DYNACONF_FOO=bar`.
# `settings_files` = Load this files in the order.

DEFAULT_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept": "application/json, text/javascript, */*; q=0.01",
    "Accept-Language": "en-US,en;q=0.9",
    "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
    "ReqUid": "CN204852",
    "sec-ch-ua-mobile": "?0",
    "sec-fetch-dest": "empty",
    "sec-fetch-mode": "cors",
    "sec-fetch-site": "same-origin",
    "x-requested-with": "XMLHttpRequest",
}

COUNT_REQUEST_BODY = {
    "criteria[ListNo]": "",
    "criteria[OwnerFirstName]": "",
    "criteria[OwnerLastName]": "",
    "criteria[UnitNo]": "",
    "criteria[StreetNo]": "",
    "criteria[StreetName]": "",
    "criteria[ZipCode]": "",
    "criteria[Radius]": "",
    "criteria[StateTaxNum]": "25",
    "criteria[StateTaxNumFromTownsList]": "",
    "criteria[LastSaleDate]": "",
}

# viewSettings[RenderMode]=1&viewSettings[ReportTypeId]=1&viewSettings[ActionType]=0&viewSettings[CachedTotalCount]=NaN&viewSettings[RowsOffset]=0&viewSettings[PageSize]=250&viewSettings[ViewState][Id]=&viewSettings[ViewState][Type]=1&criteria[ListNo]=&criteria[OwnerFirstName]=Jose&criteria[OwnerLastName]=&criteria[UnitNo]=&criteria[StreetNo]=&criteria[StreetName]=&criteria[ZipCode]=&criteria[Radius]=&criteria[StateTaxNum]=25&criteria[StateTaxNumFromTownsList]=&criteria[LastSaleDate]=

RECORDS_REQUEST_BODY = {
    "viewSettings[RenderMode]": "1",
    "viewSettings[ReportTypeId]": "1",
    "viewSettings[ActionType]": "0",
    "viewSettings[CachedTotalCount]": "NaN",
    "viewSettings[RowsOffset]": "0",
    "viewSettings[PageSize]": "250",
    "viewSettings[ViewState][Id]": "",
    "viewSettings[ViewState][Type]": "1",
}


SINGLE_RECORD_REQUEST_BODY = {"stateTaxNum": "25", "selectedPageNumber": "1"}

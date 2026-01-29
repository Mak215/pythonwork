import os
import re
import json
import pytesseract
from tqdm import tqdm
from PIL import Image
from lxml import html
from time import sleep
from datetime import date
from random import randint
from datetime import datetime
from string import ascii_lowercase
from seleniumwire import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver import ChromeOptions
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import logging
from logging.handlers import RotatingFileHandler
import coloredlogs

coloredlogs.install(level="DEBUG")

def rand_wait():
    sleep(randint(1, 5))


def get_driver_chrome():
    options = ChromeOptions()
    options.add_argument("--start-maximized")
    options.add_argument("--mute-audio")
    options.add_argument("--lang=en")
    options.add_experimental_option("useAutomationExtension", False)
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--disable-search-engine-choice-screen")
    options.add_experimental_option("excludeSwitches", ["enable-logging"])
    options.add_argument("--log-level=3")
    options.add_argument('--verbose')
    options.add_argument('--no-sandbox')
    options.add_argument('--ignore-certificate-errors')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--disable-extensions')
    options.add_argument('--disable-gpu')
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("prefs", {
        "download.default_directory": os.getcwd() + '\\images',
        "download.prompt_for_download": False,
        "download.directory_upgrade": True,
        "safebrowsing.enabled": True
    })
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    driver.implicitly_wait(5)
    return driver


def extract_data(source_code):
    tree = html.fromstring(source_code)
    table = tree.xpath('//form[@id="search"]/table')[0]
    rows = table.xpath('./tbody/tr/td')
    final_data = []
    one_row = {}
    for row in rows:
        has_hr = row.xpath('./hr')
        if has_hr:
            if one_row and one_row.get('Bk-Pg'):
                final_data.append(one_row)
            one_row = {}
            continue
        has_table = row.xpath('./table')
        if has_table:
            sub_rows = row.xpath('./table/tbody//tr')
            for sub_row in sub_rows:
                tds = [x.strip() for x in sub_row.xpath('./td//text()') if x.strip()]
                if len(tds) == 2:
                    keys = ['Gtee', 'Gtor']
                    for key in keys:
                        if tds[0].startswith(f'{key}:'):
                            if key in one_row:
                                one_row[key] += f' | {tds[1]}'
                            else:
                                one_row[key] = tds[1]
            continue
        image = row.xpath('./a[@title="View Document Image"]/@href')
        if image:
            one_row['Url'] = f'https://search.hampdendeeds.com{image[0]}'
        all_text = [x.replace('\xa0', ' ').strip() for x in row.xpath('./text()')]
        final_texts = []
        for text in all_text:
            text = text.split('  ')
            final_texts.extend(text)
        all_text = final_texts
        keys = ['Bk-Pg', 'Recorded', 'Inst #', 'Chg', 'Vfy', 'Sec', 'Type', 'Town', 'Addr']
        for text in all_text:
            for key in keys:
                if text.startswith(f'{key}:'):
                    one_row[key] = text.split(':', 1)[1].strip()
                    break
                elif text == 'Refers to Book:':
                    refer_to_book = row.xpath('./a')[0]
                    refer_to_book_value = refer_to_book.xpath('./text()')[0]
                    refer_to_book_link = refer_to_book.xpath('./@href')[0]
                    one_row['Refers to Book'] = refer_to_book_value
                    one_row['Refers to Book Link'] = f'https://search.hampdendeeds.com{refer_to_book_link}'
    if one_row and one_row.get('Bk-Pg'):
        final_data.append(one_row)
    return final_data


def read_from_image(imag_path):
    image = Image.open(imag_path)
    gray_image = image.convert('L')
    custom_config = r'--oem 3 --psm 6 -c tessedit_char_blacklist=_-—'
    text = pytesseract.image_to_string(gray_image, config=custom_config)
    date_match = re.search(r'on\s+or\s+before\s+([0-9]+/[0-9]+/[0-9]+)', text)
    if date_match:
        return date_match.group(1)
    return None


def extract_data_mortage(source_code):
    tree = html.fromstring(source_code)
    table = tree.xpath('//form[@id="search"]/div[@class="mainContent"]/table')[0]
    rows = table.xpath('./tbody/tr/td')
    one_row = {}
    for row in rows:
        has_hr = row.xpath('./hr')
        if has_hr:
            break
        has_table = row.xpath('./table')
        if has_table:
            sub_rows = row.xpath('./table/tbody//tr')
            for sub_row in sub_rows:
                tds = [x.strip() for x in sub_row.xpath('./td//text()') if x.strip()]
                if len(tds) == 2:
                    keys = ['Gtee', 'Gtor']
                    for key in keys:
                        if tds[0].startswith(f'{key}:'):
                            if key in one_row:
                                one_row[key] += f' | {tds[1]}'
                            else:
                                one_row[key] = tds[1]
            continue
        all_text = [x.replace('\xa0', ' ').strip() for x in row.xpath('./text()')]
        final_texts = []
        for text in all_text:
            text = text.split('  ')
            final_texts.extend(text)
        all_text = final_texts
        keys = ['Bk-Pg', 'Recorded', 'Inst #', 'Chg', 'Vfy', 'Sec', 'Type', 'Doc$', 'Desc', 'Town', 'Addr']
        for text in all_text:
            for key in keys:
                if text.startswith(f'{key}:'):
                    one_row[key] = text.split(':', 1)[1].strip()
                    break
                elif text == 'Refers to Book:':
                    refer_to_book = row.xpath('./a')[0]
                    refer_to_book_value = refer_to_book.xpath('./text()')[0]
                    refer_to_book_link = refer_to_book.xpath('./@href')[0]
                    one_row['Refers to Book'] = refer_to_book_value
                    one_row['Refers to Book Link'] = f'https://search.hampdendeeds.com{refer_to_book_link}'
                    break
                elif text.startswith('Ref By:'):
                    ref_by_text = text.split('Ref By: ', 1)[1].strip()
                    ref_by_url_value = row.xpath('./a/text()')[0]
                    reference_text = f'{ref_by_text} {ref_by_url_value}'
                    one_row['Ref By'] = one_row.get('Ref By', []) + [reference_text]
                    break
    return one_row


def extract_data_deed(source_code):
    tree = html.fromstring(source_code)
    table = tree.xpath('//form[@id="search"]/table')[0]
    rows = table.xpath('./tbody/tr/td')
    final_data = []
    one_row = {}
    for row in rows:
        has_hr = row.xpath('./hr')
        if has_hr:
            if one_row and one_row.get('Bk-Pg'):
                final_data.append(one_row)
            one_row = {}
            continue
        has_table = row.xpath('./table')
        if has_table:
            sub_rows = row.xpath('./table/tbody//tr')
            for sub_row in sub_rows:
                tds = [x.strip() for x in sub_row.xpath('./td//text()') if x.strip()]
                if len(tds) == 2:
                    keys = ['Gtee', 'Gtor']
                    for key in keys:
                        if tds[0].startswith(f'{key}:'):
                            if key in one_row:
                                one_row[key] += f' | {tds[1]}'
                            else:
                                one_row[key] = tds[1]
            continue
        all_text = [x.replace('\xa0', ' ').strip() for x in row.xpath('./text()')]
        final_texts = []
        for text in all_text:
            text = text.split('  ')
            final_texts.extend(text)
        all_text = final_texts
        keys = ['Bk-Pg', 'Recorded', 'Inst #', 'Chg', 'Vfy', 'Sec', 'Type', 'Desc', 'Doc$', 'Town', 'Addr']
        for text in all_text:
            for key in keys:
                if text.startswith(f'{key}:'):
                    one_row[key] = text.split(':', 1)[1].strip()
                    break
    if one_row and one_row.get('Bk-Pg'):
        final_data.append(one_row)
    return final_data


def extract_data_extra_mortages(source_code):
    tree = html.fromstring(source_code)
    table = tree.xpath('//form[@id="search"]/table')[0]
    rows = table.xpath('./tbody/tr/td')
    final_data = []
    one_row = {}
    for row in rows:
        has_hr = row.xpath('./hr')
        if has_hr:
            if one_row and one_row.get('Bk-Pg'):
                final_data.append(one_row)
            one_row = {}
            continue
        has_table = row.xpath('./table')
        if has_table:
            sub_rows = row.xpath('./table/tbody//tr')
            for sub_row in sub_rows:
                tds = [x.strip() for x in sub_row.xpath('./td//text()') if x.strip()]
                if len(tds) == 2:
                    keys = ['Gtee', 'Gtor']
                    for key in keys:
                        if tds[0].startswith(f'{key}:'):
                            if key in one_row:
                                one_row[key] += f' | {tds[1]}'
                            else:
                                one_row[key] = tds[1]
            continue
        all_text = [x.replace('\xa0', ' ').strip() for x in row.xpath('./text()')]
        final_texts = []
        for text in all_text:
            text = text.split('  ')
            final_texts.extend(text)
        all_text = final_texts
        keys = ['Bk-Pg', 'Recorded', 'Inst #', 'Chg', 'Vfy', 'Sec', 'Type', 'Desc', 'Doc$', 'Town', 'Addr']
        for text in all_text:
            for key in keys:
                if text.startswith(f'{key}:'):
                    one_row[key] = text.split(':', 1)[1].strip()
                    break
                elif text.startswith('Ref By:'):
                    ref_by_text = text.split('Ref By: ', 1)[1].strip()
                    ref_by_url_value = row.xpath('./a/text()')[0]
                    reference_text = f'{ref_by_text} {ref_by_url_value}'
                    one_row['Ref By'] = one_row.get('Ref By', []) + [reference_text]
                    break
    if one_row and one_row.get('Bk-Pg'):
        final_data.append(one_row)
    return final_data


if '__main__' == __name__:
    logger = logging.getLogger(__name__)

    # Set the log level
    logger.setLevel(logging.DEBUG)

    # Create a rotating file handler
    handler = RotatingFileHandler('woon_log_file.log', maxBytes=500000, backupCount=5)

    # Create a formatter for the file handler
    formatter = logging.Formatter('%(asctime)s :: %(levelname)s :: %(funcName)s in %(filename)s (l:%(lineno)d) :: %(message)s')

    # Add the formatter to the handler
    handler.setFormatter(formatter)

    # Add the handler to the logger
    logger.addHandler(handler)

    # Install coloredlogs
    coloredlogs.install(level='DEBUG', logger=logger)

    try:
        os.makedirs('images', exist_ok=True)
        driver = get_driver_chrome()
        if os.path.exists('data_start.json'):
            with open('data_start.json') as f:
                full_data = json.load(f)
        else:
            today = date.today()
            date_past = today.replace(month=today.month - 4)
            date_past = date_past.strftime('%m%d%Y')
            full_data = []
            for letter in tqdm(ascii_lowercase, desc='Extracting Data'):
                driver.get(f'https://search.hampdendeeds.com/ALIS/WW400R.HTM?W9PADR={letter}&W9ABR=ON&W9TOWN=*ALL&W9FDTA={date_past}&W9TDTA=&WSHTNM=WW414R00&WSIQTP=SY14AP&WSKYCD=T&WSWVER=2#schTerms')
                has_more = True
                while has_more:
                    sleep(5)
                    page_source = driver.page_source
                    data = extract_data(page_source)
                    if data:
                        full_data.extend(data)
                    else:
                        break
                    next_page = driver.find_element(By.XPATH, '//a[@class="nextPage" and text()="Next"]')
                    if next_page:
                        next_page.click()
                        rand_wait()
                    else:
                        has_more = False
                with open('data_start.json', 'w') as f:
                    json.dump(full_data, f)
        if os.path.exists('data_images.json'):
            with open('data_images.json') as f:
                full_new_data = json.load(f)
        else:
            image_link = {}
            full_new_data = []
            for data in full_data:
                image_path = image_link.get(data['Url'])
                if image_path:
                    continue
                bk_pg_id = data.get('Bk-Pg')
                local_path = f'images/{bk_pg_id}.TIF'
                if os.path.exists(local_path):
                    data['Local Path'] = local_path
                    full_new_data.append(data)
                    continue
                driver.get(data['Url'])
                rand_wait()
                image_url = driver.find_element(By.XPATH, '//a[text()="Download the Image"]').get_attribute('href')
                driver.get(image_url)
                rand_wait()
                download_path = f'images/{image_url.split("/")[-1].split(".")[0]}.tif'
                os.rename(download_path, local_path)
                image_link[data['Url']] = image_url
                data['Local Path'] = local_path
                full_new_data.append(data)
            sleep(10)
            with open('data_images.json', 'w') as f:
                json.dump(full_new_data, f)
        if os.path.exists('data_mortage.json'):
            with open('data_mortage.json') as f:
                rows_with_mortage = json.load(f)
        else:
            rows_with_mortage = []
            for row in tqdm(full_new_data, desc='Extracting Mortage Data'):
                driver.get(row['Refers to Book Link'])
                rand_wait()
                page_source = driver.page_source
                data = extract_data_mortage(page_source)
                row['Mortage Info'] = data
                del row['Refers to Book Link']
                rows_with_mortage.append(row)
            with open('data_mortage.json', 'w') as f:
                json.dump(rows_with_mortage, f)
        if os.path.exists('final_data.json'):
            with open('final_data.json') as f:
                final_data = json.load(f)
        else:
            final_data = []
            for row in tqdm(rows_with_mortage, desc='Extracting Dates'):
                court_date = read_from_image(row['Local Path'])
                row['Court Date'] = court_date
                del row['Url']
                final_data.append(row)
            with open('final_data.json', 'w') as f:
                json.dump(final_data, f)
        towns = {
            "AGAWAM": "AGA",
            "BLANDFORD": "BLFD",
            "BRIMFIELD": "BMF",
            "CHESTER": "CHES",
            "CHICOPEE": "CHIC",
            "EAST LONGMEADOW": "E+L",
            "GRANVILLE": "GVL",
            "HAMPDEN": "HAMP",
            "HAMPDEN COUNTY": "H+C",
            "HOLLAND": "HLND",
            "HOLYOKE": "HOL",
            "LONGMEADOW": "LONG",
            "LUDLOW": "LUD",
            "MONSON": "MONS",
            "MONTGOMERY": "MONT",
            "PALMER": "PAL",
            "RUSSELL": "RUSS",
            "SOUTHWICK": "SWK",
            "SPRINGFIELD": "SPD",
            "TOLLAND": "TOLL",
            "WALES": "WA",
            "WEST SPRINGFIELD": "W+S",
            "WESTFIELD": "WFD",
            "WILBRAHAM": "WILB"
        }
        if os.path.exists('final_data_deed.json'):
            with open('final_data_deed.json') as f:
                data_step_3 = json.load(f)
        else:
            data_step_3 = []
            key_data = {}
            for row in tqdm(final_data, desc='Step 3'):
                address = row.get('Addr')
                pattern = r'\s(?:RD|CIR|ST|AVE|DR|PL|BLVD|LN|TRAIL|CT|BLVD)\b$'
                address = re.sub(pattern, '', address)
                address = address.replace(' ', '+')
                town = row.get('Town')
                town_code = towns.get(town)
                full_key_search = f'{address}|{town_code}'
                if full_key_search in key_data:
                    row['Sale Activity'] = key_data[full_key_search]
                    data_step_3.append(row)
                    continue
                driver.get(f'https://search.hampdendeeds.com/ALIS/WW400R.HTM?W9PADR={address}&W9ABR=*DD&W9TOWN={town_code}&W9FDTA=&W9TDTA=&WSHTNM=WW414R00&WSIQTP=SY14AP&WSKYCD=T&WSWVER=2')
                has_more = True
                data_current = []
                while has_more:
                    sleep(5)
                    page_source = driver.page_source
                    data = extract_data_deed(page_source)
                    if data:
                        data_current.extend(data)
                    else:
                        break
                    next_page = driver.find_element(By.XPATH, '//a[@class="nextPage" and text()="Next"]')
                    if next_page:
                        next_page.click()
                        rand_wait()
                    else:
                        has_more = False
                row['Sale Activity'] = data_current
                data_step_3.append(row)
                key_data[full_key_search] = data_current
            with open('final_data_deed.json', 'w') as f:
                json.dump(data_step_3, f)
        if os.path.exists('final_data_mortages.json'):
            with open('final_data_mortages.json') as f:
                data_step_4 = json.load(f)
        else:
            data_step_4 = []
            key_data = {}
            for row in tqdm(data_step_3, desc='Step 4'):
                address = row.get('Addr')
                pattern = r'\s(?:RD|CIR|ST|AVE|DR|PL|BLVD|LN|TRAIL|CT|BLVD)\b$'
                address = re.sub(pattern, '', address)
                address = address.replace(' ', '+')
                town = row.get('Town')
                town_code = towns.get(town)
                all_dates = [x['Recorded'].split(' ', 1)[0] for x in row['Sale Activity']]
                if not all_dates:
                    row['Additional Mortage'] = []
                    data_step_4.append(row)
                    continue
                latest_date = max(all_dates, key=lambda x: datetime.strptime(x, '%m-%d-%Y'))
                latest_date = latest_date.replace('-', '')
                full_key_search = f'{address}|{town_code}|{latest_date}'
                if full_key_search in key_data:
                    row['Additional Mortage'] = key_data[full_key_search]
                    data_step_4.append(row)
                    continue
                driver.get(f'https://search.hampdendeeds.com/ALIS/WW400R.HTM?W9PADR={address}&W9ABR=MTG&W9TOWN={town_code}&W9FDTA={latest_date}&W9TDTA=&WSHTNM=WW414R00&WSIQTP=SY14AP&WSKYCD=T&WSWVER=2')
                has_more = True
                data_current = []
                prev_ids = []
                while has_more:
                    rand_wait()
                    page_source = driver.page_source
                    data = extract_data_extra_mortages(page_source)
                    data = [x for x in data if x['Bk-Pg'] not in prev_ids]
                    if data:
                        data_current.extend(data)
                        prev_ids.extend([x['Bk-Pg'] for x in data])
                    else:
                        break
                    next_page = driver.find_element(By.XPATH, '//a[@class="nextPage" and text()="Next"]')
                    if next_page:
                        next_page.click()
                        rand_wait()
                    else:
                        has_more = False
                row['Additional Mortage'] = data_current
                data_step_4.append(row)
                key_data[full_key_search] = data_current
            with open('final_data_mortages.json', 'w') as f:
                json.dump(data_step_4, f)
        if os.path.exists('full_final_data.json'):
            with open('full_final_data.json') as f:
                full_final_data = json.load(f)
        else:
            full_final_data = []
            for row in data_step_4:
                keys = ['Gtor', 'Gtee']
                for x in keys:
                    row[x] = row[x].split(' | ')
                    row['Mortage Info'][x] = row['Mortage Info'][x].split(' | ')
                sales = []
                for y in row['Sale Activity']:
                    for x in keys:
                        y[x] = y.get(x, '').split(' | ')
                    sales.append(y)
                row['Sale Activity'] = sales
                mortages = []
                for y in row['Additional Mortage']:
                    for x in keys:
                        y[x] = y[x].split(' | ')
                    ref_by = []
                    is_discharge = False
                    discharge = None
                    for x in y.get('Ref By', []):
                        if not is_discharge:
                            if ' Discharge Of Mortgage In book: ' in x:
                                is_discharge = True
                                s, discharge = x.split(' Discharge Of Mortgage In book: ')
                                ref_by.append(s)
                                continue
                            continue
                        ref_by.append(x)
                    y['Ref By'] = ref_by
                    y['IsDischargeMortage'] = is_discharge
                    y['Discharge of Mortage In book'] = discharge
                    mortages.append(y)
                row['Additional Mortage'] = mortages
                full_final_data.append(row)
            with open('full_final_data.json', 'w') as f:
                json.dump(full_final_data, f)
        full_final_data = [{
            "Source": "WOON",
            "County": "Hampden",
            **row
        } for row in full_final_data]
        with open('final_updated.json', 'w') as f:
            json.dump(full_final_data, f)
        driver.quit()
    except Exception as e:
        logger.exception(e)
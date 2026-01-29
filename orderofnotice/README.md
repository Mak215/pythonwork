## Installation
1. Download the files.
2. Install Python 3.8 or later.
3. Install Tessaract OCR from the following link: [Tesseract OCR](https://tesseract-ocr.github.io/tessdoc/Downloads.html)
4. Install virtualenv using the following command:
```bash
pip install virtualenv
```
5. Create a virtual environment using the following command:
```bash
python -m virtualenv venv
```
6. Activate the virtual environment using the following command:
```bash
venv\Scripts\activate.bat
```
7. Install the required packages using the following command:
```bash
pip install -r requirements.txt
```


## Run Scraper
1. Update Line `269` if you want to get data more than 4 months ago `date_past = today.replace(month=today.month - 4)`.
2. Run the following command to scrape the data:
```bash
python scraper.py
```


## Push the Data to the Database
1. Login to Azure Portal, and get the Cosmos DB URI and Key.
2. Update `cosmos_uri`, `cosmos_key`, `database_name`, `container_name` in the `data_insert.py` file.
3. Run the following command to push the data to the database:
```bash
python data_insert.py
```
4. Go to the Azure Portal and check the data in the Cosmos DB.

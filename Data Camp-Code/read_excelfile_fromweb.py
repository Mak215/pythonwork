# Import packages
import pandas as pdS
from urllib.request import urlretrieve

# Assign url of file: url
url = 'https://assets.datacamp.com/course/importing_data_into_r/latitude.xls'
urlretrieve(url, 'latitude.xls')

# Read in all sheets of Excel file: xls
xls = pd.read_excel('latitude.xls', sheet_name=None)

# Print the sheet names to the shell
print(xls.keys())

# Print the head of the first sheet (using its name, NOT its index)
first_sheet_name = list(xls.keys())[0]
print(xls[first_sheet_name].head())

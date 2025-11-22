import requests
import json
import datetime
import pandas as pd
from difflib import get_close_matches

# Create the DataFrame to store ingredients and timestamps
ingredients_df = pd.DataFrame(columns=['ingredient', 'timestamp', 'date'])

# Prompt the user for the UPC code of the food item they want to look up
upc = input("Enter the UPC code of the food item you want to look up: ")

#Check if the UPC code entered is valid
if not upc.isdigit() or len(upc) != 12:
    print("Invalid UPC code. Please enter a 12 digit number.")
    exit()

# Make a GET request to the Open Food Facts API
response = requests.get(f'https://world.openfoodfacts.org/api/v0/product/{upc}.json')

# Parse the JSON response
data = json.loads(response.text)

# Check if the product key exists in the JSON object
if 'product' not in data:
    print(f"Invalid UPC code {upc}. No product found.")
    exit()

# Extract the ingredient list and timestamp from the response
ingredient_list = data.get('product', {}).get('ingredients', [])

# Handle missing last_modified_t field
if 'last_modified_t' in data['product']:
    dt = datetime.datetime.fromtimestamp(int(data['product']['last_modified_t']))
else:
    # Use current timestamp if last_modified_t is not available
    dt = datetime.datetime.now()

timestamp = dt.strftime('%H:%M %d-%m-%Y')
date_only = dt.strftime('%d-%m-%Y')

# Extract ingredient text strings
ingredient_texts = [ingredient.get('text', '') for ingredient in ingredient_list if ingredient.get('text', '')]

# Normalize ingredient names by finding similar ingredients
norm_ingredient_list = []
for text in ingredient_texts:
    # Compare against other ingredient texts to find duplicates with slight variations
    matches = get_close_matches(text, ingredient_texts, n=1, cutoff=0.8)
    if matches:
        norm_text = matches[0]
        norm_ingredient_list.append(norm_text)
    else:
        norm_ingredient_list.append(text)

# Remove duplicates
norm_ingredient_list = list(set(norm_ingredient_list))

# Create the report
product_name = data.get('product', {}).get('product_name', 'Unknown Product')
report = "\n"
report += "Ingredient Report\n"
report += "UPC: " + upc + "\n"
report += "Product Name: " + product_name + "\n"
report += "Timestamp: " + timestamp + "\n"

# Iterate through the ingredient list and add each ingredient to the report
for ingredient in norm_ingredient_list:
    report += "Ingredient: " + ingredient + "\n"
    report += "---\n"

#Print the report
print(report)

#Ask the user if they want to add the ingredients to the daily food log
add_to_log = input("Add these ingredients to daily food log? (Y/N) ")

#If the user enters Y, add each ingredient and timestamp to the DataFrame
if add_to_log.upper() == 'Y':
    for ingredient in norm_ingredient_list:
        ingredients_df = pd.concat([ingredients_df, pd.DataFrame({'ingredient': ingredient, 'timestamp': timestamp, 'date': date_only}, index=[0])], ignore_index=True)

#Display a report of all ingredients entered for the current day
ingredient_count = ingredients_df[ingredients_df['date'] == date_only].groupby('ingredient').size().reset_index(name='count')

if ingredient_count.shape[0]>0:
    print("Daily Food Log for " + date_only + "\n")
    print(ingredient_count)
else:
    print("No ingredients have been added to the Daily Food Log for " + date_only)

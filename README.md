Bread Price Comparison Dashboard:
This project is a Streamlit-based dashboard that scrapes and compares bread prices across three online grocery platforms: Blinkit, Zepto, and BigBasket. It uses web scraping techniques to collect product data, performs similarity matching to group similar products, and visualizes the results in an interactive dashboard.

Table of Contents:
    Features
    Prerequisites
    Installation
    Running the Project
    File Structure
    How It Works
    Troubleshooting
    Assumptions

Features:

Scrapes bread product data (name, brand, weight, price) from Blinkit, Zepto, and BigBasket.
Uses a hybrid scraping approach: Playwright for Blinkit and Zepto, and requests for BigBasket.
Performs similarity matching using SentenceTransformers to group similar products.
Generates a Streamlit dashboard displaying:
Raw scraped data.
Summary statistics by platform (min, max prices).
Price comparisons for similar products.
Platform-specific product filtering.

Saves scraped data and comparison results to CSV files.

Prerequisites:

Python 3.8 or higher
A compatible web browser for Playwright (Chromium-based browsers recommended)
Internet connection for web scraping
PIN code set to 400001 (Mumbai, India) for Blinkit and Zepto; modify as needed for your location

Installation:

Clone or download the project to your local machine.

Install dependencies from requirements.txt:
pip install -r requirements.txt

Required packages:

streamlit
pandas
plotly
playwright
beautifulsoup4
requests
sentence-transformers
numpy


Install Playwright browsers:
playwright install

Running the Project:

Run the main script to scrape data and generate CSV files:
python main.py

This will:

Scrape product data from Blinkit, Zepto, and BigBasket.
Perform similarity matching to group similar products.
Save scraped data to bread_prices_new.csv.
Save price comparison results to similar_price_comparison.csv.


Launch the Streamlit dashboard:
streamlit run dashboard.py

This will start a local web server (typically at http://localhost:8501) to view the interactive dashboard.


File Structure

main.py: Main script for web scraping and similarity matching.
dashboard.py: Streamlit dashboard for data visualization.
bread_prices_new.csv: Output file containing scraped product data.
similar_price_comparison.csv: Output file containing price comparisons for similar products.
requirements.txt: List of Python dependencies.
README.md: This documentation file.

How It Works

Scraping:

Blinkit and Zepto: Uses Playwright to handle dynamic content, with a 60-second timeout for page loading and a 30-second timeout for product list selectors.
BigBasket: Uses requests for faster static content scraping.
Scrapes up to 30 products per platform to avoid excessive load.
Applies rate limiting with a 2-second delay between requests.

Similarity Matching:

Uses the all-MiniLM-L6-v2 SentenceTransformer model to compute embeddings for product names.
Groups similar products based on a cosine similarity threshold of 0.8.
Identifies the best deal (lowest price) within each group.

Dashboard:

Displays raw data, platform summaries, similar product comparisons, and filtered views.
Includes insights about best deals and scraping methodology.

Troubleshooting

Selector Issues: If no products are scraped, check the product_list_selector or item_selectors in main.py for changes in website structure.
FileNotFoundError: If similar_price_comparison.csv is missing, run main.py first to generate it.
Timeout Errors: Increase timeouts in main.py (e.g., page.goto(timeout=60000)) or check internet connectivity.
PIN Code Issues: Update the pincode parameter in the search_url for Blinkit and Zepto to match your location.
Playwright Errors: Ensure playwright install was run and a compatible browser is installed.

Assumptions

The dashboard assumes data was scraped at time while the program is running.
Modify PIN codes in main.py (search_url for Blinkit and Zepto) for accurate regional pricing.
The similarity threshold (0.8) in main.py can be adjusted for stricter or looser product matching.
Scraping may fail if websites block requests or change their structure.
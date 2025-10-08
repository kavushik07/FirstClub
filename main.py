from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import requests
import pandas as pd
import time
from sentence_transformers import SentenceTransformer, util
import numpy as np

#Platforms Used Blinkit,Zepto,BigBasket
platforms = {
    "blinkit": {
        "name": "Blinkit",
        "search_url": "https://blinkit.com/s/?q=bread&pincode=400001",
        "product_list_selector": "div[id][role='button'][class*='tw-relative']",
        "item_selectors": {
            "name": "div.tw-text-300.tw-font-semibold.tw-line-clamp-2",
            "brand": None,
            "weight": "div.tw-text-200.tw-font-medium.tw-line-clamp-1",
            "price": "div.tw-text-200.tw-font-semibold"
        },
        "use_playwright": True
    },
    "zepto": {
        "name": "Zepto",
        "search_url": "https://www.zeptonow.com/search?query=bread&pincode=400001",
        "product_list_selector": "div.c5SZXs.ccdFPa",
        "item_selectors": {
            "name": "div[data-slot-id='ProductName'] span",
            "brand": None,
            "weight": "div[data-slot-id='PackSize'] span",
            "price": "p.cGFDG0.cB6nZL"
        },
        "use_playwright": True
    },
    "bigbasket": {
        "name": "BigBasket",
        "search_url": "https://www.bigbasket.com/ps/?q=bread",
        "product_list_selector": "li.PaginateItems___StyledLi-sc-1yrbjdr-0",
        "item_selectors": {
            "brand": "span.BrandName___StyledLabel2-sc-hssfrl-1",
            "name": "div.break-words h3",
            "weight": "span.PackSelector___StyledLabel-sc-1lmu4hv-0",
            "price": "span.Pricing___StyledLabel-sc-pldi2d-1"
        },
        "use_playwright": False
    }
}

def scrape_products(platform_key, query):
    platform = platforms[platform_key]
    url = platform['search_url']
    print(f"Fetching from: {url}")
    
    products = []
    if platform.get("use_playwright", False):
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            try:
                page.set_extra_http_headers({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"})
                page.goto(url, timeout=60000)
                try:
                    page.wait_for_selector(platform['product_list_selector'], timeout=30000, state="visible")
                except Exception as e:
                    print(f"Warning: Product list selector not found for {platform['name']}: {e}")
                    print("Falling back to page load wait...")
                    page.wait_for_load_state("networkidle")
                time.sleep(5)
                content = page.content()
                soup = BeautifulSoup(content, "lxml")
            except Exception as e:
                print(f"Error scraping {platform['name']} with Playwright: {e}")
                return products
            finally:
                browser.close()
    else:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        try:
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, "lxml")
        except requests.RequestException as e:
            print(f"Error fetching {platform['name']} with requests: {e}")
            return products
    
    product_selector = platform['product_list_selector']
    product_elements = soup.select(product_selector)
    
    if not product_elements:
        print(f"No products found for {platform['name']}. Check selector or page content.")
        return products
    
    for product in product_elements[:30]:  # Up to 30 products
        get_text = lambda selector: (product.select_one(selector).get_text(strip=True)
                                     if selector and product.select_one(selector) else None)
        
        name = get_text(platform['item_selectors']['name'])
        brand = get_text(platform['item_selectors']['brand']) if platform['item_selectors']['brand'] else None
        weight = get_text(platform['item_selectors']['weight'])
        price = get_text(platform['item_selectors']['price'])
        
        if not brand and name:
            brand = name.split()[0] if ' ' in name else "Unknown"
        
        if name and price:
            products.append({
                "platform": platform['name'],
                "brand": brand,
                "name": name,
                "weight": weight,
                "price": price
            })
        else:
            print(f"Skipping product in {platform['name']}: name={name}, price={price}")
    
    print(f"Scraped {len(products)} products from {platform['name']}")
    time.sleep(2)  #Rate limiting
    return products

def match_products(products, similarity_threshold=0.8):
    df = pd.DataFrame(products)
    if df.empty:
        print("No products to match. DataFrame is empty.")
        return df, {}
    
    df['price_float'] = df['price'].str.replace('₹', '').str.extract(r'(\d+\.\d+|\d+)').astype(float)
    
    unique_names = df['name'].unique().tolist()
    
    try:
        #pre-trained SentenceTransformer model
        model = SentenceTransformer('all-MiniLM-L6-v2')
        
        embeddings = model.encode(unique_names, convert_to_tensor=True)
        
        similarity_matrix = util.cos_sim(embeddings, embeddings).numpy()
        
        similar_groups = {}
        for i in range(len(unique_names)):
            for j in range(i + 1, len(unique_names)):
                sim_score = similarity_matrix[i, j]
                if sim_score > similarity_threshold:
                    name1, name2 = unique_names[i], unique_names[j]
                    if name1 not in similar_groups:
                        similar_groups[name1] = []
                    if name2 not in similar_groups:
                        similar_groups[name2] = []
                    similar_groups[name1].append(name2)
                    similar_groups[name2].append(name1)
        
        group_id = 0
        processed = set()
        groups = {}
        for name in unique_names:
            if name not in processed:
                group = {name} | set(similar_groups.get(name, []))
                for g_name in group:
                    groups[g_name] = group_id
                    processed.add(g_name)
                group_id += 1
        
        df['group'] = df['name'].map(groups).fillna(-1).astype(int)
        
        best_deals = df.loc[df.groupby('group')['price_float'].idxmin()]
        df['best_deal'] = df['name'].isin(best_deals['name'])
        
        price_comparison = []
        for group in df['group'].unique():
            if group >= 0: 
                group_df = df[df['group'] == group]
                if len(group_df) > 1: 
                    min_price = group_df['price_float'].min()
                    best_deal = group_df.loc[group_df['price_float'].idxmin()]
                    similar_names = group_df['name'].tolist()
                    price_comparison.append({
                        'similar_names': ', '.join(similar_names),
                        'lowest_price': min_price,
                        'best_platform': best_deal['platform'],
                        'best_product': best_deal['name'],
                        'best_price': best_deal['price']
                    })
        
        comparison_df = pd.DataFrame(price_comparison)
        comparison_df.to_csv('similar_price_comparison.csv', index=False)
        print("Price comparison for similar names saved to 'similar_price_comparison.csv'")
        
        return df, similar_groups
    
    except Exception as e:
        print(f"Error in similarity matching: {e}")
        return df, {}

#Main function
if __name__ == "__main__":
    query = "bread"
    all_products = []
    
    for platform_key in platforms:
        products = scrape_products(platform_key, query)
        all_products.extend(products)
    
    df, matched_groups = match_products(all_products)
    
    if not df.empty:
        print("\nMatched Products:")
        print(df[['platform', 'brand', 'name', 'weight', 'price', 'best_deal']])
    else:
        print("\nNo matched products to display.")
    
    if not df.empty:
        summary = df.groupby('platform')['price_float'].agg(['mean', 'min', 'max']).round(2)
        print("\nSummary Statistics:")
        print(summary)
    
    if not df.empty:
        df.to_csv("bread_prices_new.csv", index=False)
        print("Data saved to bread_prices_new.csv")
    else:
        print("No data scraped. Check website access or selectors.")
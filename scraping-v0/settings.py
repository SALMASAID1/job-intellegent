import os
from dotenv import load_dotenv

# 1. Load the .env file into the system environment
load_dotenv()

# 2. Assign the environment variables to Scrapy Settings
# This makes them accessible via 'self.settings' in any spider
SERPAPI_API_KEY = os.getenv("SERPAPI_API_KEY")

# Other standard Scrapy settings
BOT_NAME = "scraping"
SPIDER_MODULES = ["scraping.spiders"]
NEWSPIDER_MODULE = "scraping.spiders"
ROBOTSTXT_OBEY = False
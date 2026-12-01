import os
from dotenv import load_dotenv

load_dotenv()

# Scrapy settings for scraping project
#
# For simplicity, this file contains only settings considered important or
# commonly used. You can find more settings consulting the documentation:
#
#     https://docs.scrapy.org/en/latest/topics/settings.html
#     https://docs.scrapy.org/en/latest/topics/downloader-middleware.html
#     https://docs.scrapy.org/en/latest/topics/spider-middleware.html

BOT_NAME = "scraping"

SPIDER_MODULES = ["scraping.spiders"]
NEWSPIDER_MODULE = "scraping.spiders"

ADDONS = {}


# Crawl responsibly by identifying yourself (and your website) on the user-agent
#USER_AGENT = "scraping (+http://www.yourdomain.com)"

# Obey robots.txt rules
ROBOTSTXT_OBEY = False

# Concurrency and throttling settings
CONCURRENT_REQUESTS = 5
CONCURRENT_REQUESTS_PER_DOMAIN = 5
DOWNLOAD_DELAY = 0.5

# Disable cookies (enabled by default)
#COOKIES_ENABLED = False

# Disable Telnet Console (enabled by default)
#TELNETCONSOLE_ENABLED = False

# Override the default request headers:
#DEFAULT_REQUEST_HEADERS = {
#    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
#    "Accept-Language": "en",
#}

# Enable or disable spider middlewares
# See https://docs.scrapy.org/en/latest/topics/spider-middleware.html
#SPIDER_MIDDLEWARES = {
#    "scraping.middlewares.ScrapingSpiderMiddleware": 543,
#}

# Enable or disable downloader middlewares
# See https://docs.scrapy.org/en/latest/topics/downloader-middleware.html
#DOWNLOADER_MIDDLEWARES = {
#    "scraping.middlewares.ScrapingDownloaderMiddleware": 543,
#}

# Enable or disable extensions
# See https://docs.scrapy.org/en/latest/topics/extensions.html
#EXTENSIONS = {
#    "scrapy.extensions.telnet.TelnetConsole": None,
#}

# Configure item pipelines
# See https://docs.scrapy.org/en/latest/topics/item-pipeline.html
# Pipeline chain: Clean → NLP (spaCy) → Persist (PostgreSQL)
# Lower number = higher priority (runs first)
ITEM_PIPELINES = {
    "scraping.pipelines.CleaningPipeline": 100,   # Dedup + validation
    "scraping.pipelines.NLPPipeline": 200,         # Skill extraction (spaCy)
    "scraping.pipelines.PostgresPipeline": 300,    # Upsert to Postgres
}

# Enable and configure the AutoThrottle extension (disabled by default)
# See https://docs.scrapy.org/en/latest/topics/autothrottle.html
#AUTOTHROTTLE_ENABLED = True
# The initial download delay
#AUTOTHROTTLE_START_DELAY = 5
# The maximum download delay to be set in case of high latencies
#AUTOTHROTTLE_MAX_DELAY = 60
# The average number of requests Scrapy should be sending in parallel to
# each remote server
#AUTOTHROTTLE_TARGET_CONCURRENCY = 1.0
# Enable showing throttling stats for every response received:
#AUTOTHROTTLE_DEBUG = False

# Enable and configure HTTP caching (disabled by default)
# See https://docs.scrapy.org/en/latest/topics/downloader-middleware.html#httpcache-middleware-settings
#HTTPCACHE_ENABLED = True
#HTTPCACHE_EXPIRATION_SECS = 0
#HTTPCACHE_DIR = "httpcache"
#HTTPCACHE_IGNORE_HTTP_CODES = []
#HTTPCACHE_STORAGE = "scrapy.extensions.httpcache.FilesystemCacheStorage"

# Set settings whose default value is deprecated to a future-proof value
FEED_EXPORT_ENCODING = "utf-8"
# Scrapy logs request URLs at DEBUG; the ScrapingBee key is part of its URL.
# INFO keeps Airflow logs useful without exposing that credential.
LOG_LEVEL = os.getenv("SCRAPY_LOG_LEVEL", "INFO")


FEEDS = {
    # The %(name)s placeholder automatically swaps with the spider's "name" attribute
    # The %(time)s placeholder adds a timestamp so you don't overwrite yesterday's data
    'data/raw/%(name)s/%(name)s_%(time)s.json': {
        'format': 'json',
        'encoding': 'utf8',
        'store_empty': False,
        'fields': None,  # Exports all fields in JobItem
        'indent': 4,
    }
}


# France travail load from .env
FT_CLIENT_ID = os.getenv("FT_CLIENT_ID")
FT_CLIENT_SECRET = os.getenv("FT_CLIENT_SECRET")
FT_TOKEN_URL = os.getenv("FT_TOKEN_URL")
FT_API_URL = os.getenv("FT_API_URL")
FT_SCOPE = os.getenv("FT_SCOPE", "api_offresdemploiv2 o2dsoffre")



SCRAPINGBEE_API_KEY = os.getenv("SCRAPINGBEE_API_KEY")
SERPAPI_API_KEY = os.getenv("SERPAPI_API_KEY")

DOWNLOADER_MIDDLEWARES = {
    'scrapy.downloadermiddlewares.useragent.UserAgentMiddleware': None,
    'scraping.middlewares.RandomUserAgentMiddleware': 400,
    # ScrapingBee should run BEFORE the ProxyRotator
    'scraping.middlewares.ScrapingBeeMiddleware': 500, 
    'scraping.middlewares.ProxyRotatorMiddleware': 610,
}


raw_proxies = os.getenv("PROXY_LIST", "").split(",")
PROXY_LIST = [p.strip() for p in raw_proxies if p.strip()]


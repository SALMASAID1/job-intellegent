# # Define here the models for your spider middleware
# #
# # See documentation in:
# # https://docs.scrapy.org/en/latest/topics/spider-middleware.html

# from scrapy import signals

# # useful for handling different item types with a single interface
# from itemadapter import ItemAdapter


# class ScrapingSpiderMiddleware:
#     # Not all methods need to be defined. If a method is not defined,
#     # scrapy acts as if the spider middleware does not modify the
#     # passed objects.

#     @classmethod
#     def from_crawler(cls, crawler):
#         # This method is used by Scrapy to create your spiders.
#         s = cls()
#         crawler.signals.connect(s.spider_opened, signal=signals.spider_opened)
#         return s

#     def process_spider_input(self, response, spider):
#         # Called for each response that goes through the spider
#         # middleware and into the spider.

#         # Should return None or raise an exception.
#         return None

#     def process_spider_output(self, response, result, spider):
#         # Called with the results returned from the Spider, after
#         # it has processed the response.

#         # Must return an iterable of Request, or item objects.
#         for i in result:
#             yield i

#     def process_spider_exception(self, response, exception, spider):
#         # Called when a spider or process_spider_input() method
#         # (from other spider middleware) raises an exception.

#         # Should return either None or an iterable of Request or item objects.
#         pass

#     async def process_start(self, start):
#         # Called with an async iterator over the spider start() method or the
#         # matching method of an earlier spider middleware.
#         async for item_or_request in start:
#             yield item_or_request

#     def spider_opened(self, spider):
#         spider.logger.info("Spider opened: %s" % spider.name)


# class ScrapingDownloaderMiddleware:
#     # Not all methods need to be defined. If a method is not defined,
#     # scrapy acts as if the downloader middleware does not modify the
#     # passed objects.

#     @classmethod
#     def from_crawler(cls, crawler):
#         # This method is used by Scrapy to create your spiders.
#         s = cls()
#         crawler.signals.connect(s.spider_opened, signal=signals.spider_opened)
#         return s

#     def process_request(self, request, spider):
#         # Called for each request that goes through the downloader
#         # middleware.

#         # Must either:
#         # - return None: continue processing this request
#         # - or return a Response object
#         # - or return a Request object
#         # - or raise IgnoreRequest: process_exception() methods of
#         #   installed downloader middleware will be called
#         return None

#     def process_response(self, request, response, spider):
#         # Called with the response returned from the downloader.

#         # Must either;
#         # - return a Response object
#         # - return a Request object
#         # - or raise IgnoreRequest
#         return response

#     def process_exception(self, request, exception, spider):
#         # Called when a download handler or a process_request()
#         # (from other downloader middleware) raises an exception.

#         # Must either:
#         # - return None: continue processing this exception
#         # - return a Response object: stops process_exception() chain
#         # - return a Request object: stops process_exception() chain
#         pass

#     def spider_opened(self, spider):
#         spider.logger.info("Spider opened: %s" % spider.name)

import random


class ScrapingBeeMiddleware:
    def __init__(self, api_key):
        self.api_key = api_key
        self.api_url = "https://app.scrapingbee.com/api/v1/"
    
    @classmethod
    def from_crawler(cls, crawler):
        # Pull API key from settings
        return cls(crawler.settings.get('SCRAPINGBEE_API_KEY'))
    
    def process_request(self, request, spider):
        # 1. Only act if the explicit flag is True
        if not request.meta.get('use_scrapingbee'):
            return None

        if not self.api_key:
            spider.logger.error(" ScrapingBee API Key missing in .env!")
            return None

        # 2. SENIOR FIX: "Consume" the flag immediately to prevent infinite recursion
        # Scrapy sends replaced requests back to the start of the middleware chain.
        request.meta['use_scrapingbee'] = False

        params = {
            'api_key': self.api_key,
            'url': request.url,
            'render_js': request.meta.get('render_js', 'false'),
            'block_ads': 'true',
        }

        new_url = f"{self.api_url}?{urlencode(params)}"
        spider.logger.debug(f"🐝 ScrapingBee transformation applied: {request.url[:50]}...")

        # 3. SENIOR FIX: Ensure no other proxy touches this premium API call
        request.meta['proxy'] = None 
        
        return request.replace(url=new_url)

class RandomUserAgentMiddleware:
    def __init__(self):
        # SENIOR FIX: use_external_data=False stops connectivity warnings in logs
        self.ua = UserAgent(browsers=['chrome', 'edge', 'firefox'])

    def process_request(self, request, spider):
        # Senior Bypass: Don't rotate for official APIs or ScrapingBee itself
        if getattr(spider.config, 'is_api', False) or 'scrapingbee.com' in request.url:
            return None
        
        user_agent = self.ua.random 
        request.headers['User-Agent'] = user_agent

class ProxyRotatorMiddleware:
    def __init__(self, proxies):
        self.proxies = proxies

    @classmethod
    def from_crawler(cls, crawler):
        # Pull list from settings populated by .env
        return cls(crawler.settings.get('PROXY_LIST'))

    def process_request(self, request, spider):
        # 1. SENIOR FIX: Bypass if spider is an API or using ScrapingBee
        if getattr(spider.config, 'is_api', False) or 'scrapingbee.com' in request.url:
            return None
        
        # Don't add a second proxy if ScrapingBee transformation already occurred
        if request.meta.get('use_scrapingbee') is False:
            return None

        if self.proxies:
            proxy = random.choice(self.proxies)
            
            # 2. SENIOR FIX: Defensive check for empty strings to prevent AssertionError
            if not proxy or proxy.strip() == "":
                return None

            if not proxy.startswith('http'):
                proxy = f'http://{proxy}'
            
            request.meta['proxy'] = proxy
            spider.logger.debug(f"🌍 Routing through IP: {proxy}")


class ScrapingSpiderMiddleware:
    # Not all methods need to be defined. If a method is not defined,
    # scrapy acts as if the spider middleware does not modify the
    # passed objects.

    @classmethod
    def from_crawler(cls, crawler):
        # This method is used by Scrapy to create your spiders.
        s = cls()
        crawler.signals.connect(s.spider_opened, signal=signals.spider_opened)
        return s

    def process_spider_input(self, response, spider):
        # Called for each response that goes through the spider
        # middleware and into the spider.

        # Should return None or raise an exception.
        return None

    def process_spider_output(self, response, result, spider):
        # Called with the results returned from the Spider, after
        # it has processed the response.

        # Must return an iterable of Request, or item objects.
        for i in result:
            yield i

    def process_spider_exception(self, response, exception, spider):
        # Called when a spider or process_spider_input() method
        # (from other spider middleware) raises an exception.

        # Should return either None or an iterable of Request or item objects.
        pass

    async def process_start(self, start):
        # Called with an async iterator over the spider start() method or the
        # matching method of an earlier spider middleware.
        async for item_or_request in start:
            yield item_or_request

    def spider_opened(self, spider):
        spider.logger.info("Spider opened: %s" % spider.name)


class ScrapingDownloaderMiddleware:
    # Not all methods need to be defined. If a method is not defined,
    # scrapy acts as if the downloader middleware does not modify the
    # passed objects.

    @classmethod
    def from_crawler(cls, crawler):
        # This method is used by Scrapy to create your spiders.
        s = cls()
        crawler.signals.connect(s.spider_opened, signal=signals.spider_opened)
        return s

    def process_request(self, request, spider):
        # Called for each request that goes through the downloader
        # middleware.

        # Must either:
        # - return None: continue processing this request
        # - or return a Response object
        # - or return a Request object
        # - or raise IgnoreRequest: process_exception() methods of
        #   installed downloader middleware will be called
        return None

    def process_response(self, request, response, spider):
        # Called with the response returned from the downloader.

        # Must either;
        # - return a Response object
        # - return a Request object
        # - or raise IgnoreRequest
        return response

    def process_exception(self, request, exception, spider):
        # Called when a download handler or a process_request()
        # (from other downloader middleware) raises an exception.

        # Must either:
        # - return None: continue processing this exception
        # - return a Response object: stops process_exception() chain
        # - return a Request object: stops process_exception() chain
        pass

    def spider_opened(self, spider):
        spider.logger.info("Spider opened: %s" % spider.name)

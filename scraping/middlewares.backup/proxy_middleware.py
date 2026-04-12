import random
import base64

class ProxyRotatorMiddleware:
    # IMPORTANT: Free proxies usually won't work for Indeed.
    # You need at least 10-20 working proxies to see results.
    PROXIES = [
        # Put your working proxies here
        "http://65.108.159.129:8081",
        "http://20.27.14.220:8561",
        "hhtp://103.113.70.189:1081"
    ]

    def process_request(self, request, spider):
        if self.PROXIES:
            chosen_proxy = random.choice(self.PROXIES)
            
            if "@" in chosen_proxy:
                protocol, rest = chosen_proxy.split("://")
                auth_parts, address = rest.split("@")
                request.meta["proxy"] = f"{protocol}://{address}"
                auth_header = "Basic " + base64.b64encode(auth_parts.encode()).decode()
                request.headers["Proxy-Authorization"] = auth_header
            else:
                request.meta["proxy"] = chosen_proxy
            
            # Log which proxy is being used to help you debug
            spider.logger.debug(f"Using Proxy: {request.meta['proxy']}")
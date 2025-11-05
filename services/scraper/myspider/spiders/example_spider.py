import scrapy
import json

class ExampleSpider(scrapy.Spider):
    name = "example"
    start_urls = ["https://example.com"]

    def parse(self, response):
        yield {
            "url": response.url,
            "status": response.status,
            "html": response.text[:2000]  # store partial HTML to avoid huge payload in demo
        }

import scrapy
from bs4 import BeautifulSoup

class ExampleSpider(scrapy.Spider):
    name = "example_spider"
    start_urls = ["https://example.com"]

    def parse(self, response):
        yield {
            "url": response.url,
            "raw_html": response.text
        }

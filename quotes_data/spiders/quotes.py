import scrapy
from scrapy_splash import SplashRequest

class QuotesSpider(scrapy.Spider):
    name = "quotes"
    allowed_domains = ["quotes.toscrape.com", "localhost"]


    script = """
        function main(splash, args)
            splash.private_mode_enabled = false
            splash:set_user_agent("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115 Safari/537.36")
            assert(splash:go(args.url))
            splash:wait(1)
            return splash:html()
        end
    """

    def start_requests(self):
        yield SplashRequest(
            url="https://quotes.toscrape.com/js",
            callback=self.parse,
            endpoint="execute",
            args={"lua_source": self.script}
        )

    def parse(self, response):
        for quote in response.xpath('//div[@class="quote"]'):
            yield {
                'text': quote.xpath('.//span[1]/text()').get(),
                'author': quote.xpath('.//span[2]/small/text()').get(),
                'tags': quote.xpath('.//div/a/text()').getall(),
            }

        next_page = response.xpath('//ul[@class="pager"]/li/a/@href').get()

        if next_page:
            yield SplashRequest(
                url=response.urljoin(next_page),
                callback=self.parse,
                endpoint="execute",
                args={"lua_source": self.script}
            )

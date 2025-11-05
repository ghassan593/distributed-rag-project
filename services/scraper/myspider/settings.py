BOT_NAME = "myspider"
SPIDER_MODULES = ["myspider.spiders"]
NEWSPIDER_MODULE = "myspider.spiders"
ROBOTSTXT_OBEY = True

ITEM_PIPELINES = {
  "myspider.pipelines.MongoPipeline": 300,
}

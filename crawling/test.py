from crawl4ai import AsyncWebCrawler
from crawl4ai.extraction_strategy import CSSExtractionStrategy
import asyncio

async def crawl_thuvienphapluat():
    async with AsyncWebCrawler(verbose=True) as crawler:
        # Crawl trang danh sách câu hỏi
        result = await crawler.arun(
            url="https://thuvienphapluat.vn/hoi-dap-phap-luat/",
            extraction_strategy=CSSExtractionStrategy(
                rules={
                    "links": ".question-item a::attr(href)"
                }
            )
        )

        links = result.extracted_content["links"]
        print(f"Tìm thấy {len(links)} câu hỏi")

        dataset = []
        for link in links:
            detail = await crawler.arun(
                url=link,
                extraction_strategy=CSSExtractionStrategy(
                    rules={
                        "question": "h1::text",
                        "answer_raw": ".answer-content"
                    }
                )
            )
            dataset.append(detail.extracted_content)

        return dataset

if __name__ == "__main__":
    data = asyncio.run(crawl_thuvienphapluat())
    print(data)

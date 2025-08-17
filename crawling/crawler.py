import asyncio
import json
import os
import sys
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import List, Optional, Dict
import time

from bs4 import BeautifulSoup
from tqdm import tqdm

# Crawl4AI
from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig

# Add project root to sys.path for imports
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# MongoDB
from mongodb.mongodb import connection
from core.config import settings

BASE_URLS = [
    "https://thuvienphapluat.vn/phap-luat/doanh-nghiep",
    
]


@dataclass
class QAItem:
    question: str
    answers: List[str]
    link: str
    category: str
    page: int


def ensure_absolute_url(href: str) -> str:
    if href.startswith("http://") or href.startswith("https://"):
        return href
    # Site uses absolute paths like /hoi-dap-phap-luat/...; prefix host
    return f"https://thuvienphapluat.vn{href}"


async def fetch_html(crawler: AsyncWebCrawler, url: str) -> Optional[str]:
    try:
        result = await crawler.arun(
            url=url,
            config=CrawlerRunConfig(
                wait_until="domcontentloaded", 
                wait_for="document.readyState === 'complete'",
                page_timeout=15000,  # Reduce timeout to 15s
                delay_before_return_html=1.0  # Minimal delay
            ),
        )
        return result.html if getattr(result, "html", None) else None
    except Exception:
        return None


# Rate limiting semaphore to control concurrent requests
MAX_CONCURRENT_REQUESTS = 5
request_semaphore = asyncio.Semaphore(MAX_CONCURRENT_REQUESTS)


async def fetch_html_with_rate_limit(crawler: AsyncWebCrawler, url: str) -> Optional[str]:
    """Fetch HTML with rate limiting to avoid overwhelming the server."""
    async with request_semaphore:
        return await fetch_html(crawler, url)


def parse_news_cards(html: str) -> List[Dict[str, str]]:
    soup = BeautifulSoup(html, "lxml")
    cards: List[Dict[str, str]] = []
    # Each news card contains the question and link
    for card in soup.select(".news-card"):
        # Prefer the anchor inside the card for href and text
        a = card.select_one("a[href]")
        if not a:
            continue
        link = a.get("href", "").strip()
        link = ensure_absolute_url(link) if link else ""
        # Question text: try anchor text, else full card text
        question_text = a.get_text(strip=True) or card.get_text(" ", strip=True)
        if not question_text or not link:
            continue
        cards.append({"question": question_text, "link": link})
    return cards


def parse_answers_from_detail(html: str) -> List[str]:
    soup = BeautifulSoup(html, "lxml")
    answers: List[str] = []

    # Only parse content within elements that match the `.news-content` selector
    for node in soup.select(".news-content"):
        text = node.get_text(" ", strip=True)
        if text:
            answers.append(text)

    # Deduplicate while preserving order
    seen = set()
    unique_answers: List[str] = []
    for ans in answers:
        if ans not in seen:
            unique_answers.append(ans)
            seen.add(ans)
    return unique_answers


async def process_single_detail(crawler: AsyncWebCrawler, card: Dict[str, str], category_url: str, page: int) -> Optional[QAItem]:
    """Process a single detail page concurrently."""
    detail_html = await fetch_html_with_rate_limit(crawler, card["link"])
    answers = parse_answers_from_detail(detail_html) if detail_html else []
    return QAItem(
        question=card["question"],
        answers=answers,
        link=card["link"],
        category=category_url,
        page=page,
    )


async def crawl_category(category_url: str, pages: int = 10) -> List[QAItem]:
    # Optimized browser config for better performance
    browser_config = BrowserConfig(
        headless=True, 
        verbose=False,
        browser_type="chromium",  # Specify browser type
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
        extra_args=["--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu"]  # Performance optimizations
    )
    items: List[QAItem] = []

    async with AsyncWebCrawler(config=browser_config) as crawler:
        # Process pages concurrently with limited concurrency
        page_tasks = []
        for page in range(1, pages + 1):
            list_url = f"{category_url}?page={page}" if "?" not in category_url else f"{category_url}&page={page}"
            page_tasks.append(process_page_links(crawler, list_url, category_url, page))
        
        # Process pages with limited concurrency
        page_semaphore = asyncio.Semaphore(3)  # Process 3 pages concurrently
        async def process_page_with_limit(task):
            async with page_semaphore:
                return await task
        
        page_results = await asyncio.gather(*[process_page_with_limit(task) for task in page_tasks], return_exceptions=True)
        
        # Flatten results and filter out exceptions
        for result in page_results:
            if isinstance(result, list):
                items.extend(result)
    
    return items


async def process_page_links(crawler: AsyncWebCrawler, list_url: str, category_url: str, page: int) -> List[QAItem]:
    """Process all links from a single page concurrently."""
    list_html = await fetch_html_with_rate_limit(crawler, list_url)
    if not list_html:
        return []
    
    cards = parse_news_cards(list_html)
    if not cards:
        return []
    
    # Process all detail pages for this listing page concurrently
    detail_tasks = [
        process_single_detail(crawler, card, category_url, page) 
        for card in cards
    ]
    
    detail_results = await asyncio.gather(*detail_tasks, return_exceptions=True)
    
    # Filter out exceptions and None results
    items = [item for item in detail_results if isinstance(item, QAItem)]
    return items


async def save_items_to_mongodb(items: List[QAItem], batch_size: int = 100):
    """Save items to MongoDB in batches for better performance."""
    if not items:
        return
    
    try:
        db = connection.get_database()
        collection = db["lawsQA_items"]
        
        # Process in batches to avoid memory issues with large datasets
        documents = [asdict(item) for item in items]
        for i in range(0, len(documents), batch_size):
            batch = documents[i:i + batch_size]
            collection.insert_many(batch, ordered=False)
            
    except Exception as e:
        print(f"Error saving to MongoDB: {e}")
        raise


async def main(output_path: str = "output.jsonl", pages: int = 10):
    # Note: output_path is kept for backward-compat CLI but not used; we save to MongoDB instead.
    start_time = time.time()
    total_items = 0
    
    # Process categories concurrently for maximum performance
    category_tasks = []
    for category in BASE_URLS:
        category_tasks.append(crawl_category(category, pages=pages))
    
    print(f"Starting concurrent crawling of {len(BASE_URLS)} categories with {pages} pages each...")
    
    # Use progress tracking with asyncio.gather
    try:
        results = await asyncio.gather(*category_tasks, return_exceptions=True)
        
        all_items: List[QAItem] = []
        for i, result in enumerate(results):
            if isinstance(result, list):
                all_items.extend(result)
                total_items += len(result)
                print(f"Category {i+1}: Crawled {len(result)} items")
            else:
                print(f"Category {i+1}: Error - {result}")
        
        # Save to MongoDB in batches
        if all_items:
            print(f"Saving {len(all_items)} items to MongoDB...")
            await save_items_to_mongodb(all_items)
            
        elapsed_time = time.time() - start_time
        print(f"\nCrawling completed!")
        print(f"Total items: {total_items}")
        print(f"Total time: {elapsed_time:.2f} seconds")
        if total_items > 0:
            print(f"Average time per item: {elapsed_time/total_items:.2f} seconds")
        else:
            print("No items were crawled successfully.")
        
    finally:
        try:
            connection.close()
        except Exception:
            pass


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--pages", type=int, default=10, help="Number of pages per category to crawl")
    parser.add_argument("--out", type=str, default="output.jsonl", help="Output JSONL path")
    args = parser.parse_args()

    asyncio.run(main(output_path=args.out, pages=args.pages))



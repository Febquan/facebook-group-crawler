# ==================== UTILS ====================
from datetime import datetime
import pandas as pd
from playwright.async_api import Page, TimeoutError as PlaywrightTimeout

from config import WAIT_MEDIUM, WAIT_LONG


async def safe_click(locator, timeout=WAIT_MEDIUM):
    """Safely click an element if it exists"""
    try:
        if await locator.count() > 0:
            await locator.first.click()
            await locator.page.wait_for_timeout(timeout)
            return True
    except PlaywrightTimeout:
        pass
    return False


async def safe_get_text(locator) -> str:
    """Safely get text from an element"""
    try:
        if await locator.count() > 0:
            return await locator.first.inner_text()
    except PlaywrightTimeout:
        pass
    return ""


async def safe_get_attribute(locator, attr: str) -> str:
    """Safely get attribute from an element"""
    try:
        if await locator.count() > 0:
            return await locator.first.get_attribute(attr) or ""
    except PlaywrightTimeout:
        pass
    return ""


async def wait_and_click(page: Page, selector: str, timeout=WAIT_LONG):
    """Wait for element and click it"""
    try:
        await page.wait_for_selector(selector, timeout=timeout)
        await page.click(selector)
        return True
    except PlaywrightTimeout:
        return False


def get_group_name(url: str) -> str:
    """Extract group name from URL for filename"""
    # https://www.facebook.com/groups/cholinhkienmaytinhcu -> cholinhkienmaytinhcu
    return url.rstrip('/').split('/')[-1]


def save_to_csv(posts_data: list[dict], filename: str = None) -> pd.DataFrame:
    """Save crawled posts to CSV file"""
    if not filename:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"facebook_posts_{timestamp}.csv"
    
    rows = []
    for post in posts_data:
        rows.append({
            "group_url": post.get('group_url', ''),
            "post_author_name": post.get('post_author_name', ''),
            "post_author_link": post.get('post_author_link', ''),
            "post_link": post.get('post_link', ''),
            "like_count": post.get('like_count', ''),
            "content": post.get('content', '').replace('\n', ' '),
            "comments": post.get('comments', [])
        })
    
    df = pd.DataFrame(rows)
    df.to_csv(filename, index=False, encoding='utf-8')
    
    print(f"💾 Saved to: {filename}")
    print(f"📊 Total rows: {len(df)}")
    return df

# ==================== MAIN ====================
import asyncio
from playwright.async_api import async_playwright

from config import FACEBOOK_GROUPS
from crawler import login_facebook, crawl_single_group


async def main():
    """Open browser, login once, then crawl all groups"""
    print(f"🚀 Starting crawler for {len(FACEBOOK_GROUPS)} group(s)")
    all_posts_data = []
    
    async with async_playwright() as p:
        # Launch browser
        browser = await p.chromium.launch(
            channel="chrome",
            headless=False,
            args=["--disable-blink-features=AutomationControlled"]
        )
        
        # Create context with clipboard permissions
        context = await browser.new_context(
            permissions=["clipboard-read", "clipboard-write"]
        )
        page = await context.new_page()
        
        # Login ONCE
        await login_facebook(page)
        
        # Crawl each group (each saves its own CSV)
        for i, url in enumerate(FACEBOOK_GROUPS):
            print(f"\n{'='*60}")
            print(f"📂 Group {i + 1}/{len(FACEBOOK_GROUPS)}")
            
            try:
                posts = await crawl_single_group(page, url)
                all_posts_data.extend(posts)
            except Exception as e:
                print(f"❌ Failed to crawl {url}: {e}")
                continue
        
        print(f"\n{'='*60}")
        print(f"🎉 All groups complete! Total: {len(all_posts_data)} posts")
        print("\n🔍 Browser open for 30s. Press Ctrl+C to close.")
        await page.wait_for_timeout(30_000)
        
        await browser.close()
    
    return all_posts_data


if __name__ == "__main__":
    asyncio.run(main())

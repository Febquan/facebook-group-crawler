# ==================== CRAWLER ====================
from datetime import datetime
from playwright.async_api import Page, TimeoutError as PlaywrightTimeout

from config import (
    FACE_EMAIL, FACE_PASSWORD,
    WAIT_SHORT, WAIT_MEDIUM, WAIT_LONG, WAIT_PAGE_LOAD,
    MAX_SCROLL_ATTEMPTS, MAX_COMMENTS
)
from fb_selectors import Selectors
from utils import safe_click, safe_get_text, safe_get_attribute, get_group_name, save_to_csv


async def login_facebook(page: Page):
    """Login to Facebook"""
    print("🔐 Logging into Facebook...")
    await page.goto("https://www.facebook.com/login", wait_until="networkidle")
    
    # Fill login form
    await page.fill(Selectors.EMAIL_INPUT, FACE_EMAIL)
    await page.fill(Selectors.PASSWORD_INPUT, FACE_PASSWORD)
    
    # Click login button
    login_btn = page.locator(Selectors.LOGIN_BUTTON)
    if await login_btn.count() > 0:
        await login_btn.click()
    else:
        await page.locator(Selectors.LOGIN_TEXT).first.click()
    
    # Wait for navigation after login
    await page.wait_for_timeout(WAIT_LONG)
    print("✅ Logged in!")


async def get_comment_buttons(page: Page):
    """Get all comment buttons on the page"""
    await page.wait_for_timeout(WAIT_SHORT)
    elements = await page.locator(Selectors.COMMENT_BUTTON).all()
    print(f"🔍 Found {len(elements)} comment button(s)")
    return elements


async def get_post_link(page: Page, post_locator) -> str:
    """Get post link by clicking Share -> Copy link"""
    post_link = ""
    
    share_btn = post_locator.locator(Selectors.SHARE_BUTTON)
    if not await safe_click(share_btn, WAIT_SHORT):
        return post_link
    
    # Wait for share menu to appear
    copy_link_btn = page.locator(Selectors.COPY_LINK_BUTTON)
    try:
        await copy_link_btn.wait_for(state="visible", timeout=WAIT_LONG)
        await copy_link_btn.click()
        await page.wait_for_timeout(WAIT_SHORT)
        
        # Get link from clipboard
        post_link = await page.evaluate("navigator.clipboard.readText()")
        print(f"🔗 Post link: {post_link}")
    except PlaywrightTimeout:
        print("⚠️ Could not get post link")
    
    # Close share menu
    await page.keyboard.press("Escape")
    await page.wait_for_timeout(WAIT_SHORT)
    
    return post_link


async def get_comments(post_locator, max_comments: int) -> list[dict]:
    """Extract comments from post"""
    comment_locators = await post_locator.locator(Selectors.COMMENT_ARTICLE).all()
    print(f"💬 Found {len(comment_locators)} comment(s)")
    
    comments = []
    for i, comment_loc in enumerate(comment_locators[:max_comments]):
        # Get aria-label (contains author name and timestamp)
        aria_label = await safe_get_attribute(comment_loc, "aria-label")
        
        # Get author name from the link
        author_name = await safe_get_text(comment_loc.locator(Selectors.COMMENT_AUTHOR_NAME))
        
        # Get author profile link
        author_link = "https://www.facebook.com" + await safe_get_attribute(
            comment_loc.locator(Selectors.COMMENT_AUTHOR_LINK), 
            "href"
        )
        
        # Get comment text
        comment_text = await safe_get_text(comment_loc.locator(Selectors.COMMENT_TEXT))
        
        # Get timestamp from the comment link
        timestamp = await safe_get_text(comment_loc.locator(Selectors.COMMENT_TIMESTAMP))
        
        # Fallback to aria-label for author if not found
        if not author_name and aria_label:
            author_name = aria_label.replace("Comment by ", "").rsplit(" ", 3)[0] if aria_label else "Unknown"
        
        comments.append({
            "author_name": author_name,
            "author_link": author_link,
            "text": comment_text,
            "timestamp": timestamp
        })
        
        if comment_text:
            preview = comment_text[:60] + "..." if len(comment_text) > 60 else comment_text
            print(f"  {i+1}. [{author_name}] {preview}")
    
    return comments


async def get_post_data(page: Page) -> dict:
    """Extract all data from a post modal"""
    post_locator = page.locator(Selectors.POST_CARD).first
    
    # Wait for post to load
    try:
        await post_locator.wait_for(state="visible", timeout=WAIT_PAGE_LOAD)
    except PlaywrightTimeout:
        print("⚠️ Post not found")
        return {}
    
    # Click "See more" if exists
    see_more = post_locator.locator(Selectors.SEE_MORE_BUTTON)
    await safe_click(see_more, WAIT_SHORT)
    
    # Get author info
    author_loc = post_locator.locator(Selectors.AUTHOR_LINK)
    post_author_name = await safe_get_text(author_loc)
    post_author_link = "https://www.facebook.com" + await safe_get_attribute(author_loc, "href")
    if post_author_name:
        print(f"👤 Author: {post_author_name}")
    
    # Get post content
    post_content = await safe_get_text(post_locator.locator(Selectors.POST_CONTENT))
    if post_content:
        preview = post_content[:100] + "..." if len(post_content) > 100 else post_content
        print(f"📝 Content: {preview}")
    
    # Get like count
    like_count = await safe_get_text(post_locator.locator(Selectors.LIKE_COUNT))
    print(f"👍 Likes: {like_count or '0'}")
    
    # Get comments
    comments = await get_comments(post_locator, MAX_COMMENTS)
    
    # Get post link
    post_link = await get_post_link(page, post_locator)
    
    # Close modal
    close_btn = page.locator(Selectors.CLOSE_BUTTON)
    if await safe_click(close_btn, WAIT_SHORT):
        print("❌ Closed modal")
    
    return {
        "post_author_name": post_author_name,
        "post_author_link": post_author_link,
        "post_link": post_link,
        "like_count": like_count,
        "content": post_content,
        "comments": comments
    }


async def crawl_single_group(page: Page, url: str) -> list[dict]:
    """Crawl a single group (page already logged in)"""
    group_name = get_group_name(url)
    print(f"\n🔍 Crawling: {group_name}")
    posts_data = []
    
    # Navigate to group
    print(f"📍 Navigating to group...")
    await page.goto(url, wait_until="domcontentloaded")
    print(f"✅ Page loaded")
    
    # Scroll to load posts
    for i in range(MAX_SCROLL_ATTEMPTS):
        await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        await page.wait_for_timeout(WAIT_LONG)
        print(f"📜 Scrolled {i + 1}/{MAX_SCROLL_ATTEMPTS}")
    
    # Get and process comment buttons
    comment_buttons = await get_comment_buttons(page)
    
    for i, btn in enumerate(comment_buttons):
        print(f"\n{'='*50}")
        print(f"📌 Processing post {i + 1}/{len(comment_buttons)}")
        
        try:
            await btn.click()
            await page.wait_for_timeout(WAIT_MEDIUM)
            
            post_data = await get_post_data(page)
            if post_data:
                post_data['group_url'] = url
                posts_data.append(post_data)
                print(f"✅ Crawled {len(posts_data)} posts")
        except Exception as e:
            print(f"⚠️ Error processing post: {e}")
            continue
    
    # Save CSV for this group
    if posts_data:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{group_name}_{timestamp}.csv"
        save_to_csv(posts_data, filename)
    
    print(f"✅ Group complete! Posts: {len(posts_data)}")
    return posts_data

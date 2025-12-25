# ==================== SELECTORS ====================

def to_css_selector(class_name: str) -> str:
    """Convert space-separated class names to CSS selector"""
    return "." + ".".join(class_name.split())


class Selectors:
    # Login
    EMAIL_INPUT = 'input[name="email"]'
    PASSWORD_INPUT = 'input[name="pass"]'
    LOGIN_BUTTON = 'button[name="login"]'
    LOGIN_TEXT = 'span:has-text("Log In")'
    
    # Post
    POST_CARD = to_css_selector('x1n2onr6 x1ja2u2z x1afcbsf xdt5ytf x1a2a7pz x71s49j x1qjc9v5 xazwl86 x1hl0hii x1aq6byr x2k6n7x x78zum5 x1plvlek xryxfnj xcatxm7 xrgej4m xh8yej3')
    COMMENT_BUTTON = '[role="button"][aria-label="Leave a comment"]'
    SEE_MORE_BUTTON = '[role="button"]:has-text("See more")'
    CLOSE_BUTTON = '[aria-label="Close"]'
    
    # Post data
    AUTHOR_LINK = '[data-ad-rendering-role="profile_name"] a[role="link"]'
    POST_CONTENT = '[data-ad-rendering-role="story_message"]'
    LIKE_COUNT = to_css_selector('xt0b8zv x135b78x')
    SHARE_BUTTON = '[aria-label="Send this to friends or post it on your profile."]'
    COPY_LINK_BUTTON = '[role="button"]:has-text("Copy link")'
    
    # Comments
    COMMENT_ARTICLE = '[role="article"][aria-label^="Comment by"]'
    COMMENT_AUTHOR_LINK = 'a[role="link"][tabindex="0"]'
    COMMENT_AUTHOR_NAME = 'a[role="link"][tabindex="0"] span[dir="auto"]'
    COMMENT_TEXT = '[dir="auto"][style*="text-align: start"]'
    COMMENT_TIMESTAMP = 'a[role="link"][href*="comment_id"]'

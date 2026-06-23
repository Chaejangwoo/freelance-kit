import os
import random
import time

from dotenv import load_dotenv
from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout

from config import DISQUIET_POST
from logger import get_logger, save_error_screenshot

load_dotenv()

SCRIPT = "post_disquiet"
EMAIL = os.getenv("DISQUIET_EMAIL")
PASSWORD = os.getenv("DISQUIET_PASSWORD")
LANDING_URL = os.getenv("LANDING_URL")


def run():
    log = get_logger(SCRIPT)
    log.info("=== 디스콰이엇 포스팅 시작 ===")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()
        page.set_default_timeout(30_000)

        try:
            _login(page, log)
            _write_post(page, log)
        finally:
            browser.close()

    log.info("=== 디스콰이엇 포스팅 종료 ===")


def _login(page, log):
    log.info("디스콰이엇 로그인 시도")
    page.goto("https://disquiet.io/login", timeout=60_000)
    page.wait_for_load_state("networkidle")

    page.fill('input[type="email"]', EMAIL)
    page.fill('input[type="password"]', PASSWORD)
    page.click('button[type="submit"]')

    try:
        page.wait_for_url("**/feed**", timeout=30_000)
        log.info("디스콰이엇 로그인 성공")
    except PWTimeout:
        path = save_error_screenshot(page, SCRIPT)
        log.error(f"디스콰이엇 로그인 실패 — 스크린샷: {path}")
        raise RuntimeError("로그인 실패")


def _write_post(page, log):
    log.info("글쓰기 버튼 클릭")
    # 글쓰기 버튼 — 실제 선택자는 사이트 변경 시 수정 필요
    page.click('a[href*="/product/new"], button:has-text("만들기"), a:has-text("글쓰기")')
    page.wait_for_load_state("networkidle")
    time.sleep(random.uniform(2, 5))

    content = DISQUIET_POST.format(landing_url=LANDING_URL)

    log.debug("본문 입력 중")
    # 본문 입력 영역 — 에디터 종류에 따라 선택자 조정 필요
    editor = page.locator('div[contenteditable="true"], textarea[name="content"]').first
    editor.click()
    editor.fill(content)
    time.sleep(random.uniform(2, 5))

    # 태그 추가 시도
    _add_tags(page, log)

    log.info("게시 버튼 클릭")
    page.click('button:has-text("게시"), button:has-text("발행"), button[type="submit"]')
    time.sleep(random.uniform(2, 5))

    try:
        page.wait_for_load_state("networkidle", timeout=30_000)
        published_url = page.url
        log.info(f"게시 성공 — URL: {published_url}")
    except PWTimeout:
        path = save_error_screenshot(page, SCRIPT)
        log.warning(f"게시 후 URL 확인 실패 — 스크린샷: {path}")


def _add_tags(page, log):
    tags = ["프리랜서", "사이드프로젝트", "AI", "자동화"]
    for tag in tags:
        try:
            tag_input = page.locator('input[placeholder*="태그"], input[name*="tag"]').first
            tag_input.click()
            tag_input.fill(tag)
            page.keyboard.press("Enter")
            time.sleep(random.uniform(0.5, 1.5))
            log.debug(f"태그 추가: {tag}")
        except Exception as e:
            log.debug(f"태그 추가 실패 ({tag}): {e}")


if __name__ == "__main__":
    run()

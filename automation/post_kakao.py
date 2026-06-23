import os
import random
import time

from dotenv import load_dotenv
from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout

from config import KAKAO_MESSAGE, KAKAO_ROOMS
from logger import get_logger, save_error_screenshot

load_dotenv()

SCRIPT = "post_kakao"
EMAIL = os.getenv("KAKAO_EMAIL")
PASSWORD = os.getenv("KAKAO_PASSWORD")
LANDING_URL = os.getenv("LANDING_URL")


def run():
    log = get_logger(SCRIPT)
    log.info("=== 카카오 오픈채팅 포스팅 시작 ===")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()
        page.set_default_timeout(30_000)

        try:
            _login(page, log)
            for room in KAKAO_ROOMS:
                try:
                    _send_to_room(page, room, log)
                except Exception as e:
                    path = save_error_screenshot(page, SCRIPT)
                    log.warning(f"[{room}] 전송 실패: {e} — 스크린샷: {path}")
                time.sleep(random.uniform(10, 20))
        finally:
            browser.close()

    log.info("=== 카카오 오픈채팅 포스팅 종료 ===")


def _login(page, log):
    log.info("카카오 웹 로그인 시도")
    page.goto("https://web.kakao.com", timeout=60_000)
    page.wait_for_load_state("networkidle")

    # 카카오계정으로 로그인 버튼
    try:
        page.click('a:has-text("카카오계정으로 로그인"), button:has-text("카카오계정")')
        page.wait_for_load_state("networkidle")
    except Exception:
        pass

    page.fill('input[name="loginId"], input[type="email"]', EMAIL)
    page.fill('input[name="password"], input[type="password"]', PASSWORD)
    page.click('button[type="submit"], input[type="submit"]')

    try:
        page.wait_for_url("*web.kakao.com*", timeout=30_000)
        page.wait_for_load_state("networkidle")
        log.info("카카오 로그인 성공")
    except PWTimeout:
        path = save_error_screenshot(page, SCRIPT)
        log.error(f"카카오 로그인 실패 — 스크린샷: {path}")
        raise RuntimeError("로그인 실패")

    time.sleep(random.uniform(2, 5))


def _send_to_room(page, room_name: str, log):
    log.info(f"[{room_name}] 오픈채팅 검색 중")

    # 오픈채팅 탭 또는 검색 진입
    try:
        page.click('button[aria-label*="오픈채팅"], a:has-text("오픈채팅")')
        page.wait_for_load_state("networkidle")
        time.sleep(random.uniform(2, 5))
    except Exception as e:
        log.debug(f"오픈채팅 탭 클릭 실패: {e}")

    # 검색
    search = page.locator('input[placeholder*="검색"], input[type="search"]').first
    search.click()
    search.fill(room_name)
    page.keyboard.press("Enter")
    time.sleep(random.uniform(2, 5))

    # 첫 번째 검색 결과 클릭
    result = page.locator(f'[role="listitem"]:has-text("{room_name}"), li:has-text("{room_name}")').first
    result.click()
    log.info(f"[{room_name}] 채팅방 입장")
    time.sleep(random.uniform(2, 5))

    # 메시지 입력
    message = KAKAO_MESSAGE.format(landing_url=LANDING_URL)
    msg_input = page.locator('div[contenteditable="true"][role="textbox"], textarea[placeholder*="메시지"]').first
    msg_input.click()
    msg_input.fill(message)
    time.sleep(random.uniform(1, 3))

    page.keyboard.press("Enter")
    time.sleep(random.uniform(2, 5))
    log.info(f"[{room_name}] 메시지 전송 성공")


if __name__ == "__main__":
    run()

import os
import random
import time
from pathlib import Path

from dotenv import load_dotenv
from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout

from config import KMONG_CATEGORIES, KMONG_DM, KMONG_DM_LIMIT
from logger import get_logger, save_error_screenshot

load_dotenv()

SCRIPT = "send_kmong_dm"
EMAIL = os.getenv("KMONG_EMAIL")
PASSWORD = os.getenv("KMONG_PASSWORD")
LANDING_URL = os.getenv("LANDING_URL")
SENT_LOG = Path("logs/kmong_sent.txt")


def _load_sent() -> set:
    if SENT_LOG.exists():
        return set(SENT_LOG.read_text(encoding="utf-8").splitlines())
    return set()


def _mark_sent(seller_id: str):
    SENT_LOG.parent.mkdir(parents=True, exist_ok=True)
    with SENT_LOG.open("a", encoding="utf-8") as f:
        f.write(seller_id + "\n")


def run():
    log = get_logger(SCRIPT)
    log.info("=== 크몽 DM 발송 시작 ===")

    sent = _load_sent()
    log.info(f"기존 발송 완료 판매자 수: {len(sent)}")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()
        page.set_default_timeout(30_000)

        try:
            _login(page, log)
            profiles = _collect_profiles(page, log, sent)
            _send_dms(page, log, profiles, sent)
        finally:
            browser.close()

    log.info("=== 크몽 DM 발송 종료 ===")


def _login(page, log):
    log.info("크몽 로그인 시도")
    page.goto("https://kmong.com/login", timeout=60_000)
    page.wait_for_load_state("networkidle")

    page.fill('input[type="email"], input[name="email"]', EMAIL)
    page.fill('input[type="password"], input[name="password"]', PASSWORD)
    page.click('button[type="submit"]')

    try:
        page.wait_for_url("https://kmong.com/**", timeout=30_000)
        page.wait_for_load_state("networkidle")
        log.info("크몽 로그인 성공")
    except PWTimeout:
        path = save_error_screenshot(page, SCRIPT)
        log.error(f"크몽 로그인 실패 — 스크린샷: {path}")
        raise RuntimeError("로그인 실패")

    time.sleep(random.uniform(2, 5))


def _collect_profiles(page, log, sent: set) -> list:
    profiles = []

    for category_url in KMONG_CATEGORIES:
        if len(profiles) >= KMONG_DM_LIMIT:
            break

        log.info(f"카테고리 접근: {category_url}")
        page.goto(category_url, timeout=60_000)
        page.wait_for_load_state("networkidle")
        time.sleep(random.uniform(2, 5))

        # 판매자 프로필 링크 수집 — 실제 선택자는 사이트 구조에 따라 조정 필요
        links = page.locator('a[href*="/gig/"], a[href*="/seller/"]').all()
        log.debug(f"카테고리 {category_url}에서 링크 {len(links)}개 발견")

        for link in links:
            if len(profiles) >= KMONG_DM_LIMIT:
                break
            href = link.get_attribute("href") or ""
            if not href:
                continue
            if not href.startswith("http"):
                href = "https://kmong.com" + href

            # 판매자 ID 추출 (URL 기반)
            seller_id = href.split("/")[-1].split("?")[0]
            if seller_id and seller_id not in sent and href not in profiles:
                profiles.append(href)
                log.debug(f"판매자 프로필 수집: {href}")

        time.sleep(random.uniform(2, 5))

    log.info(f"총 {len(profiles)}명 판매자 수집")
    return profiles


def _send_dms(page, log, profiles: list, sent: set):
    message = KMONG_DM.format(landing_url=LANDING_URL)
    success = 0
    fail = 0

    for profile_url in profiles:
        seller_id = profile_url.split("/")[-1].split("?")[0]
        log.info(f"판매자 프로필 접근: {profile_url}")

        try:
            page.goto(profile_url, timeout=60_000)
            page.wait_for_load_state("networkidle")
            time.sleep(random.uniform(2, 5))

            # 1:1 문의 버튼 클릭
            log.debug(f"판매자 {seller_id} — 1:1 문의 버튼 클릭 시도")
            page.click('button:has-text("1:1 문의"), a:has-text("1:1 문의"), button:has-text("문의하기")')
            page.wait_for_load_state("networkidle")
            time.sleep(random.uniform(2, 5))

            # 메시지 입력
            msg_area = page.locator('textarea, div[contenteditable="true"]').first
            msg_area.click()
            msg_area.fill(message)
            time.sleep(random.uniform(1, 3))

            # 전송
            page.click('button:has-text("전송"), button:has-text("보내기"), button[type="submit"]')
            time.sleep(random.uniform(2, 5))

            _mark_sent(seller_id)
            sent.add(seller_id)
            success += 1
            log.info(f"판매자 {seller_id} DM 발송 성공 ({success}건)")

        except Exception as e:
            fail += 1
            path = save_error_screenshot(page, SCRIPT)
            log.warning(f"판매자 {seller_id} DM 발송 실패: {e} — 스크린샷: {path}")

        time.sleep(random.uniform(2, 5))

    log.info(f"DM 발송 완료 — 성공: {success}, 실패: {fail}")


if __name__ == "__main__":
    run()

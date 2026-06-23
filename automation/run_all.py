import argparse
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from logger import get_logger

log = get_logger("run_all")


def run_disquiet():
    log.info(">>> 디스콰이엇 포스팅 시작")
    from post_disquiet import run
    run()
    log.info(">>> 디스콰이엇 포스팅 완료")


def run_kakao():
    log.info(">>> 카카오 오픈채팅 포스팅 시작")
    from post_kakao import run
    run()
    log.info(">>> 카카오 오픈채팅 포스팅 완료")


def run_kmong():
    log.info(">>> 크몽 DM 발송 시작")
    from send_kmong_dm import run
    run()
    log.info(">>> 크몽 DM 발송 완료")


def main():
    parser = argparse.ArgumentParser(description="프리랜서 베타 홍보 자동화")
    parser.add_argument("--disquiet", action="store_true", help="디스콰이엇 포스팅만 실행")
    parser.add_argument("--kakao", action="store_true", help="카카오 오픈채팅만 실행")
    parser.add_argument("--kmong", action="store_true", help="크몽 DM만 실행")
    args = parser.parse_args()

    run_all = not (args.disquiet or args.kakao or args.kmong)

    tasks = []
    if run_all or args.disquiet:
        tasks.append(("디스콰이엇", run_disquiet))
    if run_all or args.kakao:
        tasks.append(("카카오", run_kakao))
    if run_all or args.kmong:
        tasks.append(("크몽", run_kmong))

    log.info(f"실행 대상: {[name for name, _ in tasks]}")

    for name, task in tasks:
        try:
            task()
        except Exception as e:
            log.error(f"[{name}] 실행 중 오류 발생: {e}")
            log.info(f"[{name}] 오류 무시하고 다음 스크립트 계속 진행")

    log.info("=== 전체 실행 완료 ===")


if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    main()

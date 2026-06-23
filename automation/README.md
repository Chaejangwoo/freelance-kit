# 프리랜서 베타 홍보 자동화

## 설치

```bash
pip install playwright python-dotenv
playwright install chromium
```

## 환경 설정

```bash
cp .env.example .env
```

`.env` 파일을 열어 크리덴셜 입력:

```
DISQUIET_EMAIL=your@email.com
DISQUIET_PASSWORD=yourpassword
KAKAO_EMAIL=your@email.com
KAKAO_PASSWORD=yourpassword
KMONG_EMAIL=your@email.com
KMONG_PASSWORD=yourpassword
LANDING_URL=https://freelance-kit-snowy.vercel.app
```

## 실행

```bash
# 전체 실행
python run_all.py

# 개별 실행
python run_all.py --disquiet
python run_all.py --kakao
python run_all.py --kmong

# 직접 실행
python post_disquiet.py
python post_kakao.py
python send_kmong_dm.py
```

## 로그

- 콘솔: INFO 레벨
- 파일: `logs/{스크립트명}_{날짜}.log` (DEBUG 레벨)
- 에러 스크린샷: `logs/screenshots/`
- 크몽 발송 기록: `logs/kmong_sent.txt` (중복 발송 방지)

## 주의사항

- 각 플랫폼의 UI가 변경될 경우 CSS 선택자 수정이 필요할 수 있습니다.
- 카카오 오픈채팅 방 입장 시 운영 정책을 확인하세요.
- 크몽 DM은 하루 최대 `KMONG_DM_LIMIT`건으로 제한됩니다 (기본값: 10).

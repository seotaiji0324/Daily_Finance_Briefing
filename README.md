# Daily Finance Briefing

매일 반복되는 금융 브리핑 준비 작업을 GitHub Actions로 자동화합니다. 워크플로는 평일 아침마다 FinanceDataReader에서 조회한 미국 달러/한국 원화 환율과 체크리스트가 담긴 GitHub Issue를 만들며, 이미 같은 날짜의 이슈가 있으면 중복 생성하지 않습니다.

## 환율 데이터

브리핑의 환율 표는 FinanceDataReader의 `USD/KRW` 종가를 매매기준율로 표시합니다. 최근 거래일의 `1 USD`당 원화 가치, 직전 거래일 대비 증감액과 증감률, 데이터 기준일을 함께 제공합니다. 휴일에는 요청 날짜 이전의 가장 최근 거래일 값이 사용됩니다.

이 값은 시장 종가 기반 참고 정보이므로 실제 은행별 고시 매매기준율과 차이가 날 수 있습니다.

## 자동 실행

`.github/workflows/daily-briefing.yml`은 일요일부터 목요일까지 **22:00 UTC**에 실행됩니다. 이는 한국 시간으로 다음 날 **07:00(KST), 월요일부터 금요일**입니다.

워크플로에는 다음 안전장치가 포함되어 있습니다.

- 이슈 생성에 필요한 최소 권한(`contents: read`, `issues: write`)만 사용
- 동시 실행을 제한해 중복 실행 방지
- 동일한 날짜와 제목을 가진 열린/닫힌 이슈가 있으면 생성 생략
- 브리핑 이슈에 `daily-briefing` 라벨 자동 생성 및 적용

> GitHub Actions의 예약 실행은 부하에 따라 예정 시각보다 늦게 시작될 수 있습니다.

## 수동 실행

1. GitHub 저장소의 **Actions** 탭을 엽니다.
2. **Create daily finance briefing** 워크플로를 선택합니다.
3. **Run workflow**를 누릅니다.
4. 필요하면 `YYYY-MM-DD` 형식으로 브리핑 날짜를 입력합니다. 비워 두면 한국 시간 기준 오늘 날짜를 사용합니다.

## 로컬 확인

스크립트는 GitHub CLI(`gh`)와 다음 환경 변수를 사용합니다.

```bash
GH_TOKEN=... \
GH_REPO=owner/repository \
BRIEFING_DATE=2026-08-04 \
./scripts/create_daily_briefing_issue.sh
```

`GH_TOKEN`에는 대상 저장소의 이슈 읽기 및 쓰기 권한이 필요합니다.

## 테스트

외부 API를 호출하지 않는 단위 테스트는 다음 명령으로 실행합니다.

```bash
python -m unittest discover -s tests -v
```

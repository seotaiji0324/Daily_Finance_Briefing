#!/usr/bin/env bash
set -euo pipefail

briefing_date="${BRIEFING_DATE:-$(TZ=Asia/Seoul date +%F)}"
parsed_date=""

if [[ ! "$briefing_date" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}$ ]] || \
  ! parsed_date="$(TZ=UTC date -d "$briefing_date" +%F 2>/dev/null)" || \
  [[ "$parsed_date" != "$briefing_date" ]]; then
  echo "BRIEFING_DATE must be a valid date in YYYY-MM-DD format." >&2
  exit 1
fi

title="[Daily Finance Briefing] ${briefing_date}"

# Scheduled jobs can be retried. An exact-title check keeps retries idempotent.
existing_issue="$({ gh issue list \
  --repo "$GH_REPO" \
  --state all \
  --limit 100 \
  --search "${title} in:title" \
  --json title \
  --jq ".[] | select(.title == \"${title}\") | .title"; } | head -n 1)"

if [[ -n "$existing_issue" ]]; then
  echo "An issue named '${title}' already exists; nothing to do."
  exit 0
fi

body_file="$(mktemp)"
trap 'rm -f "$body_file"' EXIT

cat >"$body_file" <<EOF
## ${briefing_date} 금융 브리핑

$(python -m scripts.render_exchange_rate --date "$briefing_date")

### 시장 요약
- [ ] 국내 증시
- [ ] 미국 증시
- [ ] 환율·금리
- [ ] 원자재·가상자산

### 주요 뉴스
- [ ] 핵심 뉴스와 출처 링크 정리
- [ ] 시장 영향 및 주목할 지표 정리

### 오늘의 일정
- [ ] 경제지표 발표
- [ ] 기업 실적 발표
- [ ] 주요 정책·행사

### 확인 사항
- [ ] 수치와 링크의 출처 및 기준 시각 확인
- [ ] 브리핑 검토 및 공유

> 이 이슈는 GitHub Actions에서 자동 생성했습니다.
EOF

gh label create daily-briefing \
  --repo "$GH_REPO" \
  --description "Daily finance briefing task" \
  --color "1D76DB" \
  --force

gh issue create \
  --repo "$GH_REPO" \
  --title "$title" \
  --body-file "$body_file" \
  --label daily-briefing

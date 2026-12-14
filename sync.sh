#!/bin/sh
# 오드뷰티 홈페이지(피클 mini-app)를 GitHub Pages 공개 사이트로 동기화한다.
# 사용법: sh sites/odd-beauty-gh/sync.sh "커밋 메시지"
#  - mini-apps/odd-beauty(대화에서 수정하는 원본) -> sites/odd-beauty-gh(공개 사이트) 변환
#  - 바뀐 내용만 커밋·푸시하고 https://goteng75-del.github.io/ 가 200 인지 확인
#  - 네이버·Bing IndexNow 에 갱신 알림
set -e
cd "$(dirname "$0")"
MSG="${1:-오드뷰티 홈페이지 업데이트}"

python3 build-public.py

if [ -n "$(git status --porcelain)" ]; then
  git add -A
  git commit -q -m "$MSG"
  git push -q origin main
  echo "pushed: $MSG"
else
  echo "변경 없음 — 푸시 생략"
fi

echo "== 라이브 확인 (최대 5분) =="
i=0
while [ $i -lt 30 ]; do
  code=$(curl -s -o /dev/null -w '%{http_code}' https://goteng75-del.github.io/)
  [ "$code" = "200" ] && { echo "https://goteng75-del.github.io/ -> HTTP 200"; break; }
  i=$((i+1)); sleep 10
done
[ "$code" = "200" ] || { echo "!! HTTP $code — Pages 빌드 기록 확인 필요"; exit 1; }

# IndexNow: 네이버·Bing 에 갱신 알림 (키 파일이 저장소에 있을 때만)
KEYFILE=$(ls ./*.txt 2>/dev/null | grep -v robots.txt | head -1 || true)
if [ -n "$KEYFILE" ]; then
  KEY=$(basename "$KEYFILE" .txt)
  body="{\"host\":\"goteng75-del.github.io\",\"key\":\"$KEY\",\"keyLocation\":\"https://goteng75-del.github.io/$KEY.txt\",\"urlList\":[\"https://goteng75-del.github.io/\"]}"
  printf 'IndexNow naver: '; curl -s -m 20 -o /dev/null -w '%{http_code}\n' \
    "https://searchadvisor.naver.com/indexnow?url=https%3A%2F%2Fgoteng75-del.github.io%2F&key=$KEY" || true
  printf 'IndexNow bing : '; curl -s -m 20 -o /dev/null -w '%{http_code}\n' \
    -X POST https://www.bing.com/indexnow -H 'Content-Type: application/json; charset=utf-8' -d "$body" || true
fi

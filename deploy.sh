#!/bin/sh
# 오드뷰티 GitHub Pages 배포 스크립트
# 사용법: sh sites/odd-beauty-gh/deploy.sh
# 전제: GitHub에 공개 저장소 goteng75-del/goteng75-del.github.io 가 이미 존재해야 함
#       (Pickle의 GitHub 앱 권한에 '저장소 생성(administration:write)'이 없어 저장소 생성만 사용자가 해야 함)
set -e
OWNER=goteng75-del
REPO=$OWNER.github.io
SITE=https://$REPO/
cd "$(dirname "$0")"

echo "== 1) 저장소 확인 =="
gh repo view "$OWNER/$REPO" --json name,visibility,url 2>&1 || {
  echo "!! 저장소가 없습니다. https://github.com/new 에서 이름을 정확히 '$REPO', Public 으로 만들어 주세요."
  exit 2
}

echo "== 2) 푸시 =="
git remote remove origin 2>/dev/null || true
git remote add origin "https://github.com/$OWNER/$REPO.git"
git fetch -q origin main 2>/dev/null && git pull -q --rebase origin main 2>/dev/null || true
git push -u origin main 2>&1

echo "== 3) Pages 활성화 시도 =="
gh api "repos/$OWNER/$REPO/pages" --jq '.source,.status,.html_url' 2>/dev/null || \
  gh api -X POST "repos/$OWNER/$REPO/pages" \
    -f "source[branch]=main" -f "source[path]=/" 2>&1 || \
  echo "!! Pages API 권한 없음 → GitHub 저장소 Settings > Pages 에서 Source: Deploy from a branch, main / (root) 로 저장해 주세요."

echo "== 4) 실제 응답 확인 (최대 7분 대기) =="
i=0
while [ $i -lt 42 ]; do
  code=$(curl -s -o /dev/null -w '%{http_code}' "$SITE")
  echo "  $SITE -> HTTP $code"
  [ "$code" = "200" ] && { echo "== 배포 완료 =="; exit 0; }
  i=$((i+1)); sleep 10
done
echo "!! 아직 200이 아닙니다. Pages 빌드 기록과 Settings>Pages 설정을 확인하세요."
exit 1

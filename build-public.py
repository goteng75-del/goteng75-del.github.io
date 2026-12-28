#!/usr/bin/env python3
"""mini-apps/odd-beauty(피클 홈페이지)을 GitHub Pages용 공개 웹사이트로 변환한다.

사용: python3 sites/odd-beauty-gh/build-public.py   (그 다음 sync.sh 로 커밋·푸시)
- 피클 전용 요소(embed/googlemap iframe, prompt: 수정요청 링크)를 공개 웹용으로 치환
- 검색·AI 크롤러용 절대 URL(og:url, og:image, JSON-LD url/image, canonical) 보강
- sitemap.xml / robots.txt / .nojekyll 생성
"""
import datetime
import json
import os
import re
import shutil
import sys

BASE = "https://goteng75-del.github.io/"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SRC = os.path.join(ROOT, "mini-apps", "odd-beauty")

src_html = os.path.join(SRC, "index.html")
if not os.path.exists(src_html):
    sys.exit("!! 원본이 없습니다: " + src_html)

s = open(src_html, encoding="utf-8").read()
report = []

# 1) 피클 전용 지도 iframe -> 공개 Google Maps embed
old_iframe = ('<iframe src="embed/googlemap/37.645429,126.630858,16" '
              'style="width:100%;height:240px;border:0;display:block;"></iframe>')
new_iframe = ('<iframe src="https://maps.google.com/maps?q=37.645429,126.630858&z=16&output=embed" '
              'style="width:100%;height:240px;border:0;display:block;" loading="lazy" '
              'referrerpolicy="no-referrer-when-downgrade"></iframe>')
if old_iframe in s:
    s = s.replace(old_iframe, new_iframe)
    report.append("지도 iframe 교체")

# 2) 피클 전용 '홈페이지 내용 수정 요청' 링크 제거
s = re.sub(r'\n?[ \t]*<div class="edit-prompt-wrap">.*?</div>\n', '\n', s, flags=re.S)

# 3) head 보강 (og:image 절대주소 + og:url/canonical 등)
if 'property="og:image" content="' + BASE not in s:
    old_img = '<meta property="og:image" content="images/hero_entrance.jpg">'
    if old_img in s:
        s = s.replace(old_img,
            '<meta property="og:image" content="' + BASE + 'images/hero_entrance.jpg">\n'
            '  <meta property="og:image:width" content="900">\n'
            '  <meta property="og:image:height" content="1600">\n'
            '  <meta property="og:image:alt" content="오드뷰티 김포 구래동 피부관리실">\n'
            '  <meta property="og:url" content="' + BASE + '">\n'
            '  <meta property="og:site_name" content="오드뷰티">\n'
            '  <meta property="og:locale" content="ko_KR">\n'
            '  <meta name="twitter:card" content="summary_large_image">\n'
            '  <link rel="canonical" href="' + BASE + '">', 1)
        report.append("og:image 절대주소/og:url/canonical 추가")

# 4) JSON-LD 에 url · image 추가
if '"url": "' + BASE not in s:
    old = '"name": "오드뷰티",\n    "alternateName": "ODD BEAUTY",'
    if old in s:
        s = s.replace(old,
            '"name": "오드뷰티",\n'
            '    "alternateName": "ODD BEAUTY",\n'
            '    "url": "' + BASE + '",\n'
            '    "image": "' + BASE + 'images/care_cover.jpg",', 1)
        report.append("JSON-LD url/image 추가")

# JSON-LD 유효성 검사
m = re.search(r'<script type="application/ld\+json">(.*?)</script>', s, re.S)
if m:
    json.loads(m.group(1))
else:
    sys.exit("!! JSON-LD 블록을 찾지 못했습니다")

open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(s)

# 5) 이미지 동기화 (원본에 있는 파일만 복사)
si, di = os.path.join(SRC, "images"), os.path.join(HERE, "images")
os.makedirs(di, exist_ok=True)
copied = 0
for f in sorted(os.listdir(si)):
    sp = os.path.join(si, f)
    if os.path.isfile(sp):
        dp = os.path.join(di, f)
        if not os.path.exists(dp) or os.path.getmtime(sp) > os.path.getmtime(dp):
            shutil.copy2(sp, dp)
            copied += 1
report.append("이미지 %d개 갱신" % copied)

# 6) sitemap / robots / .nojekyll
TODAY = datetime.date.today().isoformat()
open(os.path.join(HERE, "sitemap.xml"), "w", encoding="utf-8").write(
f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>https://goteng75-del.github.io/</loc>
    <lastmod>{TODAY}</lastmod>
    <changefreq>weekly</changefreq>
    <priority>1.0</priority>
  </url>
</urlset>
""")
open(os.path.join(HERE, "robots.txt"), "w", encoding="utf-8").write(
    "User-agent: *\nAllow: /\n\nSitemap: https://goteng75-del.github.io/sitemap.xml\n")
open(os.path.join(HERE, ".nojekyll"), "w").write("")

print("build ok:", ", ".join(report) if report else "변경 없음(그대로)")

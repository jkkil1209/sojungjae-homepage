#!/usr/bin/env python3
"""소정재학원 홈페이지 빌드 스크립트.

사용법 (저장소 맨 위 폴더에서):
  python3 _build/build.py            # 실제 사이트용: index.html, dokhak/, winter/, teachers/, manage/, sitemap.xml 생성
  python3 _build/build.py --preview OUT_DIR   # 미리보기용: 링크 끝에 index.html을 붙여 OUT_DIR에 생성

본문은 이 파일(하위 페이지)과 _build/home.html(첫 페이지)에서 고칩니다.
생성된 HTML을 직접 고치면 다음 빌드 때 덮어써집니다.
"""
import json
import os
import shutil
import sys
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD = os.path.join(ROOT, "_build")
SITE = "https://sojungjae.com"
TEL = "02-6952-7267"
TEL_LINK = "tel:0269527267"
NAVER_BOOK = "https://naver.me/FMTACqKr"
BLOG = "https://blog.naver.com/selfstudy-sjj"

# 페이지 목록: (키, 경로, 메뉴 이름)
PAGES = [
    ("home", "", "홈"),
    ("dokhak", "dokhak/", "독학재수반"),
    ("winter", "winter/", "윈터스쿨"),
    ("teachers", "teachers/", "선생님"),
    ("manage", "manage/", "관리 방식"),
]

ORG = {
    "@type": ["EducationalOrganization", "LocalBusiness"],
    "@id": SITE + "/#org",
    "name": "소정재학원",
    "url": SITE + "/",
    "telephone": "+82-2-6952-7267",
  "openingHoursSpecification": [
    {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"], "opens": "07:30", "closes": "22:00"},
    {"@type": "OpeningHoursSpecification", "dayOfWeek": "Sunday", "opens": "13:00", "closes": "22:00"}
  ],
    "address": {
        "@type": "PostalAddress",
        "streetAddress": "노원로 449 명주빌딩 7층",
        "addressLocality": "노원구",
        "addressRegion": "서울특별시",
        "addressCountry": "KR",
    },
}


def ld(obj):
    obj = dict(obj)
    obj.setdefault("@context", "https://schema.org")
    return '<script type="application/ld+json">\n' + json.dumps(obj, ensure_ascii=False, indent=1) + "\n</script>\n"


def faq_ld(items):
    return ld({
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in items
        ],
    })


def faq_html(items):
    return "\n".join(
        f'      <details><summary>{q}</summary><p>{a}</p></details>' for q, a in items
    )


def crumb_ld(name, path):
    return ld({
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "홈", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": name, "item": SITE + "/" + path},
        ],
    })


def course_ld(name, desc, path):
    return ld({
        "@type": "Course",
        "name": name,
        "description": desc,
        "url": SITE + "/" + path,
        "provider": {"@id": SITE + "/#org", "name": "소정재학원"},
        "offers": {"@type": "Offer", "price": "650000", "priceCurrency": "KRW", "category": "월 수강료"},
    })


# ---------------------------------------------------------------- 하위 페이지 본문

DOKHAK_FAQ = [
    ("하루 종일 자습하는 독학재수 전용반이 있나요?",
     "네, 재수생(N수생)을 위한 독학재수반을 상시 모집합니다. 원하는 때에 등록해 바로 시작할 수 있고, 출결·휴대폰·플래너 관리와 과목별 1:1 관리를 받습니다."),
    ("2028학년도 수능 대비반도 모집하나요?",
     "네, 2028학년도 수능을 준비하는 재수생을 모집합니다. 1월부터 미리 시작하려는 학생을 위한 재수선행반은 2027년 1월 2일(토)에 개강합니다."),
    ("휴대폰은 등원할 때 수거하나요?",
     "네, 등원하면 휴대폰을 학원 보관함에 제출하고 하원할 때 돌려받습니다."),
    ("인강용 태블릿이나 노트북을 쓸 수 있나요?",
     "네, 인강용 태블릿과 노트북은 자유롭게 쓸 수 있습니다. 학원 와이파이는 학습 사이트 외에는 접속할 수 없도록 제한합니다."),
    ("지각이나 결석에 대한 벌점 제도가 있나요?",
     "벌점 제도는 두지 않습니다. 학습 의지가 없거나 면학 분위기를 해친다고 원장이 판단하면 바로 권고 퇴원하고, 따르지 않으면 부모님과 상담한 뒤 퇴원 조치합니다."),
    ("수강료는 얼마인가요?",
     "독학재수반과 검정고시반 모두 월 65만 원입니다. 모의고사비(1회 28,000원)와 급식비(1식 8,100원)는 별도입니다."),
]

DOKHAK = {
    "title": "노원 독학재수학원 독학재수반 | 재수생·N수생 2028 수능 대비 | 소정재학원",
    "desc": "노원역 1번 출구 소정재학원 독학재수반. 재수생·N수생 상시 모집, 재수선행반 2027년 1월 2일 개강, 검정고시반 상시 모집. 휴대폰 제출, 과목별 1:1 관리, 매월 모의고사, 월 65만 원.",
    "h1": "독학재수반 · 검정고시반",
    "lead": "재수생과 N수생이 하루 종일 학원에서 스스로 공부하고, 선생님이 출결과 공부량, 과목별 계획을 함께 챙기는 반입니다. 2028학년도 수능을 준비하는 학생을 상시 모집합니다.",
    "img": "window-seats.jpg",
    "img_alt": "창밖으로 산이 보이는 소정재학원 자습실 좌석",
    "ld": lambda: course_ld("독학재수반", "재수생·N수생 대상 관리형 독학재수 과정, 2028학년도 수능 대비, 상시 모집", "dokhak/") + faq_ld(DOKHAK_FAQ),
    "body": lambda L, P: f'''
<section>
  <div class="wrap">
    <h2>이런 학생에게 맞습니다</h2>
    <div class="cards">
      <div class="card"><h3>재수생 · N수생</h3><p>2028학년도 수능을 준비하며, 혼자 공부하되 생활과 공부량은 누군가 함께 챙겨 주길 바라는 학생</p></div>
      <div class="card"><h3>인강 위주로 공부하는 학생</h3><p>인강용 태블릿·노트북을 자유롭게 쓰면서, 와이파이는 학습 사이트만 열려 딴짓을 줄이고 싶은 학생</p></div>
      <div class="card"><h3>검정고시생</h3><p>검정고시와 이후 수능까지 같은 공간에서 꾸준히 준비하려는 학생</p></div>
    </div>
  </div>
</section>

<section class="alt" id="early">
  <div class="wrap">
    <h2>모집 일정</h2>
    <div class="cards">
      <div class="card"><span class="tag">상시 모집</span><h3>독학재수반</h3><p>원하는 때에 등록해 바로 시작합니다.</p></div>
      <div class="card"><span class="tag">2027년 1월 2일(토) 개강</span><h3>재수선행반</h3><p>재수는 보통 2월 말~3월 초에 시작하는 경우가 많습니다. 1월부터 미리 시작하려는 학생을 위한 과정입니다.</p></div>
      <div class="card" id="geomjeong"><span class="tag">상시 모집</span><h3>검정고시반</h3><p>독학재수반과 같은 관리를 받으며 검정고시를 준비합니다.</p></div>
    </div>
  </div>
</section>

<section>
  <div class="wrap">
    <h2>독학재수반에서 받는 관리</h2>
    <ol class="steps">
      <li><b>출결과 휴대폰</b><p>등원하면 전자출결과 함께 부모님께 알림톡이 갑니다. 휴대폰은 보관함에 제출하고, 관리 선생님이 매시간 출석을 직접 확인합니다.</p></li>
      <li><b>과목별 1:1 관리</b><p>메가스터디 재수종합반 출신 국어·수학·영어 선생님과 면담해 개인별 공부 계획을 세웁니다. 국어·수학은 매일 질의응답이 가능하고, 영어는 매일 영단어 테스트를 봅니다.</p></li>
      <li><b>매월 모의고사와 피드백</b><p>6월·9월 평가원 모의고사, 교육청 모의고사, 대성 더프 모의고사, 시대인재 서바이벌 프로 모의고사를 보고 결과를 바탕으로 다음 달 계획을 다시 잡습니다.</p></li>
      <li><b>하원 전 플래너 점검</b><p>학원에서 드리는 플래너로 과목별 순공부시간, 수학 문항 수, 영단어 결과를 원장 선생님이 매일 확인합니다.</p></li>
    </ol>
    <p class="more"><a href="{L("manage")}">하루 관리 방식 자세히 보기 →</a></p>
  </div>
</section>

<section class="alt">
  <div class="wrap">
    <h2>공부 분위기를 지키는 원칙</h2>
    <p class="lead">벌점 제도는 두지 않습니다. 학습 의지가 없거나 면학 분위기를 해친다고 원장이 판단하면 바로 권고 퇴원하고, 따르지 않으면 부모님과 상담한 뒤 퇴원 조치합니다. 2023년 이후 이 원칙에 따라 7명이 퇴원했습니다.</p>
  </div>
</section>

<section>
  <div class="wrap">
    <h2>수강료</h2>
    <div class="price">
      <div class="pbox main">
        <div>독학재수반 · 검정고시반</div>
        <div class="big">월 65만 원</div>
        <ul><li>모의고사비 1회 28,000원 별도</li><li>급식 1식 8,100원, 선택 신청</li></ul>
      </div>
      <div class="pbox">
        <h3>1월 2일(토) 개강일까지 등록 혜택</h3>
        <ul><li><b>1월 과정 등록 시 12월 과정 50% 할인</b> (12월은 등록일수만큼 결제)</li><li>먼저 등록한 학생부터 좌석 선택</li></ul>
        <p class="note">교습비등 게시표는 <a href="{L("home")}#fee-notice">첫 페이지</a>에서 보실 수 있습니다.</p>
      </div>
    </div>
  </div>
</section>

<section class="alt">
  <div class="wrap">
    <h2>독학재수반 자주 묻는 질문</h2>
    <div class="faq">
{faq_html(DOKHAK_FAQ)}
    </div>
  </div>
</section>
''',
}

WINTER_FAQ = [
    ("노원 윈터스쿨은 누가 대상인가요?",
     "2027 재학생 윈터스쿨은 예비 고1·고2·고3(2026년 기준 중3·고1·고2) 학생이 대상입니다."),
    ("윈터스쿨은 언제 시작하나요?",
     "윈터정규반은 2027년 1월 2일(토)에 개강해 1월~2월에 등원합니다. 윈터스쿨을 등록한 학생은 12월에 방과후 미리 등원하는 윈터선행반으로 시작할 수 있습니다."),
    ("윈터스쿨은 어떻게 진행되나요?",
     "과목별 선생님과 면담해 개인별 공부 계획을 세우고, 강좌 수강, 모의고사 응시와 피드백, 상시 질의응답 순서로 진행됩니다."),
    ("윈터스쿨 수강료와 할인은 어떻게 되나요?",
     "수강료는 월 65만 원입니다. 12월 말까지 1월 과정을 등록하면 12월 과정을 50% 할인하고, 1월과 2월 과정을 함께 등록하면 수강료를 10% 할인합니다."),
    ("접수는 어떻게 하나요?",
     "방문 접수, 네이버 예약, 전화(02-6952-7267)로 접수할 수 있습니다."),
]

WINTER = {
    "title": "노원 윈터스쿨 2027 | 예비 고1·고2·고3 겨울방학 관리 | 소정재학원",
    "desc": "노원역 1번 출구 소정재학원 2027 윈터스쿨. 예비 고1·고2·고3 대상, 2027년 1월 2일(토) 개강, 1월~2월 등원. 출결·플래너 관리, 과목별 1:1 코칭, 윈터 모의고사. 월 65만 원, 12월 등록 혜택.",
    "h1": "2027 노원 윈터스쿨",
    "lead": "예비 고1·고2·고3이 겨울방학 동안 생활 리듬을 지키며 새 학년을 준비하는 과정입니다. 출결부터 하루 공부량까지 선생님이 함께 챙깁니다.",
    "img": "desk.jpg",
    "img_alt": "조명과 콘센트가 있는 소정재학원 칸막이 개인 좌석",
    "ld": lambda: course_ld("2027 윈터스쿨", "예비 고1·고2·고3 대상 겨울방학 관리형 자습 과정, 2027년 1월 2일 개강", "winter/") + faq_ld(WINTER_FAQ),
    "body": lambda L, P: f'''
<section>
  <div class="wrap">
    <h2>모집 요강</h2>
    <table class="spec">
      <tr><th>대상</th><td>예비 고1·고2·고3 (2026년 기준 중3·고1·고2)</td></tr>
      <tr><th>윈터정규반</th><td>2027년 1월 2일(토) 개강, 1월~2월 등원</td></tr>
      <tr><th>윈터선행반</th><td>윈터스쿨 등록 학생이 12월에 방과후 미리 등원, 12월 과정 50% 할인</td></tr>
      <tr><th>수강료</th><td>월 65만 원 (모의고사비·급식비 별도)</td></tr>
      <tr><th>접수</th><td>방문 접수, 네이버 예약, 전화 {TEL}</td></tr>
    </table>
  </div>
</section>

<section class="alt">
  <div class="wrap">
    <h2>1월 2일(토) 개강일까지 등록 혜택</h2>
    <div class="cards">
      <div class="card"><span class="tag">50% 할인</span><h3>12월 과정</h3><p>1월 과정을 등록하면 12월 과정을 50% 할인합니다. 12월은 등록일수만큼 결제합니다.</p></div>
      <div class="card"><span class="tag">10% 할인</span><h3>1월+2월 동시 등록</h3><p>1월과 2월 과정을 함께 등록(결제)하면 수강료를 10% 할인합니다.</p></div>
      <div class="card"><span class="tag">선착순</span><h3>좌석 선택</h3><p>먼저 등록한 학생부터 좌석을 고를 수 있습니다.</p></div>
    </div>
  </div>
</section>

<section>
  <div class="wrap">
    <h2>윈터스쿨은 이렇게 진행됩니다</h2>
    <ol class="steps">
      <li><b>개인별 공부 계획</b><p>국어·수학·영어 과목별 선생님과 면담해 학생 수준에 맞는 계획을 세웁니다.</p></li>
      <li><b>강좌 수강</b><p>레벨에 맞는 강좌와 교재 커리큘럼을 안내받아 공부합니다.</p></li>
      <li><b>모의고사와 피드백</b><p>윈터 모의고사를 본 뒤, 2027년을 어떻게 공부해야 할지 피드백합니다.</p></li>
      <li><b>상시 질의응답</b><p>막히는 문제는 과목별 선생님에게 묻습니다. 국어·수학은 매일 질의응답이 가능합니다.</p></li>
    </ol>
  </div>
</section>

<section class="alt">
  <div class="wrap">
    <h2>겨울방학 생활 관리</h2>
    <div class="cards">
      <div class="card"><h3>실시간 출결 알림</h3><p>등원하면 전자출결과 함께 부모님께 알림톡이 자동으로 갑니다.</p></div>
      <div class="card"><h3>휴대폰 제출</h3><p>등원 시 휴대폰을 보관함에 제출하고, 와이파이는 학습 사이트만 열립니다.</p></div>
      <div class="card"><h3>매시간 출석·순찰</h3><p>관리 선생님이 매시간 출석을 확인하고 수시로 자습실을 살핍니다.</p></div>
      <div class="card"><h3>플래너 점검</h3><p>하원 전 학원 플래너로 그날 공부량을 원장 선생님이 확인합니다.</p></div>
      <div class="card"><h3>급식</h3><p>월~금 점심·저녁, 토 점심 급식을 신청할 수 있습니다(1식 8,100원, 선택).</p></div>
      <div class="card"><h3>자습실</h3><p>층고 3m 이상, 모든 좌석에서 산과 하늘이 보이고 쉬는 시간용 테라스가 있습니다.</p></div>
    </div>
    <p class="more"><a href="{L("manage")}">하루 관리 방식 자세히 보기 →</a> &nbsp; <a href="https://blog.naver.com/selfstudy-sjj/224452168251" target="_blank" rel="noopener">네이버 블로그 모집 공지 →</a></p>
  </div>
</section>

<section>
  <div class="wrap">
    <h2>윈터스쿨 자주 묻는 질문</h2>
    <div class="faq">
{faq_html(WINTER_FAQ)}
    </div>
  </div>
</section>
''',
}

TEACHERS = {
    "title": "노원 독학재수학원 선생님 소개 | 메가스터디 재수종합반 출신 원장·국어·영어 | 소정재학원",
    "desc": "소정재학원 선생님 소개. 수학 길원섭 원장(대학입시 30년, 메가스터디 재수종합반 15년), 국어 편준호 선생님, 영어 장재혁 선생님. 과목별 1:1 관리와 매일 질의응답.",
    "h1": "선생님 소개",
    "lead": "수학은 원장 선생님, 국어와 영어는 과목 선생님이 맡습니다. 세 분 모두 메가스터디 재수종합반에서 수능을 가르쳐 왔습니다.",
    "img": "coaching-math.jpg",
    "img_alt": "원장 선생님이 학생과 마주 앉아 수학을 1:1로 코칭하는 모습",
    "ld": lambda: "",
    "body": lambda L, P: f'''
<section>
  <div class="wrap">
    <div class="tgrid">
      <article class="tcard"><img src="{P}images/teacher-math.jpg" alt="소정재학원 길원섭 원장(수학) 선생님 소개" loading="lazy">
        <div><span class="s">원장 · 수학</span><h3>길원섭 원장</h3>
        <p>대학입시 30년, 메가스터디 재수종합반 15년 강의. 학원에 상주하며 매일 학생들과 함께하고, 모든 입학 상담을 직접 합니다.</p>
        <ul class="cv"><li>(현) 소정재학원 원장</li><li>2016–2022 신촌 메가스터디 수학강사</li><li>2015–2016 서초 메가스터디 기숙 수학강사</li><li>2007–2015 노량진 메가스터디 수학강사</li><li>1990~ 대입 수학강사</li></ul></div></article>
      <article class="tcard"><img src="{P}images/teacher-korean.jpg" alt="소정재학원 국어 편준호 선생님 소개" loading="lazy">
        <div><span class="s">국어</span><h3>편준호 선생님</h3>
        <p>고등학교 교사와 메가스터디 재수종합반 강사를 모두 경험했습니다.</p>
        <ul class="cv"><li>(현) 소정재학원 국어과</li><li>(현) 안성탑클래스기숙학원 교무부장 및 국어과 대표</li><li>(전) 경희여고 국어과 정교사</li><li>(전) 노량진·강북 메가스터디 대표강사</li><li>(전) 송파이투스 국어·논술팀장</li><li>저서 『531프로젝트 고전시가S』(이투스북)</li></ul></div></article>
      <article class="tcard"><img src="{P}images/teacher-english.jpg" alt="소정재학원 영어 장재혁 선생님 소개" loading="lazy">
        <div><span class="s">영어</span><h3>장재혁 선생님</h3>
        <p>메가스터디 여러 지점에서 수능 영어를 가르쳐 왔습니다.</p>
        <ul class="cv"><li>(현) 소정재 영어과</li><li>(현) 대치토나아카데미학원 원장</li><li>(전) 강북·노량진·성북 메가스터디 영어강사</li><li>(전) 목동 종로학원, 대치동 대한국민학원, 압구정 정보학원 영어강사</li><li>저서 『521 논리독해 MASTER』, 『521 빈칸추론 MASTER』, 『521 수능 GRAMMAR MASTER』</li></ul></div></article>
    </div>
  </div>
</section>

<section class="alt">
  <div class="wrap">
    <h2>과목별로 이렇게 관리합니다</h2>
    <div class="cards">
      <div class="card"><h3>수학</h3><p>원장 선생님이 학생 옆에서 막힌 문제를 직접 짚어 주는 1:1 코칭을 합니다. 그날 푼 수학 문항 수도 플래너로 매일 확인합니다.</p></div>
      <div class="card"><h3>국어</h3><p>편준호 선생님과 1:1로 면담하며 지금 실력에 맞는 공부 계획을 세우고, 막히는 지문과 문제는 질문으로 해결합니다.</p></div>
      <div class="card"><h3>영어</h3><p>매일 영단어 테스트로 기본기를 다지고, 장재혁 선생님과 1:1 코칭으로 독해·빈칸 같은 취약 유형을 점검합니다.</p></div>
    </div>
    <div class="coach">
      <figure><img src="{P}images/coaching-math.jpg" alt="원장 선생님이 학생과 마주 앉아 수학을 1:1로 코칭하는 모습" loading="lazy"><figcaption>원장 선생님의 수학 1:1 코칭</figcaption></figure>
      <figure><img src="{P}images/coaching-korean.jpg" alt="국어 선생님과 학생이 마주 앉아 1:1 국어 코칭하는 모습" loading="lazy"><figcaption>국어 선생님과의 1:1 면담</figcaption></figure>
    </div>
  </div>
</section>

<section>
  <div class="wrap">
    <h2>상담 때 이것만은 꼭 여쭤보세요</h2>
    <p class="lead">같은 '관리형'이어도 누가 어떻게 관리하는지는 학원마다 다릅니다. 상담 때 아래 세 가지를 확인해 보시길 권합니다.</p>
    <ol class="steps">
      <li><b>학습 관리와 상담은 누가 직접 하나요?</b><p>소정재학원은 원장 선생님이 매일 직접 관리하고 모든 상담을 합니다.</p></li>
      <li><b>모르는 문제가 생기면 누가 답해 주나요?</b><p>국어·수학·영어 과목별 선생님이 답합니다. 국어와 수학은 매일 질의응답이 가능합니다.</p></li>
      <li><b>공부 계획과 모의고사 피드백은 누가 봐주나요?</b><p>과목별 선생님과 면담해 계획을 세우고, 매월 모의고사 결과로 다음 달 계획을 다시 잡습니다.</p></li>
    </ol>
  </div>
</section>
''',
}

MANAGE_FAQ = [
    ("독학재수학원에서는 학생을 어떻게 관리하나요?",
     "등원하면 전자출결과 함께 부모님께 알림톡이 가고, 휴대폰은 보관함에 제출합니다. 관리 선생님이 매시간 출석을 확인하고 수시로 순찰하며, 하원 전에는 원장 선생님이 플래너로 과목별 순공부시간, 수학 문항 수, 영단어 결과를 확인합니다."),
    ("외출할 때도 부모님이 알 수 있나요?",
     "네, 수업 수강이나 병원 등으로 외출할 때 부모님께 알림톡을 드립니다."),
    ("모의고사는 어떤 것을 보나요?",
     "6월·9월 평가원 모의고사, 교육청 모의고사, 대성 더프 모의고사, 시대인재 서바이벌 프로 모의고사를 실시합니다. 모의고사비는 1회 28,000원입니다."),
]

MANAGE = {
    "title": "노원 관리형 독학재수학원 하루 관리 방식 | 출결·휴대폰·플래너·모의고사 | 소정재학원",
    "desc": "소정재학원의 하루 관리 방식. 전자출결과 부모님 알림톡, 휴대폰 제출, 매시간 수기 출석, 순찰, 원장 플래너 점검, 매월 모의고사, 벌점 대신 퇴원 원칙. 노원역 1번 출구.",
    "h1": "하루 관리 방식",
    "lead": "학부모님이 가장 궁금해하시는 것은 \"아이가 정말 공부하고 있을까\"입니다. 소정재학원은 등원부터 하원까지 순서대로 확인합니다.",
    "img": "study-room-wide.jpg",
    "img_alt": "소정재학원 자습실 전체 모습",
    "ld": lambda: faq_ld(MANAGE_FAQ),
    "body": lambda L, P: f'''
<section>
  <div class="wrap">
    <h2>등원부터 하원까지</h2>
    <ol class="timeline">
      <li><span class="t">등원</span><div><h3>전자출결과 휴대폰 제출</h3><p>등원하면 전자출결을 체크하고 부모님께 등원 알림톡이 자동으로 발송됩니다. 휴대폰은 "전원을 끄고 보관하세요"라고 적힌 보관함에 제출하고, 하원할 때 돌려받습니다. 학원 와이파이는 학습 사이트만 열리고, 인강용 태블릿·노트북은 쓸 수 있습니다.</p></div></li>
      <li><span class="t">자습 중</span><div><h3>매시간 출석 확인과 순찰</h3><p>전자출결과 별도로 관리 선생님이 매시간 직접 출석을 점검합니다. 선생님들이 수시로 자습실을 돌며 졸거나 집중하지 않는 학생이 없는지 살핍니다. 수업 수강이나 병원 등으로 외출할 때도 부모님께 알림톡을 드립니다.</p></div></li>
      <li><span class="t">공부</span><div><h3>과목별 질의응답과 테스트</h3><p>국어·수학은 매일 질의응답을 할 수 있고, 영어는 매일 영단어 테스트를 봅니다. 공부 계획은 과목별 선생님과 면담해 세웁니다.</p></div></li>
      <li><span class="t">식사</span><div><h3>급식 (선택)</h3><p>월~금 점심(11:50~13:00)·저녁(17:50~19:00), 토요일 점심 급식이 나옵니다. 자율 배식이고 자습실 자기 자리에서 먹습니다. 1식 8,100원이며 도시락이나 외출 식사도 됩니다.</p></div></li>
      <li><span class="t">하원</span><div><h3>원장 선생님의 플래너 점검</h3><p>학원에서 드리는 플래너로 그날 과목별 순공부시간, 푼 수학 문항 수, 영단어 테스트 결과를 원장 선생님이 직접 확인합니다.</p></div></li>
    </ol>
  </div>
</section>

<section class="alt">
  <div class="wrap">
    <h2>매월 모의고사와 피드백</h2>
    <p class="lead">매월 모의고사를 보고, 결과를 바탕으로 다음 달 공부 계획을 다시 잡습니다.</p>
    <div class="facts"><span>6월·9월 평가원 모의고사</span><span>교육청 모의고사</span><span>대성 더프 모의고사</span><span>시대인재 서바이벌 프로</span></div>
    <p class="note">모의고사비 1회 28,000원 (수강료와 별도)</p>
  </div>
</section>

<section>
  <div class="wrap">
    <h2>벌점 대신 분명한 원칙</h2>
    <p class="lead">벌점 제도는 두지 않습니다. 학습 의지가 없거나 면학 분위기를 해친다고 원장이 판단하면 바로 권고 퇴원하고, 따르지 않으면 부모님과 상담한 뒤 퇴원 조치합니다.</p>
    <div class="cards">
      <div class="card"><h3>2023년 이후 7명</h3><p>이 원칙에 따라 퇴원 조치된 학생 수입니다.</p></div>
      <div class="card"><h3>주요 사유</h3><p>이성 간 교제, 허위 사유로 조퇴·무단결석, 다른 학생과 연락처 교환 시도, 무단 외출</p></div>
      <div class="card"><h3>이유</h3><p>함께 공부하는 다른 학생들의 공부 분위기를 지키기 위해서입니다.</p></div>
    </div>
  </div>
</section>

<section class="alt">
  <div class="wrap">
    <h2>공부에 집중하는 자습실</h2>
    <p class="lead">층고 3m 이상, 모든 좌석에서 산과 하늘이 보입니다. 남학생과 여학생 공간은 칸막이로 나뉘어 있고, 졸릴 때 쉴 수 있는 테라스가 있습니다.</p>
    <div class="gal3">
      <figure><img src="{P}images/window-seats.jpg" alt="창밖으로 북한산이 보이는 소정재학원 자습실" loading="lazy"></figure>
      <figure><img src="{P}images/study-room-seats.jpg" alt="소정재학원 자습실 좌석 배치" loading="lazy"></figure>
      <figure><img src="{P}images/terrace.jpg" alt="쉬는 시간에 이용하는 인조잔디 테라스" loading="lazy"></figure>
    </div>
  </div>
</section>

<section>
  <div class="wrap">
    <h2>관리 방식 자주 묻는 질문</h2>
    <div class="faq">
{faq_html(MANAGE_FAQ)}
    </div>
  </div>
</section>
''',
}

SUB = {"dokhak": DOKHAK, "winter": WINTER, "teachers": TEACHERS, "manage": MANAGE}

# ---------------------------------------------------------------- 공통 틀

GA = """<!-- Google Analytics 4 -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-HCJ49MFQ9J"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag('js',new Date());gtag('config','G-HCJ49MFQ9J');</script>
"""

TRACK = r"""<script>
document.addEventListener('click',function(e){
  var a=e.target.closest('a');if(!a||typeof gtag!=='function')return;
  var h=a.getAttribute('href')||'',where=a.closest('.bar')?'하단바':a.closest('.hero,.phero')?'첫화면':a.closest('header')?'상단':a.closest('.contact')?'상담안내':'본문';
  var ev=a.getAttribute('data-ev');
  if(ev)gtag('event',ev,{위치:where});
  else if(h.indexOf('tel:')===0)gtag('event','전화_클릭',{위치:where,페이지:location.pathname});
  else if(h.indexOf('naver.me')>-1)gtag('event','네이버예약_클릭',{위치:where,페이지:location.pathname});
  else if(/map\.(naver|kakao)|google\.com\/maps/.test(h))gtag('event','지도_클릭',{위치:where,페이지:location.pathname});
});
</script>
"""


def make_links(depth, preview):
    P = "../" * depth

    def L(key):
        path = dict((k, p) for k, p, _ in PAGES)[key]
        if preview:
            return P + path + "index.html"
        return P + path if (P + path) else "./"
    return P, L


def head(title, desc, path, P, extra, og_img):
    sm = PREVIEW_META if PREVIEW[0] else ""
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
{GA}<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
{sm}<meta name="description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:locale" content="ko_KR">
<meta property="og:site_name" content="소정재학원">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{SITE}/images/{og_img}">
<link rel="canonical" href="{SITE}/{path}">
<meta property="og:url" content="{SITE}/{path}">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png">
<link rel="icon" type="image/png" sizes="16x16" href="/favicon-16x16.png">
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<meta name="theme-color" content="#232f66">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/pretendard@1.3.9/dist/web/static/pretendard.min.css">
<link rel="stylesheet" href="{P}style.css">
{extra}</head>
<body>
"""


def header(key, L):
    cur = ' aria-current="page"'
    items = "".join(
        f'<a href="{L(k)}"{cur if k == key else ""}>{name}</a>'
        for k, _, name in PAGES if k != "home"
    )
    items += f'<a href="{L("home")}#results">진학 실적</a><a href="{L("home")}#price">수강료</a><a href="{L("home")}#map">오시는 길</a>'
    home = L("home")
    base = home[:-len("index.html")] if home.endswith("index.html") else home
    if not base.endswith("/"):
        base += "/"
    return f"""
<header>
  <div class="wrap">
    <a class="logo" href="{L("home")}"><img src="{base}images/logo-mark.png" alt="" width="36" height="36"><span>소정재학원<small>노원역 관리형 독학재수학원</small></span></a>
    <nav aria-label="사이트 메뉴">{items}</nav>
    <a class="tel-s" href="{TEL_LINK}">{TEL}</a>
  </div>
  <nav class="subnav scroll" aria-label="모바일 메뉴">{items}</nav>
</header>
"""


def contact(L):
    return f"""
<section class="contact" aria-label="상담 문의">
  <div class="wrap">
    <h2>상담은 원장 선생님이 직접 합니다</h2>
    <p style="margin-top:10px;opacity:.85">노원 독학재수학원, 노원 윈터스쿨을 알아보고 계신다면 편하게 문의해 주세요.</p>
    <a class="num" href="{TEL_LINK}">{TEL}</a>
    <div class="cta">
      <a class="btn p" href="{NAVER_BOOK}" target="_blank" rel="noopener">네이버 예약</a>
      <a class="btn g" href="{L("home")}#map">오시는 길</a>
    </div>
  </div>
</section>
"""


def footer(L):
    links = " · ".join(f'<a href="{L(k)}">{n}</a>' for k, _, n in PAGES)
    return f"""
<footer>
  <div class="wrap">
    {links}<br>
    소정재학원 (관리형 독학재수학원) · 서울 노원구 노원로 449 명주빌딩 7층 (노원역 1번 출구) · {TEL}<br>
    서울특별시북부교육지원청 등록 제2023-7호 · <a href="{BLOG}" target="_blank" rel="noopener">네이버 블로그</a> · <a href="{L("home")}#fee-notice">교습비등 게시표</a>
  </div>
</footer>

<div class="bar">
  <a class="c" href="{TEL_LINK}">전화 상담</a>
  <a class="r" href="{NAVER_BOOK}" target="_blank" rel="noopener">방문 상담 예약</a>
</div>
{TRACK}</body>
</html>
"""


def build(out, preview):
    PREVIEW[0] = preview
    for key, path, name in PAGES:
        depth = 1 if path else 0
        P, L = make_links(depth, preview)
        if key == "home":
            body = open(os.path.join(BUILD, "home.html"), encoding="utf-8").read()
            body = body.replace("{P}", P)
            for k, _, _ in PAGES:
                body = body.replace("{L:%s}" % k, L(k))
            extra = open(os.path.join(BUILD, "home_ld.html"), encoding="utf-8").read()
            html = head(
                "소정재학원 | 노원역 1번 출구 관리형 독학재수학원 · 노원 윈터스쿨",
                "노원역 1번 출구 노원 독학재수학원 소정재학원. 재수생·검정고시생 독학재수반 상시 모집, 예비 고1~고3 2027 윈터스쿨. 원장 직접 관리, 국어·수학·영어 과목별 1:1 관리, 수강료 월 65만 원. 상담 02-6952-7267.",
                "", P, VERIFY + extra, "hero-study-room.jpg")
            html += header(key, L) + '\n<main id="top">\n' + body + "</main>\n" + contact(L) + footer(L)
        else:
            pg = SUB[key]
            extra = pg["ld"]() + crumb_ld(name, path)
            html = head(pg["title"], pg["desc"], path, P, extra, pg["img"])
            html += header(key, L)
            html += f"""
<main>
<section class="phero">
  <img src="{P}images/{pg["img"]}" alt="{pg["img_alt"]}">
  <div class="txt"><div class="wrap">
    <p class="crumb"><a href="{L("home")}">홈</a> › {name}</p>
    <h1>{pg["h1"]}</h1>
    <p>{pg["lead"]}</p>
    <div class="cta"><a class="btn p" href="{TEL_LINK}">전화 상담 {TEL}</a><a class="btn g" href="{NAVER_BOOK}" target="_blank" rel="noopener">네이버 예약으로 방문 상담</a></div>
  </div></div>
</section>
{pg["body"](L, P)}
</main>
"""
            html += contact(L) + footer(L)
        dest = os.path.join(out, path)
        os.makedirs(dest, exist_ok=True)
        with open(os.path.join(dest, "index.html"), "w", encoding="utf-8") as f:
            f.write(html)
    if not preview:
        today = date.today().isoformat()
        urls = "\n".join(
            f"  <url><loc>{SITE}/{p}</loc><lastmod>{today}</lastmod></url>" for _, p, _ in PAGES
        )
        with open(os.path.join(out, "sitemap.xml"), "w", encoding="utf-8") as f:
            f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "\n</urlset>\n")
    else:
        for name in ("style.css",):
            shutil.copy(os.path.join(ROOT, name), os.path.join(out, name))
        shutil.copytree(os.path.join(ROOT, "images"), os.path.join(out, "images"), dirs_exist_ok=True)


PREVIEW = [False]
PREVIEW_META = '<meta name="claude:search" content="소정재학원 홈페이지 여러 페이지 시안입니다. 노원역 독학재수학원의 첫 페이지와 독학재수반, 윈터스쿨, 선생님 소개, 하루 관리 방식 페이지를 메뉴로 오가며 볼 수 있는 학원 웹사이트입니다.">\n'
VERIFY = """<meta name="google-site-verification" content="19ooKCjp49AnZcQJvknFxs9kAiIreO_avLXyugQL_9M" />
<meta name="naver-site-verification" content="4af185cb42a0f0f18f4a16fdb938aa1dd6f26e08" />
<meta name="keywords" content="노원 독학재수학원, 노원 재수학원, 노원역 독학재수학원, 노원 윈터스쿨, 중계동 독학재수학원, 은행사거리 독학재수학원, 관리형 독학재수학원, 소정재학원, 소정제학원">
"""

if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "--preview":
        build(os.path.abspath(sys.argv[2]), True)
    else:
        build(ROOT, False)
    print("done")

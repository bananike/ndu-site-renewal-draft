"""index.html(한국어 원본)에서 en.html(영문판)을 만든다.

한국어 문구를 고치면 아래 표의 같은 줄도 고친 뒤 `python3 build_en.py`를 다시 실행한다.
표에 없는 한국어가 화면에 남으면 그 줄을 출력하고 실패한다.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parent
SRC, OUT = ROOT / "index.html", ROOT / "en.html"

# 화면 글자·속성·스크립트 문자열 (한국어, 영어)
TEXT = [
    ("현장으로 들고 가는 관제 장비", "A control station you carry to the field"),
    ("화면과 조작부를 운반 케이스 하나에 담은 관제 장비.", "Screen and controls built into a single transport case."),
    ("구성·사양 확인", "configuration and specs TBC"),
    ("케이스형 관제 장비 참고 모형(실물 확정 전 형상, 설계 도면 아님).",
     "Reference model of the case‑type control station (shape not final, not an engineering drawing)."),
    ("케이스형 관제 장비 3D 모형. 끌거나 좌우 방향키로 회전", "3D model of the case‑type control station. Drag or use the left and right arrow keys to rotate"),
    ("케이스형 관제 장비 참고 모형", "Reference model of the case‑type control station"),
    ("앤듀소프트 드론 시스템", "NDUSOFT Drone Systems"),
    ("본문 바로가기", "Skip to content"),
    ("드론 시스템", "Drone systems"),
    ("적용 분야", "Applications"),
    ("회사 소개", "Company"),
    ("어두운 테마", "Dark theme"),
    ("밝은 테마", "Light theme"),
    ("문의", "Contact"),
    ("현장에 필요한 드론,", "Drones for the field,"),
    ("기체부터 관제·통신까지", "from airframe to control and link"),
    ("공공 안전·재난 대응·시설 경비 현장을 위한 드론 기체, 다중 드론 관제 소프트웨어, 기체 간 데이터링크를 함께 개발합니다.",
     "We develop drones, multi-drone ground control software and a drone-to-drone data link for public safety, disaster response and facility security."),
    ("드론 시스템 살펴보기", "Explore the system"),
    ("시연·협력 문의", "Request a demo or partnership"),
    ("끌어서 회전", "Drag to rotate"),
    ("자동 회전 멈춤", "Pause rotation"),
    ("자동 회전 시작", "Resume rotation"),
    ("특수드론", "Special‑purpose drone"),
    ("(정식 명칭 확인)", "(official name TBC)"),
    (". 실물 사진을 보고 만든 참고 모형(설계 도면 아님).",
     ". Reference model built from photos of the real drone (not an engineering drawing)."),
    ("드론쇼코리아 2027", "Drone Show Korea 2027"),
    ("출품 예정", "exhibitor (planned)"),
    ("2027년 2월 24일~26일, 부산 벡스코 제1전시장. 부스에서 관제 화면 직접 조작 체험.",
     "Feb 24 to 26, 2027, BEXCO Hall 1, Busan. Try the control software yourself at our booth."),
    ("리뉴얼 초안. 점선 밑줄은 회사 확인 필요. 기체 사진은 AI 보정 참고 이미지(실물과 질감·윤곽 차이 있음), 관제 화면은 가상 기체 테스트 화면.",
     "Renewal draft. Dotted underlines need company confirmation. Drone photos are AI-retouched reference images (texture and outline differ from the real drone); control screens show simulated drones in test mode."),
    ("기체·관제·통신, 한 회사에서", "Airframe, control and link from one company"),
    ("셋이 맞물려 동작하도록 처음부터 함께 설계.", "Designed together from the start so the three work as one."),
    ("관제 장비", "Ground station"),
    ("기체 1", "Drone 1"),
    ("기체 4", "Drone 4"),
    ("기체 5", "Drone 5"),
    ("기체 4·5", "Drones 4 and 5"),
    ("관제 장비와 직접 연결", "Linked directly to the ground station"),
    ("관제 장비 한 대로 여러 기체", "One station, many drones"),
    ("관제 장비 한 대로 여러 기체를 함께 연결. 기체 3과는 건물·지형에 막혀 직접 연결 불가.",
     "Ground station linked to several drones at once. Buildings and terrain block a direct link to Drone 3."),
    ("관제 장비 한 대가 기체 여러 대와 함께 연결되고, 건물에 막혀 직접 닿지 않는 기체 3에는 기체 1과 기체 2가 신호를 이어 전달하는 개념도",
     "Diagram: one ground station linked to several drones at once, while Drones 1 and 2 relay the signal to Drone 3, which a building blocks from a direct link"),
    ("기체 2", "Drone 2"),
    ("기체 3", "Drone 3"),
    ("관제 장비에서 먼 기체", "Drone far from the ground station"),
    ("직접 연결 어려움", "No direct link"),
    ("기체가 신호를 이어 전달", "Drones relay the signal"),
    ("관제 장비. 기체 3과는 건물·지형에 막혀 직접 연결 불가.",
     "Ground station. Buildings or terrain block a direct link to drone 3."),
    ("신호를 이어 전달", "Relays the signal"),
    ("중계 연결 개념도. 실제 연결은 배치·전파 환경에 따라 다름.",
     "Relay concept diagram. Actual links depend on placement and radio conditions."),
    ("기체", "Airframe"),
    ("적외선 영상 센서와 임무 컴퓨터를 실은 10인치급 쿼드콥터.",
     "A 10-inch-class quadcopter carrying an infrared camera and a mission computer."),
    ("관제 소프트웨어", "Ground control software"),
    ("운용자 한 명이 지도 위에서 여러 기체를 보고 명령.", "One operator sees and commands several drones on a map."),
    ("데이터링크", "Data link"),
    ("이동통신망·인터넷 없이 관제 통신. 직접 닿지 않는 기체는 다른 기체가 중계.",
     "Control link without a cellular network or internet. Drones out of direct range are relayed by other drones."),
    ("여러 기체를 한 화면에서", "Many drones, one screen"),
    ("지도 위 기체별 위치·상태 표시, 명령 전송, 전송 상태 확인까지.",
     "Each drone’s position and status on the map, sending commands, and checking that they arrived."),
    ("가상 기체 테스트 화면(실제 운용 기록 아님).", "Simulated drones in test mode (not real operation records)."),
    ("여러 기체 함께 선택", "Select several drones"),
    ("지도나 목록에서 여러 기체를 골라 명령. 가능한 명령은 연결 장비·연동 상태에 따라 다름.",
     "Pick drones on the map or in the list and command them together. Available commands depend on the connected hardware and integration status."),
    ("그룹 구성", "Groups"),
    ("기체를 그룹으로 묶어 운용. 왕복 순찰은 테스트 모드에서 체험 가능.",
     "Operate drones in groups. Round-trip patrol can be tried in test mode."),
    ("제한 구역 표시", "Restricted zones"),
    ("지도에 구역을 그려 두고 운용 중 확인.", "Draw zones on the map and keep them in view during operation."),
    ("인터넷 없는 지도", "Maps without internet"),
    ("지역 지도를 미리 저장해 현장에서 오프라인 사용.", "Save area maps in advance and use them offline in the field."),
    ("기체 선택", "Select drones"),
    ("지도나 목록에서 한 대 또는 여러 대.", "One or more, from the map or the list."),
    ("명령 지정", "Choose a command"),
    ("목적지 지정 또는 귀환 등 명령 선택.", "Set a destination or pick a command such as return to home."),
    ("전송 상태 확인", "Check delivery"),
    ("명령 접수 여부 확인. 수신 확인 가능한 명령은 결과까지 표시.",
     "See whether the command was received. For commands that report back, the result is shown too."),
    ("실물 사진을 AI로 보정한 참고 이미지", "Reference image: photo of the real drone, retouched with AI"),
    ("공공 현장 임무에 맞춘 기체. 관제 소프트웨어·데이터링크와 함께 개발.",
     "Built for public-sector missions and developed together with the control software and data link."),
    ("형태", "Type"),
    ("10인치급 쿼드콥터", "10-inch-class quadcopter"),
    ("영상 센서", "Camera"),
    ("적외선 영상 센서, 글로벌 셔터, 초당 90장", "Infrared sensor, global shutter, 90 frames per second"),
    ("탑재", "Onboard"),
    ("임무 컴퓨터", "Mission computer"),
    ("관제", "Ground control"),
    ("KC 인증 진행 중", "KC certification in progress"),
    ("이런 현장을 위해", "Where it fits"),
    ("현장별 운용 목적과 환경에 맞춰 기능 검토.", "Features are reviewed against each site’s purpose and conditions."),
    ("공공 안전", "Public safety"),
    ("넓은 구역을 여러 기체로 나눠 감시, 상황 발생 지점에 가까운 기체 투입.",
     "Split a wide area among several drones and send the nearest one to an incident."),
    ("재난 대응", "Disaster response"),
    ("통신 기반이 부족한 현장에서 기체 간 중계 활용.", "Relay between drones where communications infrastructure is limited."),
    ("시설 경비", "Facility security"),
    ("여러 기체로 시설 주변을 나눠 순찰, 한 화면에서 모두 확인.",
     "Divide a site’s perimeter among several drones on patrol and watch them all on one screen."),
    ("적용 제안이며 실증 실적 아님. 시범 운용 협력 기관 모집 중.",
     "These are proposed uses, not proven deployments. We are looking for partner agencies for pilot operations."),
    ("지금 보여 드릴 수 있는 것", "What we can show today"),
    ("개발 중인 시스템. 바로 시연 가능한 것과 확인 중인 것을 나눠 안내.",
     "The system is in development. Here is what we can demo now and what we are still verifying."),
    ("바로 시연", "Demo now"),
    ("가상 기체로 돌리는 관제 화면 조작", "Control software running simulated drones"),
    ("지도 선택, 그룹, 제한 구역 표시", "Map selection, groups and restricted zones"),
    ("기체 실물과 3D 모형", "The real drone and its 3D model"),
    ("실장비 연동 확인 중", "Verifying with real hardware"),
    ("이동·귀환 같은 명령의 기체 수신과 실행", "Drones receiving and executing commands such as move and return"),
    ("데이터링크 중계 범위", "Data link relay range"),
    ("협의해서 정하는 것", "To be agreed with you"),
    ("임무에 맞춘 탑재 장비", "Payloads for your mission"),
    ("운용 장비와 설치 환경", "Operating equipment and installation environment"),
    ("시범 운용 범위와 일정", "Pilot scope and schedule"),
    ("운용 장비에 설치해 사용", "Installed on your operating equipment"),
    ("인터넷 없는 현장 기준 설계. 관제 소프트웨어는 지원 운용 장비에 설치.",
     "Designed for sites without internet. The control software is installed on supported operating equipment."),
    ("설치 환경", "Environment"),
    ("(지원 버전 확인)", "(supported versions TBC)"),
    ("관제 통신", "Control link"),
    ("관제 통신은 이동통신망·인터넷 불필요.", "control link needs no cellular network or internet."),
    ("오프라인 지도", "Offline maps"),
    ("지역 지도를 미리 저장해 인터넷 없이 사용.", "Save area maps in advance and use them without internet."),
    ("서버 카메라 영상", "Server camera feed"),
    ("관제 서버에 연결한 USB 카메라 영상을 별도 창으로 확인.",
     "View a USB camera connected to the control server in a separate window."),
    ("앤듀소프트", "NDUSOFT"),
    ("남양부직포(주) 소프트웨어 사업부, 경기도 안산시. 드론 기체와 관제·통신 소프트웨어 개발,",
     "The software division of Namyang Nonwoven Co., Ltd., based in Ansan, Gyeonggi-do. We develop drones and control and communications software, and run"),
    ("공공기관 운용자 대상 드론 조종 교육", "drone pilot training for public agency operators"),
    ("진행.", "."),
    ("웹·업무 시스템 개발도 계속.", "We also continue to build web and business systems."),
    ("대기 관리 시스템, 업무용 ERP 등 개발 사례", "Development cases such as a queue management system and a business ERP"),
    ("는 별도 페이지에서 소개.", " are presented on a separate page."),
    ("운용 지역·목적, 예상 기체 수, 보유 장비를 알려 주시면 시연 일정과 검토 방향을 안내해 드립니다.",
     "Tell us your operating area and purpose, how many drones you expect and what equipment you have, and we will suggest a demo date and how to evaluate the system."),
    ("문의하기", "Contact us"),
    ("전화", "Phone"),
    ("메일", "Email"),
    ("주소", "Address"),
    ("경기도 안산시 단원구 산단로68번길 85(초지동)",
     "85, Sandan-ro 68beon-gil, Danwon-gu, Ansan-si, Gyeonggi-do, Republic of Korea"),
    ("남양부직포(주) 앤듀소프트사업부", "Namyang Nonwoven Co., Ltd. NDUSOFT Division"),
    ("사업자등록번호 152-85-00666", "Business registration no. 152-85-00666"),
    ("담당자가 확인 후 연락드립니다.", "We will get back to you after reviewing your request."),
    ("문의 유형", "Inquiry type"),
    ("시연 요청", "Demo request"),
    ("시범 운용 협력", "Pilot partnership"),
    ("제품 문의", "Product inquiry"),
    ("기타", "Other"),
    ("기관·회사명", "Organization"),
    ("담당자", "Contact person"),
    ("연락처", "Phone number"),
    ("이메일", "Email"),
    ("운용 목적", "Purpose"),
    ("선택", "Select"),
    ("기타·미정", "Other / undecided"),
    ("예상 기체 수", "Expected number of drones"),
    ("1~2대", "1 to 2"),
    ("3~5대", "3 to 5"),
    ("6대 이상", "6 or more"),
    ("미정", "Undecided"),
    ("운용 지역", "Operating area"),
    ("보유 장비", "Current equipment"),
    ("문의 내용", "Message"),
    ("개인정보 수집·이용 동의", "I agree to the collection and use of my personal information"),
    ("개인정보 동의", "Consent"),
    ("내용 보기", "View details"),
    ("항목: 기관·회사명, 담당자, 연락처, 이메일", "Items: organization, contact person, phone number, email"),
    ("목적: 문의 확인과 회신", "Purpose: reviewing and replying to your inquiry"),
    ("보유 기간:", "Retention:"),
    ("문의 처리 후 1년", "1 year after the inquiry is handled"),
    ("초안 동작: 접수 서버가 없어 메일 앱으로 내용을 넘깁니다. 정식 오픈 때 서버 접수로 교체.",
     "Draft behavior: there is no submission server yet, so your message is handed to your mail app. This will switch to server submission at launch."),
    ("취소", "Cancel"),
    ("문의 보내기", "Send inquiry"),
    ("메일 앱에서 보내기를 눌러 주세요", "Press send in your mail app"),
    ("작성한 내용이 메일 앱에 채워졌습니다. 메일이 열리지 않았다면 support@ndusoft.com 으로 보내 주세요.",
     "Your message has been filled in your mail app. If it did not open, please email support@ndusoft.com."),
    ("닫기", "Close"),
    ("앤듀소프트는 공공 안전·재난 대응·시설 경비 현장을 위한 드론 기체, 다중 드론 관제 소프트웨어, 기체 간 데이터링크를 함께 개발합니다.",
     "NDUSOFT develops drones, multi-drone ground control software and a drone-to-drone data link for public safety, disaster response and facility security."),
    ("주 메뉴", "Main menu"),
    ("특수드론 참고 이미지", "Reference image of the special‑purpose drone"),
    ("건물에 막혀 관제 장비와 직접 닿지 않는 기체 3에, 기체 1과 기체 2가 신호를 이어 전달하는 개념도",
     "Concept diagram: drones 1 and 2 relay the signal to drone 3, which buildings block from the ground station"),
    ("밝은 테마의 관제 화면. 비스듬히 기운 지도 위에 여러 기체가 고도와 함께 3D로 떠 있고 왼쪽에 기체 목록, 오른쪽에 기체별 상태 기록, 아래에 고른 기체의 정보와 명령 버튼이 있다",
     "Control screen in light theme: several 3D drones with altitude labels on a tilted map, the drone list on the left, a per-drone status log on the right, and the selected drone's details and command buttons below"),
    ("어두운 테마의 관제 화면. 비스듬히 기운 지도 위 3D 기체 가운데 한 대를 골라 전압, 고도, 속도를 보는 모습",
     "Control screen in dark theme: one of the 3D drones on a tilted map selected, showing voltage, altitude and speed"),
    ("검은 몸체와 X자형 팔, 프로펠러 네 개, 안테나가 보이는 쿼드콥터",
     "A quadcopter with a black body, X-shaped arms, four propellers and an antenna"),
    ("실물 촬영본을 바탕으로 AI로 만든 참고 이미지. 프로펠러 등 세부 형상은 실물과 일부 다름.",
     "Reference image made with AI from photos of the real drone. Some details, such as the propellers, differ from the real one."),
    ("예: 경기 남부 산림 지역", "e.g. forest area in southern Gyeonggi"),
    ("예: 기존 드론 2대, 관제 노트북", "e.g. two existing drones, a control laptop"),
    ("운용 목적, 희망 일정 등", "Purpose, preferred schedule, etc."),
    ("특수드론 3D 모형. 끌거나 좌우 방향키로 회전",
     "3D model of the special‑purpose drone. Drag or use the left and right arrow keys to rotate"),
]

# 문장 구조가 달라 통째로 바꾸는 곳 (원문, 영문)
RAW = [
    ('<html lang="ko">', '<html lang="en">'),
    ('<a class="lang" href="en.html" hreflang="en" lang="en">EN</a>',
     '<a class="lang" href="index.html" hreflang="ko" lang="ko">한국어</a>'),
    ('<a href="tel:031-8042-3894">031-8042-3894</a>', '<a href="tel:+82-31-8042-3894">+82-31-8042-3894</a>'),
    ("bad.map(el => labels[el.name]).join(', ') + ' 확인 필요'", "'Please check: ' + bad.map(el => labels[el.name]).join(', ')"),
]

# 영문판에 남아도 되는 한국어 (다른 언어로 가는 링크 이름)
ALLOWED = {"한국어"}


def build() -> int:
    s = SRC.read_text(encoding="utf-8")
    for ko, en in RAW:
        if s.count(ko) != 1:
            print(f"원문에서 못 찾음(또는 여러 번): {ko[:60]}")
            return 1
        s = s.replace(ko, en)
    # 긴 문구부터 바꿔야 짧은 낱말이 긴 문장 안을 건드리지 않는다
    for ko, en in sorted(TEXT, key=lambda kv: -len(kv[0])):
        k = re.escape(ko)
        s = re.sub(r">(\s*)" + k + r"(\s*)<", lambda m: ">" + m.group(1) + en + m.group(2) + "<", s)
        s = re.sub(r'="' + k + '"', lambda m: '="' + en + '"', s)
        s = re.sub(r"'" + k + "'", lambda m: "'" + en.replace("'", "\\'") + "'", s)

    # 남은 한국어 찾기 (주석은 빼고)
    body = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    body = re.sub(r"/\*.*?\*/", "", body, flags=re.S)
    left = []
    for n, line in enumerate(body.splitlines(), 1):
        code = re.sub(r"(^|\s)//.*$", "", line)
        for hit in re.findall(r"[^<>'\"]*[가-힣][^<>'\"]*", code):
            if hit.strip() not in ALLOWED:
                left.append(f"{n}: {hit.strip()[:80]}")
    if left:
        print("번역 안 된 한국어:")
        print("\n".join(left))
        return 1
    OUT.write_text(s, encoding="utf-8")
    print(f"만듦: {OUT.name}")
    return 0


if __name__ == "__main__":
    sys.exit(build())

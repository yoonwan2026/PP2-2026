# BMI 건강관리 프로그램

## 1. 프로젝트 소개
사용자의 신체 정보를 입력받아 BMI(체질량지수)를 자동으로 계산하고 건강 상태를 확인할 수 있는 프로그램입니다.

## 2. 주요 기능
- 사용자 건강정보 추가 및 등록
- BMI 자동 계산 및 비만도 판정
- 건강정보 조회 및 검색
- 등록된 정보 수정 및 삭제
- 전체 사용자 건강정보 통계 확인
- JSON, CSV, TXT, PKL 파일 저장 및 불러오기
- Tkinter를 활용한 GUI 화면 제공

## 3. 개발 환경
- 언어: Python
- GUI: Tkinter
- 개발 도구: Visual Studio Code
- 버전 관리: GitHub

## 4. 프로젝트 구조
```text
health_management_project/
├── main.py
├── modules/
│   ├── __init__.py
│   ├── health_db.py
│   ├── health_logic.py
│   └── health_gui.py
└── data/
```

## 5. 실행 방법
1. 프로젝트 폴더를 다운로드합니다.
2. Python이 설치되어 있는지 확인합니다.
3. 터미널에서 다음 명령어를 실행합니다.

```bash
python main.py
```

## 6. 프로젝트 목표
Python의 클래스와 모듈을 활용하여 건강정보를 체계적으로 관리하고, GUI 구현 및 파일 입출력 기능을 직접 경험하는 것을 목표로 합니다.
# FOOTBALL LEGACY

Ursina 기반 3D 축구 커리어 게임 프로토타입입니다. 선수 생성, 훈련/휴식, 저장, 직접 조작 경기와 경기 결과를 하나의 루프로 연결합니다.

## 실행

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

VS Code에서는 프로젝트 폴더를 열고 위 가상환경을 Python 인터프리터로 선택한 뒤 `main.py`를 실행하세요.

## 파일 구성

- `main.py`: Ursina 시작, 커리어 UI, 화면 전환
- `career.py`: 선수/시즌 데이터, 성장, 일정, JSON 저장
- `match.py`: 경기장, 선수 모델, 공/골/AI/입력/경기 HUD
- `requirements.txt`: 의존성

## 조작

WASD 이동, 마우스 좌우로 이동 방향 조정, Shift 질주, Space 슈팅, E 패스, Q 스루패스, C 드리블, F 태클, Tab 조작 선수 전환, Esc 경기 종료 화면.

현재 버전은 에셋 없이 실행되는 절차형 3D 아케이드 경기 기반입니다. 팀 전술, 정교한 애니메이션/모션캡처, 풀 리그 이적 협상은 이후 확장 영역입니다.

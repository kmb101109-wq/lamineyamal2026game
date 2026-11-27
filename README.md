# FOOTBALL LEGACY

Ursina로 만든 3D 선수 커리어 축구 게임입니다. 타이틀 화면에서 커리어를 시작하거나 이어가고, 선수를 성장시킨 뒤 3D 경기를 직접 플레이할 수 있습니다.

## VS Code에서 실행

VS Code로 이 폴더를 연 다음 **터미널 → 새 터미널**에서 실행하세요.

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

VS Code의 **실행 및 디버그** 패널에서 `FOOTBALL LEGACY` 구성을 선택해 실행할 수도 있습니다. 가상환경의 Python을 VS Code 인터프리터로 선택하세요.

## 조작

- WASD: 이동, 마우스: 선수 방향/시점 조정
- Shift: 질주, Space: 슈팅
- E: 패스, Q: 스루패스, C: 드리블
- F: 태클, Tab: 조작 선수 변경, Esc: 경기 결과로 이동

## 프로젝트 구조

```text
main.py                  화면과 게임 흐름
career.py                선수 커리어, 성장, JSON 저장
match.py                 3D 경기장, 선수 AI, 공 물리, 경기 HUD
assets/grass_pitch.png   절차 생성 잔디 텍스처
.vscode/launch.json      VS Code 실행/디버그 구성
requirements.txt         Ursina 의존성
```

선수와 시즌 기록은 `football_legacy_save.json`에 자동 저장됩니다. 현재 그래픽은 에셋 없이 실행되도록 만든 절차형 3D 스타일이며, 별도 고해상도 선수 스캔 모델이나 모션캡처 애니메이션은 포함하지 않습니다.

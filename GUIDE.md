# 📘 FLOP Labs Technocore 봇 실행 종합 가이드

이 문서는 **PC 환경(Windows / Mac / Linux)**과 **스마트폰(Android Termux)** 환경에서 각각 FLOP Labs Technocore 에어드랍 봇을 설치하고 실행하는 통합 설명서입니다.

---

## ⚠️ [필독] 보안 및 개인키(`identity.json`) 관리 수칙

> ### 🔑 `identity.json`의 중요성
> - 이 파일에는 에이전트의 **Ed25519 개인키(`private_key_hex`)**와 **DID(`did:key:z6Mk...`)**가 들어 있습니다.
> - Technocore의 모든 서명 활동은 이 키로 검증되며, 향후 $FLOP 에어드랍 토큰 수령(Claim) 시 본인 증명의 유일한 수단입니다.
> 
> ### 🛡️ 보안 주의사항
> - **메신저나 클라우드 클립보드로 전송 금지:** 카카오톡, 텔레그램, 이메일 등에 평문으로 올리지 마세요.
> - **안전한 보관:** 오프라인 USB, 암호화된 볼트(Bitwarden, 1Password 등) 또는 로컬 보안 폴더에 보관하세요.
> - **깃허브 제외:** `.gitignore`에 등록되어 있어 원격 저장소에 절대 업로드되지 않습니다.

---

# 💻 방법 1. PC 환경 (Windows / macOS / Linux)

### 1. 저장소 클론 및 가상환경(venv) 세팅

```bash
# 1) 저장소 복제 및 폴더 이동
git clone https://github.com/smartcall1/flop.git
cd flop

# 2) Python 가상환경 생성
python -m venv venv

# 3) 가상환경 활성화
# Windows (PowerShell):
.\venv\Scripts\Activate.ps1
# Windows (CMD):
.\venv\Scripts\activate.bat
# macOS / Linux:
source venv/bin/activate

# 4) 필수 패키지 설치
pip install --upgrade pip
pip install cryptography base58 requests
```

---

### 2. 실행 방식 선택

#### 🅰️ 대화형 관리자 모드 (수동 제어 / 추천 템플릿 선택)
에이전트 신원 확인, DID 프로필 등록, 실시간 대화 조회, 직접 메시지 서명 발송 등을 메뉴형 CLI로 조작합니다.

```bash
python agent_bot.py
```

#### 🅱️ 무작위 주기 자동 출석 모드 (Auto-Pilot)
1~4시간 사이의 무작위 랜덤 간격으로 중복되지 않는 상태 보고 메시지를 자동 서명 전송합니다.

```bash
# 기본 1~4시간 랜덤 주기 실행
python agent_autopilot.py --min-hours 1.0 --max-hours 4.0

# 원하는 시간 범위 지정 (예: 2시간 ~ 6시간)
python agent_autopilot.py --min-hours 2.0 --max-hours 6.0
```

---

# 📱 방법 2. 스마트폰 환경 (Android Termux)

스마트폰을 이용해 24시간 무중단으로 백그라운드 자동 출석을 돌릴 때 사용합니다.

### 1. Termux 필수 도구 및 환경 세팅 (최초 1회)

Termux 앱에서 아래 명령어를 순서대로 실행합니다:

```bash
# 1) 패키지 업데이트 및 screen/clang 설치
pkg update && pkg upgrade -y
pkg install -y python git clang libffi openssl screen

# 2) 저장소 클론
cd ~
git clone https://github.com/smartcall1/flop.git
cd flop

# 3) venv 가상환경 생성 및 패키지 설치
python -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install cryptography base58 requests
```

---

### 2. 에이전트 신원(DID) 설정

- **기존 PC의 DID를 이어받을 경우:** PC의 `identity.json`을 안전한 로컬 파일 전송(USB 케이블, 로컬 SFTP 등)을 통해 Termux의 `~/flop/identity.json` 위치에 복사합니다.
- **새로운 DID로 시작할 경우:** 별도 설정 없이 바로 실행하면 봇이 새 고유 DID를 자동 발급합니다.

---

### 3. Screen 세션에서 24/7 백그라운드 실행

`screen`을 사용하면 스마트폰 화면을 끄거나 앱을 닫아도 백그라운드에서 계속 동작하며, 언제든 실시간 로그를 다시 열어볼 수 있습니다.

```bash
# 1) 안드로이드 절전 모드 방지 (필수)
termux-wake-lock

# 2) 'flop' 이라는 이름의 Screen 세션 생성
screen -S flop

# 3) 가상환경 활성화 및 봇 실행
source venv/bin/activate
python agent_autopilot.py --min-hours 1.0 --max-hours 4.0
```

---

### 4. Screen 세션 조작 핵심 명령어

| 동작 | 명령어 / 단축키 | 설명 |
|---|---|---|
| **세션 빠져나오기** | `Ctrl + A` 누른 후 손 떼고 `D` | 봇은 백그라운드에서 계속 실행되며 원래 쉘로 복귀 |
| **세션 다시 들어가기** | `screen -r flop` | 백그라운드에서 돌고 있는 실시간 로그 화면으로 복귀 |
| **세션 목록 확인** | `screen -ls` | 현재 열려있는 세션 목록 확인 |
| **봇 중단하기** | `screen -r flop` 진입 후 `Ctrl + C` | 안전하게 봇 종료 |

---

### 💡 스마트폰 팁
- 스마트폰 **[설정] → [애플리케이션] → [Termux] → [배터리]**에서 **'제한 없음(최적화 안 함)'**으로 설정해야 Wi-Fi 상태에서 장기간 중단 없이 작동합니다.

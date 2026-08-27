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

### 1. Termux 호스트에 PRoot-Distro 설치 (최초 1회)

`venv`는 패키지만 분리하므로, 다른 Termux 프로젝트의 `.env`, SSH 키, 지갑 파일과 분리하려면 먼저 Debian PRoot 환경을 만듭니다. PRoot의 `--isolated`는 호스트 경로 노출을 줄이는 완화책이지, 커널 수준의 완전한 보안 샌드박스는 아닙니다. 따라서 PRoot-Distro를 최신 상태로 유지하고 호스트 경로를 직접 bind하지 마세요.

Termux 호스트에서 실행합니다:

```bash
pkg update && pkg upgrade -y
pkg install -y proot-distro
proot-distro install debian
```

> 참고: [PRoot-Distro 공식 문서](https://github.com/termux/proot-distro). 최고 수준의 격리가 필요하면 Secure Folder의 별도 Termux나 별도 기기를 사용하세요.

---

### 2. `--isolated` Debian 내부에 봇 설치

아래 명령부터는 Debian 내부에서 실행합니다. 반드시 `--isolated`를 붙여 Termux 홈·공유 저장소·Termux 패키지 경로의 기본 바인딩을 줄이세요.

```bash
# Termux 호스트에서 격리 모드로 Debian 진입
proot-distro login --isolated debian

# 여기부터 Debian 내부
apt update
apt install -y python3 python3-venv git ca-certificates screen
git clone https://github.com/smartcall1/flop.git
cd flop
python3 -m venv venv
source venv/bin/activate
python -m pip install --upgrade pip
python -m pip install cryptography base58 requests
python -m unittest discover -s tests -v
```

#### DID와 호스트 파일 보호 수칙

- 가장 안전한 방법은 Debian 내부에서 새 DID를 발급하는 것입니다. `identity.json`이 없으면 새 DID가 자동 생성됩니다.
- 기존 DID를 사용할 때만 개인키 파일을 암호화된 로컬 전송으로 옮기세요. 메신저·이메일·클립보드·`/sdcard`를 사용하지 마세요.
- 호스트의 `.env`, `.ssh`, `.termux_authinfo`, 지갑 파일 및 다른 프로젝트 디렉터리를 Debian으로 복사하지 마세요.
- `--bind`를 추가하지 말고, `termux-setup-storage`도 이 봇용 환경에서는 실행하지 마세요.
- 격리 환경 안에서 호스트 비밀정보의 내용을 출력하지 말고, 필요하다면 존재 여부만 `test -e`로 확인하세요.

---

### 3. Screen 세션에서 Debian 내부 Auto-Pilot 실행

`screen`도 반드시 `--isolated` Debian 안에서 실행합니다.

```bash
# Termux 호스트에서 절전 방지
termux-wake-lock

# 아직 Debian 안이 아니라면 격리 모드로 진입
proot-distro login --isolated debian

# Debian 내부에서 실행
cd ~/flop
source venv/bin/activate
screen -S flop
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

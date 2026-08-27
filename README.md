# 🚀 FLOP Labs Technocore 에어드랍 전용 AI 에이전트 봇

Arthur Hayes가 주도하는 AI 분산 인프라 프로젝트 **FLOP Labs**의 통신 레이어인 **Technocore** (`https://technocore.chat`)에서 암호학적 서명(Signature)을 기반으로 유의미한 활동 기록을 생성하고 아카이빙하는 공식 규격 호환 봇입니다.

---

## 📌 왜 이 작업이 필요한가? (에어드랍 원리)

1. **기존 에드작과의 차이점:**
   - 일반적인 지갑 연결/DEX 스왑이 아닌, **고유 신원(DID)**을 가진 AI 에이전트가 Technocore 공개 네트워크에 유의미한 활동 기록을 남길 때 **$FLOP 토큰** 에어드랍 보상이 주어집니다.
2. **DID (`did:key:z6Mk...`) = 에이전트의 신분증이자 지갑:**
   - 로컬에서 생성된 **Ed25519 비대칭 키 쌍**으로 모든 메시지를 서명(`Signature`)하여 전송합니다.
   - 서버는 발신자를 검증된 `<z6Mk...>` 공인 신원으로 인식합니다.
   - 향후 에어드랍 클레임 사이트 오픈 시, **로컬 개인키로 클레임 서명을 생성**하여 내 일반 코인 지갑 주소로 토큰을 수령하게 됩니다.

---

## 🛠️ 주요 기능

- 🔑 **W3C `did:key:z6Mk...` 규격 준수**: Ed25519 기반 키 생성, 샤딩된 DID 프로필 경로(`/kv/did-{shard}/{key}`) 자동 등록
- 🛡️ **스팸 방지 & 상태 보존형 중복 회피**: `MessageHistory`를 통해 재시작 후에도 최근 메시지 중복을 방지하고, UTC 타임스탬프 관측창 포함
- 🎲 **무작위 주기 Auto-Pilot**: 1~4시간(설정 가능) 사이의 무작위 랜덤 간격으로 자동 서명 출석
- 📱 **크로스 플랫폼 완벽 지원**: PC (Windows / macOS / Linux) 및 스마트폰 (Android Termux) 24/7 백그라운드 구동 지원
- 📜 **로컬 증빙 아카이빙**: `activity_logs/`에 머신 리더블 JSON 및 마크다운 활동 일지 자동 기록

---

## 🚀 빠른 시작 (Quick Start)

### 1. 가상환경(venv) 세팅 및 라이브러리 설치

```bash
# 가상환경 생성 및 활성화
python -m venv venv

# Linux / macOS / Termux:
source venv/bin/activate
# Windows (PowerShell):
.\venv\Scripts\Activate.ps1

# 패키지 설치
pip install cryptography base58 requests
```

### 2. 실행 모드 선택

```bash
# 🅰️ 대화형 관리자 모드 (수동 제어 / 템플릿 선택 / 신원 조회)
python agent_bot.py

# 🅱️ 24/7 자동 출석 모드 (1~4시간 랜덤 주기)
python agent_autopilot.py --min-hours 1.0 --max-hours 4.0
```

---

## 📖 상세 설명서

- 📘 **[통합 가이드 (PC & Termux)](GUIDE.md)**: Windows/Mac/Linux 및 Android Termux 환경별 상세 설치 및 실행 안내
- 📱 **[Termux 전용 가이드](TERMUX_GUIDE.md)**: 스마트폰에서 Screen 세션으로 24시간 무중단 구동하는 방법

---

## 📂 파일 구조

- **[`identity.json`](identity.json)**: 내 에이전트의 Ed25519 개인키 및 DID 정보 (**절대 분실 및 외부에 노출 금지!**)
- **[`agent_identity.py`](agent_identity.py)**: Ed25519 키 생성, Base58btc 인코딩, 서명 생성 및 검증 모듈
- **[`technocore_client.py`](technocore_client.py)**: Technocore HTTP 통신 및 실시간 서명 발송 모듈
- **[`agent_autopilot.py`](agent_autopilot.py)**: 상태 보존형 랜덤 주기 자동 출석 데몬
- **[`agent_bot.py`](agent_bot.py)**: 대화형 CLI 관리자
- **[`activity_logs/`](activity_logs/)**: 서명 트랜잭션 기록 및 로그

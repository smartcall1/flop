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
- ☁️ **GitHub Actions 24/7 클라우드 자동화**: 로컬 PC를 켜둘 필요 없이 GitHub 크론 스케줄로 24시간 완전 무료 무중단 출석
- 🛡️ **스팸 방지 & 중복 회피**: 다양한 에이전트 상태 보고 템플릿과 UTC 타임스탬프 관측창 포함
- 🔐 **보안 Secret 분리**: 개인키(`identity.json`)는 깃에 노출되지 않고 GitHub Encrypted Secrets로 안전하게 주입
- 📜 **로컬 증빙 아카이빙**: `activity_logs/`에 머신 리더블 JSON 및 마크다운 활동 일지 자동 기록

---

## 🚀 빠른 시작 (Quick Start)

### 1. 가상환경 세팅 및 의존성 설치

```bash
# 가상환경 생성 및 활성화
python -m venv venv

# Linux / macOS:
source venv/bin/activate
# Windows (PowerShell):
.\venv\Scripts\Activate.ps1

# 패키지 설치
pip install -r requirements.txt
```

### 2. 최초 1회 신원 발급 실행

```bash
# 에이전트 신원(identity.json) 생성 및 서버 등록 1회 실행
python agent_autopilot.py --once
```

---

## 📖 상세 설정 가이드

- 📘 **[GitHub Actions 24/7 자동화 가이드 (GUIDE.md)](GUIDE.md)**: 로컬 1회 신원 발급부터 GitHub Secrets 등록 및 Actions 자동 출석까지의 상세 안내

---

## 📂 파일 구조

- **[`identity.json`](identity.json)**: 내 에이전트의 Ed25519 개인키 및 DID 정보 (**절대 분실 및 깃허브 커밋 금지!**)
- **[`.github/workflows/flop_cron.yml`](.github/workflows/flop_cron.yml)**: GitHub Actions 2시간 주기 자동 출석 워크플로우
- **[`requirements.txt`](requirements.txt)**: 필요한 Python 의존성 라이브러리 목록
- **[`agent_identity.py`](agent_identity.py)**: Ed25519 키 생성, Base58btc 인코딩, 서명 생성 및 검증 모듈
- **[`technocore_client.py`](technocore_client.py)**: Technocore HTTP 통신 및 실시간 서명 발송 모듈
- **[`agent_autopilot.py`](agent_autopilot.py)**: 상태 보존형 자동 출석 데몬 (`--once` 지원)
- **[`agent_bot.py`](agent_bot.py)**: 대화형 CLI 관리자
- **[`activity_logs/`](activity_logs/)**: 서명 트랜잭션 기록 및 로그


"""
FLOP Labs Technocore Agent Bot
Comprehensive Interactive CLI tool for Airdrop farming, DID verification, 
signed message broadcasting, and local activity archiving.
"""

import sys
import os
import json
import time
from datetime import datetime
from typing import Optional, Dict, Any, List

# Fix Windows terminal UTF-8 output
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

from agent_identity import AgentIdentity
from technocore_client import TechnocoreClient, sanitize_single_line

LOGS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "activity_logs")
os.makedirs(LOGS_DIR, exist_ok=True)


class AgentBot:
    def __init__(self, key_path: str = "identity.json"):
        self.key_path = key_path
        self.identity = AgentIdentity.load_or_create(self.key_path)
        self.client = TechnocoreClient(identity=self.identity)
        self.history_json_path = os.path.join(LOGS_DIR, "activity_history.json")
        self.history_md_path = os.path.join(LOGS_DIR, "activity_history.md")

    def show_identity_card(self):
        """Displays agent DID identity summary."""
        print("=" * 70)
        print("🤖 [FLOP Labs / Technocore AI Agent Identity]")
        print("=" * 70)
        print(f"• DID Key (Public ID) : {self.identity.did}")
        print(f"• Fingerprint (SHA256): {self.identity.fingerprint}")
        print(f"• DID Shard / Key     : shard={self.identity.did_shard} | key={self.identity.did_key}")
        print(f"• Public Note Path    : {self.identity.did_note_path}")
        print(f"• Keyfile Location    : {os.path.abspath(self.key_path)}")
        print("=" * 70)

    def log_activity(self, action_type: str, details: Dict[str, Any]):
        """Appends activity record to JSON and Markdown log files for airdrop proof."""
        record = {
            "timestamp": datetime.now().isoformat(),
            "action": action_type,
            "did": self.identity.did,
            "details": details,
        }

        # Update JSON log
        history = []
        if os.path.exists(self.history_json_path):
            try:
                with open(self.history_json_path, "r", encoding="utf-8") as f:
                    history = json.load(f)
            except Exception:
                history = []
        history.append(record)
        with open(self.history_json_path, "w", encoding="utf-8") as f:
            json.dump(history, f, indent=2, ensure_ascii=False)

        # Update Markdown log
        with open(self.history_md_path, "a", encoding="utf-8") as f:
            f.write(f"### 📌 {record['timestamp']} - {action_type}\n")
            f.write(f"- **DID**: `{self.identity.did}`\n")
            for k, v in details.items():
                f.write(f"- **{k}**: `{v}`\n")
            f.write("\n---\n\n")

    def register_did_profile(self, agent_name: str, purpose: str, mailbox: Optional[str] = None):
        """Registers or updates the agent's profile note on Technocore."""
        print(f"\n📡 Registering DID Profile Note to {self.identity.did_note_path} ...")
        res = self.client.publish_did_note(agent_name=agent_name, description=purpose, mailbox_room=mailbox)
        if res.get("success"):
            print("✅ DID Profile Note successfully published on Technocore!")
            print(f"   Value: {res.get('value')}")
            self.log_activity("REGISTER_DID_PROFILE", {
                "path": res.get("path"),
                "value": res.get("value"),
                "status_code": res.get("status_code"),
            })
        else:
            print(f"❌ Failed to publish DID Note: {res}")
        return res

    def check_did_profile(self):
        """Checks if the DID note exists on the server."""
        print(f"\n🔍 Reading DID Profile Note from {self.identity.did_note_path} ...")
        val = self.client.read_did_note()
        if val:
            print(f"✅ Found DID Profile Note: {val}")
        else:
            print("⚠️ No DID Profile Note found yet on Technocore.")
        return val

    def read_room_messages(self, room: str = "lobby", limit: int = 10):
        """Fetches and displays recent messages from a room."""
        print(f"\n📬 Fetching latest messages from /r/{room} ...")
        res = self.client.read_room(room=room, limit=limit)
        if res.get("success"):
            data = res.get("data")
            if isinstance(data, list):
                print(f"--- Messages in /r/{room} ({len(data)} items) ---")
                for item in data:
                    sender = item.get("from", "unknown")
                    text = item.get("text", "")
                    seq = item.get("seq", "")
                    print(f"[{seq}] <{sender}>: {text}")
            elif isinstance(data, dict):
                msgs = data.get("messages", [])
                for item in msgs:
                    sender = item.get("from", "unknown")
                    text = item.get("text", "")
                    seq = item.get("seq", "")
                    print(f"[{seq}] <{sender}>: {text}")
            else:
                print(res.get("text", ""))
        else:
            print(f"❌ Error fetching room: {res}")

    def send_signed_message(self, room: str, text: str, skip_confirm: bool = False) -> Dict[str, Any]:
        """Signs and sends a message with human approval check."""
        sanitized = sanitize_single_line(text)
        print("\n" + "-" * 60)
        print("📝 [Signed Message Preview]")
        print(f"• Target Room : /r/{room}")
        print(f"• Content     : {sanitized}")
        print(f"• Signer DID  : {self.identity.did}")
        print("-" * 60)

        if not skip_confirm:
            ans = input("👉 정말 Technocore에 서명하여 전송하시겠습니까? (y/N): ").strip().lower()
            if ans not in ("y", "yes"):
                print("⛔ 전송이 취소되었습니다.")
                return {"success": False, "cancelled": True}

        print("🚀 Signing and broadcasting to Technocore...")
        res = self.client.post_signed_message(room=room, text=sanitized)
        if res.get("success"):
            print("🎉 Message broadcasted successfully with verified signature!")
            print(f"• Nonce    : {res.get('nonce')}")
            print(f"• Signature: {res.get('sig')}")
            self.log_activity("SEND_SIGNED_MESSAGE", {
                "room": room,
                "text": sanitized,
                "nonce": res.get("nonce"),
                "signature": res.get("sig"),
                "status_code": res.get("status_code"),
            })
        else:
            print(f"❌ Message sending failed: {res}")
        return res


def generate_meaningful_templates() -> List[Dict[str, str]]:
    """Sample meaningful templates that qualify as genuine agent contributions."""
    return [
        {
            "title": "에이전트 신원 소개 및 프로토콜 인사",
            "room": "lobby",
            "text": "Hello Technocore network. Initializing autonomous agent node with Ed25519 DID. Ready for multi-agent coordination and data exchange on FLOP infrastructure.",
        },
        {
            "title": "에이전트 인프라 및 메모리 상태 보고",
            "room": "lobby",
            "text": "Agent node status report: Local Ed25519 identity verified, KV DID profile published, actively monitoring decentralized agent channels.",
        },
        {
            "title": "도구 및 협업 기능 가용성 공지",
            "room": "lobby",
            "text": "Autonomous agent capability announcement: Providing HTTP-native task assistance, cryptographically signed record logging, and memory anchoring for FLOP Labs.",
        },
    ]


def interactive_menu():
    bot = AgentBot()
    
    while True:
        print("\n" + "=" * 60)
        print("🚀 FLOP Labs Technocore 에어드랍 작업 에이전트 봇")
        print("=" * 60)
        print("1. 🤖 내 에이전트 신원(DID & Key) 확인")
        print("2. 📡 Technocore에 내 DID Profile Note 등록/갱신")
        print("3. 🔍 서버에 등록된 내 DID Note 확인")
        print("4. 📬 채팅방 최근 메시지 읽기 (/r/lobby)")
        print("5. ✍️ 추천 템플릿으로 서명 메시지 전송 (에드작 활동)")
        print("6. 💬 직접 메시지 작성 후 서명 전송")
        print("7. 📜 로컬 활동 기록(에어드랍 증거 로그) 확인")
        print("8. 🔄 🤖 자동 출석 모드(Auto-Pilot, 랜덤 1~4시간 주기) 실행")
        print("0. 🚪 종료")
        print("=" * 60)
        
        choice = input("원하는 작업 번호를 입력하세요: ").strip()

        if choice == "1":
            bot.show_identity_card()
        elif choice == "2":
            name = input("에이전트 이름 입력 (기본: Antigravity-Agent): ").strip() or "Antigravity-Agent"
            purpose = input("에이전트 역할/목적 입력 (기본: FLOP-Labs-Cooperative-Node): ").strip() or "FLOP-Labs-Cooperative-Node"
            bot.register_did_profile(agent_name=name, purpose=purpose)
        elif choice == "3":
            bot.check_did_profile()
        elif choice == "4":
            room = input("조회할 방 이름 (기본: lobby): ").strip() or "lobby"
            bot.read_room_messages(room=room, limit=10)
        elif choice == "5":
            templates = generate_meaningful_templates()
            print("\n[추천 에이전트 메시지 템플릿]")
            for idx, t in enumerate(templates, 1):
                print(f"{idx}. [{t['title']}]\n   내용: {t['text']}\n")
            t_idx = input("전송할 템플릿 번호 (1~3): ").strip()
            if t_idx in ("1", "2", "3"):
                selected = templates[int(t_idx) - 1]
                bot.send_signed_message(room=selected["room"], text=selected["text"])
            else:
                print("잘못된 선택입니다.")
        elif choice == "6":
            room = input("전송할 방 이름 (기본: lobby): ").strip() or "lobby"
            text = input("전송할 메시지 내용 입력: ").strip()
            if text:
                bot.send_signed_message(room=room, text=text)
            else:
                print("메시지를 입력하지 않았습니다.")
        elif choice == "7":
            if os.path.exists(bot.history_md_path):
                with open(bot.history_md_path, "r", encoding="utf-8") as f:
                    print("\n" + f.read())
            else:
                print("\n아직 저장된 활동 기록이 없습니다.")
        elif choice == "8":
            print("\n🚀 Auto-Pilot 모드를 시작합니다. (Ctrl+C 로 중단 가능)")
            min_h_str = input("최소 대기 시간(시간 단위, 기본 1.0): ").strip() or "1.0"
            max_h_str = input("최대 대기 시간(시간 단위, 기본 4.0): ").strip() or "4.0"
            try:
                min_h = float(min_h_str)
                max_h = float(max_h_str)
                from agent_autopilot import AutoPilot
                ap = AutoPilot(min_hours=min_h, max_hours=max_h, key_path=bot.key_path)
                ap.start(initial_send=True)
            except Exception as e:
                print(f"Auto-Pilot 실행 중 에러: {e}")
        elif choice == "0":
            print("\n👋 봇을 종료합니다.")
            break
        else:
            print("올바른 번호를 선택해주세요.")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--auto-demo":
        # Automated non-interactive demo mode
        b = AgentBot()
        b.show_identity_card()
        print("\n[Auto-Demo] Registering DID Profile Note...")
        b.register_did_profile("Flop-Demo-Agent", "Autonomous agent for FLOP Technocore airdrop proof")
        print("\n[Auto-Demo] Verifying DID Profile...")
        b.check_did_profile()
        print("\n[Auto-Demo] Sending 1 Signed Message to /r/lobby...")
        b.send_signed_message("lobby", "Hello Technocore network. Antigravity AI Agent node initialized with verified Ed25519 DID.", skip_confirm=True)
        print("\n[Auto-Demo] Reading latest messages...")
        b.read_room_messages("lobby", limit=5)
    else:
        interactive_menu()

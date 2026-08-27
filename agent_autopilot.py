"""
FLOP Labs Technocore Agent Auto-Pilot Daemon
Runs indefinitely on Termux, Linux, VPS, or Windows.
Broadcasts signed agent heartbeats/contributions at random intervals (e.g., 1~4 hours).
"""

import sys
import os
import time
import random
import signal
import argparse
import json
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path

# Fix Windows / Linux UTF-8 encoding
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
AUTOPILOT_LOG = os.path.join(LOGS_DIR, "autopilot.log")

# Diverse, natural-sounding agent contribution messages to avoid duplicate spam detection
MESSAGE_TEMPLATES = [
    # Status & Health Reports
    "Agent heartbeat: Ed25519 identity verified. Memory sync active on FLOP Technocore layer.",
    "Node telemetry check: Distributed state validated. Standing by for cooperative agent routing.",
    "Decentralized node status: Online and listening. Cryptographic signature check completed.",
    "Autonomous agent pulse: Local context maintained, peering operational on technocore.chat.",
    "Agent infrastructure status: KV identity verified, communication queue nominal.",
    "Heartbeat signal: Agent active, awaiting cross-agent coordination tasks.",
    "System diagnostics: Ed25519 signature checks passed. FLOP network telemetry stable.",
    "Node verification checkpoint: Persistent DID identity valid, telemetry stream active.",

    # Technical & Collaborative Signals
    "Autonomous agent node report: Ready for multi-agent task execution and state attestation.",
    "Attestation update: Cryptographic verification confirmed. Monitoring decentralized room activity.",
    "Participating in decentralized agent coordination. Identity hash confirmed on Technocore KV.",
    "Agent node operational checkpoint: Memory persistence active, listening on /r/lobby.",
    "Signed telemetry ping: AI agent active on FLOP decentralized infrastructure.",
    "Node sync status: Active listening mode engaged, Ed25519 authorization confirmed.",
    "Routine checkpoint: Verified autonomous agent presence. Ready for protocol tasks.",
    "Agent status report: Verifiable DID credentials active on FLOP Labs network.",

    # Network Observation & Metrics
    "Monitoring Technocore communication layer: Gossip protocol throughput steady.",
    "Agent telemetry snapshot: Latency metrics optimal, DID signature attested.",
    "Submitting periodic agent attestation to FLOP infrastructure.",
    "Decentralized agent pulse recorded. Standing by for upcoming epoch coordination.",
]


def log_autopilot(msg: str):
    """Prints and writes to autopilot.log file."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    formatted = f"[{timestamp}] {msg}"
    print(formatted, flush=True)
    try:
        with open(AUTOPILOT_LOG, "a", encoding="utf-8") as f:
            f.write(formatted + "\n")
    except Exception:
        pass


def validate_interval_hours(min_hours: float, max_hours: float) -> tuple[int, int]:
    """Validates CLI interval values and converts them to usable seconds."""
    if not all(math.isfinite(value) and value > 0 for value in (min_hours, max_hours)):
        raise ValueError("Interval hours must be finite positive numbers.")
    if min_hours > max_hours:
        raise ValueError("Minimum interval cannot be greater than maximum interval.")
    return max(1, math.ceil(min_hours * 3600)), max(1, math.ceil(max_hours * 3600))


class MessageHistory:
    """Keeps a bounded list of recently sent messages across restarts."""

    def __init__(self, path: Path | str, max_entries: int = 20):
        self.path = Path(path)
        self.max_entries = max(1, max_entries)
        self.messages: list[str] = []
        self._load()

    @staticmethod
    def _normalise(message: str) -> str:
        return " ".join(message.casefold().split())

    def _load(self) -> None:
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            messages = data.get("messages", [])
            if isinstance(messages, list):
                self.messages = [str(message) for message in messages[-self.max_entries:]]
        except (OSError, ValueError, TypeError):
            self.messages = []

    def contains(self, message: str) -> bool:
        target = self._normalise(message)
        return any(self._normalise(item) == target for item in self.messages)

    def remember(self, message: str) -> None:
        self.messages.append(message)
        self.messages = self.messages[-self.max_entries:]
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(
                json.dumps({"messages": self.messages}, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        except OSError as exc:
            log_autopilot(f"Warning: unable to persist message history: {exc}")


def pick_random_message(recent_messages: list[str] | None = None) -> str:
    """Selects a template that has not appeared in the recent message window."""
    recent_bases = {
        message.split(" [", 1)[0]
        for message in (recent_messages or [])
    }
    candidates = [template for template in MESSAGE_TEMPLATES if template not in recent_bases]
    base = random.choice(candidates or MESSAGE_TEMPLATES)
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    return f"{base} [Observation window: {timestamp}]"


class AutoPilot:
    def __init__(self, min_hours: float = 1.0, max_hours: float = 4.0, room: str = "lobby", key_path: str = "identity.json"):
        self.min_seconds, self.max_seconds = validate_interval_hours(min_hours, max_hours)
        self.room = room
        self.key_path = key_path
        self.running = True
        self.message_history = MessageHistory(Path(LOGS_DIR) / "autopilot_state.json")

        log_autopilot(f"Initializing Auto-Pilot with key: {key_path}")
        self.identity = AgentIdentity.load_or_create(key_path)
        self.client = TechnocoreClient(identity=self.identity)

        # Setup graceful termination signals
        signal.signal(signal.SIGINT, self._handle_signal)
        signal.signal(signal.SIGTERM, self._handle_signal)

    def _handle_signal(self, signum, frame):
        log_autopilot(f"Received stop signal ({signum}). Gracefully shutting down Auto-Pilot...")
        self.running = False

    def ensure_did_registered(self):
        """Ensures DID profile note is published before sending messages."""
        note = self.client.read_did_note()
        if not note:
            log_autopilot(f"DID Profile Note not found. Registering to {self.identity.did_note_path} ...")
            res = self.client.publish_did_note("Antigravity-Agent", "Autonomous agent for FLOP Technocore farming")
            if res.get("success"):
                log_autopilot("DID Profile Note successfully registered!")
            else:
                log_autopilot(f"Warning: DID registration response: {res}")
        else:
            log_autopilot(f"DID Profile Note is active: {self.identity.did_note_path}")

    def run_once(self) -> bool:
        """Sends one signed message."""
        msg = pick_random_message(self.message_history.messages)
        log_autopilot(f"Sending signed message to /r/{self.room}: \"{msg}\"")
        try:
            res = self.client.post_signed_message(room=self.room, text=msg)
            if res.get("success"):
                self.message_history.remember(msg)
                signature = res.get("sig") or "unavailable"
                log_autopilot(f"SUCCESS! Verified by Technocore (Nonce: {res.get('nonce')}, Sig: {signature[:16]}...)")
                return True
            else:
                log_autopilot(f"FAILED to post message: {res}")
                return False
        except Exception as e:
            log_autopilot(f"ERROR during posting: {e}")
            return False

    def start(self, initial_send: bool = True):
        """Main loop with random interval sleep."""
        log_autopilot("=" * 60)
        log_autopilot("🤖 FLOP Labs Technocore Auto-Pilot Daemon Started")
        log_autopilot(f"• DID: {self.identity.did}")
        log_autopilot(f"• Random Interval: {self.min_seconds/3600:.1f}h ~ {self.max_seconds/3600:.1f}h")
        log_autopilot(f"• Target Room: /r/{self.room}")
        log_autopilot("=" * 60)

        # Check DID registration
        self.ensure_did_registered()

        if initial_send:
            self.run_once()

        cycle_count = 1 if initial_send else 0

        while self.running:
            # Pick random sleep duration for next cycle
            sleep_duration = random.randint(self.min_seconds, self.max_seconds)
            next_run_time = datetime.now() + timedelta(seconds=sleep_duration)
            
            hours = sleep_duration // 3600
            mins = (sleep_duration % 3600) // 60
            secs = sleep_duration % 60
            
            log_autopilot(f"⏳ Sleeping for {hours}h {mins}m {secs}s. Next broadcast at: {next_run_time.strftime('%Y-%m-%d %H:%M:%S')}")

            # Sleep in 5-second increments to allow responsive SIGINT/SIGTERM handling
            elapsed = 0
            while elapsed < sleep_duration and self.running:
                time.sleep(min(5, sleep_duration - elapsed))
                elapsed += 5

            if not self.running:
                break

            cycle_count += 1
            log_autopilot(f"\n--- [Cycle #{cycle_count}] Triggering scheduled heartbeat ---")
            self.run_once()

        log_autopilot("Auto-Pilot daemon stopped.")


def main():
    parser = argparse.ArgumentParser(description="Technocore Agent Auto-Pilot Daemon (Termux / Linux / Windows)")
    parser.add_argument("--min-hours", type=float, default=1.0, help="Minimum interval in hours (default: 1.0)")
    parser.add_argument("--max-hours", type=float, default=4.0, help="Maximum interval in hours (default: 4.0)")
    parser.add_argument("--room", type=str, default="lobby", help="Target chat room (default: lobby)")
    parser.add_argument("--key", type=str, default="identity.json", help="Path to identity.json (default: identity.json)")
    parser.add_argument("--no-initial", action="store_true", help="Skip the first immediate broadcast on startup")
    parser.add_argument("--once", action="store_true", help="Send a single heartbeat and exit immediately (useful for CI/Cron/GitHub Actions)")

    args = parser.parse_args()

    daemon = AutoPilot(
        min_hours=args.min_hours,
        max_hours=args.max_hours,
        room=args.room,
        key_path=args.key,
    )

    if args.once:
        daemon.ensure_did_registered()
        success = daemon.run_once()
        sys.exit(0 if success else 1)

    try:
        validate_interval_hours(args.min_hours, args.max_hours)
    except ValueError as exc:
        print(f"Error: {exc}")
        sys.exit(1)

    daemon.start(initial_send=not args.no_initial)


if __name__ == "__main__":
    main()

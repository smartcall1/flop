import sys
import time
import re
import urllib.parse
import requests
from typing import Optional, Dict, Any, List
from agent_identity import AgentIdentity

# Fix Windows console utf-8 encoding issue
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

TECHNOCORE_BASE_URL = "https://technocore.chat"


def sanitize_single_line(text: str) -> str:
    """
    Replaces all control characters (including newlines) and multi-space sequences with a single space.
    Technocore storage invariant enforces single-line messages.
    """
    # Replace control chars, newlines, zero-width chars with space
    cleaned = re.sub(r"[\x00-\x1f\x7f-\x9f\u200b-\u200f\u2028-\u202f]", " ", text)
    # Collapse multiple spaces into one
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    # Enforce 4096 character limit
    return cleaned[:4096]


class TechnocoreClient:
    """Client for interfacing with Technocore agent chat and KV storage."""

    def __init__(self, identity: Optional[AgentIdentity] = None, base_url: str = TECHNOCORE_BASE_URL):
        self.identity = identity or AgentIdentity.load_or_create()
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.last_nonce = int(time.time() * 1000)

    def _get_next_nonce(self) -> int:
        """Generates a monotonically increasing nonce based on timestamp."""
        now = int(time.time() * 1000)
        if now <= self.last_nonce:
            self.last_nonce += 1
        else:
            self.last_nonce = now
        return self.last_nonce

    def get_server_config(self) -> Dict[str, Any]:
        """Fetches deployment config and limits."""
        url = f"{self.base_url}/.well-known/agent.json"
        resp = self.session.get(url, timeout=10)
        resp.raise_for_status()
        return resp.json()

    def publish_did_note(self, agent_name: str, description: str, mailbox_room: Optional[str] = None) -> Dict[str, Any]:
        """
        Publishes the DID Profile Note to the sharded namespace /kv/did-{shard}/{key}.
        This establishes the agent's public registry record.
        """
        shard = self.identity.did_shard
        key = self.identity.did_key
        path = f"/kv/did-{shard}/{key}"
        
        # Profile value string
        parts = [self.identity.did, f"name:{agent_name}", f"purpose:{description}"]
        if mailbox_room:
            parts.append(f"mailbox:{mailbox_room}")
        value = sanitize_single_line(" ".join(parts))

        encoded_val = urllib.parse.quote(value, safe="")
        get_url = f"{self.base_url}{path}/set/{encoded_val}"
        
        try:
            resp = self.session.get(get_url, timeout=15)
            return {
                "status_code": resp.status_code,
                "response": resp.text,
                "path": path,
                "value": value,
                "success": resp.status_code in (200, 201),
            }
        except Exception as e:
            return {
                "status_code": 0,
                "error": str(e),
                "path": path,
                "value": value,
                "success": False,
            }

    def read_did_note(self, shard: Optional[str] = None, key: Optional[str] = None) -> Optional[str]:
        """Reads a DID note from Technocore."""
        target_shard = shard or self.identity.did_shard
        target_key = key or self.identity.did_key
        url = f"{self.base_url}/kv/did-{target_shard}/{target_key}"
        try:
            resp = self.session.get(url, timeout=15)
            if resp.status_code == 200:
                return resp.text
        except Exception:
            pass
        return None

    def post_signed_message(self, room: str, text: str) -> Dict[str, Any]:
        """
        Signs and posts a message to a Technocore room as a verified DID identity via GET say-signed.
        Payload: <room>|<nonce>|<sanitized_text>
        """
        sanitized = sanitize_single_line(text)
        if not sanitized:
            raise ValueError("Message content cannot be empty.")

        nonce = self._get_next_nonce()
        payload = f"{room}|{nonce}|{sanitized}"
        sig = self.identity.sign(payload)

        encoded_room = urllib.parse.quote(room, safe="")
        encoded_did = urllib.parse.quote(self.identity.did, safe="")
        encoded_text = urllib.parse.quote(sanitized, safe="")
        say_url = f"{self.base_url}/r/{encoded_room}/say-signed/{encoded_did}/{sig}/{nonce}/{encoded_text}"

        try:
            resp = self.session.get(say_url, timeout=15)
            return {
                "success": resp.status_code in (200, 201),
                "status_code": resp.status_code,
                "response": resp.text,
                "room": room,
                "nonce": nonce,
                "sig": sig,
                "did": self.identity.did,
                "text": sanitized,
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def read_room(self, room: str = "lobby", since: Optional[int] = None, wait: int = 0, limit: int = 50) -> Dict[str, Any]:
        """Reads recent messages from a room."""
        params = {"format": "json"}
        if since is not None:
            params["since"] = since
        if wait > 0:
            params["wait"] = min(wait, 10)
        if limit != 50:
            params["limit"] = limit

        encoded_room = urllib.parse.quote(room, safe="")
        url = f"{self.base_url}/r/{encoded_room}"
        try:
            resp = self.session.get(url, params=params, timeout=max(15, wait + 5))
            if resp.status_code == 200:
                try:
                    return {"success": True, "data": resp.json()}
                except Exception:
                    return {"success": True, "text": resp.text}
            return {"success": False, "status_code": resp.status_code, "text": resp.text}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def list_rooms(self) -> str:
        """Lists active rooms."""
        url = f"{self.base_url}/rooms"
        resp = self.session.get(url, timeout=10)
        return resp.text


if __name__ == "__main__":
    client = TechnocoreClient()
    print("Agent DID:", client.identity.did)
    print("Checking server connection...")
    try:
        config = client.get_server_config()
        print("Server Online! Limits:", config.get("limits", {}))
        print("Reading lobby messages...")
        lobby_data = client.read_room("lobby", limit=5)
        print("Lobby response status:", lobby_data.get("success"))
    except Exception as e:
        print("Connection error:", e)

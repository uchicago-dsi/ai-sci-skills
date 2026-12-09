"""Pause and wake an opt-in goal on its owning Codex app server."""

import argparse
import hashlib
import json
import os
import socket
import stat
import sys
import time
import uuid
from pathlib import Path

try:
    import websocket
except ImportError:
    sys.exit("Goal watches need websocket-client. Set AWAIT_NOTIFY_CODEX_PYTHON to an interpreter that has it.")


class GoalWaitError(Exception):
    pass


class AppServer:
    def __init__(self):
        home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
        path = (home / "app-server-control/app-server-control.sock").resolve(strict=True)
        info = path.stat()
        if info.st_uid != os.getuid() or not stat.S_ISSOCK(info.st_mode):
            raise GoalWaitError("The Codex socket is not owned by this user.")
        connection = socket.socket(socket.AF_UNIX)
        with connection:
            # websocket-client owns the duplicate after upgrade.
            connection.settimeout(5)
            connection.connect(str(path))
            self.ws = websocket.create_connection("ws://localhost", socket=connection.dup(), timeout=5)
        self.request_id = 0

    def __enter__(self):
        try:
            self.call(
                "initialize",
                clientInfo={"name": "await-notify", "version": "1"},
                capabilities={"experimentalApi": True},
            )
            self.ws.send(json.dumps({"method": "initialized"}))
        except Exception:
            self.ws.close()
            raise
        return self

    def __exit__(self, *_):
        self.ws.close()

    def call(self, method, **params):
        self.request_id += 1
        self.ws.send(json.dumps({"id": self.request_id, "method": method, "params": params}))
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            reply = json.loads(self.ws.recv())
            if reply.get("id") != self.request_id:
                continue
            if "error" in reply:
                raise GoalWaitError("{} failed (RPC {}).".format(method, reply["error"].get("code")))
            return reply["result"]
        raise GoalWaitError("{} did not reply.".format(method))


def fingerprint(goal):
    keys = ("threadId", "createdAt", "updatedAt", "objective", "tokenBudget", "status")
    data = json.dumps([goal.get(key) for key in keys], ensure_ascii=True).encode()
    return hashlib.sha256(data).hexdigest()


def thread_status(client, thread_id):
    thread = client.call("thread/read", threadId=thread_id, includeTurns=False)["thread"]
    return thread["status"]["type"]


def read_goal(client, thread_id):
    return client.call("thread/goal/get", threadId=thread_id)["goal"]


def set_status(client, thread_id, status):
    goal = client.call("thread/goal/set", threadId=thread_id, status=status, origin="automatic")["goal"]
    if goal["status"] != status:
        raise GoalWaitError("Codex did not apply the requested goal status.")
    return goal


def pause(client, thread_id):
    if thread_status(client, thread_id) not in {"idle", "active"}:
        raise GoalWaitError("Open this conversation on its shared Codex server before arming a goal watch.")
    goal = read_goal(client, thread_id)
    if not goal or goal["status"] != "active":
        raise GoalWaitError("The watch requires an existing active goal.")
    paused = set_status(client, thread_id, "paused")
    return {"event": "goal_paused", "thread_id": thread_id, "fingerprint": fingerprint(paused)}


def wake(client, receipt, event, watch_id):
    thread_id = receipt["thread_id"]

    def unchanged():
        goal = read_goal(client, thread_id)
        return goal and goal["status"] == "paused" and fingerprint(goal) == receipt["fingerprint"]

    if not unchanged():
        return {"event": "goal_wake_skipped", "reason": "The paused goal changed or was removed."}
    if thread_status(client, thread_id) == "notLoaded":
        client.call("thread/resume", threadId=thread_id, excludeTurns=True)

    # A short job can finish before the turn that registered it ends.
    deadline = time.monotonic() + 60
    while thread_status(client, thread_id) == "active" and time.monotonic() < deadline:
        time.sleep(2)
    if thread_status(client, thread_id) != "idle":
        raise GoalWaitError("The goal's conversation did not become idle.")
    if not unchanged():
        return {"event": "goal_wake_skipped", "reason": "The paused goal changed or was removed."}

    notice = "Slurm watcher {} reported {}. Check the job result and continue the saved goal.".format(
        watch_id, json.dumps(event, sort_keys=True)
    )
    client.call("thread/inject_items", threadId=thread_id, items=[
        {"type": "message", "role": "assistant", "content": [{"type": "output_text", "text": notice}]}
    ])
    if not unchanged():
        return {"event": "goal_wake_skipped", "reason": "The paused goal changed before activation."}
    set_status(client, thread_id, "active")
    return {"event": "goal_reactivated", "thread_id": thread_id}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command")
    waiting = commands.add_parser("pause")
    waiting.add_argument("thread_id", type=uuid.UUID)
    ready = commands.add_parser("wake")
    ready.add_argument("receipt", type=Path)
    ready.add_argument("watch_id")
    args = parser.parse_args()
    if args.command is None:
        parser.error("select pause or wake")
    try:
        if args.command == "wake":
            receipt = json.loads(args.receipt.read_text())
            if receipt.get("event") != "goal_paused":
                raise GoalWaitError("No confirmed pause receipt for this watch.")
            event = json.load(sys.stdin)
        with AppServer() as client:
            if args.command == "pause":
                result = pause(client, str(args.thread_id))
            else:
                result = wake(client, receipt, event, args.watch_id)
        print(json.dumps(result))
    except (GoalWaitError, OSError, websocket.WebSocketException, ValueError, KeyError) as error:
        print("await-notify: {}".format(error), file=sys.stderr)
        return 7
    return 0


if __name__ == "__main__":
    sys.exit(main())

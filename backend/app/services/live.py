"""Đẩy tín hiệu một chiều trong một tiến trình. Không kèm dữ liệu nghiệp vụ."""

from __future__ import annotations

import asyncio
import threading
from dataclasses import dataclass
from datetime import datetime, timezone

from app.models import UserRole

_MAX_QUEUED = 20
_lock = threading.Lock()
_loop: asyncio.AbstractEventLoop | None = None
_next_id = 0
_connections: dict[int, "_Connection"] = {}


@dataclass
class _Connection:
    role: UserRole
    queue: asyncio.Queue


def bind_loop(loop: asyncio.AbstractEventLoop | None) -> None:
    global _loop
    _loop = loop


def connection_count() -> int:
    with _lock:
        return len(_connections)


def reset() -> None:
    """Xóa kết nối thử. Không gọi khi đang phục vụ người dùng."""
    global _next_id
    with _lock:
        _connections.clear()
        _next_id = 0


def roles_for(href: str) -> set[UserRole]:
    """Cùng cách chia vai trò với chuông cảnh báo. Quản trị luôn nhận."""
    if href == "/users":
        return {UserRole.admin}
    if href == "/purchase":
        return {UserRole.admin, UserRole.thu_kho, UserRole.ql_nm}
    if href == "/inventory":
        return {UserRole.admin, UserRole.thu_kho, UserRole.ql_nm, UserRole.ky_thuat}
    if href == "/production":
        return {UserRole.admin, UserRole.ky_thuat, UserRole.ql_nm, UserRole.lab}
    if href == "/capa":
        return {UserRole.admin, UserRole.attp, UserRole.ql_nm}
    if href == "/haccp":
        return {UserRole.admin, UserRole.lab, UserRole.attp, UserRole.ql_nm, UserRole.ky_thuat}
    if href == "/quality":
        return {UserRole.admin, UserRole.lab, UserRole.attp, UserRole.ql_nm}
    return {UserRole.admin}


def subscribe(role: UserRole) -> tuple[int, asyncio.Queue]:
    global _next_id
    queue: asyncio.Queue = asyncio.Queue(maxsize=_MAX_QUEUED)
    with _lock:
        _next_id += 1
        connection_id = _next_id
        _connections[connection_id] = _Connection(role=role, queue=queue)
    return connection_id, queue


def unsubscribe(connection_id: int) -> None:
    with _lock:
        _connections.pop(connection_id, None)


def _drop_oldest(queue: asyncio.Queue) -> None:
    try:
        queue.get_nowait()
    except asyncio.QueueEmpty:
        return


def _enqueue(queue: asyncio.Queue, payload: dict) -> None:
    if queue.full():
        _drop_oldest(queue)
    try:
        queue.put_nowait(payload)
    except asyncio.QueueFull:
        _drop_oldest(queue)
        queue.put_nowait(payload)


def _fanout(kind: str, href: str) -> None:
    allowed = roles_for(href)
    payload = {
        "kind": kind,
        "href": href,
        "at": datetime.now(timezone.utc).isoformat(),
    }
    with _lock:
        targets = [item.queue for item in _connections.values() if item.role in allowed]
    for queue in targets:
        _enqueue(queue, payload)


def publish(kind: str, href: str) -> None:
    loop = _loop
    if loop is not None and loop.is_running():
        loop.call_soon_threadsafe(_fanout, kind, href)
        return
    _fanout(kind, href)


def announce(kind: str, *hrefs: str) -> None:
    for href in hrefs:
        publish(kind, href)

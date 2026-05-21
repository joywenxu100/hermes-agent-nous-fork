from unittest.mock import MagicMock

import pytest

import gateway.run as gateway_run
from gateway.platforms.base import MessageEvent, MessageType
from gateway.session import build_session_key
from tests.gateway.restart_test_helpers import make_restart_runner, make_restart_source


@pytest.mark.asyncio
async def test_restart_draining_message_falls_back_when_i18n_key_missing(monkeypatch):
    runner, _adapter = make_restart_runner()
    runner._draining = True
    runner._restart_requested = True
    source = make_restart_source()
    session_key = build_session_key(source)
    runner._running_agents[session_key] = MagicMock()
    event = MessageEvent(
        text="/restart",
        message_type=MessageType.TEXT,
        source=source,
        message_id="m1",
    )
    monkeypatch.setattr(
        gateway_run,
        "t",
        lambda key, **kwargs: "gateway.draining" if key == "gateway.draining" else key,
    )

    result = await runner._handle_restart_command(event)

    assert result == "Draining 1 active agent(s) before restart..."

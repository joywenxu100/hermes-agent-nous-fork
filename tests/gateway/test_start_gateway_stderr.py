import logging

import gateway.run as gateway_run


class _FakeStderr:
    def __init__(self):
        self.reconfigure_calls = []
        self.writes = []

    def reconfigure(self, **kwargs):
        self.reconfigure_calls.append(kwargs)

    def write(self, text):
        self.writes.append(text)

    def flush(self):
        pass


def test_build_stderr_handler_reconfigures_utf8(monkeypatch):
    stream = _FakeStderr()
    monkeypatch.setattr(gateway_run.sys, "stderr", stream)

    handler = gateway_run._build_stderr_handler(verbosity=1)

    assert stream.reconfigure_calls == [{"encoding": "utf-8", "errors": "replace"}]
    assert isinstance(handler, logging.StreamHandler)
    assert handler.level == logging.INFO


def test_build_stderr_handler_tolerates_reconfigure_failure(monkeypatch):
    class _FailingStderr(_FakeStderr):
        def reconfigure(self, **kwargs):
            raise OSError("unsupported")

    stream = _FailingStderr()
    monkeypatch.setattr(gateway_run.sys, "stderr", stream)

    handler = gateway_run._build_stderr_handler(verbosity=0)

    assert isinstance(handler, logging.StreamHandler)
    assert handler.level == logging.WARNING

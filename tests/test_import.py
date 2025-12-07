from __future__ import annotations

import agent_orchestration


def test_import():
    assert hasattr(agent_orchestration, "__version__")

from datetime import datetime
from unittest.mock import Mock

import main
from usage_calc import UsageSnapshot
from usage_service import RefreshResult


def _tray_app(last_result):
    app = object.__new__(main.TrayApp)
    app._last_result = last_result
    app.tray = Mock()
    app.status_action = Mock()
    app.detail_window = None
    return app


def test_refresh_failure_keeps_last_result_as_stale(monkeypatch):
    result = RefreshResult(
        snapshot=UsageSnapshot(used=250, quota=1000, elapsed_bdays=3, total_bdays=22),
        daily_series=[],
        last_updated=datetime(2026, 12, 2, 12, 30),
    )
    app = _tray_app(result)
    monkeypatch.setattr(main, "make_stale_icon", lambda pct: "stale-icon")

    app._on_refresh_failed("응답 시간 초과")

    app.tray.setIcon.assert_called_once_with("stale-icon")
    tooltip = app.tray.setToolTip.call_args.args[0]
    assert "오래된 Copilot 사용량" in tooltip
    assert "250 / 1,000 (25.0%)" in tooltip
    assert "2026-12-02 12:30:00" in tooltip
    assert "응답 시간 초과" in tooltip
    app.status_action.setText.assert_called_once_with("상태: 갱신 실패 - 이전 값 25.0%")


def test_refresh_failure_without_last_result_shows_error_icon(monkeypatch):
    app = _tray_app(None)
    monkeypatch.setattr(main, "make_error_icon", lambda: "error-icon")

    app._on_refresh_failed("로그인이 필요합니다.")

    app.tray.setIcon.assert_called_once_with("error-icon")
    app.tray.setToolTip.assert_called_once_with("Copilot 사용량 모니터 - 오류: 로그인이 필요합니다.")
    app.status_action.setText.assert_called_once_with("상태: 오류 (설정/토큰 확인)")

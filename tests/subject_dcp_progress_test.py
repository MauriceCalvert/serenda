"""The DCP sweep progress meter: draws on a TTY, silent when detached."""

import io

from subject_generator.subject_dcp_progress import ProgressMeter, _hms


class _FakeTty(io.StringIO):
    def isatty(self) -> bool:
        return True


def check_hms_formats_minutes_and_hours() -> None:
    assert _hms(0) == "00:00"
    assert _hms(75) == "01:15"
    assert _hms(3661) == "1:01:01"


def check_meter_draws_on_a_tty() -> None:
    stream = _FakeTty()
    meter = ProgressMeter(total=4, desc="DCP sweep", stream=stream)
    assert meter.on
    meter.update(postfix="inv=2")
    meter.update(postfix="inv=3")
    out = stream.getvalue()
    assert "DCP sweep" in out and "2/4" in out and "inv=3" in out
    assert "50.0%" in out          # 2 of 4 on the first update
    meter.close()
    assert stream.getvalue().endswith("\n")


def check_meter_is_silent_when_detached() -> None:
    stream = io.StringIO()          # a plain StringIO reports isatty() False
    meter = ProgressMeter(total=10, desc="DCP sweep", stream=stream)
    assert not meter.on
    for _ in range(10):
        meter.update(postfix="inv=1")
    meter.close()
    assert stream.getvalue() == "", "a detached meter must not write to the stream"

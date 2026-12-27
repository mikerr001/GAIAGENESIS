import pytest
from gaiagenesis.timing.clock import SimulationClock
from gaiagenesis.core.errors import ModelInputError

def test_clock_uses_integer_ticks_and_snapshot_restore():
    clock=SimulationClock.from_step(15,"min")
    assert clock.advance(4).elapsed_seconds==3600
    snap=clock.snapshot()
    clock.advance()
    clock.restore(snap)
    assert clock.tick==4

def test_clock_rejects_inconsistent_snapshot():
    from gaiagenesis.timing.clock import ClockSnapshot
    clock=SimulationClock(1.0)
    with pytest.raises(ModelInputError):
        clock.restore(ClockSnapshot(4,3.0))

import pytest
from gaiagenesis.core.errors import ModelInputError
from gaiagenesis.timing.clock import ClockSnapshot,SimulationClock

def test_clock_advances_in_integer_ticks_without_accumulated_addition():
    clock=SimulationClock.from_step(0.1,"s"); clock.advance(10)
    assert clock.tick==10 and clock.elapsed_seconds==pytest.approx(1.0)
def test_clock_snapshot_can_be_restored():
    clock=SimulationClock(2.5); snapshot=clock.advance(4); clock.advance(3); clock.restore(snapshot)
    assert clock.snapshot()==ClockSnapshot(tick=4,elapsed_seconds=10.0)
@pytest.mark.parametrize("value",[0,-1,float("nan"),float("inf"),True])
def test_clock_rejects_invalid_step(value):
    with pytest.raises(ModelInputError): SimulationClock(value)
@pytest.mark.parametrize("steps",[0,-1,True,1.5])
def test_clock_rejects_invalid_advance(steps):
    with pytest.raises(ModelInputError): SimulationClock(1.0).advance(steps)
def test_clock_rejects_snapshot_from_different_step_size():
    snapshot=SimulationClock(1.0).advance(3)
    with pytest.raises(ModelInputError): SimulationClock(2.0).restore(snapshot)
@pytest.mark.parametrize("value",[True,"1",0,-1,float("nan")])
def test_clock_from_step_rejects_invalid_step_value(value):
    with pytest.raises(ModelInputError): SimulationClock.from_step(value,"s")
def test_clock_restore_rejects_non_numeric_snapshot_time():
    with pytest.raises(ModelInputError): SimulationClock(1.0).restore(ClockSnapshot(tick=1,elapsed_seconds="1"))

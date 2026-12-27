import pytest
from gaiagenesis.core.errors import ModelInputError
from gaiagenesis.timing.multirate import MultiRatePlan

def test_multirate_plan_uses_lcm_as_synchronization_interval():
    plan=MultiRatePlan.create(0.5,{"fast":1,"intermediate":5,"slow":20})
    assert plan.macro_step_ticks==20 and plan.macro_step_seconds==pytest.approx(10.0)
    assert plan.partition_step_seconds=={"fast":pytest.approx(0.5),"intermediate":pytest.approx(2.5),"slow":pytest.approx(10.0)}
def test_multirate_schedule_is_deterministic_and_synchronized():
    plan=MultiRatePlan.create(1.0,{"fast":1,"medium":2,"slow":4}); events=plan.schedule(2)
    assert events==plan.schedule(2) and plan.barrier_ticks(2)==(4,8)
    for partition,step in plan.partitions:
        selected=[event for event in events if event.partition==partition]
        assert len(selected)==(8//step)
        assert all(event.end_tick-event.start_tick==step for event in selected)
        assert selected[-1].end_tick==8
def test_multirate_events_are_sorted_by_end_tick_then_partition():
    events=MultiRatePlan.create(1.0,{"zeta":2,"alpha":2,"fast":1}).schedule()
    keys=[(event.end_tick,event.partition) for event in events]; assert keys==sorted(keys)
def test_multirate_schedule_supports_aligned_restart_tick():
    events=MultiRatePlan.create(1.0,{"fast":1,"slow":6}).schedule(1,start_tick=12)
    assert min(e.start_tick for e in events)==12 and max(e.end_tick for e in events)==18
@pytest.mark.parametrize("base_tick",[0,-1,float("nan"),float("inf"),True])
def test_multirate_rejects_invalid_base_tick(base_tick):
    with pytest.raises(ModelInputError): MultiRatePlan.create(base_tick,{"fast":1})
@pytest.mark.parametrize("steps",[{},[],None])
def test_multirate_rejects_empty_or_invalid_partition_mapping(steps):
    with pytest.raises(ModelInputError): MultiRatePlan.create(1.0,steps)
@pytest.mark.parametrize("step",[0,-1,True,1.5])
def test_multirate_rejects_invalid_partition_step(step):
    with pytest.raises(ModelInputError): MultiRatePlan.create(1.0,{"fast":step})
def test_multirate_rejects_unaligned_restart_tick():
    plan=MultiRatePlan.create(1.0,{"fast":2,"slow":6})
    with pytest.raises(ModelInputError,match="align"): plan.schedule(start_tick=1)
def test_multirate_rejects_invalid_schedule_window():
    plan=MultiRatePlan.create(1.0,{"fast":1})
    with pytest.raises(ModelInputError): plan.schedule(0)
    with pytest.raises(ModelInputError): plan.schedule(1,start_tick=-1)

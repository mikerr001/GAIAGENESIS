from gaiagenesis.timing.multirate import MultiRatePlan

def test_multirate_plan_synchronizes_partitions_on_lcm_barrier():
    plan=MultiRatePlan.create(1.0,{"gas":2,"algae":6,"crop":12})
    assert plan.macro_step_ticks==12
    assert plan.barrier_ticks(2)==(12,24)
    assert len(plan.schedule())==1+2+6

def test_multirate_schedule_is_ordered_by_end_tick_then_partition():
    plan=MultiRatePlan.create(1.0,{"slow":4,"fast":2})
    events=plan.schedule()
    assert [e.end_tick for e in events]==sorted(e.end_tick for e in events)

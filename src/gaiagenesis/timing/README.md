# Timing contract

Time is first-class. The canonical clock and timestep policy are owned by GAIAGENESIS. Tool-native time units and internal solver timesteps must be declared by adapters. The orchestrator must record synchronization points and prevent implicit mixing of incompatible clocks.

Scenario timing must represent, where applicable: light/dark cycles, hydraulic residence time, dilution and harvest intervals, crop and algae process timescales, controller sampling and numerical stability limits.

from blazebox_model import running_per_sec, paused_per_sec, breakeven_idle_gap_s, agent_day
# Listed size rates on blazebox.ai/pricing, Dec 17, 2026
assert abs(running_per_sec("extra_small") * 3600 - 0.05994) < 0.0001
assert abs(running_per_sec("small") * 3600 - 0.07466) < 0.0001
assert abs(running_per_sec("medium") * 3600 - 0.1492) < 0.0002
assert abs(running_per_sec("large") * 3600 - 0.2982) < 0.0002
assert paused_per_sec("extra_small") == 0
assert 2.7 < breakeven_idle_gap_s("small") < 2.8
d = agent_day(); assert d["ratio"] > 9
print("all checks pass")

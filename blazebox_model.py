"""BlazeBox pause/resume economics from listed rates, read Dec 17, 2026.
Sources: https://blazebox.ai/ and https://blazebox.ai/pricing
No BlazeBox account was used; every competitor number is listed, not measured.
"""
import json

# Listed component rates, USD per second (blazebox.ai/pricing)
VCPU_SEC = 0.0000126
GIB_MEM_SEC = 0.00000405
GIB_DISK_SEC = 0.00000004      # per GiB of disk after the first, free, GiB
START_S = 0.108                # create request until it runs commands
PAUSE_S = 2.36                 # until paused; pausing counts as running
RESUME_S = 0.359               # until it runs commands again

SIZES = {  # name: (vCPU, GiB memory, GiB disk)
    "extra_small": (1, 1, 1),
    "small": (1, 2, 2),
    "medium": (2, 4, 2),
    "large": (4, 8, 2),
}

def running_per_sec(size):
    vcpu, mem, disk = SIZES[size]
    return vcpu * VCPU_SEC + mem * GIB_MEM_SEC + max(0, disk - 1) * GIB_DISK_SEC

def paused_per_sec(size):
    _, _, disk = SIZES[size]
    return max(0, disk - 1) * GIB_DISK_SEC

def breakeven_idle_gap_s(size):
    """Idle gap where pausing starts to win over staying running.
    Stay: r*G. Pause: r*(PAUSE_S+RESUME_S) + p*(G-PAUSE_S), G > PAUSE_S.
    Solve r*G = r*(PAUSE_S+RESUME_S) + p*(G-PAUSE_S)."""
    r, p = running_per_sec(size), paused_per_sec(size)
    return (r * (PAUSE_S + RESUME_S) - p * PAUSE_S) / (r - p)

def agent_day(size="small", turns=40, work_s=60, wait_s=540):
    """Defined scenario: turns of work separated by waits for input."""
    r, p = running_per_sec(size), paused_per_sec(size)
    gaps = turns - 1
    stay = r * (turns * work_s + gaps * wait_s)
    pause = (r * (turns * work_s + gaps * (PAUSE_S + RESUME_S))
             + p * gaps * (wait_s - PAUSE_S))
    return {"stay_running_usd": round(stay, 4), "pause_between_usd": round(pause, 4),
            "ratio": round(stay / pause, 2)}

def main():
    out = {
        "component_rates_usd_per_hour": {
            "per_vcpu": round(VCPU_SEC * 3600, 5),
            "per_gib_memory": round(GIB_MEM_SEC * 3600, 5),
            "per_gib_disk_after_first": round(GIB_DISK_SEC * 3600, 6),
        },
        "sizes": {s: {"running_usd_per_hour": round(running_per_sec(s) * 3600, 5),
                      "paused_usd_per_month": round(paused_per_sec(s) * 3600 * 24 * 30, 4),
                      "breakeven_idle_gap_s": round(breakeven_idle_gap_s(s), 2)}
                  for s in SIZES},
        "pause_resume_cycle_usd_small": round(running_per_sec("small") * (PAUSE_S + RESUME_S), 6),
        "pause_resume_1000_cycles_usd_small": round(running_per_sec("small") * (PAUSE_S + RESUME_S) * 1000, 4),
        "agent_day_small_40x60s_work_9min_waits": agent_day(),
        "start_overhead_share": {f"{w}s_job": round(START_S / (START_S + w), 4)
                                 for w in (1, 5, 30, 60)},
        "short_jobs_10000x5s_small_usd": round(10000 * (START_S + 5) * running_per_sec("small"), 4),
    }
    print(json.dumps(out, indent=2))
    return out

if __name__ == "__main__":
    main()

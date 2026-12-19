"""Add telemetry in memory to the pinned course rollout. No changes to scoring."""
from pathlib import Path
from hashlib import sha256
import sys

source = Path("scripts/rollout.py").resolve()
assert sha256(source.read_bytes()).hexdigest() == "0179bb5a0c15afca50319fa4117fd15bd1ef864ec13d9b418b9561abe7fcbe41"
code = source.read_text()
sys.path.insert(0, str(source.parent))


def after(marker, lines):
    global code
    assert code.count(marker) == 1, marker
    indent = marker[:len(marker) - len(marker.lstrip())]
    code = code.replace(marker, marker + "\n" + "\n".join(indent + line for line in lines.splitlines()))


def before(marker, lines):
    global code
    assert code.count(marker) == 1, marker
    indent = marker[:len(marker) - len(marker.lstrip())]
    code = code.replace(marker, "\n".join(indent + line for line in lines.splitlines()) + "\n" + marker)


after("    max_episode_count = args_cli.eval_rounds", """import json as _json
_timing = open("steps.jsonl", "x", buffering=65536)
_select_start = torch.cuda.Event(enable_timing=True)
_select_end = torch.cuda.Event(enable_timing=True)
policy_class = LeRobotSyncPolicy
policy_class._start_event = _select_start
policy_class._end_event = _select_end""")
before("            action = self.policy.select_action(observation)", "self._start_event.record()")
after("            action = self.policy.select_action(observation)", "self._end_event.record()")
after("        done_mask[batch:] = True", """_n = 0
torch.cuda.synchronize()
_t0 = time.perf_counter_ns()
_trace = []""")
before("                actions = policy.get_action(policy_obs_dict).to(env.device)", """torch.cuda.synchronize()
_t1 = time.perf_counter_ns()""")
after("                actions = policy.get_action(policy_obs_dict).to(env.device)", """torch.cuda.synchronize()
_t2 = time.perf_counter_ns()
_ms = _select_start.elapsed_time(_select_end)""")
after("                done_mask |= reset_terminated | reset_time_outs", """_n += 1
_finished = newly_done[:batch].tolist()
_elapsed = (time.perf_counter_ns() - _t0) / 1e9
_trace.append(dict(first=episodes_done, batch=batch, step=_n, step_dt=env.step_dt,
                   select_ms=_ms, policy_ms=(_t2-_t1)/1e6, wall_s=_elapsed,
                   finished=[episodes_done+i for i, flag in enumerate(_finished) if flag]))""")
after("        rollout_log.flush()", """_timing.writelines(_json.dumps(row) + chr(10) for row in _trace)
_timing.flush()""")
after("    rollout_log.close()", "_timing.close()")
exec(compile(code, str(source), "exec"))

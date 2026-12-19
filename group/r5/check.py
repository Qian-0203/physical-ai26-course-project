"""Check actual saved R5 episode starts against the complete collector log."""
import ast
import json
import re
import sys
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq

root = Path("datasets/Cody/cup_stacking_r5")
text = Path("pilot.log").read_text(errors="replace")
assert "Completed all 32 episodes." in text and "Traceback" not in text
xy = np.array([row for line in re.findall(r"^R5 starts (.*)$", text, re.M)
               for row in ast.literal_eval(line)])
results = re.findall(r"\[Data Usage\](\d+)/32 (success|fail)\.", text)
assert xy.shape == (32, 4) and [int(k) for k, _ in results] == list(range(1, 33))
keep = np.array([s == "success" for _, s in results])
gap = np.linalg.norm(xy[:, :2] - xy[:, 2:], axis=1)
np.savetxt("starts.csv", np.c_[np.arange(1, 33), xy, gap, keep], delimiter=",",
           header="attempt,bx,by,px,py,gap_m,saved", comments="", fmt=["%d"]+["%.8f"]*5+["%d"])
print(f"{keep.sum()}/32 successful, gaps (cm)", np.round(100*gap[keep], 2))
meta = json.loads((root / "meta/info.json").read_text())
assert meta["total_episodes"] == keep.sum() and meta["fps"] == 60
merged = "--merged" in sys.argv
if merged:
    root = root.parent / "cup_stacking_r12345"
    combined = json.loads((root / "meta/info.json").read_text())
    assert combined["total_episodes"] == 547 + keep.sum()
    assert combined["total_frames"] == 333657 + meta["total_frames"]
cols = ["object_position.blue_cup", "object_position.pink_cup"]
table = pq.read_table(root / "data", columns=cols+["episode_index", "frame_index"],
                      filters=[("episode_index", ">=", 547 if merged else 0)])
assert len(table) == meta["total_frames"]
data = table.filter(table["frame_index"].combine_chunks().to_numpy() == 0).sort_by("episode_index")
actual = np.hstack([np.asarray(data[c].to_pylist())[:, :2] for c in cols])
assert len(actual) == len(np.unique(actual, axis=0)) == keep.sum()
# The recorder skips five physics frames. Require a small common translation
# per cup and verify the target region directly from saved positions.
shift = np.median(actual - xy[keep], axis=0)
assert np.max(np.abs(shift)) < .006
np.testing.assert_allclose(actual - shift, xy[keep], rtol=0, atol=.0002)
dist = np.linalg.norm(actual[:, :2]-actual[:, 2:], axis=1)
assert np.all((dist > .322732) & (actual[:, 1] < 6.5) & (actual[:, 3] > actual[:, 1]))
np.savetxt("saved.csv", np.c_[np.flatnonzero(keep)+1, actual, dist], delimiter=",",
           header="attempt,bx,by,px,py,gap_m", comments="", fmt=["%d"]+["%.8f"]*5)
ordered = table.sort_by([("episode_index", "ascending"), ("frame_index", "ascending")])
ids = ordered["episode_index"].to_numpy()
end = ordered.filter(np.r_[np.diff(ids) != 0, True])
delta = np.subtract(*[np.asarray(end[c].to_pylist()) for c in cols])
valid = (np.abs(delta[:, :2]) <= .02).all(axis=1) & (delta[:, 2] >= .08) & (delta[:, 2] <= .10)
print("Last frame offsets (mm)", np.round(delta*1000, 1), "valid", valid.tolist())
assert valid.all(), "Reject false-positive demonstrations before merging"
assert keep.sum() >= 5, "Review and supplement the pilot before merging"
print("Verified saved starts and frame counts", root, len(table))

"""Build scripts/rollout_video.py: a copy of rollout.py that saves one mp4 per episode
(front | wrist camera, 320x240 each, 15 fps) to $VIDEO_OUT/epNN_<status>.mp4.
Does not touch rollout.py."""
import pathlib
src = pathlib.Path("scripts/rollout.py").read_text()

helper = '''
import cv2 as _cv2, imageio as _imageio
_VID = {}
def _vid_add(obs, batch, step):
    if step % 4:
        return
    for e in range(batch):
        f, w = (obs[k][e].cpu().numpy().astype("uint8") for k in ("front", "wrist"))
        _VID.setdefault(e, []).append(_cv2.hconcat([_cv2.resize(f, (320, 240)), _cv2.resize(w, (320, 240))]))
def _vid_save(ep, status):
    out = os.environ.get("VIDEO_OUT", "outputs/rollout_video")
    os.makedirs(out, exist_ok=True)
    frames = _VID.pop(ep[0], [])
    if frames:
        _imageio.mimsave(f"{out}/ep{ep[1]:02d}_{status}.mp4", frames, fps=15)
'''

def sub(old, new):
    global src
    assert src.count(old) == 1, f"pattern not unique/found: {old[:60]!r}"
    src = src.replace(old, new)

sub("def preprocess_obs_dict(", helper + "\n\ndef preprocess_obs_dict(")
sub("""        while simulation_app.is_running():
            with torch.inference_mode():""", """        _VID.clear(); _vstep = 0
        while simulation_app.is_running():
            with torch.inference_mode():
                _vid_add(obs_dict["policy"], batch, _vstep); _vstep += 1""")
sub("""            rollout_log.write_episode(episodes_done + e, status, round_factors[e], instruction)""",
    """            rollout_log.write_episode(episodes_done + e, status, round_factors[e], instruction)
            _vid_save((e, episodes_done + e), status)""")
pathlib.Path("scripts/rollout_video.py").write_text(src)
print("wrote scripts/rollout_video.py")

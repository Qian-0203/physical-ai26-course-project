"""Download the 12 public rollout logs for score.py and coverage.py into a fresh folder."""
import json
from pathlib import Path
from urllib.request import urlopen

R4 = "act_r123b_r4/resolve/690a2c089f627747fed71a8ebceef8734006b2ee"
CONTROL = "act_r123b_control/resolve/ebebd25ca7479dc2f594fdd009ce5e08c3b8157d"


def main():
    dst = Path("results")
    dst.mkdir(exist_ok=True)
    for key, repo, folder in [("A", R4, "baseline"), ("B", CONTROL, "rollouts"), ("C", R4, "rollouts")]:
        for seed in (42, 43, 44, 45):
            path = dst / f"{key}-{seed}.jsonl"
            url = f"https://huggingface.co/PiXelManKao/{repo}/{folder}/seed{seed}.jsonl"
            with urlopen(url, timeout=60) as response:
                body = response.read()
            header, *rows = map(json.loads, body.splitlines())
            if header["seed"] != seed or len(rows) != 50:
                raise ValueError(f"Unexpected rollout at {url}")
            if path.exists() and path.read_bytes() != body:
                raise FileExistsError(f"{path} contains other results. Use a fresh directory.")
            path.write_bytes(body)
            print(path, flush=True)


if __name__ == "__main__":
    main()

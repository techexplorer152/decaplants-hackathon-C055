"""Single-command reproducible entry point for DP-7 R-401 outputs."""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PARENT = os.path.dirname(HERE)


def _find_step5_script() -> str | None:
    candidates = [
        os.path.join(HERE, "step5_model_and_outputs.py"),
        os.path.join(HERE, "scripts", "step5_model_and_outputs.py"),
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    return None


def main() -> int:
    step5 = _find_step5_script()
    if step5 is None:
        print("Could not find step5_model_and_outputs.py in repo or scripts/.", file=sys.stderr)
        return 1

    env = os.environ.copy()
    existing_pp = env.get("PYTHONPATH", "")
    pp_parts = [p for p in [HERE, PARENT, existing_pp] if p]
    env["PYTHONPATH"] = os.pathsep.join(pp_parts)

    res = subprocess.run([sys.executable, step5], cwd=HERE, env=env)
    if res.returncode != 0:
        return res.returncode

    for fname in ["predictions.csv", "recommendation.json"]:
        fpath = os.path.join(HERE, fname)
        if not os.path.exists(fpath):
            print(f"Expected output not generated: {fpath}", file=sys.stderr)
            return 1
        print(f"Verified output: {fpath} ({os.path.getsize(fpath)} bytes)")

    memo_path = os.path.join(HERE, "memo.md")
    if os.path.exists(memo_path):
        print(f"Found memo: {memo_path} ({os.path.getsize(memo_path)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
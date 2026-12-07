"""Create a synthetic TWOPT output tree, report its fits, and check both mappings."""

from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


def main() -> None:
    tool = Path(__file__).resolve().parents[1] / "skills/gevp/scripts/summarize_twopt_case.py"
    with TemporaryDirectory() as directory:
        basis = Path(directory)
        (basis / "orthog.list").write_text("synthetic_A\nsynthetic_B\n", encoding="utf-8")
        (basis / "twopt.ini.xml").write_text(
            "<root><gevp><type>synthetic</type></gevp><tmin>2</tmin>"
            "<tmax>12</tmax><t0_ref>4</t0_ref></root>",
            encoding="utf-8",
        )
        for t0, level in [(4, "ord0"), (5, "unord0")]:
            output = basis / f"out/t0_{t0}/prin_corrs/{level}"
            output.mkdir(parents=True)
            (output / "log").write_text(
                "acceptable ensem fit :: exp_tmin6_tmax10\n"
                "minimized with chisq/nDoF = 1.1\n"
                "ensem_model_avgs: mass = 0.28 (synthetic)\n",
                encoding="utf-8",
            )
        result = subprocess.run(
            [sys.executable, str(tool), str(basis), "--state", "0"],
            check=True, capture_output=True, text=True,
        )
        for expected in ("| 4 | ord0 |", "| 5 | unord0 fallback |", "fit starts after t0"):
            if expected not in result.stdout:
                raise RuntimeError(f"Missing expected diagnostic: {expected}")
        print(result.stdout)


if __name__ == "__main__":
    main()

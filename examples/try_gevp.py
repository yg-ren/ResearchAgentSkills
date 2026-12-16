"""Check the synthetic TWOPT example or a preserved pion fit."""

import argparse
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--real", action="store_true", help="read the preserved pion fit at t0=12")
    args = parser.parse_args()
    skill = Path(__file__).resolve().parents[1] / "skills/gevp"
    tool = skill / "scripts/summarize_twopt_case.py"
    with TemporaryDirectory() as directory:
        basis = Path(directory)
        if args.real:
            case = skill / "assets/cases/good-plateau"
            level = basis / "out/t0_12/prin_corrs/ord0"
            level.mkdir(parents=True)
            for name in ("orthog.list", "twopt.ini.xml"):
                shutil.copyfile(case / name, basis / name)
            for source, target in [
                ("fit.log", level / "log"),
                ("summary.pdf", level / "summary.pdf"),
                ("matching.log", basis / "out/fit_logs/matching.log"),
                ("level0-mass-vs-t0.dat", basis / "out/fit_plots/m_ord0"),
            ]:
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(case / source, target)
            checks = ("| 12 | ord0 |", "2exp_tmin5_tmax30", "m=0.069173 +/- 0.000178765")
        else:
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
            checks = ("| 4 | ord0 |", "| 5 | unord0 fallback |", "fit starts after t0")
        result = subprocess.run(
            [sys.executable, str(tool), str(basis), "--state", "0"],
            check=True, capture_output=True, text=True,
        )
        for expected in checks:
            if expected not in result.stdout:
                raise RuntimeError(f"Missing expected diagnostic: {expected}")
        print(result.stdout)


if __name__ == "__main__":
    main()

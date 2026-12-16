#!/usr/bin/env python3
"""Stage elastic fit XMLs in a new directory. Does not launch a fit."""
import argparse
from pathlib import Path
import shutil
import xml.etree.ElementTree as ET

ASSETS = Path(__file__).resolve().parents[1] / "assets"


def extract_levels(source, destination):
    """Create a levels-only copy for LF readers that expect that root."""
    root = ET.parse(source).getroot()
    if root.tag == "NonInteracting":
        root = root.find("NonInteractingLevels")
    if root is None or root.tag != "NonInteractingLevels" or not root.findall("elem"):
        raise ValueError("expected a nonempty NonInteractingLevels block")
    with destination.open("xb") as stream:
        ET.ElementTree(root).write(stream, encoding="utf-8", xml_declaration=True)


def stage(model, ecm, hadrons, splines, out, nonint=None):
    paths = {"EcmData": ecm, "Hadrons": hadrons, "Splines": splines}
    if model not in ("BW", "Kmat", "SD"):
        raise ValueError("expected BW, Kmat or SD")
    if (model != "BW") != (nonint is not None):
        raise ValueError("Kmat and SD require --nonint, the BW template omits it")
    for name, path in paths.items():
        if not path.is_file():
            raise FileNotFoundError(path)
        root = ET.parse(path).getroot()
        if name == "EcmData" and not root.findall("Energy_Levels/elem/Val/DATA/elem"):
            raise ValueError("no CM levels")
        if name == "Hadrons" and "pi" not in [e.findtext("name") for e in root.findall("elem")]:
            raise ValueError("expected a pi entry in hadrons XML")
    template = ASSETS / ("fit.ini.xml" if model == "BW" else f"{model}.fit.ini.xml")
    tree = ET.parse(template)
    out.mkdir(parents=True, exist_ok=False)
    if nonint:
        paths["NonInt"] = out / "noninteracting_energies.levels.xml"
        extract_levels(nonint, paths["NonInt"])
    for name, suffix in [("Amplitudes", "amp"), ("Params", "params")]:
        filename = f"{model}.{suffix}.ini.xml"
        paths[name] = out / filename
        shutil.copyfile(ASSETS / filename, paths[name])
    for name, path in paths.items():
        tree.find(name).text = str(path.resolve())
    ini = out / f"fit_finite_volume_spectrum_{model}.ini.xml"
    tree.write(ini, encoding="utf-8", xml_declaration=True)
    return ini


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("model", choices=["BW", "Kmat", "SD"])
    for name in ("ecm", "hadrons", "splines", "out"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--nonint", type=Path, help="Kmat or SD, wrapped or levels-only XML")
    args = p.parse_args()
    try:
        print(stage(**vars(args)))
    except (ValueError, OSError, ET.ParseError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()

# Native noninteracting levels

Verified with the installed LF tools on 2026-09-29. Use these instructions
to generate free two-hadron CM energies or diagnose their input to the
amplitude fitter. This calculation needs masses and geometry, not fitted
two-hadron energies or regenerated Lüscher splines.

## Generator and local inputs

Native CLI:

```text
make_non_interacting <control_xml> <hadron_xml> <output_xml> [overwrite]
```

The local directory is `$HOME/dbs/840/rho/amplitude/noninteraction`.
Its control file is `noninteracting_energies.ini.xml`; the hadron file is
`../hadrons.xml`. From that directory, the generation command is:

```bash
"$LF/make_non_interacting" noninteracting_energies.ini.xml \
  ../hadrons.xml noninteracting_energies.data.xml
```

Reuse an existing validated output, or test generation in a fresh directory
with absolute input paths. Do not overwrite the retained file as a routine
check. The optional `overwrite` flag is not a filesystem safeguard: the
current executable writes the output XML anew. Preserve established names.
Record executable/input hashes, working directory, exit status and log.

the reference analysis’s retained source files are under
`$HOME/dbs/840/rho/amplitude/reference_amplitude`:
`noninteracting_energies.ini.xml`, `hadrons.xml`, and
`noninteracting_energies.data.xml`. Their verified control has root
`MakeNonInteracting` and the following fields:

| Field | Value |
|---|---|
| `channels/elem` | `pi:pi/1^P_1`, `pi:pi/1^F_3` |
| `xi` | `3.444` |
| `Ls` | `16 20 24` |
| `ecm_max` | `0.4` |
| `irreps/elem` | `000_T1m`, `100_A1`, `110_A1`, `111_A1`, `200_A1`, `100_E2`, `110_B1`, `110_B2`, `111_E2`, `200_E2` |

`hadrons.xml` supplies the hadron name, spin, parity and mass; here
`a_t m_pi=0.06906`. The generated levels use central masses; a `mass_err`
entry does not make this generator propagate uncertainty. P/F labels in
this control do not add an F-wave interaction to a separate amplitude ini.

## Meaning of the data

The code enumerates momentum pairs compatible with the total momentum and
irrep using hadron subductions/Clebsch-Gordan coefficients. With energies in
temporal lattice units, it evaluates

```text
q = 2 pi / (xi Ls)
Elab = sqrt(m1^2 + q^2 |n1|^2) + sqrt(m2^2 + q^2 |n2|^2)
Ecm  = sqrt(Elab^2 - q^2 |d|^2),  n1 + n2 = d
```

Entries above `ecm_max` are excluded; results are sorted and duplicate
energy/label pairs removed. Output keys contain `L = xi * Ls`, not `Ls`:
the three volumes appear as `55.104`, `68.88`, `82.656`. Momentum labels
are canonicalized, e.g. input `100` is stored as `0 0 1`.

For the retained control, native regeneration reproduced all **30
volume/irrep blocks and 187 labeled entries**, with maximum energy difference
below `1e-15` against the reference analysis’s file. Compare by `(L,d,irrep,label)`, not raw
XML bytes. The current implementation hard-codes each particle's momentum
squared cutoff to 10; inspect that limit if extending the energy/volume
coverage rather than assuming `ecm_max` alone guarantees completeness.

## Generator/fitter XML mismatch and the verified fix

The installed generator produces:

```xml
<NonInteracting>
  <Thresholds>...</Thresholds>
  <NonInteractingLevels>...</NonInteractingLevels>
</NonInteracting>
```

The installed derivative fitter reads the absolute XML path
`/NonInteractingLevels`. the reference analysis’s saved file uses that older root layout.
Supplying the current generator's wrapped output therefore aborts just
after `loaded nonint_file`, with an uncaught `std::string` exception and
SIGABRT, before minimization. Recheck the reader if changing the LF build;
this is a verified local compatibility defect, not a universal XML rule.

Preserve the generated file. Extract a separate compatibility copy named
`noninteracting_energies.levels.xml`, with identical level keys and values:

```python
from copy import deepcopy
from pathlib import Path
import xml.etree.ElementTree as ET

source = Path("noninteracting_energies.data.xml")
target = Path("noninteracting_energies.levels.xml")
root = ET.parse(source).getroot()
if root.tag == "NonInteracting":
    levels = root.find("NonInteractingLevels")
elif root.tag == "NonInteractingLevels":
    levels = root
else:
    raise ValueError(f"Unexpected XML root: {root.tag}")
if levels is None:
    raise ValueError("NonInteractingLevels is missing")
with target.open("xb") as stream:
    ET.ElementTree(deepcopy(levels)).write(
        stream, encoding="utf-8", xml_declaration=True)
```

This intentionally refuses to overwrite an existing compatibility file.
When reusing one, compare every key, energy and label against the current
source. Regeneration of the source requires refreshing its compatibility
copy as part of the same documented update; never reuse a stale copy.

In `amplitude/K_matrix/fit_finite_volume_spectrum_Kmat.ini.xml`, use:

```xml
<NonInt>../noninteraction/noninteracting_energies.levels.xml</NonInt>
```

The installed `view_non_interacting` instead reads the wrapped layout:

```bash
"$LF/view_non_interacting" noninteracting_energies.data.xml
```

Do not remove the wrapper from the retained generator output globally, or
rename existing files, to satisfy only one consumer. The fitter can also
compute free levels on the fly when `NonInt` is absent; the tested repair
above retains the user's explicitly supplied levels.

## Primary local sources

Under `$HOME/software/spectroform/scattering_stack/src/scattering_devel/src/`:

- `exe/make_non_interacting.cc`: CLI, control fields, thresholds and wrapper.
- `non_interacting.cc`: momentum enumeration, free energies and cutoff.
- `exe/view_non_interacting.cc`: wrapped XML reader.
- `exe/fit_finite_volume_spectrum_with_derivatives.cc`: `NonInt` reader
  (line 167 in the verified checkout).

See [K-matrix fitting](kmatrix.md) for the completed compatibility test.

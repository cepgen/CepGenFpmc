# FPMC interface for CepGen
This repository provides an interface to the [FPMC](https://github.com/fpmc-hep/fpmc) forward physics generator as a [CepGen](https://github.com/cepgen/cepgen) process. It requires CepGen 1.4.0 or later.

Each phase space point probed by CepGen corresponds to one trial of FPMC. CepGen therefore handles the cross section computation, the unweighting, the kinematic cuts, and the output of events, while FPMC provides the physics.

## Installation
FPMC is built along with this library, from its sources. CLHEP, HepMC 2, GSL, and a Fortran compiler are required; LHAPDF is optional.
```bash
git clone https://github.com/fpmc-hep/fpmc.git
export FPMC_PATH=$PWD/fpmc
export CEPGEN_PATH=/path/to/cepgen/install
cmake -B build
cmake --build build
```
CMake's Makefiles generator has to be used, as the FPMC Fortran sources do not build with Ninja.

## Usage
```bash
cd build
$CEPGEN_PATH/bin/cepgen -a libCepGenFpmc.so -i cards/fpmc_mumu_cfg.py
```
The following cards are provided, and run in the continuous integration:

| Card | Process |
|---|---|
| `fpmc_mumu`, `fpmc_ww` | Standard model &gamma;&gamma; &rarr; &mu;&mu;, WW |
| `fpmc_dpe_jets`, `fpmc_dpe_bbbar`, `fpmc_dpe_gammagamma`, `fpmc_dpe_mumu` | Inclusive double pomeron exchange |
| `fpmc_kmr_higgs`, `fpmc_kmr_jets` | Central exclusive production (KMR model) |
| `fpmc_anom_ww`, `fpmc_anom_zz`, `fpmc_anom_gammagamma`, `fpmc_anom_zgamma`, `fpmc_anom_ttbar` | Anomalous &gamma;&gamma; couplings |

The couplings and cuts set in these cards are examples, not recommended values.

Each card prints a few ASCII distributions at the end of the run, through the CepGen `text` output module. They may be edited in its `histVariables` block, where particles are referred to by their index in the event content (e.g. 4 for the central system, 7 and 8 for its particles), or their role (e.g. `ob1` for the positive-z scattered proton).

The `processParameters` block accepts:
- `fpmc`: any FPMC steering parameter, with the (lowercase) name used in its datacards;
- `datacard`: path to an existing FPMC datacard. The content of `fpmc` takes precedence;
- `numDimensions`: number of FPMC random numbers used as integration variables (default: 7). The result does not depend on it, but the preparation of the events generation scales as 3^N.

The centre of mass energy is always the one from the CepGen `inKinematics` block. The `outKinematics` cuts are applied by CepGen on top of the FPMC ones (`ptmin`, `yjmin`, ...). FPMC applies its own in the two-parton frame: keep them looser than the CepGen ones.

Processes using tables look for them relative to the working directory. They are copied into the build directory: run from there, or copy its `External` directory. FPMC also writes a `lastrun.card` file in the working directory.

FPMC's C++ interface ignores some of its documented parameters (`dlambda`, `kmr2_delta`, `chide_iglu`, `bmin`, and the `xi1`/`xi2` ranges). They are restored by this library, as in the FPMC Fortran executable.

## Limitations
- Both protons have to be scattered (exclusive, or double pomeron/photon exchange). Single diffraction is not supported.
- Events are at parton level. Hadronisation and decays are to be handled by a CepGen event modifier; the colour flow, and the pomeron remnants of inclusive processes are not transmitted.
- Only one FPMC configuration may be used per run, on a single thread.
- FPMC embeds its own version of HERWIG 6. Its symbols are kept private to this library, which can be loaded along with the CepGen Herwig 6 add-on (only tested on Linux).
- The CHIDe exclusive model was not made to work: its Higgs and dijet datacards also fail in the FPMC executable.

import Config.Core as cepgen
from Config.PDG_cfi import PDG
from Config.generator_cfi import generator as _generator
from OutputModules.dump_cfi import dump as _dump_output

# Two-photon production of W pairs, with anomalous triple and quartic gauge couplings
process = cepgen.Module('fpmc',
    processParameters = cepgen.Parameters(
        fpmc = cepgen.Parameters(  # same names as in the FPMC datacards
            typepr = 'EXC',
            typint = 'QED',
            iproc = 16010,
            nflux = 15,  # coherent photon emission from protons (Budnev)
            isoftm = 1,  # apply the gap survival factor
            aaanom = 2,  # anomalous couplings matrix elements
            dkappa = 0.,
            dlambda = 0.,
            a0w = 2.5e-6,  # a0W/Lambda^2, in GeV^-2
            acw = 0.,  # aCW/Lambda^2, in GeV^-2
            anomcutoff = -1.,  # no form factor for the anomalous couplings
            yjmin = -10.,
            yjmax = 10.,
            q2wwmx = 4.,
            ywwmin = 0.015,  # typical forward proton detectors acceptance
            ywwmax = 0.15,
        ),
    ),
    inKinematics = cepgen.Parameters(
        pdgIds = (PDG.proton, PDG.proton),
        sqrtS = 13.e3,
    ),
)

generator = _generator.clone(
    numEvents = 1000,
)
dump = _dump_output.clone(printEvery = generator.numEvents)
output = cepgen.Sequence(dump)

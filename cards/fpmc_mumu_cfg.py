import Config.Core as cepgen
from Config.PDG_cfi import PDG
from Config.generator_cfi import generator as _generator
from OutputModules.dump_cfi import dump as _dump_output

process = cepgen.Module('fpmc',
    processParameters = cepgen.Parameters(
        # datacard = 'path/to/a/fpmc/datacard',
        fpmc = cepgen.Parameters(  # same names as in the FPMC datacards
            typepr = 'EXC',
            typint = 'QED',
            iproc = 16008,
            nflux = 15,  # coherent photon emission from protons (Budnev)
            ptmin = 3.,
            q2wwmx = 2.,
            isoftm = 0,  # no gap survival factor
            ywwmin = 0.,
            ywwmax = 1.,
        ),
    ),
    inKinematics = cepgen.Parameters(
        pdgIds = (PDG.proton, PDG.proton),
        sqrtS = 14.e3,
    ),
)

generator = _generator.clone(
    numEvents = 10000,
)
dump = _dump_output.clone(printEvery = generator.printEvery)
output = cepgen.Sequence(dump)

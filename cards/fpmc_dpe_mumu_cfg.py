import Config.Core as cepgen
from Config.PDG_cfi import PDG
from Config.generator_cfi import generator as _generator
from OutputModules.dump_cfi import dump as _dump_output

# Inclusive double pomeron exchange production of muon pairs (Drell-Yan)
process = cepgen.Module('fpmc',
    processParameters = cepgen.Parameters(
        fpmc = cepgen.Parameters(  # same names as in the FPMC datacards
            typepr = 'INC',
            typint = 'QCD',
            iproc = 11353,  # gamma*/Z Drell-Yan, 3 = muons
            nflux = 9,  # factorised pomeron flux from both protons
            ifit = 100,  # H1 fit A of the pomeron structure
            isoftm = 1,  # apply the gap survival factor
            emmin = 10.,  # minimal dimuon mass
            yjmin = -6.,
            yjmax = 6.,
            ywwmin = 0.,
            ywwmax = 0.1,  # maximal proton momentum loss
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

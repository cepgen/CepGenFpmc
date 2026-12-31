import Config.Core as cepgen
from Config.PDG_cfi import PDG
from Config.generator_cfi import generator as _generator
from OutputModules.dump_cfi import dump as _dump_output
from OutputModules.text_cfi import text as _text_output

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
    numEvents = 10000,
)
dump = _dump_output.clone(printEvery = generator.numEvents)
text = _text_output.clone(  # ASCII distributions, printed at the end of the run
    histVariables = {
        'm(4)': cepgen.Parameters(xrange = (0., 150.), nbins = 20, log = True),  # dimuon invariant mass, in GeV
        'pt(7)': cepgen.Parameters(xrange = (0., 80.), nbins = 20, log = True),  # single muon transverse momentum, in GeV/c
        'y(4)': cepgen.Parameters(xrange = (-5., 5.), nbins = 20, log = False),  # dimuon rapidity
        'xi(ob1)': cepgen.Parameters(xrange = (0., 0.1), nbins = 10, log = False),  # positive-z proton momentum loss
    },
)
output = cepgen.Sequence(dump, text)

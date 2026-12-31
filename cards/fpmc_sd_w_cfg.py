import Config.Core as cepgen
from Config.PDG_cfi import PDG
from Config.generator_cfi import generator as _generator
from OutputModules.dump_cfi import dump as _dump_output
from OutputModules.text_cfi import text as _text_output

# Single diffractive production of W bosons, decaying into leptons
process = cepgen.Module('fpmc',
    processParameters = cepgen.Parameters(
        survivalFactor = cepgen.Module('constant', value = 0.1),  # gap survival factor (example value)
        fpmc = cepgen.Parameters(  # same names as in the FPMC datacards
            typepr = 'INC',
            typint = 'QCD',
            part1 = 'E+',  # scattered proton (FPMC naming)
            part2 = 'P',  # broken up proton; swap both values for the opposite side
            iproc = 11450,  # W production, all lepton flavours
            nflux = 9,  # factorised pomeron flux
            ifit = 100,  # H1 fit A of the pomeron structure
            modpdf2 = -1,  # broken up proton: HERWIG built-in parton densities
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
        'm(4)': cepgen.Parameters(xrange = (60., 100.), nbins = 20, log = True),  # lepton-neutrino invariant mass, in GeV
        'pt(7)': cepgen.Parameters(xrange = (0., 60.), nbins = 20, log = False),  # first lepton transverse momentum, in GeV/c
        'y(4)': cepgen.Parameters(xrange = (-6., 6.), nbins = 24, log = False),  # W boson rapidity
        'xi(ob1)': cepgen.Parameters(xrange = (0., 0.1), nbins = 10, log = False),  # scattered proton momentum loss
    },
)
output = cepgen.Sequence(dump, text)

import Config.Core as cepgen
from Config.PDG_cfi import PDG
from Config.generator_cfi import generator as _generator
from OutputModules.dump_cfi import dump as _dump_output
from OutputModules.text_cfi import text as _text_output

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
    numEvents = 10000,
)
dump = _dump_output.clone(printEvery = generator.numEvents)
text = _text_output.clone(  # ASCII distributions, printed at the end of the run
    histVariables = {
        'm(4)': cepgen.Parameters(xrange = (100., 2100.), nbins = 20, log = True),  # W pair invariant mass, in GeV
        'pt(7)': cepgen.Parameters(xrange = (0., 1000.), nbins = 20, log = True),  # single W transverse momentum, in GeV/c
        'y(4)': cepgen.Parameters(xrange = (-2., 2.), nbins = 20, log = False),  # W pair rapidity
        'xi(ob1)': cepgen.Parameters(xrange = (0., 0.15), nbins = 15, log = False),  # positive-z proton momentum loss
    },
)
output = cepgen.Sequence(dump, text)

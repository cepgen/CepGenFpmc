import Config.Core as cepgen
from Config.PDG_cfi import PDG
from Config.generator_cfi import generator as _generator
from OutputModules.dump_cfi import dump as _dump_output
from OutputModules.text_cfi import text as _text_output

# Two-photon production of top quark pairs, with anomalous photon-top couplings
process = cepgen.Module('fpmc',
    processParameters = cepgen.Parameters(
        numDimensions = 4,  # smaller generation grid, as this matrix element is slow to evaluate
        fpmc = cepgen.Parameters(  # same names as in the FPMC datacards
            typepr = 'EXC',
            typint = 'QED',
            iproc = 16075,
            nflux = 15,  # coherent photon emission from protons (Budnev)
            isoftm = 1,  # apply the gap survival factor
            aaexotic = 1,  # effective field theory matrix elements
            xi1ttbar = 1.e-12,  # first of the six couplings (xi1ttbar to xi6ttbar)
            anomcutoff = -1.,  # no form factor for the anomalous couplings
            ptmin = 20.,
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

integrator = cepgen.Module('Vegas',
    numFunctionCalls = 5000,
)
generator = _generator.clone(
    numEvents = 5000,
)
dump = _dump_output.clone(printEvery = generator.numEvents)
text = _text_output.clone(  # ASCII distributions, printed at the end of the run
    histVariables = {
        'm(4)': cepgen.Parameters(xrange = (300., 2100.), nbins = 20, log = False),  # top quark pair invariant mass, in GeV
        'pt(7)': cepgen.Parameters(xrange = (0., 1000.), nbins = 20, log = False),  # single top quark transverse momentum, in GeV/c
        'y(4)': cepgen.Parameters(xrange = (-2., 2.), nbins = 20, log = False),  # top quark pair rapidity
        'xi(ob1)': cepgen.Parameters(xrange = (0., 0.15), nbins = 15, log = False),  # positive-z proton momentum loss
    },
)
output = cepgen.Sequence(dump, text)

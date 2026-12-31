import Config.Core as cepgen
from Config.PDG_cfi import PDG
from Config.generator_cfi import generator as _generator
from OutputModules.dump_cfi import dump as _dump_output
from OutputModules.text_cfi import text as _text_output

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
text = _text_output.clone(  # ASCII distributions, printed at the end of the run
    histVariables = {
        'm(4)': cepgen.Parameters(xrange = (0., 100.), nbins = 20, log = True),  # dimuon invariant mass, in GeV
        'pt(7)': cepgen.Parameters(xrange = (0., 50.), nbins = 20, log = True),  # single muon transverse momentum, in GeV/c
        'y(4)': cepgen.Parameters(xrange = (-8., 8.), nbins = 20, log = False),  # dimuon rapidity
        'acop(7,8)': cepgen.Parameters(xrange = (0., 0.2), nbins = 20, log = True),  # pair acoplanarity
    },
)
output = cepgen.Sequence(dump, text)

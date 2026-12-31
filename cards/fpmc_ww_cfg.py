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
            iproc = 16010,
            nflux = 15,  # coherent photon emission from protons (Budnev)
            yjmin = -15.,
            yjmax = 15.,
            q2wwmx = 4.,
            isoftm = 1,  # apply the gap survival factor
            ywwmin = 0.,
            ywwmax = 1.,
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
dump = _dump_output.clone(printEvery = generator.printEvery)
text = _text_output.clone(  # ASCII distributions, printed at the end of the run
    histVariables = {
        'm(4)': cepgen.Parameters(xrange = (150., 1650.), nbins = 20, log = True),  # W pair invariant mass, in GeV
        'pt(7)': cepgen.Parameters(xrange = (0., 400.), nbins = 20, log = True),  # single W transverse momentum, in GeV/c
        'y(4)': cepgen.Parameters(xrange = (-5., 5.), nbins = 20, log = False),  # W pair rapidity
        'xi(ob1)': cepgen.Parameters(xrange = (0., 0.5), nbins = 25, log = True),  # positive-z proton momentum loss
    },
)
output = cepgen.Sequence(dump, text)

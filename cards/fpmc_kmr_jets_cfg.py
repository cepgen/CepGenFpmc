import Config.Core as cepgen
from Config.PDG_cfi import PDG
from Config.generator_cfi import generator as _generator
from OutputModules.dump_cfi import dump as _dump_output
from OutputModules.text_cfi import text as _text_output

# Central exclusive production (two-pomeron/gluon exchange) of dijets
process = cepgen.Module('fpmc',
    processParameters = cepgen.Parameters(
        numDimensions = 3,  # smaller generation grid, as this matrix element is slow to evaluate
        fpmc = cepgen.Parameters(  # same names as in the FPMC datacards
            typepr = 'EXC',
            typint = 'QCD',
            iproc = 16013,  # gluon pairs
            nflux = 16,  # KMR exclusive gluons luminosity
            ptmin = 20.,
            yjmin = -2.5,
            yjmax = 2.5,
            ywwmin = 0.002,
            ywwmax = 0.2,
        ),
    ),
    inKinematics = cepgen.Parameters(
        pdgIds = (PDG.proton, PDG.proton),
        sqrtS = 13.e3,
    ),
)

integrator = cepgen.Module('plain',  # no warm-up phase
    numFunctionCalls = 10000,
)
generator = _generator.clone(
    numEvents = 2000,
)
dump = _dump_output.clone(printEvery = generator.numEvents)
text = _text_output.clone(  # ASCII distributions, printed at the end of the run
    histVariables = {
        'm(4)': cepgen.Parameters(xrange = (0., 200.), nbins = 20, log = True),  # dijet invariant mass, in GeV
        'pt(7)': cepgen.Parameters(xrange = (20., 80.), nbins = 20, log = True),  # single jet transverse momentum, in GeV/c
        'y(4)': cepgen.Parameters(xrange = (-4., 4.), nbins = 20, log = False),  # dijet rapidity
        'xi(ob1)': cepgen.Parameters(xrange = (0., 0.2), nbins = 20, log = True),  # positive-z proton momentum loss
    },
)
output = cepgen.Sequence(dump, text)

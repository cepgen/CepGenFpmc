import Config.Core as cepgen
from Config.PDG_cfi import PDG
from Config.generator_cfi import generator as _generator
from OutputModules.dump_cfi import dump as _dump_output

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
    numEvents = 100,
)
dump = _dump_output.clone(printEvery = generator.numEvents)
output = cepgen.Sequence(dump)

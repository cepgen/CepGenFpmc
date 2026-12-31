import Config.Core as cepgen
from Config.PDG_cfi import PDG
from Config.generator_cfi import generator as _generator
from OutputModules.dump_cfi import dump as _dump_output
from OutputModules.text_cfi import text as _text_output

# Central exclusive production (two-pomeron/gluon exchange) of a Higgs boson
process = cepgen.Module('fpmc',
    processParameters = cepgen.Parameters(
        numDimensions = 3,  # smaller generation grid, as this matrix element is slow to evaluate
        fpmc = cepgen.Parameters(  # same names as in the FPMC datacards
            typepr = 'EXC',
            typint = 'QCD',
            iproc = 19999,  # Higgs, all decay channels
            nflux = 16,  # KMR exclusive gluons luminosity
            hmass = 125.,
            ywwmin = 0.,  # only applied to the first proton for this process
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
    numEvents = 5000,
)
dump = _dump_output.clone(printEvery = generator.numEvents)
text = _text_output.clone(  # ASCII distributions, printed at the end of the run
    histVariables = {
        'y(4)': cepgen.Parameters(xrange = (-5., 5.), nbins = 20, log = False),  # Higgs boson rapidity
        'pt(4)': cepgen.Parameters(xrange = (0., 3.), nbins = 20, log = False),  # Higgs boson transverse momentum, in GeV/c
        'xi(ob1)': cepgen.Parameters(xrange = (0., 0.2), nbins = 20, log = False),  # positive-z proton momentum loss
        'pt(ob1)': cepgen.Parameters(xrange = (0., 2.), nbins = 20, log = False),  # scattered proton transverse momentum, in GeV/c
    },
)
output = cepgen.Sequence(dump, text)

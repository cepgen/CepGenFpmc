import Config.Core as cepgen
from Config.PDG_cfi import PDG
import Config.ktProcess_cfi as kt

process = kt.process.clone('dummy',
    processParameters = cepgen.Parameters(
    ),
    inKinematics = cepgen.Parameters(
        pdgIds = (PDG.proton, PDG.proton),
        sqrtS = 13.e3,
        partonFluxes = (kt.ProtonFlux.PhotonElasticBudnev, kt.ProtonFlux.PhotonElasticBudnev),
    )
)

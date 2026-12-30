import Config.Core as cepgen
from Config.PDG_cfi import PDG
import Config.collinearProcess_cfi as coll

process = coll.process.clone('dummy',
    processParameters = cepgen.Parameters(
    ),
    inKinematics = cepgen.Parameters(
        pdgIds = (PDG.proton, PDG.proton),
        sqrtS = 13.e3,
        partonFluxes = (coll.ProtonFlux.PhotonElastic, coll.ProtonFlux.PhotonInelastic),
    )
)

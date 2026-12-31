/*
 *  CepGen: a central exclusive processes event generator
 *  Copyright (C) 2026  Laurent Forthomme
 *
 *  This program is free software: you can redistribute it and/or modify
 *  it under the terms of the GNU General Public License as published by
 *  the Free Software Foundation, either version 3 of the License, or
 *  any later version.
 *
 *  This program is distributed in the hope that it will be useful,
 *  but WITHOUT ANY WARRANTY; without even the implied warranty of
 *  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 *  GNU General Public License for more details.
 *
 *  You should have received a copy of the GNU General Public License
 *  along with this program.  If not, see <http://www.gnu.org/licenses/>.
 */

#include <CepGen/Core/Exception.h>
#include <CepGen/Event/Event.h>
#include <CepGen/Modules/ProcessFactory.h>
#include <CepGen/Physics/Constants.h>
#include <CepGen/Physics/PDG.h>
#include <CepGen/Process/Process.h>
#include <Fpmc/Fpmc.h>

#include <array>
#include <cmath>
#include <fstream>
#include <map>
#include <sstream>
#include <string>
#include <vector>

#include "CepGenFpmc/RandomStream.h"

extern "C" {
/// Standard HEPEVT block, with the dimension used in FPMC's version of HERWIG
extern struct {
  int nevhep, nhep, isthep[nmxhep], idhep[nmxhep], jmohep[nmxhep][2], jdahep[nmxhep][2];
  double phep[nmxhep][5], vhep[nmxhep][4];
} hepevt_;
extern struct {
  int called;
} hwdbug_;  ///< HERWIG's check that an event was properly finalised
}

extern "C" {
/// Kinematics of the exclusive pomeron exchange processes, not steered by the FPMC C++ interface
extern struct {
  double kinematics[21];
  double xi1min, xi1max, xi2min, xi2max, gapmin, gapmax;
} chide_;
}

using namespace cepgen;
using namespace std::string_literals;

/// Interface to the FPMC event generator
/// \note FPMC (hence HERWIG) is used in its "weighted" mode: each phase space point probed by CepGen corresponds to one
///  single trial of FPMC. The integration, unweighting, and storage of events are steered by CepGen.
class FpmcProcess final : public proc::Process {
public:
  explicit FpmcProcess(const ParametersList& params)
      : Process(params), num_dimensions_(steer<int>("numDimensions")), coordinates_(num_dimensions_, 0.) {
    if (num_dimensions_ < 1)
      throw CG_FATAL("FpmcProcess") << "At least one integration variable is required.";
  }
  proc::ProcessPtr clone() const override { return proc::ProcessPtr(new FpmcProcess(*this)); }
  bool singleThreaded() const override { return true; }  // Fortran common blocks...

  static ParametersDescription description() {
    auto desc = Process::description();
    desc.setDescription("FPMC forward physics processes");
    desc.add("numDimensions", 7)
        .setDescription("number of FPMC random numbers handled as integration variables (others are drawn internally)");
    desc.add("datacard", ""s).setDescription("path to a FPMC steering card (optional)");
    desc.add("fpmc", ParametersDescription{})
        .setDescription("FPMC steering parameters, following its datacards naming; override the datacard content");
    return desc;
  }

private:
  void addEventContent() override {
    Process::setEventContent({{Particle::Role::IncomingBeam1, {PDG::proton}},
                              {Particle::Role::IncomingBeam2, {PDG::proton}},
                              {Particle::Role::Parton1, {PDG::photon}},
                              {Particle::Role::Parton2, {PDG::photon}},
                              {Particle::Role::OutgoingBeam1, {PDG::proton}},
                              {Particle::Role::OutgoingBeam2, {PDG::proton}},
                              {Particle::Role::CentralSystem, {}}});
  }
  void prepareKinematics() override {
    for (size_t i = 0; i < num_dimensions_; ++i)
      defineVariable(coordinates_[i], Mapping::linear, {0., 1.}, "r" + std::to_string(i), "FPMC random number");
    initialiseFpmc();
  }
  double computeWeight() override {
    cepgen::fpmc::RandomStream::get().start(coordinates_);
    hwevnt_.IERROR = 0;
    hepevt_.nevhep = 0;  // compute the weight for one single trial, accepted or not
    hwepro();
    weight_ = hwevnt_.EVWGT;
    return weight_ * 1.e3 /* nb -> pb */ / constants::GEVM2_TO_PB /* reintroduced by CepGen */;
  }
  void fillKinematics() override {
    // replay the same trial, this time building the event record
    hepevt_.nevhep = 1;  // 0 is for weights computation, and 1 triggers HERWIG's first event initialisation
    hwdbug_.called = 1;
    hwuine();
    cepgen::fpmc::RandomStream::get().start(coordinates_);
    hwevnt_.WGTSUM = 0.;  // sum of weights for all trials performed in the next call: only one is expected
    hwepro();
    if (hwevnt_.IERROR != 0 || std::fabs(hwevnt_.WGTSUM - weight_) > 1.e-6 * std::fabs(weight_))
      throw CG_FATAL("FpmcProcess") << "Failed to replay the FPMC trial (error code: " << hwevnt_.IERROR
                                    << ", weights: " << weight_ << " -> " << hwevnt_.WGTSUM << ").";
    hwufne();
    int init = 0;
    hwfxer(&init);  // restore the correct intermediate states
    convertEvent();
  }

  void initialiseFpmc() {
    const auto &beam1 = kinematics().incomingBeams().positive(), &beam2 = kinematics().incomingBeams().negative();
    if (std::fabs(beam1.momentum().pz() + beam2.momentum().pz()) > 1.e-3 * std::fabs(beam1.momentum().pz()))
      throw CG_FATAL("FpmcProcess") << "FPMC only handles symmetric beams.";

    auto fpmc_params = ::fpmc::FpmcParameters();
    if (const auto datacard = steer<std::string>("datacard"); !datacard.empty()) {
      if (!std::ifstream(datacard).good())
        throw CG_FATAL("FpmcProcess") << "Failed to open the FPMC datacard '" << datacard << "'.";
      fpmc_params = ::fpmc::FpmcParameters::parseCard(datacard.data());
    }
    const auto user_params = steer<ParametersList>("fpmc");
    auto known_params = ::fpmc::FpmcParameters().map();
    for (const auto& [name, fpmc_name] : aliases())
      known_params[fpmc_name];
    for (const auto& key : user_params.keys()) {
      const auto alias = aliases().find(key);
      const auto& fpmc_key = alias != aliases().end() ? alias->second : key;
      if (known_params.count(key) == 0)
        throw CG_FATAL("FpmcProcess") << "Unknown FPMC parameter: '" << key << "' (names are lowercase).";
      if (user_params.has<int>(key))
        fpmc_params.add(fpmc_key, std::to_string(user_params.get<int>(key)));
      else if (user_params.has<double>(key))
        fpmc_params.add(fpmc_key, toString(user_params.get<double>(key)));
      else if (user_params.has<std::string>(key))
        fpmc_params.add(fpmc_key, user_params.get<std::string>(key));
      else
        throw CG_FATAL("FpmcProcess") << "Unsupported type for FPMC parameter '" << key << "'.";
    }
    if (steer<ParametersList>("survivalFactor").hasName()) {  // CepGen modelling: switch off the FPMC one
      if (user_params.has<int>("isoftm") && user_params.get<int>("isoftm") != 0)
        throw CG_FATAL("FpmcProcess") << "Both the CepGen ('survivalFactor') and FPMC ('isoftm') gap survival factors "
                                      << "are requested. Please choose one.";
      fpmc_params.add("isoftm", "0"s);
      if (const auto flux = static_cast<int>(fpmc_params.intermediateFlux());
          (flux == 16 || flux == 18) && fpmc_params.getFloat("chides2") != 1.)
        CG_WARNING("FpmcProcess") << "A gap survival factor is already part of the FPMC exclusive luminosity (flux "
                                  << flux << "). Use 'chides2 = 1.' to only account for the CepGen one.";
    }
    fpmc_params.add("ecms", toString(kinematics().incomingBeams().sqrtS()));
    fpmc_params.add("hadr", "N"s);
    fpmc_params.validate();
    completeParameters(fpmc_params);

    // single diffraction: one of the two protons ("P" in FPMC, instead of "E+") does not radiate, and is broken up
    dissociated_ = dissociatedBeams(fpmc_params);
    if (dissociated_[0] && dissociated_[1])
      throw CG_FATAL("FpmcProcess") << "At least one of the two protons has to be scattered.";
    if (dissociated_[0] || dissociated_[1]) {
      if (const auto flux = static_cast<int>(fpmc_params.intermediateFlux()); flux != 9 && flux != 10)
        throw CG_FATAL("FpmcProcess") << "Single diffraction is only supported for pomeron (nflux=9), and reggeon "
                                      << "(nflux=10) fluxes.";
      if (fpmc_params.getInt("isoftm") != 0)
        CG_WARNING("FpmcProcess") << "FPMC only applies its gap survival factor if the negative-z proton is scattered. "
                                  << "For single diffraction, use the CepGen 'survivalFactor' modelling instead.";
    }

    // FPMC is only initialised once, as all its parameters are stored in common blocks
    static std::map<std::string, std::string> initialised_params;
    if (!initialised_params.empty()) {
      if (initialised_params != fpmc_params.map())
        throw CG_FATAL("FpmcProcess") << "FPMC can only be initialised with one set of parameters per run.";
      return;
    }
    if (fpmc_params.processType() != ::fpmc::ExclusiveProcess)
      CG_WARNING("FpmcProcess") << "Inclusive process requested: the pomeron/reggeon remnants are not part of the "
                                << "CepGen event content.";
    ::fpmc::Fpmc generator(fpmc_params);
    chide_.xi1min = fpmc_params.getFloat("xi1min");
    chide_.xi1max = fpmc_params.getFloat("xi1max");
    chide_.xi2min = fpmc_params.getFloat("xi2min");
    chide_.xi2max = fpmc_params.getFloat("xi2max");
    generator.initialise();

    // probe one point, to ensure FPMC is using our random numbers (this also triggers its first-call initialisations)
    cepgen::fpmc::RandomStream::get().start(std::vector<double>(num_dimensions_, 0.5));
    hepevt_.nevhep = 0;
    hwepro();
    if (cepgen::fpmc::RandomStream::get().numCalls() == 0)
      throw CG_FATAL("FpmcProcess") << "FPMC is not using the CepGen random numbers. This library was not linked "
                                    << "properly.";
    CG_INFO("FpmcProcess") << cepgen::fpmc::RandomStream::get().numCalls() << " random numbers requested by FPMC for the first point probed, "
                           << num_dimensions_ << " of which are integration variables.";
    CG_INFO("FpmcProcess") << "FPMC initialised for process " << fpmc_params.processId() << " (flux "
                           << fpmc_params.intermediateFlux()
                           << "). Cross section from its initial search: " << generator.crossSection() << " pb.";
    initialised_params = fpmc_params.map();
    hwevnt_.NOWGT = 0;     // weighted events: unweighting is performed by CepGen
    hwevnt_.MAXPR = 0;     // no event printout
    hwpram_.EFFMIN = 0.;   // never stop on low efficiencies
  }

  /// Parameters documented in FPMC, but searched for under another name by its C++ interface
  static const std::map<std::string, std::string>& aliases() {
    static const std::map<std::string, std::string> names{
        {"dlambda", "lambda"}, {"kmr2_delta", "kmr2delta"}, {"chide_iglu", "chideiglu"}, {"bmin", "ubmin"}};
    return names;
  }
  /// Restore the parameters lost by the FPMC C++ interface, following the behaviour of its Fortran executable
  static void completeParameters(::fpmc::FpmcParameters& params) {
    for (const auto& [name, fpmc_name] : aliases())
      if (!params.has(fpmc_name))
        params.add(fpmc_name, params.getString(name));
    // unless specified, the momentum loss ranges of exclusive processes are the ones of the fluxes
    const auto default_params = ::fpmc::FpmcParameters();
    for (const auto& beam : {"xi1"s, "xi2"s})
      for (const auto& bound : {"min"s, "max"s})
        if (params.getFloat(beam + bound) == default_params.getFloat(beam + bound))
          params.add(beam + bound, params.getString("yww" + bound));
    // paths are to be padded with spaces to be handled as Fortran strings
    auto chide_path = params.getString("chidepath");
    chide_path.resize(sizeof(chideenv_.CHIDe_PATH), ' ');
    params.add("chidepath", chide_path);
  }

  /// Which of the two incoming protons are not radiating a pomeron/photon?
  static std::array<bool, 2> dissociatedBeams(const ::fpmc::FpmcParameters& params) {
    std::array<bool, 2> dissociated{false, false};
    for (size_t i = 0; i < 2; ++i)
      if (const auto beam = params.getString("part" + std::to_string(i + 1)); beam == "P")
        dissociated[i] = true;
      else if (beam != "E+" && beam != "E-")
        throw CG_FATAL("FpmcProcess") << "Unsupported FPMC beam: '" << beam << "'. Only 'E+'/'E-' (scattered proton), "
                                      << "and 'P' (broken up proton) are handled.";
    return dissociated;
  }

  /// Fill the CepGen event from the HEPEVT block
  void convertEvent() {
    const auto momentum = [](int i) {
      const auto* p = hepevt_.phep[i];
      return Momentum::fromPxPyPzE(p[0], p[1], p[2], p[3]);
    };
    const auto set_particle = [this, &momentum](Particle::Role role, int i) {
      auto& particle = event().oneWithRole(role);
      particle.setIntegerPdgId(hepevt_.idhep[i]);
      particle.setMomentum(momentum(i), true);
    };
    int hard_system = -1;
    std::vector<int> central;
    std::vector<int> partons(2, -1), outgoing_beams(2, -1);
    for (int i = 0; i < hepevt_.nhep; ++i) {
      const auto status = hepevt_.isthep[i], mother = hepevt_.jmohep[i][0];
      if (mother == 1 || mother == 2) {  // (Fortran indices)
        if (status == 1)
          outgoing_beams[mother - 1] = i;
        else if (status == 3)
          partons[mother - 1] = i;
      }
      if ((status == 111 && dissociated_[0]) || (status == 112 && dissociated_[1]))
        partons[status - 111] = i;  // parton directly extracted from the proton
      if (status == 110)  // hard subprocess centre of mass
        hard_system = i;
      else if (status > 112 && status < 120)
        central.emplace_back(i);
    }
    for (size_t i = 0; i < 2; ++i)
      if (partons[i] < 0 || (outgoing_beams[i] < 0 && !dissociated_[i]) || hard_system < 0)
        throw CG_FATAL("FpmcProcess") << "Unsupported FPMC event content.";
    if (central.empty())  // 2-to-1 process: the hard system is the particle produced
      central.emplace_back(hard_system);

    set_particle(Particle::Role::IncomingBeam1, 0);
    set_particle(Particle::Role::IncomingBeam2, 1);
    set_particle(Particle::Role::Parton1, partons[0]);
    set_particle(Particle::Role::Parton2, partons[1]);
    for (size_t i = 0; i < 2; ++i) {
      const auto role = i == 0 ? Particle::Role::OutgoingBeam1 : Particle::Role::OutgoingBeam2;
      if (dissociated_[i]) {  // proton remnant, not part of the FPMC record at parton level
        auto& remnant = event().oneWithRole(role);
        remnant.setMomentum(momentum(i) - momentum(partons[i]), true);
        remnant.setStatus(Particle::Status::Unfragmented);
      } else
        set_particle(role, outgoing_beams[i]);
    }
    auto& intermediate = event().oneWithRole(Particle::Role::Intermediate);
    for (const auto& i : central) {
      auto particle = Particle(Particle::Role::CentralSystem, 0, Particle::Status::FinalState);
      particle.setIntegerPdgId(hepevt_.idhep[i]);
      particle.setMomentum(momentum(i), true);
      event().addParticle(particle).get().addMother(intermediate);
    }
  }

  static std::string toString(double value) {
    std::ostringstream os;
    os.precision(12);
    os << value;
    return os.str();
  }

  const size_t num_dimensions_;
  std::vector<double> coordinates_;  ///< Random numbers fed to FPMC
  std::array<bool, 2> dissociated_{false, false};  ///< Protons broken up (single diffraction)
  double weight_{0.};                ///< Last weight computed, in nb
};

REGISTER_PROCESS("fpmc", FpmcProcess);

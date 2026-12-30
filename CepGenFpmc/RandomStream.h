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

#ifndef CepGenFpmc_RandomStream_h
#define CepGenFpmc_RandomStream_h

#include <cstddef>
#include <cstdint>
#include <vector>

namespace cepgen::fpmc {
  /// Replacement of HERWIG's random number generator, fed by the phase space point probed by CepGen
  /// \note The first N numbers requested by HERWIG/FPMC are the N coordinates of the point. Any further number is
  ///  drawn from a stream seeded by these coordinates, hence the whole trial is a function of the point only, and may
  ///  be replayed.
  class RandomStream {
  public:
    static RandomStream& get();  ///< HERWIG common blocks are global, and so is this stream

    void start(const std::vector<double>& coordinates);  ///< (Re)start the stream for a given phase space point
    void seed(int seed1, int seed2);                     ///< Free-running mode, for the FPMC initialisation
    double next();                                       ///< Next uniform number in ]0, 1[

    inline size_t numCalls() const { return num_calls_; }  ///< Numbers requested since the last start/seed
    inline const int* seeds() const { return seeds_; }

  private:
    RandomStream() = default;
    std::vector<double> coordinates_;
    size_t num_calls_{0};
    uint64_t state_{0x9e3779b97f4a7c15ull};
    int seeds_[2]{12345, 67890};
  };
}  // namespace cepgen::fpmc

#endif

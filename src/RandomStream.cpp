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

#include "CepGenFpmc/RandomStream.h"

#include <algorithm>
#include <cstring>

using namespace cepgen::fpmc;

RandomStream& RandomStream::get() {
  static RandomStream instance;
  return instance;
}

void RandomStream::start(const std::vector<double>& coordinates) {
  coordinates_ = coordinates;
  num_calls_ = 0;
  state_ = 0xcbf29ce484222325ull;  // FNV-like combination of all coordinates
  for (const auto& coordinate : coordinates_) {
    uint64_t bits;
    std::memcpy(&bits, &coordinate, sizeof(bits));
    state_ = (state_ ^ bits) * 0x100000001b3ull;
    state_ ^= state_ >> 32;
  }
}

void RandomStream::seed(int seed1, int seed2) {
  coordinates_.clear();
  num_calls_ = 0;
  seeds_[0] = seed1;
  seeds_[1] = seed2;
  state_ = (static_cast<uint64_t>(static_cast<uint32_t>(seed1)) << 32) | static_cast<uint32_t>(seed2);
}

double RandomStream::next() {
  static constexpr double EPSILON = 1.e-15;  // HERWIG expects the bounds to be excluded
  if (const auto index = num_calls_++; index < coordinates_.size())
    return std::clamp(coordinates_[index], EPSILON, 1. - EPSILON);
  // splitmix64 algorithm (public domain, S. Vigna)
  auto z = (state_ += 0x9e3779b97f4a7c15ull);
  z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ull;
  z = (z ^ (z >> 27)) * 0x94d049bb133111ebull;
  z ^= z >> 31;
  return std::clamp((z >> 11) * 0x1.0p-53, EPSILON, 1. - EPSILON);
}

// These symbols take precedence over the ones defined in FPMC's version of HERWIG, as this library is loaded first.
extern "C" {
double hwrgen_(int*) { return RandomStream::get().next(); }
double hwrset_(int* seeds) {
  RandomStream::get().seed(seeds[0], seeds[1]);
  return 0.;
}
double hwrget_(int* seeds) {
  std::copy_n(RandomStream::get().seeds(), 2, seeds);
  return 0.;
}
void hwaend_() {}  ///< User-defined HERWIG terminal routine, required by FPMC
}

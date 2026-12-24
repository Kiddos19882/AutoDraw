// T4 reuses T3 verbatim apart from the checked cap expression in run_s5_t4.py.
#include <cstdlib>
#include <stdexcept>
#include <string>

static int phase_cap(int phase) {
    const char *limit = std::getenv("T4_LIMIT"), *reserve = std::getenv("T4_RESERVE");
    if (!limit || !reserve) throw std::invalid_argument("Missing T4 parameters");
    int budget = std::stoi(limit), first = std::stoi(reserve);
    if (std::to_string(budget) != limit || std::to_string(first) != reserve ||
        budget < 2 || budget > 5990 || (first != 0 && first != 1996))
        throw std::invalid_argument("Invalid T4 parameters");
    return phase == 0 && first < budget ? first : budget;
}

#include "t4_runtime.inc"

#include <chrono>
#include <print>
#include <string>
#include <vector>

using Clock = std::chrono::steady_clock;
using std::chrono::milliseconds;

class Stopwatch {
public:
    explicit Stopwatch(const std::string& label)
        : label_{label} {}
    ~Stopwatch() {
        auto ms = (Clock::now() - start_) / milliseconds{1};
        std::println("{}: {} ms", label_, ms);
    }

private:
    std::string label_;
    Clock::time_point start_ = Clock::now();
};

bool contains(const std::vector<int>& list, int wanted) {
    Stopwatch watch{"search"};
    for (int n : list) {
        if (n == wanted) return true;
    }
    return false;
}

int main() {
    std::vector<int> zeros(50'000'000);
    contains(zeros, 0);
    contains(zeros, 7);
}

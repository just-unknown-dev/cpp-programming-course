#include <print>
#include <utility>
#include <vector>

int main() {
    std::vector<int> scores = {95, 80, 72};
    const void* before = scores.data();

    std::vector<int> archive = std::move(scores);
    const void* after = archive.data();

    std::println("before: {}", before);
    std::println("after:  {}", after);
}

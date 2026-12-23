#include <print>
#include <vector>

int main() {
    std::vector<int> scores{
        72, 85, 90, 64, 78};
    std::println("sixth: {}",
                 scores.at(5));
}

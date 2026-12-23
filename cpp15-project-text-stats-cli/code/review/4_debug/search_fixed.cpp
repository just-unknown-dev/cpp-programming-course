#include <print>
#include <vector>

// The index of wanted in a sorted list, or -1.
int find(const std::vector<int>& list, int wanted) {
    int low = 0;
    int high = static_cast<int>(list.size()) - 1;
    while (low <= high) {
        const int middle = low + (high - low) / 2;
        if (list[middle] == wanted) return middle;
        if (list[middle] < wanted) low = middle + 1;
        else high = middle - 1;
    }
    return -1;
}

int main() {
    const std::vector<int> list = {2, 3, 5, 7, 11, 13};
    for (int n : list) std::print("{} ", find(list, n));
    std::println("");
}

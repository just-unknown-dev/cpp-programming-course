#include <print>

void look(int nums[]) {
    std::println("{}", sizeof(nums));
}

int main() {
    int nums[5] = {90, 72, 85, 64, 99};
    std::println("{}", sizeof(nums));
    look(nums);
}

#include <print>
#include <span>

void look(std::span<int> nums) {
    std::println("{}", nums.size());
}

int main() {
    int nums[5] = {90, 72, 85, 64, 99};
    look(nums);
}

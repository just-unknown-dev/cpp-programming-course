#include <print>

class Guest {
public:
    Guest() { ++here_; }
    ~Guest() { --here_; }
    static int here() { return here_; }

private:
    static inline int here_ = 0;
};

int main() {
    std::println("{}", Guest::here());
    Guest ada;
    {
        Guest ben;
        std::println("{}", Guest::here());
    }
    std::println("{}", Guest::here());
}

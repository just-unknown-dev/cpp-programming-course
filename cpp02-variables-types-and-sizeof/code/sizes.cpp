#include <print>

int main() {
    std::println("char      {}", sizeof(char));
    std::println("bool      {}", sizeof(bool));
    std::println("short     {}", sizeof(short));
    std::println("int       {}", sizeof(int));
    std::println("long      {}", sizeof(long));
    std::println("long long {}", sizeof(long long));
    std::println("float     {}", sizeof(float));
    std::println("double    {}", sizeof(double));
}

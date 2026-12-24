#include <type_traits>

static_assert(std::is_same_v<const int&, int const&>);
static_assert(std::is_same_v<const int*, int const*>);

int main() {}

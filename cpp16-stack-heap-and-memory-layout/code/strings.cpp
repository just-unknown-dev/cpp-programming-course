#include <print>
#include <string>
#include <string_view>

void show(std::string_view name, const void* where) {
    std::println("{:<10} {}", name, where);
}

int main() {
    std::string fits = "fifteen letters";
    std::string longer = "sixteen letters!";
    show("fits", &fits);
    show("fits[0]", &fits[0]);
    show("longer", &longer);
    show("longer[0]", &longer[0]);
    std::println("{} bytes, room for {}",
                 sizeof(fits), fits.capacity());
}

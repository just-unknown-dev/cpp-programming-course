#include <iostream>
#include <memory>

int main() {
    std::auto_ptr<int> ada(new int(95));
    std::auto_ptr<int> winner = ada;
    std::cout << "winner: " << *winner << '\n';
    std::cout << "ada: " << ada.get() << '\n';
}

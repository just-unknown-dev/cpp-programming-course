int main() {
    int ada = 40;
    const int& one = ada;
    int* const two = &ada;
    const int* three = &ada;
    int const* four = &ada;
    const int* const five = &ada;

    one = 45;
    *two = 45;
    *three = 45;
    *four = 45;
    *five = 45;
}

int main() {
    int ada = 40;
    int ben = 50;
    int* const two = &ada;
    const int* three = &ada;
    int const* four = &ada;
    const int* const five = &ada;

    two = &ben;
    three = &ben;
    four = &ben;
    five = &ben;
}

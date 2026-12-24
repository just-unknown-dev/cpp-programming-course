int main() {
    int ada = 40;
    int ben = 50;
    int* open = &ada;
    const int* look = &ada;
    int* const fixed = &ada;
    const int* const sealed = &ada;

    *open = 45;
    *look = 45;
    *fixed = 45;
    *sealed = 45;

    open = &ben;
    look = &ben;
    fixed = &ben;
    sealed = &ben;
}

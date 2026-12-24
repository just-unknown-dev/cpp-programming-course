struct Door {
    Door();
    ~Door();
};

void talk();

int visit(bool in_a_hurry) {
    Door door;
    if (in_a_hurry) return 1;
    talk();
    return 2;
}

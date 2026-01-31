#include <assert.h>
#include <limits.h>

unsigned long long int csprng(unsigned long long int prev) {
    return (1103515245 * prev + 12345) % ULLONG_MAX; // function name lies: this is lcg
}

unsigned char read(unsigned char* arr, unsigned long long int seed, int idx) {
    return arr[idx] ^ (unsigned char)csprng(seed + idx);
}

void write(unsigned char* arr, unsigned long long int seed, int idx, unsigned char byte) {
    arr[idx] = byte ^ (unsigned char)csprng(seed + idx);
}

int main(void) {
    unsigned char arr[100];
    unsigned long long int seed = 3748273894;
    write(arr, seed, 0, 123);
    assert(arr[0] != read(arr, seed, 0));
    assert(read(arr, seed, 0) == 123);
    write(arr, seed, 1, 123);
    assert(arr[1] != read(arr, seed, 1));
    assert(read(arr, seed, 1) == 123);
    assert(arr[0] != arr[1]);
    assert(read(arr, seed, 0) == read(arr, seed, 1));
    write(arr, seed, 2, 123);
    assert(arr[2] - arr[1] != arr[1] - arr[0]);
    return 0;
}

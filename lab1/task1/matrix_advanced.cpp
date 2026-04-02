#include <iostream>
#include <sys/time.h>
#include <cmath>

using namespace std;

double get_time() {
    struct timeval tv;
    gettimeofday(&tv, nullptr);
    return tv.tv_sec * 1e6 + tv.tv_usec;
}

const int MAXN = 4096;
double b[MAXN][MAXN];
double a[MAXN];
double sum1[MAXN], sum2[MAXN], sum3[MAXN];
volatile double sink;

void init(int n) {
    for (int i = 0; i < n; i++) {
        a[i] = i;
        for (int j = 0; j < n; j++)
            b[i][j] = i + j;
    }
}

// 平凡算法（列主序）
void naive(int n) {
    for (int i = 0; i < n; i++) {
        sum1[i] = 0.0;
        for (int j = 0; j < n; j++)
            sum1[i] += b[j][i] * a[j];
    }
}

// Cache优化（行主序）
void optimized(int n) {
    for (int i = 0; i < n; i++) sum2[i] = 0.0;
    for (int j = 0; j < n; j++)
        for (int i = 0; i < n; i++)
            sum2[i] += b[j][i] * a[j];
}

// Cache优化 + 内层循环展开4路
void optimized_unroll4(int n) {
    for (int i = 0; i < n; i++) sum3[i] = 0.0;
    for (int j = 0; j < n; j++) {
        double aj = a[j];
        int i;
        for (i = 0; i + 3 < n; i += 4) {
            sum3[i]   += b[j][i]   * aj;
            sum3[i+1] += b[j][i+1] * aj;
            sum3[i+2] += b[j][i+2] * aj;
            sum3[i+3] += b[j][i+3] * aj;
        }
        for (; i < n; i++)
            sum3[i] += b[j][i] * aj;
    }
}

bool verify(double* s1, double* s2, int n) {
    for (int i = 0; i < n; i++)
        if (abs(s1[i] - s2[i]) > 1e-6) return false;
    return true;
}

int main() {
    int sizes[] = {64, 128, 256, 512, 1024, 2048, 4096};
    int num_sizes = sizeof(sizes) / sizeof(sizes[0]);

    cout << "=== Matrix Dot: Cache Opt + Unroll ===" << endl;
    cout << "n\tNaive(ms)\tOpt(ms)\t\tUnroll4(ms)\tOpt/Naive\tUnroll/Naive" << endl;
    cout << string(80, '-') << endl;

    for (int s = 0; s < num_sizes; s++) {
        int n = sizes[s];
        init(n);
        int repeat = max(1, 500 / (n + 1));
        if (n >= 2048) repeat = 1;

        double t_start, t_end;

        naive(n);
        t_start = get_time();
        for (int r = 0; r < repeat; r++) naive(n);
        t_end = get_time();
        double t_naive = (t_end - t_start) / repeat / 1000.0;

        optimized(n);
        t_start = get_time();
        for (int r = 0; r < repeat; r++) optimized(n);
        t_end = get_time();
        double t_opt = (t_end - t_start) / repeat / 1000.0;

        optimized_unroll4(n);
        t_start = get_time();
        for (int r = 0; r < repeat; r++) optimized_unroll4(n);
        t_end = get_time();
        double t_unroll = (t_end - t_start) / repeat / 1000.0;

        bool ok = verify(sum1, sum2, n) && verify(sum1, sum3, n);

        cout << n << "\t"
             << t_naive  << "\t\t"
             << t_opt    << "\t\t"
             << t_unroll << "\t\t"
             << t_naive / t_opt    << "x\t\t"
             << t_naive / t_unroll << "x"
             << (ok ? "" : "  WRONG!") << endl;
    }
    return 0;
}
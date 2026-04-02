#include <iostream>
#include <cstring>
#include <ctime>
#include <sys/time.h>

using namespace std;

// 获取当前时间（微秒）
double get_time() {
    struct timeval tv;
    gettimeofday(&tv, nullptr);
    return tv.tv_sec * 1e6 + tv.tv_usec;
}

const int MAXN = 4096;  
double b[MAXN][MAXN];  
double a[MAXN];          
double sum_naive[MAXN];  
double sum_opt[MAXN];    

// 初始化：A[i][j] = i + j，a[i] = i
void init(int n) {
    for (int i = 0; i < n; i++) {
        a[i] = i;
        for (int j = 0; j < n; j++)
            b[i][j] = i + j;
    }
}

// 平凡算法：逐列访问
void naive(int n) {
    for (int i = 0; i < n; i++) {
        sum_naive[i] = 0.0;
        for (int j = 0; j < n; j++)
            sum_naive[i] += b[j][i] * a[j];  
    }
}

// Cache优化算法：逐行访问
void optimized(int n) {
    for (int i = 0; i < n; i++)
        sum_opt[i] = 0.0;
    for (int j = 0; j < n; j++)
        for (int i = 0; i < n; i++)
            sum_opt[i] += b[j][i] * a[j];   
}

// 验证两种算法结果是否一致
bool verify(int n) {
    for (int i = 0; i < n; i++)
        if (abs(sum_naive[i] - sum_opt[i]) > 1e-6)
            return false;
    return true;
}

int main() {
   
    int sizes[] = {64, 128, 256, 512, 1024, 2048, 4096};
    int num_sizes = sizeof(sizes) / sizeof(sizes[0]);

    cout << "n\tNaive(ms)\tOpt(ms)\t\tSpeedup\t\tCorrect" << endl;
    cout << string(70, '-') << endl;

    for (int s = 0; s < num_sizes; s++) {
        int n = sizes[s];
        init(n);

        //算法计时
        int repeat = max(1, 1000 / (n + 1));  // 小规模多次，大规模少次
        if (n >= 2048) repeat = 1;
        if (n >= 1024) repeat = max(1, repeat / 2);

        double t_start, t_end;

        // 预热
        naive(n);

        t_start = get_time();
        for (int r = 0; r < repeat; r++)
            naive(n);
        t_end = get_time();
        double time_naive = (t_end - t_start) / repeat / 1000.0;  // 转换为ms

        // 算法计时
        optimized(n);  // 预热

        t_start = get_time();
        for (int r = 0; r < repeat; r++)
            optimized(n);
        t_end = get_time();
        double time_opt = (t_end - t_start) / repeat / 1000.0;

        bool correct = verify(n);
        double speedup = time_naive / time_opt;

        cout << n << "\t"
             << time_naive << "\t\t"
             << time_opt << "\t\t"
             << speedup << "x\t\t"
             << (correct ? "Yes" : "NO!") << endl;
    }

    return 0;
}
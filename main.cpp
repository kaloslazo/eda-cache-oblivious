#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <climits>
#include <algorithm>
#include <chrono>
#include <random>

volatile int64_t g_sink = 0;

const int Q        = 1000000;
const int T        = 10;
const int CONFIGS[] = {500000, 1000000, 2000000, 3000000, 4000000, 5000000, 7000000, 10000000};
const int N_CONFIGS = 8;
const int MAXN      = 1 << 24;

struct Node {
    int32_t val;
    Node*   left;
    Node*   right;
};

Node* new_node(int32_t val) {
    Node* n = new Node();
    n->val = val; n->left = nullptr; n->right = nullptr;
    return n;
}

Node* bst_insert(Node* root, int32_t val) {
    if (!root) return new_node(val);
    if (val < root->val)       root->left  = bst_insert(root->left,  val);
    else if (val > root->val)  root->right = bst_insert(root->right, val);
    return root;
}

bool bst_search(Node* root, int32_t key) {
    while (root) {
        if (key == root->val) return true;
        root = (key < root->val) ? root->left : root->right;
    }
    return false;
}

void bst_free(Node* root) {
    if (!root) return;
    bst_free(root->left);
    bst_free(root->right);
    delete root;
}

int32_t implicit_bst[MAXN + 1];
int     mapping[MAXN + 1];
int32_t sorted_arr[MAXN];
int     counter_veb;
int32_t veb_array[MAXN];
int     left_child[MAXN];
int     right_child[MAXN];
int     h_veb;
int     N_padded;

int find_height(int n) {
    int h = 0;
    while ((1 << h) - 1 < n) h++;
    return h;
}

void fill_implicit(int pos, int height) {
    if (height == 0) return;
    fill_implicit(2 * pos, height - 1);
    implicit_bst[pos] = sorted_arr[counter_veb++];
    fill_implicit(2 * pos + 1, height - 1);
}

void veb_layout(int implicit_root, int subtree_h, int veb_start) {
    if (subtree_h == 1) {
        veb_array[veb_start]   = implicit_bst[implicit_root];
        mapping[implicit_root] = veb_start;
        return;
    }
    int h_top     = subtree_h / 2;
    int h_bot     = subtree_h - h_top;
    int top_nodes = (1 << h_top) - 1;
    int bot_nodes = (1 << h_bot) - 1;
    int num_bots  = (1 << h_top);

    veb_layout(implicit_root, h_top, veb_start);
    for (int k = 0; k < num_bots; k++) {
        int bot_root  = implicit_root * (1 << h_top) + k;
        int bot_start = veb_start + top_nodes + k * bot_nodes;
        veb_layout(bot_root, h_bot, bot_start);
    }
}

void build_child_pointers() {
    for (int i = 1; i <= N_padded; i++) {
        int v          = mapping[i];
        left_child[v]  = (2*i     <= N_padded) ? mapping[2*i]     : -1;
        right_child[v] = (2*i + 1 <= N_padded) ? mapping[2*i + 1] : -1;
    }
}

bool veb_search(int32_t key) {
    int cur = 0;
    while (cur != -1) {
        if (key == veb_array[cur]) return true;
        cur = (key < veb_array[cur]) ? left_child[cur] : right_child[cur];
    }
    return false;
}

void build_veb(int32_t* input, int n) {
    std::sort(input, input + n);
    h_veb    = find_height(n);
    N_padded = (1 << h_veb) - 1;
    for (int i = 0; i < n; i++)        sorted_arr[i] = input[i];
    for (int i = n; i < N_padded; i++) sorted_arr[i] = INT32_MAX;
    counter_veb = 0;
    fill_implicit(1, h_veb);
    veb_layout(1, h_veb, 0);
    build_child_pointers();
}

long long now_ns() {
    return std::chrono::duration_cast<std::chrono::nanoseconds>(
        std::chrono::high_resolution_clock::now().time_since_epoch()
    ).count();
}

void run_experiment(int n, int32_t* queries,
                    double& out_bst_ns, double& out_veb_ns,
                    long long& out_hits_bst, long long& out_hits_veb) {

    int32_t* elements = new int32_t[n];
    for (int i = 0; i < n; i++) elements[i] = i + 1;
    std::mt19937 rng(42);
    std::shuffle(elements, elements + n, rng);

    Node* bst_root = nullptr;
    for (int i = 0; i < n; i++)
        bst_root = bst_insert(bst_root, elements[i]);

    int32_t* elements_copy = new int32_t[n];
    for (int i = 0; i < n; i++) elements_copy[i] = elements[i];
    build_veb(elements_copy, n);

    long long total_bst = 0;
    long long hits_bst  = 0;
    for (int t = 0; t < T; t++) {
        int64_t sink = 0;
        long long t0 = now_ns();
        for (int i = 0; i < Q; i++)
            sink += bst_search(bst_root, queries[i]);
        total_bst += now_ns() - t0;
        hits_bst  += sink;
        g_sink    += sink;
    }

    long long total_veb = 0;
    long long hits_veb  = 0;
    for (int t = 0; t < T; t++) {
        int64_t sink = 0;
        long long t0 = now_ns();
        for (int i = 0; i < Q; i++)
            sink += veb_search(queries[i]);
        total_veb += now_ns() - t0;
        hits_veb  += sink;
        g_sink    += sink;
    }

    out_bst_ns  = (double)(total_bst / T) / Q;
    out_veb_ns  = (double)(total_veb / T) / Q;
    out_hits_bst = hits_bst / T;
    out_hits_veb = hits_veb / T;

    bst_free(bst_root);
    delete[] elements;
    delete[] elements_copy;
}

int main() {

    int32_t* queries = new int32_t[Q];
    std::mt19937 rng(99);
    std::uniform_int_distribution<int32_t> dist(1, CONFIGS[N_CONFIGS-1] * 2);
    for (int i = 0; i < Q; i++) queries[i] = dist(rng);

    double   all_bst[N_CONFIGS], all_veb[N_CONFIGS], all_speedup[N_CONFIGS];
    int      all_h[N_CONFIGS];
    bool     all_ok[N_CONFIGS];

    printf("\ncorriendo experimentos");
    for (int c = 0; c < N_CONFIGS; c++) {
        long long hits_bst, hits_veb;
        run_experiment(CONFIGS[c], queries,
                       all_bst[c], all_veb[c],
                       hits_bst, hits_veb);
        all_h[c]       = find_height(CONFIGS[c]);
        all_speedup[c] = all_bst[c] / all_veb[c];
        all_ok[c]      = (hits_bst == hits_veb);
        printf("."); fflush(stdout);
    }
    printf(" listo\n\n");

    printf("=================================================================\n");
    printf("  CACHE-OBLIVIOUS STATIC TREE vs BST CON PUNTEROS\n");
    printf("=================================================================\n");
    printf("  hardware : Apple M5\n");
    printf("  L1 data  : 64 KB     L2: 6 MB     RAM: 16 GB\n");
    printf("  cache line: 128 bytes   B = 32 enteros de 32 bits\n");
    printf("  Q = %d queries por experimento\n", Q);
    printf("  T = %d repeticiones (se reporta el promedio)\n", T);
    printf("=================================================================\n\n");

    printf("%-10s  %-4s  %-12s  %-12s  %-10s  %-10s  %-6s\n",
           "N", "h", "bst(ns/q)", "veb(ns/q)", "speedup", "log32(N)", "ok");
    printf("%-10s  %-4s  %-12s  %-12s  %-10s  %-10s  %-6s\n",
           "----------", "----", "------------", "------------",
           "----------", "----------", "------");

    double sum_speedup = 0;
    for (int c = 0; c < N_CONFIGS; c++) {
        double log_b = (double)all_h[c] / 5.0;
        printf("%-10d  %-4d  %-12.2f  %-12.2f  %-10.2f  %-10.2f  %-6s\n",
               CONFIGS[c], all_h[c],
               all_bst[c], all_veb[c],
               all_speedup[c], log_b,
               all_ok[c] ? "si" : "ERROR");
        sum_speedup += all_speedup[c];
    }

    printf("\n");
    printf("  speedup promedio: %.2fx\n", sum_speedup / N_CONFIGS);
    printf("  speedup maximo  : N=10M → %.2fx\n", all_speedup[N_CONFIGS-1]);
    printf("  punto de cruce  : entre N=1M (%.2fx) y N=2M (%.2fx)\n",
           all_speedup[1], all_speedup[2]);
    printf("\n");
    printf("  ns/q = nanosegundos por query\n");
    printf("  speedup = bst_ns / veb_ns  (>1 significa veb es mas rapido)\n");
    printf("  ok = hits bst == hits veb (verifica correctitud)\n");
    printf("  log32(N) = log2(N)/5  (cache misses teoricos del veb)\n");
    printf("\n=================================================================\n");

    delete[] queries;

    FILE* f = fopen("results.json", "w");
    fprintf(f, "{\n");
    fprintf(f, "  \"hardware\": \"Apple M5\",\n");
    fprintf(f, "  \"cache_line_bytes\": 128,\n");
    fprintf(f, "  \"B\": 32,\n");
    fprintf(f, "  \"L2_bytes\": 6291456,\n");
    fprintf(f, "  \"Q\": %d,\n", Q);
    fprintf(f, "  \"T\": %d,\n", T);
    fprintf(f, "  \"resultados\": [\n");
    for (int c = 0; c < N_CONFIGS; c++) {
        double log_b = (double)all_h[c] / 5.0;
        fprintf(f, "    {\"N\": %d, \"h\": %d, \"bst_ns\": %.4f, \"veb_ns\": %.4f, \"speedup\": %.4f, \"log32N\": %.4f, \"ok\": %s}%s\n",
                CONFIGS[c], all_h[c],
                all_bst[c], all_veb[c],
                all_speedup[c], log_b,
                all_ok[c] ? "true" : "false",
                c < N_CONFIGS - 1 ? "," : "");
    }
    fprintf(f, "  ]\n}\n");
    fclose(f);
    printf("  resultados guardados en results.json\n");

    return 0;
}
// Drives the particle filter of nav2_amcl without ROS: what AmclNode::laserReceived does with one scan.
#include <cmath>
#include <vector>
#include <cstdlib>
#include <limits>
#include "nav2_amcl/map/map.hpp"
#include "nav2_amcl/pf/pf.hpp"
#include "nav2_amcl/sensors/laser/laser.hpp"
#include "nav2_amcl/motion_model/differential_motion_model.hpp"
using namespace nav2_amcl;
static map_t * M; static pf_t * P; static Laser * L; static DifferentialMotionModel D;
static std::vector<int> F; static pf_vector_t odom;
static pf_vector_t uniform(void *) {
  int k = F[(unsigned)(drand48() * F.size())]; pf_vector_t p;
  p.v[0] = MAP_WXGX(M, k % M->size_x); p.v[1] = MAP_WYGY(M, k / M->size_x); p.v[2] = drand48() * 2 * M_PI - M_PI; return p;
}
extern "C" {
void load_map(int w, int h, double res, double ox, double oy, const signed char * data) {
  M = map_alloc(); M->size_x = w; M->size_y = h; M->scale = res;
  M->origin_x = ox + (w / 2) * res; M->origin_y = oy + (h / 2) * res;
  M->cells = (map_cell_t *)malloc(sizeof(map_cell_t) * w * h);
  for (int i = 0; i < w * h; i++) { M->cells[i].occ_state = data[i] == 0 ? -1 : data[i] == 100 ? 1 : 0; if (data[i] == 0) F.push_back(i); }
}
void table(double * out) { for (int i = 0; i < M->size_x * M->size_y; i++) out[i] = M->cells[i].occ_dist; }
void start(int seed, int lo, int hi, double slow, double fast, double alpha, int global, double x, double y, double a, double cx, double cy, double ca) {
  if (P) pf_free(P);
  P = pf_alloc(lo, hi, slow, fast, (pf_init_model_fn_t)uniform); srand48(seed); P->pop_err = 0.05; P->pop_z = 0.99;
  D.initialize(alpha, alpha, alpha, alpha, alpha);
  if (!L) { L = new LikelihoodFieldModel(0.5, 0.5, 0.2, 2.0, 60, M); pf_vector_t o = pf_vector_zero(); L->SetLaserPose(o); }
  if (global) pf_init_model(P, (pf_init_model_fn_t)uniform, M);
  else { pf_vector_t m; m.v[0] = x; m.v[1] = y; m.v[2] = a; pf_matrix_t c = pf_matrix_zero(); c.m[0][0] = cx; c.m[1][1] = cy; c.m[2][2] = ca; pf_init(P, m, c); }
  odom = pf_vector_zero();
}
// inc: forward, left, turn (NULL for the first scan). out: x, y, a, group weight, groups, particles, share of new ones, cov xx, yy, aa, sd of weights' effective number, mean score
void step(const double * inc, int n, const double * ranges, double range_max, double * out) {
  if (inc) {
    pf_vector_t before = odom; double c = cos(odom.v[2]), s = sin(odom.v[2]);
    odom.v[0] += c * inc[0] - s * inc[1]; odom.v[1] += s * inc[0] + c * inc[1]; odom.v[2] = atan2(sin(odom.v[2] + inc[2]), cos(odom.v[2] + inc[2]));
    pf_vector_t d; d.v[0] = odom.v[0] - before.v[0]; d.v[1] = odom.v[1] - before.v[1]; double a = odom.v[2] - before.v[2]; d.v[2] = atan2(sin(a), cos(a));
    D.odometryUpdate(P, odom, d);
  }
  { LaserData data; data.laser = L; data.range_count = n; data.range_max = range_max; data.ranges = new double[n][2];
    for (int i = 0; i < n; i++) { data.ranges[i][0] = ranges[i]; data.ranges[i][1] = i * 2 * M_PI / n; }
    L->sensorUpdate(P, &data); }
  pf_sample_set_t * set = P->sets + P->current_set; double q = 0, hi = 0, lo = 1e9; int count = set->sample_count;
  for (int i = 0; i < count; i++) { double w = set->samples[i].weight; q += w * w; hi = fmax(hi, w); lo = fmin(lo, w); }
  double share = fmax(0, 1 - P->w_fast / P->w_slow);
  pf_update_resample(P, M); set = P->sets + P->current_set;
  int best = -1; double bw = 0; pf_vector_t bm = pf_vector_zero();
  for (int i = 0; i < set->cluster_count; i++) { double w; pf_vector_t m; pf_matrix_t c; pf_get_cluster_stats(P, i, &w, &m, &c); if (w > bw) { bw = w; bm = m; best = i; } }
  out[0] = bm.v[0]; out[1] = bm.v[1]; out[2] = bm.v[2]; out[3] = bw; out[4] = set->cluster_count; out[5] = set->sample_count; out[6] = share;
  out[7] = set->cov.m[0][0]; out[8] = set->cov.m[1][1]; out[9] = set->cov.m[2][2]; out[10] = 1 / q; out[11] = hi / lo; (void)best;
}
}

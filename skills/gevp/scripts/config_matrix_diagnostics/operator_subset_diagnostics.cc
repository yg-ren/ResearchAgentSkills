#include "corr_readers/corr_reader_factory.h"
#include "prep_corrs.h"
#include "linear_algebra.h"
#include "exe/xml.h"

#include <filesystem>
#include <fstream>
#include <limits>
#include <numeric>
#include <sstream>
#include <unordered_set>

namespace fs = std::filesystem;

struct MatrixStats {
  bool eigen_ok = false;
  bool chol_ok = false;
  Eigen::VectorXd eval;
  int nnegative = 0;
  double condition = std::numeric_limits<double>::infinity();
};

struct GevpResult {
  bool ok = false;
  vector<bool> keep;
  evector_matrix_t vectors;
  evalue_vector_t values;
  vector<int> failures;
};

struct Variant {
  string id;
  vector<int> keep;
};

struct PointStats {
  double mean = std::numeric_limits<double>::quiet_NaN();
  double error = std::numeric_limits<double>::quiet_NaN();
  double median = std::numeric_limits<double>::quiet_NaN();
  int negative = 0;
  double overlap = std::numeric_limits<double>::quiet_NaN();
};

static double quantile(vector<double> x, double q) {
  if (x.empty()) return std::numeric_limits<double>::quiet_NaN();
  sort(x.begin(), x.end());
  const double p = q * (x.size() - 1);
  const size_t lo = static_cast<size_t>(floor(p));
  const size_t hi = static_cast<size_t>(ceil(p));
  return x[lo] + (p - lo) * (x[hi] - x[lo]);
}

static MatrixStats matrix_stats(const Eigen::MatrixXd& input) {
  MatrixStats out;
  const Eigen::MatrixXd m = 0.5 * (input + input.transpose());
  Eigen::SelfAdjointEigenSolver<Eigen::MatrixXd> es(m);
  out.eigen_ok = es.info() == Eigen::Success;
  if (out.eigen_ok) {
    out.eval = es.eigenvalues();
    for (Eigen::Index i = 0; i < out.eval.size(); ++i)
      out.nnegative += out.eval(i) < 0.0;
    const double amin = out.eval.cwiseAbs().minCoeff();
    const double amax = out.eval.cwiseAbs().maxCoeff();
    if (amin > 0.0) out.condition = amax / amin;
  }
  Eigen::LLT<Eigen::MatrixXd> llt(m);
  out.chol_ok = llt.info() == Eigen::Success;
  return out;
}

static corr_matrix_t select_operators(const corr_matrix_t& c, const vector<int>& keep) {
  corr_matrix_t out = c;
  const int dim = static_cast<int>(keep.size());
  for (size_t t = 0; t < c.size(); ++t) {
    for (size_t s = 0; s < c[t].size(); ++s) {
      Eigen::MatrixXd m(dim, dim);
      for (int a = 0; a < dim; ++a)
        for (int b = 0; b < dim; ++b)
          m(a,b) = c[t][s](keep[a], keep[b]);
      out[t][s] = m;
    }
  }
  return out;
}

static GevpResult run_gevp(const corr_matrix_t& c, int t0, const gevp_t& control) {
  GevpResult out;
  timeslice_corr_decomp_t d = decompose_corr_matrix(c[t0]);
  string plot;
  analyse_timeslice_corr_decomp(d, control.eigen_cuts, out.keep, plot);
  corr_matrix_t k;
  string type = control.type;
  if (type == "auto") type = d.cholesky ? "chol" : "eigen";
  if (type == "chol") {
    if (!d.cholesky) return out;
    k = construct_eigen_problem_cholesky_decomp(c, d);
  } else {
    if (!d.eigen || !d.eigen_ref_success || count_true(out.keep) == 0) return out;
    k = construct_eigen_problem_eigen_decomp(c, d, out.keep);
  }
  out.failures = solve_eigenvalue_problem(k, t0 + 1, out.vectors, out.values);
  out.ok = true;
  return out;
}

static vector<vector<double>> gevp_values_up(const evalue_vector_t& down) {
  const int lt = down.size(), n = down[0].size(), dim = down[0][0].size();
  vector<vector<double>> up(lt * dim, vector<double>(n));
  for (int t = 0; t < lt; ++t) for (int level = 0; level < dim; ++level) {
    double mean = 0.0;
    for (int s = 0; s < n; ++s) mean += down[t][s](level);
    mean /= n;
    for (int s = 0; s < n; ++s)
      up[t * dim + level][s] = mean - (n - 1.0) * (down[t][s](level) - mean);
  }
  return up;
}

static PointStats point_stats(const GevpResult& g, const vector<vector<double>>& up,
                              int t, int level) {
  PointStats out;
  const int n = g.values[t].size();
  const int dim = g.values[t][0].size();
  vector<double> vals, ovs;
  vals.reserve(n); ovs.reserve(n);
  for (int s = 0; s < n; ++s) {
    const double x = up[t * dim + level][s];
    vals.push_back(x);
    out.negative += x < 0.0;
    if (t > 0 && g.vectors[t][s].cols() > level && g.vectors[t-1][s].cols() > level)
      ovs.push_back(abs(g.vectors[t][s].col(level).dot(g.vectors[t-1][s].col(level))));
  }
  out.mean = accumulate(vals.begin(), vals.end(), 0.0) / n;
  double sq = 0.0;
  for (double x : vals) sq += (x - out.mean) * (x - out.mean);
  out.error = sqrt(sq / (n * max(1, n - 1)));
  out.median = quantile(vals, 0.5);
  out.overlap = quantile(ovs, 0.5);
  return out;
}

static int identify_ground(const GevpResult& g, const vector<vector<double>>& up,
                           int t0, int lt) {
  const int dim = g.values[0][0].size();
  const int begin = max(t0 + 2, 12);
  const int end = min(24, lt - 2);
  int best_level = -1;
  double best_score = numeric_limits<double>::infinity();
  for (int level = 0; level < dim; ++level) {
    vector<double> masses, relerrs;
    int nonpositive = 0, negatives = 0, monotonic = 0;
    double previous = numeric_limits<double>::quiet_NaN();
    for (int t = begin; t <= end; ++t) {
      const PointStats p = point_stats(g, up, t, level);
      negatives += p.negative;
      if (!(p.mean > 0.0) || !isfinite(p.mean)) { ++nonpositive; continue; }
      relerrs.push_back(p.error / p.mean);
      if (isfinite(previous) && p.mean > previous) ++monotonic;
      previous = p.mean;
      const PointStats q = point_stats(g, up, t + 1, level);
      if (q.mean > 0.0 && isfinite(q.mean)) masses.push_back(log(p.mean / q.mean));
    }
    const double m = quantile(masses, 0.5);
    vector<double> mdev;
    for (double x : masses) mdev.push_back(abs(x - m));
    const double mad = quantile(mdev, 0.5);
    const double rel = quantile(relerrs, 0.5);
    double score = 0.0;
    if (masses.size() < static_cast<size_t>(max(3, (end - begin) / 2))) score += 1e9;
    if (!(m > 0.005 && m < 1.5)) score += 1e8;
    score += nonpositive * 1e7 + negatives * 1e3 + monotonic * 50.0;
    score += (isfinite(rel) ? rel : 1e5) * 200.0;
    score += (isfinite(mad) ? mad : 1e5) * 100.0;
    score += isfinite(m) ? m : 1e5;
    if (score < best_score) { best_score = score; best_level = level; }
  }
  return best_level;
}

static vector<Variant> read_manifest(const fs::path& path, int full_dim) {
  ifstream in(path);
  if (!in) throw runtime_error("cannot open subset manifest");
  vector<Variant> out;
  string line;
  getline(in, line);
  while (getline(in, line)) {
    if (line.empty()) continue;
    const size_t tab = line.find('\t');
    if (tab == string::npos) throw runtime_error("manifest must be TSV: id<TAB>keep_indices");
    Variant v; v.id = line.substr(0, tab);
    string token; stringstream ss(line.substr(tab + 1));
    while (getline(ss, token, ',')) if (!token.empty()) v.keep.push_back(stoi(token));
    sort(v.keep.begin(), v.keep.end());
    if (v.keep.size() < 2) throw runtime_error("subset " + v.id + " has fewer than two operators");
    if (adjacent_find(v.keep.begin(), v.keep.end()) != v.keep.end())
      throw runtime_error("subset " + v.id + " repeats an operator");
    for (int x : v.keep) if (x < 0 || x >= full_dim)
      throw runtime_error("subset " + v.id + " has an out-of-range operator");
    out.push_back(v);
  }
  return out;
}

static string join_indices(const vector<int>& xs) {
  ostringstream out;
  for (size_t i = 0; i < xs.size(); ++i) { if (i) out << ';'; out << xs[i]; }
  return out.str();
}

int main(int argc, char** argv) {
  if (argc != 7 && argc != 12) {
    cerr << "usage: operator_subset_diagnostics <twopt.ini.xml> <manifest.tsv> "
            "<t0_min> <t0_max> <t0_ref> <output.csv> "
            "[timeseries.csv cusp_start cusp_end late_start late_end]\n";
    return 2;
  }
  CorrReaderEnv::registerAll();
  const string xml_path = argv[1];
  const fs::path manifest_path = argv[2];
  const int t0_min = stoi(argv[3]), t0_max = stoi(argv[4]), t0_ref = stoi(argv[5]);
  const fs::path output_path = argv[6];
  const bool write_timeseries = argc == 12;
  const fs::path timeseries_path = write_timeseries ? fs::path(argv[7]) : fs::path();
  const int cusp_start_arg = write_timeseries ? stoi(argv[8]) : 15;
  const int cusp_end_arg = write_timeseries ? stoi(argv[9]) : 25;
  const int late_start_arg = write_timeseries ? stoi(argv[10]) : 26;
  const int late_end_arg = write_timeseries ? stoi(argv[11]) : numeric_limits<int>::max();

  XMLReader xml(xml_path);
  twopt_ini_t ini;
  read(xml, "/twopt", ini);
  if (!ini.do_prep) throw runtime_error("twopt XML has no <prep> section");
  raw_corr_matrix_t raw = CorrReaderEnv::get_raw_corr_matrix(ini.corrs_ini);
  vector<complex<double>> phases; vector<double> scales; corr_matrix_t full;
  full_prep(ini.prep_ini, raw, phases, scales, full);
  const int lt = full.size(), n = full[0].size(), full_dim = full[0][0].rows();
  if (t0_min < 0 || t0_max >= lt - 1 || t0_min > t0_max ||
      t0_ref < t0_min || t0_ref > t0_max)
    throw runtime_error("invalid t0 range/reference");
  const int cusp_start = max(0, cusp_start_arg);
  const int cusp_end = min(lt - 1, cusp_end_arg);
  const int late_start = max(0, late_start_arg);
  const int late_end = min(lt - 1, late_end_arg);
  if (cusp_start > cusp_end || late_start > late_end)
    throw runtime_error("invalid cusp/late diagnostic windows");
  const vector<Variant> variants = read_manifest(manifest_path, full_dim);
  fs::create_directories(output_path.parent_path());
  ofstream out(output_path);
  out << "subset_id,keep_indices,dimension,t0,ground_level,kept_modes,gevp_ok,"
         "reference_negative_samples,reference_cholesky_failures,reference_min_eig_median,"
         "reference_min_eig_q05,reference_condition_median,max_ground_negative_samples,"
         "min_adjacent_overlap,max_local_error_amplification,max_effective_mass_jump_sig,"
         "reference_mass,valley_fraction,late_upturn_fraction,plateau_like_points,solve_failures,"
         "max_error_amp_t,max_mass_jump_t,min_overlap_t,cusp_max_error_amp,cusp_max_error_t,"
         "cusp_max_curvature_sig,cusp_max_curvature_t,late_max_error_amp,late_max_error_t,"
         "late_max_curvature_sig,late_max_curvature_t\n";
  ofstream ts;
  if (write_timeseries) {
    fs::create_directories(timeseries_path.parent_path());
    ts.open(timeseries_path);
    ts << "subset_id,keep_indices,dimension,t0,ground_level,t,mean,error,negative_samples,"
          "adjacent_overlap,relative_error,local_error_amplification,effective_mass,"
          "effective_mass_error,mass_jump_sig,normalized_value,normalized_error,curvature_sig,"
          "active_fit_region,cusp_window,late_window\n";
  }

  for (size_t vi = 0; vi < variants.size(); ++vi) {
    const Variant& v = variants[vi];
    cerr << "subset " << (vi + 1) << '/' << variants.size() << " " << v.id << " dim=" << v.keep.size() << '\n';
    const corr_matrix_t c = select_operators(full, v.keep);
    for (int t0 = t0_min; t0 <= t0_max; ++t0) {
      int ref_neg = 0, ref_chol = 0;
      vector<double> ref_min, ref_cond;
      for (int s = 0; s < n; ++s) {
        MatrixStats ms = matrix_stats(c[t0][s]);
        ref_neg += ms.nnegative > 0; ref_chol += !ms.chol_ok;
        if (ms.eigen_ok) ref_min.push_back(ms.eval(0));
        if (isfinite(ms.condition)) ref_cond.push_back(ms.condition);
      }
      GevpResult g = run_gevp(c, t0, ini.fit_t0_ini.gevp_ini);
      if (!g.ok) {
        out << v.id << ',' << join_indices(v.keep) << ',' << v.keep.size() << ',' << t0
            << ",-1,0,0," << ref_neg << ',' << ref_chol << ',' << quantile(ref_min,.5) << ','
            << quantile(ref_min,.05) << ',' << quantile(ref_cond,.5)
            << "," << n << ",0,inf,inf,nan,inf,inf,0," << n
            << ",-1,-1,-1,inf,-1,inf,-1,inf,-1,inf,-1\n";
        continue;
      }
      const auto up = gevp_values_up(g.values);
      const int level = identify_ground(g, up, t0, lt);
      if (level < 0) throw runtime_error("ground identification failed for " + v.id);
      vector<PointStats> pts(lt);
      for (int t = 0; t < lt; ++t) pts[t] = point_stats(g, up, t, level);

      int max_negative = 0, solve_failures = 0, plateau_like = 0;
      int max_amp_t = -1, max_jump_t = -1, min_overlap_t = -1;
      double min_overlap = 1.0, max_amp = 0.0, max_jump = 0.0;
      vector<double> meff, meff_err, mass_pool;
      meff.assign(lt - 1, numeric_limits<double>::quiet_NaN());
      meff_err.assign(lt - 1, numeric_limits<double>::quiet_NaN());
      for (int t = 0; t < lt - 1; ++t) {
        if (pts[t].mean > 0.0 && pts[t+1].mean > 0.0) {
          meff[t] = log(pts[t].mean / pts[t+1].mean);
          meff_err[t] = hypot(pts[t].error / pts[t].mean, pts[t+1].error / pts[t+1].mean);
          if (t >= max(t0 + 2, 12) && t <= 25 && pts[t].error / pts[t].mean < 0.2)
            mass_pool.push_back(meff[t]);
        }
      }
      const double mref = quantile(mass_pool, 0.5);
      vector<double> rel(lt, numeric_limits<double>::quiet_NaN());
      vector<double> amp(lt, numeric_limits<double>::quiet_NaN());
      vector<double> jump(lt, numeric_limits<double>::quiet_NaN());
      vector<double> norm(lt, numeric_limits<double>::quiet_NaN());
      vector<double> norm_err(lt, numeric_limits<double>::quiet_NaN());
      vector<double> curvature(lt, numeric_limits<double>::quiet_NaN());
      for (int t = 0; t < lt; ++t) {
        rel[t] = pts[t].mean != 0.0 ? abs(pts[t].error / pts[t].mean) : 1e9;
        if (isfinite(mref)) {
          const double scale = exp(mref * (t - t0));
          norm[t] = pts[t].mean * scale;
          norm_err[t] = pts[t].error * abs(scale);
        }
        vector<double> neighbors;
        for (int dt : {-2,-1,1,2}) {
          const int q = t + dt;
          if (q >= 0 && q < lt && pts[q].mean != 0.0)
            neighbors.push_back(abs(pts[q].error / pts[q].mean));
        }
        const double base = quantile(neighbors, .5);
        if (base > 0.0 && isfinite(base)) amp[t] = rel[t] / base;
        if (t > 0 && t < lt - 1 && isfinite(meff[t]) && isfinite(meff[t-1])) {
          const double den = hypot(meff_err[t], meff_err[t-1]);
          if (den > 0.0) jump[t] = abs(meff[t] - meff[t-1]) / den;
        }
      }
      for (int t = 1; t < lt - 1; ++t) {
        if (!isfinite(norm[t-1]) || !isfinite(norm[t]) || !isfinite(norm[t+1])) continue;
        const double den = sqrt(norm_err[t-1]*norm_err[t-1] +
                                4.0*norm_err[t]*norm_err[t] + norm_err[t+1]*norm_err[t+1]);
        if (den > 0.0) curvature[t] = abs(norm[t+1] - 2.0*norm[t] + norm[t-1]) / den;
      }
      for (int t = 5; t <= min(30, lt - 1); ++t) {
        max_negative = max(max_negative, pts[t].negative);
        if (t != t0 && t != t0 + 1 && isfinite(pts[t].overlap) && pts[t].overlap < min_overlap) {
          min_overlap = pts[t].overlap;
          min_overlap_t = t;
        }
        solve_failures += g.failures[t];
        if (isfinite(amp[t]) && amp[t] > max_amp) { max_amp = amp[t]; max_amp_t = t; }
        if (isfinite(jump[t]) && jump[t] > max_jump) { max_jump = jump[t]; max_jump_t = t; }
        if (isfinite(mref) && t < lt - 1 && isfinite(meff[t]) && isfinite(meff_err[t]) &&
            abs(meff[t] - mref) <= 2.0 * meff_err[t]) ++plateau_like;
      }

      auto window_max = [&](const vector<double>& x, int a, int b) {
        pair<double,int> best(0.0,-1);
        for (int t = max(0,a); t <= min(b,lt-1); ++t)
          if (isfinite(x[t]) && x[t] > best.first) best = {x[t],t};
        return best;
      };
      const auto cusp_amp = window_max(amp,cusp_start,cusp_end);
      const auto cusp_curve = window_max(curvature,cusp_start,cusp_end);
      const auto late_amp = window_max(amp,late_start,late_end);
      const auto late_curve = window_max(curvature,late_start,late_end);

      auto avg_norm = [&](int a, int b) {
        vector<double> x;
        for (int t = max(0,a); t <= min(b,lt-1); ++t)
          if (pts[t].mean > 0.0 && isfinite(norm[t])) x.push_back(norm[t]);
        return quantile(x,.5);
      };
      const int early0 = max(t0 + 2, 5);
      const double early = avg_norm(early0, min(cusp_start - 1, early0 + 2));
      double middle = numeric_limits<double>::infinity();
      for (int t = max(cusp_start,1); t <= min(cusp_end,lt-2); ++t)
        middle = min(middle, avg_norm(t-1,t+1));
      const double late = avg_norm(late_start,late_end);
      double valley = 0.0, upturn = 0.0;
      if (early > 0.0 && late > 0.0 && middle > 0.0 && isfinite(middle)) {
        valley = max(0.0, min(early,late) - middle) / min(early,late);
        upturn = max(0.0, late - middle) / middle;
      }
      out << v.id << ',' << join_indices(v.keep) << ',' << v.keep.size() << ',' << t0 << ','
          << level << ',' << count_true(g.keep) << ",1," << ref_neg << ',' << ref_chol << ','
          << setprecision(17) << quantile(ref_min,.5) << ',' << quantile(ref_min,.05) << ','
          << quantile(ref_cond,.5) << ',' << max_negative << ',' << min_overlap << ',' << max_amp << ','
          << max_jump << ',' << mref << ',' << valley << ',' << upturn << ',' << plateau_like << ','
          << solve_failures << ',' << max_amp_t << ',' << max_jump_t << ',' << min_overlap_t << ','
          << cusp_amp.first << ',' << cusp_amp.second << ',' << cusp_curve.first << ',' << cusp_curve.second << ','
          << late_amp.first << ',' << late_amp.second << ',' << late_curve.first << ',' << late_curve.second << '\n';
      if (write_timeseries) {
        for (int t = 0; t < lt; ++t) {
          const double mt = t < lt - 1 ? meff[t] : numeric_limits<double>::quiet_NaN();
          const double met = t < lt - 1 ? meff_err[t] : numeric_limits<double>::quiet_NaN();
          ts << v.id << ',' << join_indices(v.keep) << ',' << v.keep.size() << ',' << t0 << ','
             << level << ',' << t << ',' << pts[t].mean << ',' << pts[t].error << ',' << pts[t].negative << ','
             << pts[t].overlap << ',' << rel[t] << ',' << amp[t] << ',' << mt << ',' << met << ','
             << jump[t] << ',' << norm[t] << ',' << norm_err[t] << ',' << curvature[t] << ','
             << (t >= 5 && t <= 30) << ',' << (t >= cusp_start && t <= cusp_end) << ','
             << (t >= late_start && t <= late_end) << '\n';
        }
      }
    }
  }
  return 0;
}

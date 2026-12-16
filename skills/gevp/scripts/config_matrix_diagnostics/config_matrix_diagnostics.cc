#include "corr_readers/corr_reader_factory.h"
#include "prep_corrs.h"
#include "linear_algebra.h"
#include "exe/xml.h"

#include <filesystem>
#include <fstream>
#include <limits>
#include <numeric>
#include <sstream>

namespace fs = std::filesystem;

struct MatrixStats {
  bool eigen_ok = false;
  bool chol_ok = false;
  Eigen::VectorXd eval;
  Eigen::VectorXd min_vec;
  int nnegative = 0;
  double condition = std::numeric_limits<double>::infinity();
};

static MatrixStats matrix_stats(const Eigen::MatrixXd& input) {
  MatrixStats out;
  const Eigen::MatrixXd m = 0.5 * (input + input.transpose());
  Eigen::SelfAdjointEigenSolver<Eigen::MatrixXd> es(m);
  out.eigen_ok = es.info() == Eigen::Success;
  if (out.eigen_ok) {
    out.eval = es.eigenvalues();
    out.min_vec = es.eigenvectors().col(0);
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

static double quantile(std::vector<double> x, double q) {
  if (x.empty()) return std::numeric_limits<double>::quiet_NaN();
  std::sort(x.begin(), x.end());
  const double p = q * (x.size() - 1);
  const size_t lo = static_cast<size_t>(std::floor(p));
  const size_t hi = static_cast<size_t>(std::ceil(p));
  return x[lo] + (p - lo) * (x[hi] - x[lo]);
}

static corr_matrix_t drop_operator(const corr_matrix_t& c, int drop) {
  corr_matrix_t out = c;
  const int dim = c[0][0].rows();
  for (size_t t = 0; t < c.size(); ++t) {
    for (size_t s = 0; s < c[t].size(); ++s) {
      Eigen::MatrixXd m(dim - 1, dim - 1);
      int a2 = 0;
      for (int a = 0; a < dim; ++a) {
        if (a == drop) continue;
        int b2 = 0;
        for (int b = 0; b < dim; ++b) {
          if (b == drop) continue;
          m(a2, b2++) = c[t][s](a, b);
        }
        ++a2;
      }
      out[t][s] = m;
    }
  }
  return out;
}

static raw_corr_matrix_t exclude_configurations(const raw_corr_matrix_t& raw,
                                                const vector<int>& excluded) {
  const int n = raw.ncfgs;
  set<int> ex(excluded.begin(), excluded.end());
  for (int x : ex) if (x < 0 || x >= n) throw runtime_error("excluded configuration out of range");
  vector<int> keep;
  for (int i = 0; i < n; ++i) if (!ex.count(i)) keep.push_back(i);
  const int m = keep.size();
  if (m < 2) throw runtime_error("too few configurations after exclusion");
  raw_corr_matrix_t out = raw;
  out.ncfgs = m;
  out.data.assign(raw.Lt, vector<Eigen::MatrixXcd>(m));
  for (int t = 0; t < raw.Lt; ++t) {
    Eigen::MatrixXcd mean = Eigen::MatrixXcd::Zero(raw.dim, raw.dim);
    for (const auto& x : raw.data[t]) mean += x;
    mean /= n;
    vector<Eigen::MatrixXcd> cfg(n);
    Eigen::MatrixXcd kept_sum = Eigen::MatrixXcd::Zero(raw.dim, raw.dim);
    for (int i = 0; i < n; ++i) {
      const Eigen::MatrixXcd jack_up = mean - (n - 1.0) * (raw.data[t][i] - mean);
      // The EDB ensemble entries are per-configuration measurements.  The
      // reader applies rescaleEnsemDown before nonlinear operations, so its
      // exact inverse recovers the values to subset; no pseudo-value step.
      cfg[i] = jack_up;
      if (!ex.count(i)) kept_sum += cfg[i];
    }
    const Eigen::MatrixXcd kept_mean = kept_sum / m;
    for (int a = 0; a < m; ++a) {
      // ADAT rescaleEnsemDown for jackknife is -1/(M-1).
      out.data[t][a] = kept_mean - (cfg[keep[a]] - kept_mean) / (m - 1.0);
    }
  }
  return out;
}

struct GevpResult {
  bool ok = false;
  vector<bool> keep;
  evector_matrix_t vectors;
  evalue_vector_t values;
  vector<int> failures;
};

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

static Eigen::MatrixXd sample_mean(const timeslice_corr_matrix_t& x) {
  Eigen::MatrixXd m = Eigen::MatrixXd::Zero(x[0].rows(), x[0].cols());
  for (const auto& a : x) m += a;
  return m / static_cast<double>(x.size());
}

static Eigen::MatrixXd pseudo_value(const Eigen::MatrixXd& mean,
                                    const Eigen::MatrixXd& jack, int n) {
  return n * mean - (n - 1.0) * jack;
}

static Eigen::MatrixXd jackknife_up(const Eigen::MatrixXd& mean,
                                    const Eigen::MatrixXd& down, int n) {
  // Exact ADAT ENSEM_JACKKNIFE rescaleFactor(): -(N-1).
  return mean - (n - 1.0) * (down - mean);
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

static string csv_quote(const string& x) {
  string y = "\"";
  for (char c : x) y += c == '\"' ? "\"\"" : string(1, c);
  return y + "\"";
}

int main(int argc, char** argv) {
  if (argc < 3 || argc > 5) {
    cerr << "usage: config_matrix_diagnostics <twopt.ini.xml> <t0> [output_dir] [--controlled=cfg:INDEX,op:INDEX,...]\n";
    return 2;
  }
  CorrReaderEnv::registerAll();
  const string xml_path = argv[1];
  const int t0 = stoi(argv[2]);
  const fs::path outdir = argc >= 4 ? fs::path(argv[3]) : fs::path("diagnostics/t0_" + to_string(t0));
  const string option = argc == 5 ? argv[4] : "";
  const string prefix = "--controlled=";
  if (argc == 5 && (option.rfind(prefix, 0) != 0 || option.size() <= prefix.size())) {
    cerr << "Expected --controlled=cfg:INDEX,op:INDEX,... with zero-based indices\n";
    return 2;
  }
  fs::create_directories(outdir);

  XMLReader xml(xml_path);
  twopt_ini_t ini;
  read(xml, "/twopt", ini);
  if (!ini.do_prep) throw runtime_error("twopt XML has no <prep> section");

  raw_corr_matrix_t raw = CorrReaderEnv::get_raw_corr_matrix(ini.corrs_ini);
  vector<complex<double>> phases;
  vector<double> scales;
  corr_matrix_t c;
  const string prep_log = full_prep(ini.prep_ini, raw, phases, scales, c);
  const int lt = c.size();
  const int n = c[0].size();
  const int dim = c[0][0].rows();
  if (dim < 2 || n < 2) throw runtime_error("need at least two operators and two samples");
  if (t0 < 0 || t0 + 1 >= lt) throw runtime_error("t0 outside valid range");

  vector<Eigen::MatrixXd> means(lt);
  for (int t = 0; t < lt; ++t) means[t] = sample_mean(c[t]);

  ofstream sm(outdir / "sample_matrix.csv");
  ofstream pm(outdir / "pseudo_matrix.csv");
  sm << "t,sample,eigen_ok,cholesky_ok,nnegative,min_eigen,max_eigen,condition,max_abs_element_z";
  pm << "t,configuration,eigen_ok,cholesky_ok,nnegative,min_eigen,max_eigen,condition,max_abs_element_z";
  for (int k = 0; k < dim; ++k) { sm << ",eigen" << k; pm << ",eigen" << k; }
  for (int k = 0; k < dim; ++k) { sm << ",minvec_op" << k; pm << ",minvec_op" << k; }
  sm << '\n'; pm << '\n';

  ofstream me(outdir / "matrix_elements.csv");
  me << "t,index,kind,op_i,op_j,value,center,spread,z\n";

  ofstream ts(outdir / "time_summary.csv");
  ts << "t,negative_samples,failed_cholesky_samples,negative_pseudo_configs,failed_cholesky_pseudo_configs,"
        "sample_min_eig_median,sample_min_eig_q05,sample_condition_median,pseudo_min_eig_median,"
        "pseudo_min_eig_q05,pseudo_condition_median\n";

  for (int t = 0; t < lt; ++t) {
    Eigen::MatrixXd center = means[t];
    Eigen::MatrixXd spread = Eigen::MatrixXd::Zero(dim, dim);
    for (const auto& m : c[t]) spread.array() += (m - center).array().square();
    spread = (spread / max(1, n - 1)).array().sqrt();

    vector<Eigen::MatrixXd> pseudos(n);
    Eigen::MatrixXd pcenter = Eigen::MatrixXd::Zero(dim, dim);
    for (int s = 0; s < n; ++s) {
      const Eigen::MatrixXd jack_up = jackknife_up(center, c[t][s], n);
      pseudos[s] = pseudo_value(center, jack_up, n);
      pcenter += pseudos[s];
    }
    pcenter /= n;
    Eigen::MatrixXd pspread = Eigen::MatrixXd::Zero(dim, dim);
    for (const auto& m : pseudos) pspread.array() += (m - pcenter).array().square();
    pspread = (pspread / max(1, n - 1)).array().sqrt();

    int neg_s = 0, chol_s = 0, neg_p = 0, chol_p = 0;
    vector<double> mine_s, cond_s, mine_p, cond_p;
    for (int kind = 0; kind < 2; ++kind) {
      const auto& mats = kind == 0 ? c[t] : pseudos;
      const auto& ctr = kind == 0 ? center : pcenter;
      const auto& spr = kind == 0 ? spread : pspread;
      ofstream& out = kind == 0 ? sm : pm;
      for (int s = 0; s < n; ++s) {
        MatrixStats st = matrix_stats(mats[s]);
        double maxz = 0.0;
        for (int i = 0; i < dim; ++i) for (int j = i; j < dim; ++j) {
          const double z = spr(i,j) > 0 ? (mats[s](i,j) - ctr(i,j)) / spr(i,j) : 0.0;
          maxz = max(maxz, abs(z));
          me << t << ',' << s << ',' << (kind == 0 ? "jackknife_sample" : "configuration_pseudo")
             << ',' << i << ',' << j << ',' << setprecision(17) << mats[s](i,j) << ','
             << ctr(i,j) << ',' << spr(i,j) << ',' << z << '\n';
        }
        out << t << ',' << s << ',' << st.eigen_ok << ',' << st.chol_ok << ',' << st.nnegative << ',';
        if (st.eigen_ok) out << setprecision(17) << st.eval(0) << ',' << st.eval(st.eval.size()-1);
        else out << "nan,nan";
        out << ',' << st.condition << ',' << maxz;
        for (int k = 0; k < dim; ++k) out << ',' << (st.eigen_ok ? st.eval(k) : numeric_limits<double>::quiet_NaN());
        for (int k = 0; k < dim; ++k) out << ',' << (st.eigen_ok ? st.min_vec(k) : numeric_limits<double>::quiet_NaN());
        out << '\n';
        if (kind == 0) {
          neg_s += st.nnegative > 0; chol_s += !st.chol_ok;
          if (st.eigen_ok) mine_s.push_back(st.eval(0));
          if (isfinite(st.condition)) cond_s.push_back(st.condition);
        } else {
          neg_p += st.nnegative > 0; chol_p += !st.chol_ok;
          if (st.eigen_ok) mine_p.push_back(st.eval(0));
          if (isfinite(st.condition)) cond_p.push_back(st.condition);
        }
      }
    }
    ts << t << ',' << neg_s << ',' << chol_s << ',' << neg_p << ',' << chol_p << ','
       << quantile(mine_s,.5) << ',' << quantile(mine_s,.05) << ',' << quantile(cond_s,.5) << ','
       << quantile(mine_p,.5) << ',' << quantile(mine_p,.05) << ',' << quantile(cond_p,.5) << '\n';
  }

  GevpResult g = run_gevp(c, t0, ini.fit_t0_ini.gevp_ini);
  if (!g.ok) throw runtime_error("GEVP construction failed with XML settings");
  const auto gup = gevp_values_up(g.values);
  ofstream gs(outdir / "gevp_samples.csv");
  gs << "t,sample,level,eigenvalue,eigenvalue_internal_downscaled,negative,adjacent_overlap,solve_failures_at_t\n";
  for (int t = 0; t < lt; ++t) for (int s = 0; s < n; ++s) {
    for (int level = 0; level < g.values[t][s].size(); ++level) {
      double overlap = numeric_limits<double>::quiet_NaN();
      if (t > 0 && g.vectors[t][s].cols() > level && g.vectors[t-1][s].cols() > level)
        overlap = abs(g.vectors[t][s].col(level).dot(g.vectors[t-1][s].col(level)));
      const double internal = g.values[t][s](level);
      const double ev = gup[t * g.values[t][s].size() + level][s];
      gs << t << ',' << s << ',' << level << ',' << setprecision(17) << ev << ',' << internal << ',' << (ev < 0)
         << ',' << overlap << ',' << g.failures[t] << '\n';
    }
  }

  ofstream om(outdir / "overlap_matrix.csv");
  om << "t,sample,level_from,level_to,abs_overlap\n";
  for (int t = 1; t < lt; ++t) for (int s = 0; s < n; ++s) {
    const int d = min(g.vectors[t-1][s].cols(), g.vectors[t][s].cols());
    for (int i = 0; i < d; ++i) for (int j = 0; j < d; ++j)
      om << t << ',' << s << ',' << i << ',' << j << ',' << setprecision(17)
         << abs(g.vectors[t-1][s].col(i).dot(g.vectors[t][s].col(j))) << '\n';
  }
  ofstream gv(outdir / "gevp_vectors.csv");
  gv << "t,sample,operator,level,coefficient\n";
  for (int t = 0; t < lt; ++t) for (int s = 0; s < n; ++s)
    for (int op = 0; op < g.vectors[t][s].rows(); ++op)
      for (int level = 0; level < g.vectors[t][s].cols(); ++level)
        gv << t << ',' << s << ',' << op << ',' << level << ',' << setprecision(17)
           << g.vectors[t][s](op, level) << '\n';

  ofstream lo(outdir / "operator_leave_one_out.csv");
  lo << "dropped_op,operator_name,t,negative_C_samples,failed_cholesky_C_samples,negative_level0_gevp_samples,"
        "level0_median,level0_q05,adjacent_overlap_median\n";
  for (int drop = -1; drop < dim; ++drop) {
    corr_matrix_t sub = drop < 0 ? c : drop_operator(c, drop);
    GevpResult gg = run_gevp(sub, t0, ini.fit_t0_ini.gevp_ini);
    vector<vector<double>> ggup;
    if (gg.ok) ggup = gevp_values_up(gg.values);
    for (int t = 0; t < lt; ++t) {
      int negc = 0, failc = 0, negg = 0;
      vector<double> vals, overlaps;
      for (int s = 0; s < n; ++s) {
        MatrixStats st = matrix_stats(sub[t][s]); negc += st.nnegative > 0; failc += !st.chol_ok;
        if (gg.ok && gg.values[t][s].size()) {
          const double x = ggup[t * gg.values[t][s].size()][s]; vals.push_back(x); negg += x < 0;
          if (t > 0) overlaps.push_back(abs(gg.vectors[t][s].col(0).dot(gg.vectors[t-1][s].col(0))));
        }
      }
      lo << drop << ',' << csv_quote(drop < 0 ? "none" : raw.op_list[drop]) << ',' << t << ',' << negc << ','
         << failc << ',' << negg << ',' << quantile(vals,.5) << ',' << quantile(vals,.05) << ','
         << quantile(overlaps,.5) << '\n';
    }
  }

  ofstream summary(outdir / "summary.txt");
  summary << "TWOPT per-configuration matrix diagnostics\n"
          << "xml=" << fs::absolute(xml_path) << "\n"
          << "t0=" << t0 << " Lt=" << lt << " dim=" << dim << " jackknife_samples=" << n << "\n"
          << "GEVP type=" << ini.fit_t0_ini.gevp_ini.type << " kept_modes=" << count_true(g.keep) << "\n\n"
          << "Normalization:\n"
          << "  sample_matrix.csv records the down-scaled Ensem matrices used internally by TWOPT.\n"
          << "  gevp_samples.csv eigenvalue is rescaled-up exactly as pc.jack; its internal value is also retained.\n"
          << "  configuration pseudo-values are reconstructed only after rescaling matrix samples up.\n\n"
          << "Interpretation warning:\n"
          << "  sample k is the delete-configuration-k jackknife estimate. A bad sample k does not by itself\n"
          << "  mean configuration k is bad; it may mean configuration k was stabilizing the full estimate.\n"
          << "  Use configuration_pseudo rows to identify raw-configuration candidates, then require raw Cij\n"
          << "  and leave-one-out consistency before excluding anything.\n\n"
          << "Preprocessing log:\n" << prep_log << '\n';

  if (!option.empty()) {
    struct Variant { string name; vector<int> configs; int drop = -1; };
    vector<Variant> variants = {{"baseline", {}, -1}};
    istringstream input(option.substr(prefix.size()));
    string token;
    set<string> seen;
    while (getline(input, token, ',')) {
      const auto pos = token.find(':');
      const string idx = token.substr(pos + 1);
      if (pos == string::npos || idx.empty() || idx.find_first_not_of("0123456789") != string::npos)
        throw runtime_error("invalid variant: " + token);
      const int i = stoi(idx);
      const string kind = token.substr(0, pos);
      if (!seen.insert(kind + to_string(i)).second) throw runtime_error("duplicate variant");
      if (kind == "cfg" && i < raw.ncfgs && raw.ncfgs > 2)
        variants.push_back({"exclude_cfg" + to_string(i), {i}, -1});
      else if (kind == "op" && i < dim && dim > 1)
        variants.push_back({"drop_op" + to_string(i), {}, i});
      else throw runtime_error("unknown or out-of-range variant: " + token);
    }
    ofstream cc(outdir / "controlled_comparison.csv");
    cc << "variant,nconfigs,dropped_op,t,level0_mean,level0_jackknife_error,negative_level0_samples,"
          "median_adjacent_overlap,negative_C_internal_samples,median_C_condition\n";
    for (const auto& variant : variants) {
      raw_corr_matrix_t rr = variant.configs.empty() ? raw : exclude_configurations(raw, variant.configs);
      vector<complex<double>> pp; vector<double> ss; corr_matrix_t vc;
      full_prep(ini.prep_ini, rr, pp, ss, vc);
      if (variant.drop >= 0) vc = drop_operator(vc, variant.drop);
      GevpResult vg = run_gevp(vc, t0, ini.fit_t0_ini.gevp_ini);
      if (!vg.ok) { cerr << "controlled comparison failed: " << variant.name << '\n'; continue; }
      auto vu = gevp_values_up(vg.values);
      const int vn = vc[0].size();
      for (int t = 0; t < static_cast<int>(vc.size()); ++t) {
        vector<double> vals, ovs, conds; int neg = 0, negc = 0;
        const int vdim = vg.values[t][0].size();
        for (int s = 0; s < vn; ++s) {
          const double x = vu[t * vdim][s]; vals.push_back(x); neg += x < 0;
          if (t > 0) ovs.push_back(abs(vg.vectors[t][s].col(0).dot(vg.vectors[t-1][s].col(0))));
          MatrixStats mst = matrix_stats(vc[t][s]); negc += mst.nnegative > 0;
          if (isfinite(mst.condition)) conds.push_back(mst.condition);
        }
        const double mean = accumulate(vals.begin(), vals.end(), 0.0) / vn;
        double sq = 0.; for (double x : vals) sq += (x-mean)*(x-mean);
        const double err = sqrt(sq / (vn * max(1, vn-1)));
        cc << variant.name << ',' << vn << ',' << variant.drop << ',' << t << ',' << setprecision(17)
           << mean << ',' << err << ',' << neg << ',' << quantile(ovs,.5) << ',' << negc << ','
           << quantile(conds,.5) << '\n';
      }
    }
  }
  cout << "Wrote diagnostics to " << fs::absolute(outdir) << "\n";
  return 0;
}

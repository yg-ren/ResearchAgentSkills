import numpy as np
import os
import os.path
import sys
from matplotlib import pyplot as plt


###############################################################################
#   JPAC color style
###############################################################################

jlab_red    = "#C0272D"
jlab_orange = "#F96600"
jlab_blue   = "#2F7A79"
jlab_green  = "#417D0A"
jlab_purple = "#800080"
jlab_gray   = "#8D8D8D"
jlab_dbl    = "#00559C"

jlab_color_around = [
    jlab_red, jlab_orange, jlab_blue, jlab_green, jlab_purple, jlab_gray,
    jlab_dbl, jlab_gray, jlab_purple, jlab_green, jlab_blue, jlab_orange,
    jlab_red
]

color_best = [
    "black", "gold", "pink", "blue", "red", "green", "orange", "purple",
    "gray", "brown", "cyan", "magenta"
]

best_max_number = 10

markerlist = [
    "o", "s", "p", "v", "^", "<", ">",
    "o", "s", "p", "v", "^", "<", ">",
    "o", "s", "p", "v", "^", "<", ">",
    "o", "s", "p", "v", "^", "<", ">",
    "o", "s", "p", "v", "^", "<", ">"
]


##------------------------------------------------------------------------------------------------------------------------------
## Main inputs for comparison
##------------------------------------------------------------------------------------------------------------------------------

print(len(sys.argv))

if len(sys.argv) < 6:
    print(
        "Usage:\n"
        "  python3 base_comp.py t0_min t0_max max_levels_to_compare "
        "sig_number_for_clustering max_error_accepted_for_levels "
        "[recon_chisq_control] [bases_to_compare]\n\n"
        "Required inputs:\n"
        "  t0_min                         first t0 included\n"
        "  t0_max                         last t0 included\n"
        "  max_levels_to_compare          number of low-energy levels to compare\n"
        "  sig_number_for_clustering      MAD-clustering threshold\n"
        "  max_error_accepted_for_levels  max relative error accepted for a level\n\n"
        "Optional inputs:\n"
        "  recon_chisq_control            candidates with recon_chisq above this are excluded from ranking\n"
        "                                 default: 1.e16\n"
        "  bases_to_compare               comma-separated list, e.g. all/,ws_all/\n"
        "                                 default: all subdirectories except diagnostics/ and plots/\n\n"
        "Examples:\n"
        "  python3 $GEVP_TOOLS/scan/base_comp.py 8 12 2 10 0.1\n"
        "  python3 $GEVP_TOOLS/scan/base_comp.py 8 12 2 10 0.1 100\n"
        "  python3 $GEVP_TOOLS/scan/base_comp.py 8 12 2 10 0.1 100 all/,ws_all/\n"
        "  python3 $GEVP_TOOLS/scan/base_comp.py 8 12 2 10 0.1 100 all/\n"
    )
    sys.exit(1)

t0_min = int(sys.argv[1])
t0_max = int(sys.argv[2])
level_max = int(sys.argv[3])
sig_cluster = float(sys.argv[4])
error_max = float(sys.argv[5])

if len(sys.argv) >= 7:
    recon_control = float(sys.argv[6])
else:
    recon_control = 1.e16


##------------------------------------------------------------------------------------------------------------------------------
## Extract names of different bases
##------------------------------------------------------------------------------------------------------------------------------

if os.path.lexists("plots"):
    sys.exit("Choose a fresh working directory or move the previous plots directory first.")

if len(sys.argv) == 8:
    abase = sys.argv[7].split(",")
else:
    command = "ls -d */ | grep -v diagnostics | grep -v plots"
    abase = os.popen(command).read().strip().split("\n")

abase = [b for b in abase if b.strip() != ""]

print(abase)

if len(abase) == 0:
    print("\nERROR: No bases were found.\n")
    sys.exit(1)

if len(abase) == 1:
    print("\nMode: single-basis t0 comparison")
    print("Basis: {}\n".format(abase[0]))
else:
    print("\nMode: basis+t0 comparison")
    print("Bases: {}\n".format(",".join(abase)))

n_t0 = t0_max + 1 - t0_min
n_rep = len(abase) * n_t0


##------------------------------------------------------------------------------------------------------------------------------
## Helper functions
##------------------------------------------------------------------------------------------------------------------------------

def is_valid_vals(vals_ordered):
    vals_arr = np.array(vals_ordered, dtype=float)

    if vals_arr.shape != (level_max, 2):
        return False

    return (
        np.all(np.isfinite(vals_arr))
        and np.all(vals_arr[:, 0] < 1e10)
        and np.all(vals_arr[:, 1] < 1e10)
        and np.all(vals_arr[:, 1] > 0)
    )


def safe_MAD_den(center_MAD):
    center_MAD_arr = np.array(center_MAD, dtype=float)
    center_MAD_arr[center_MAD_arr == 0] = 1e-16
    return center_MAD_arr


def read_mass_file(path):
    """
    Reads m.model_avg.jack using the original column convention first.

    The original code used:
        line.split('\\n')[0].split(' ')[2]

    This matters because some jack files may contain repeated spaces, so the
    desired value may appear at index 2 only when splitting literally on ' ',
    not when using split().
    """
    mass = []

    with open(path) as f:
        next(f)

        for line in f:
            line = line.rstrip("\n")

            if line.strip() == "":
                continue

            cols_old = line.split(" ")

            # First try the original convention.
            if len(cols_old) > 2:
                try:
                    mass.append(float(cols_old[2]))
                    continue
                except ValueError:
                    pass

            # Fallback: try the last numerical field.
            cols = line.split()

            for col in reversed(cols):
                try:
                    mass.append(float(col))
                    break
                except ValueError:
                    continue

    return mass


def read_fit_error_from_log(log_path):
    """
    Reads the hard-coded GEVP log format:
      ... m= ... +/- err(...)
    from the last line.
    """
    with open(log_path) as f:
        lines = f.read().splitlines()

    last_line = lines[-1].split(" m=")[1].split("+/-")[1].split("(")[0]
    return float(last_line)


def read_recon_chisq(log_recon_path):
    """
    Reads the last recon_chisq value from the t0 log.
    Keeps the old grep/cut logic, but avoids crashing if several lines appear.
    """
    command = 'cat {} | grep recon_chisq | cut -d "=" -f 2'.format(log_recon_path)
    recon_lines = os.popen(command).read().strip().splitlines()

    if len(recon_lines) == 0:
        return 1e16

    return float(recon_lines[-1])


##------------------------------------------------------------------------------------------------------------------------------
## Robust median helper
##------------------------------------------------------------------------------------------------------------------------------

def MAD_median(input_list, sig_cluster):
    list_temp = np.array(input_list.copy(), dtype=float)

    for rep in range(n_rep):
        median = np.median(list_temp)
        MAD = np.median(np.abs(list_temp - median))

        final_list = []
        for i in range(len(list_temp)):
            if abs(list_temp[i] - median) <= sig_cluster * MAD:
                final_list.append(list_temp[i])

        if len(final_list) == 0:
            break

        list_temp = np.array(final_list, dtype=float)

    return np.median(list_temp)


##------------------------------------------------------------------------------------------------------------------------------
## Extract energies and errors
##------------------------------------------------------------------------------------------------------------------------------

mass_list = []
mass_recon = []

for base in range(len(abase)):
    print("base is = {}".format(abase[base]))

    vals_base = []
    mass_base = []
    valid_t0_base_list = []

    for tnot in range(t0_min, t0_max + 1):
        print("t0 = {}".format(tnot))

        vals_t0_base = []
        mass_t0_base = []
        valid_t0_base = True

        for nlevel in range(level_max):
            print("energy level= {}".format(nlevel))

            path = "{}out/t0_{}/prin_corrs/ord{}/m.model_avg.jack".format(
                abase[base], tnot, nlevel
            )
            log_path = "{}out/t0_{}/prin_corrs/ord{}/log".format(
                abase[base], tnot, nlevel
            )

            if os.path.exists(path):
                mass = read_mass_file(path)

                if len(mass) > 0:
                    me = np.mean(mass)
                else:
                    me = 1e16
                    valid_t0_base = False
            else:
                me = 1e16
                valid_t0_base = False

            if os.path.exists(log_path):
                try:
                    err = read_fit_error_from_log(log_path)
                except Exception:
                    err = 1e16
                    valid_t0_base = False
            else:
                err = 1e16
                valid_t0_base = False

            if (
                not np.isfinite(me)
                or not np.isfinite(err)
                or err <= 0
                or me >= 1e10
                or err >= 1e10
            ):
                valid_t0_base = False

            print(me, err)

            vals_t0_base.append([me, err])
            mass_t0_base.append(me)

        vals_base.append(vals_t0_base)
        mass_base.append(mass_t0_base)
        valid_t0_base_list.append(valid_t0_base)

    if not any(valid_t0_base_list):
        print("\nERROR:")
        print(
            "Basis '{}' does not contain all requested {} levels for any t0 in [{}, {}].".format(
                abase[base], level_max, t0_min, t0_max
            )
        )
        print(
            "This basis cannot be compared safely, because incomplete level sets cannot be reliably reordered here."
        )
        print("Either reduce max_levels_to_compare or fix the failed fits for this basis.\n")
        sys.exit(1)

    mass_base_arr = np.array(mass_base, dtype=float)
    valid_mass_base_arr = mass_base_arr[np.array(valid_t0_base_list)]

    median_order = []
    median_orig = []

    for nlevel in range(level_max):
        median_order.append(MAD_median(valid_mass_base_arr[:, nlevel], sig_cluster))
        median_orig.append(np.median(valid_mass_base_arr[:, nlevel]))

    order = list(np.argsort(median_order))

    print("Order is =", order)
    print("MAD median ordered is ={}".format(np.array(median_order)[order]))
    print("Orig median ordered is ={}".format(np.array(median_orig)[order]))

    for tnot in range(t0_min, t0_max + 1):
        log_recon_path = "{}out/t0_{}/log".format(abase[base], tnot)

        if os.path.exists(log_recon_path):
            try:
                recon = read_recon_chisq(log_recon_path)
            except Exception:
                recon = 1e16

            print("Recon chisq is={}".format(recon))
        else:
            recon = 1e16

        vals_ordered = list(np.array(vals_base[tnot - t0_min], dtype=float)[order])
        valid_t0_base = valid_t0_base_list[tnot - t0_min] and is_valid_vals(vals_ordered)

        print(vals_ordered)

        # Entry format:
        # [t0, base_index, recon_chisq, order, vals_ordered, valid_t0_base]
        mass_list.append([tnot, base, recon, order, vals_ordered, valid_t0_base])

        if recon < recon_control and valid_t0_base:
            mass_recon.append([tnot, base, recon, order, vals_ordered, valid_t0_base])


print("Mass list is here")
print(mass_list)


##------------------------------------------------------------------------------------------------------------------------------
## Trim list of energies to remove outliers after clustering
##------------------------------------------------------------------------------------------------------------------------------

def trimmed(input_list):
    clustering = n_rep
    final_list_levels = []

    for elevel in range(level_max):
        m_list = []
        m_err = []

        for elem in range(len(input_list)):
            if input_list[elem][2] < recon_control:
                m_list.append(input_list[elem][4][elevel][0])
                m_err.append(input_list[elem][4][elevel][1])

        weights_list = np.ones(len(m_list))
        cluster_list = np.array(m_list, dtype=float)

        for k in range(clustering):
            median = np.median(cluster_list)
            MAD = np.median(np.abs(cluster_list - median))

            final_list = []
            final_weights_list = []

            for i in range(len(cluster_list)):
                if abs(cluster_list[i] - median) <= sig_cluster * MAD:
                    final_list.append(cluster_list[i])
                    final_weights_list.append(weights_list[i])

            if len(final_list) == 0:
                break

            cluster_list = np.array(final_list, dtype=float)
            weights_list = np.array(final_weights_list, dtype=float)

        final_list_levels.append(cluster_list)

    return final_list_levels


##------------------------------------------------------------------------------------------------------------------------------
## Obtain centers for every energy level after removing outliers
##------------------------------------------------------------------------------------------------------------------------------

def centers(input_list):
    clustering = n_rep
    median_list = []
    MAD_list = []

    if len(input_list) == 0:
        print("\nERROR:")
        print("centers() received an empty input list.")
        print("No valid basis/t0 candidates are available for comparison.\n")
        sys.exit(1)

    for elevel in range(level_max):
        m_list = []
        m_err = []

        for elem in range(len(input_list)):
            if input_list[elem][2] < recon_control:
                m_list.append(input_list[elem][4][elevel][0])
                m_err.append(input_list[elem][4][elevel][1])

        if len(m_list) == 0:
            print("\nERROR:")
            print("No valid masses found for energy level {}.".format(elevel))
            print("Check failed fits, requested number of levels, or recon_control.\n")
            sys.exit(1)

        weights_list = np.ones(len(m_list))
        cluster_list = np.array(m_list, dtype=float)

        for k in range(clustering):
            median = np.median(cluster_list)
            MAD = np.median(np.abs(cluster_list - median))

            final_list = []
            final_weights_list = []

            for i in range(len(cluster_list)):
                if abs(cluster_list[i] - median) <= sig_cluster * MAD:
                    final_list.append(cluster_list[i])
                    final_weights_list.append(weights_list[i])

            if len(final_list) == 0:
                break

            cluster_list = np.array(final_list, dtype=float)
            weights_list = np.array(final_weights_list, dtype=float)

        cluster_array = np.array(cluster_list, dtype=float)
        final_median = np.median(cluster_array)
        final_MAD = np.median(np.abs(cluster_array - final_median))

        median_list.append(final_median)
        MAD_list.append(final_MAD)

    return median_list, MAD_list


##------------------------------------------------------------------------------------------------------------------------------
## Obtain distances to centers, in terms of individual fit errors, squared
##
## Important:
##   The MAD threshold is used only to define robust centers/MADs and to flag
##   candidates. The final stat-weighted distance is always computed with the
##   original fit errors.
##------------------------------------------------------------------------------------------------------------------------------

def distances(input_list, sig_cluster):
    distance = []
    max_distance_to_MAD = []

    center_list, center_MAD = centers(input_list)
    center_list = np.array(center_list, dtype=float)
    center_MAD_den = safe_MAD_den(center_MAD)

    for elem in range(len(input_list)):
        vals_arr = np.array(input_list[elem][4], dtype=float)
        masses = vals_arr[:, 0]
        errors = vals_arr[:, 1]

        distance_to_MAD = np.abs((masses - center_list) / center_MAD_den)

        max_rel_err = max(errors / masses)
        max_MAD = max(distance_to_MAD)

        if max_rel_err > error_max or max_MAD > sig_cluster:
            print("Flagged candidate:")
            print("  t0 =", input_list[elem][0])
            print("  base =", abase[input_list[elem][1]])
            print("  relative errors =", errors / masses)
            print("  max MAD distance =", max_MAD)
            print("  stat distance computed with original fit errors")

        distance.append(np.sum((masses - center_list) ** 2 / errors ** 2))
        max_distance_to_MAD.append(max_MAD)

    return distance, max_distance_to_MAD


##------------------------------------------------------------------------------------------------------------------------------
## Rank candidates
##------------------------------------------------------------------------------------------------------------------------------

if len(mass_recon) == 0:
    print("\nERROR:")
    print("No valid basis/t0 candidates survived the level-completeness and recon_chisq cuts.")
    print("Check failed fits, requested number of levels, or recon_control.\n")
    sys.exit(1)

if len(mass_recon) == 1:
    print("\nWARNING:")
    print("Only one valid candidate survived. Ranking is trivial and MAD distances may not be meaningful.\n")


d_list, dummy = distances(mass_recon, sig_cluster)

# Explicit key avoids NumPy-array comparison if two distances are equal.
mass_ordered = [x for _, x in sorted(zip(d_list, mass_recon), key=lambda pair: pair[0])]

if len(mass_ordered) == 0:
    print("\nERROR:")
    print("No valid basis/t0 candidates survived the level-completeness and recon_chisq cuts.")
    print("Check failed fits, requested number of levels, or recon_control.\n")
    sys.exit(1)

n_best = min(best_max_number, len(mass_ordered))

d_list_ordered, d_MAD = distances(mass_ordered, sig_cluster)

print("Here is ordered list\n\n")
print(mass_ordered)

os.makedirs("plots")


##------------------------------------------------------------------------------------------------------------------------------
## Plot all levels together
##------------------------------------------------------------------------------------------------------------------------------

fig = plt.figure(figsize=(16, 9))

center, center_MAD = centers(mass_recon)
center = np.array(center, dtype=float)
center_MAD = np.array(center_MAD, dtype=float)
center_MAD_den = safe_MAD_den(center_MAD)

data_t = np.linspace(t0_min - 1, t0_max + 1, 10000)

disp = 0.2
if len(abase) > 1:
    inter = 2 * disp / (len(abase) - 1)
else:
    inter = 0

t0_range = t0_max - t0_min + 1

for base in range(len(abase)):
    for tnot in range(t0_range):
        index = base * t0_range + tnot

        if not mass_list[index][5]:
            continue

        data_E = np.array(mass_list[index][4], dtype=float)[:, 0]
        data_E_err = np.array(mass_list[index][4], dtype=float)[:, 1]
        data_x = np.repeat(tnot, len(data_E)) - disp + inter * base + t0_min

        for k in range(level_max):
            if data_E_err[k] > data_E[k] / 10.:
                err = 0
            else:
                err = data_E_err[k]

            recon_this_one = mass_list[index][2]
            distance = abs(data_E[k] - center[k])
            sd = center_MAD_den[k]

            print("Recon is = {}".format(recon_this_one))
            print(recon_control)
            print("Distance is = {}".format(distance / sd))
            print(sig_cluster)

            if recon_this_one > recon_control and distance / sd > sig_cluster:
                print("Double")
                alpha_plot = 0.1
            elif recon_this_one > recon_control or distance / sd > sig_cluster:
                print("Single")
                alpha_plot = 0.5
            else:
                alpha_plot = 1

            plt.errorbar(
                data_x[k],
                data_E[k],
                err,
                fmt=markerlist[base % len(markerlist)],
                alpha=alpha_plot,
                color=jlab_color_around[k % len(jlab_color_around)],
            )

for k in range(level_max):
    center_line = np.zeros(len(data_t)) + center[k]
    plt.plot(
        data_t,
        center_line,
        color=jlab_color_around[k % len(jlab_color_around)],
        linestyle="dashed",
        linewidth=2.,
        dashes=(7, 3),
    )

for i in range(n_best):
    best_t = mass_ordered[i][0]
    best_base = mass_ordered[i][1]
    x_best = np.repeat(best_t, 10000) - disp + inter * best_base
    y_best = np.linspace(0, 10, 10000)
    plt.plot(
        x_best,
        y_best,
        linestyle="dashed",
        linewidth=2.,
        dashes=(7, 3),
        color=color_best[i % len(color_best)],
    )

margin = (max(center) - min(center)) / 3

range_min = min(center) - max(margin, 10 * center_MAD[np.argmin(center)])
range_max = max(center) + max(margin, 10 * center_MAD[np.argmax(center)])

if range_min == range_max:
    best_errs = np.array(mass_ordered[0][4], dtype=float)[:, 1]
    fallback_scale = max(np.max(best_errs), abs(center[0]) * 1e-6, 1e-8)
    range_min = center[0] - 10 * fallback_scale
    range_max = center[0] + 10 * fallback_scale

plt.xlim(t0_min - 1, t0_max + 1)
plt.ylim(range_min, range_max)

plt.ylabel("E", rotation=90, fontsize=34)
plt.xlabel("$t_0$", fontsize=34)

plt.yticks(fontsize=18)
plt.xticks(fontsize=18)

plt.savefig("plots/base_comp_all_levels.pdf")


##------------------------------------------------------------------------------------------------------------------------------
## Plot individual levels
##------------------------------------------------------------------------------------------------------------------------------

data_t = np.linspace(t0_min - 1, t0_max + 1, 10000)
disp = 0.2

if len(abase) > 1:
    inter = 2 * disp / (len(abase) - 1)
else:
    inter = 0

for k in range(level_max):
    fig = plt.figure(figsize=(16, 9))

    t0_range = t0_max - t0_min + 1

    for base in range(len(abase)):
        for tnot in range(t0_range):
            index = base * t0_range + tnot

            if not mass_list[index][5]:
                continue

            data_E = np.array(mass_list[index][4], dtype=float)[:, 0]
            data_E_err = np.array(mass_list[index][4], dtype=float)[:, 1]
            data_x = np.repeat(tnot, len(data_E)) - disp + inter * base + t0_min

            if data_E_err[k] > data_E[k] / 10.:
                err = 0
            else:
                err = data_E_err[k]

            recon_this_one = mass_list[index][2]
            distance = abs(data_E[k] - center[k])
            sd = center_MAD_den[k]

            if recon_this_one > recon_control and distance > sig_cluster * sd:
                alpha_plot = 0.1
            elif recon_this_one > recon_control or distance > sig_cluster * sd:
                alpha_plot = 0.5
            else:
                alpha_plot = 1.

            plt.errorbar(
                data_x[k],
                data_E[k],
                err,
                fmt=markerlist[base % len(markerlist)],
                alpha=alpha_plot,
                color=jlab_color_around[k % len(jlab_color_around)],
            )

    center_line = np.zeros(len(data_t)) + center[k]
    plt.plot(
        data_t,
        center_line,
        color=jlab_color_around[k % len(jlab_color_around)],
        linestyle="dashed",
        linewidth=2.,
        dashes=(7, 3),
    )

    for i in range(n_best):
        best_t = mass_ordered[i][0]
        best_base = mass_ordered[i][1]

        x_best = best_t - disp + inter * best_base

        data_E_best = np.array(mass_ordered[i][4], dtype=float)[:, 0]
        data_E_err_best = np.array(mass_ordered[i][4], dtype=float)[:, 1]

        plt.errorbar(
            x_best,
            data_E_best[k],
            data_E_err_best[k],
            fmt=markerlist[best_base % len(markerlist)],
            alpha=0.8,
            color=color_best[i % len(color_best)],
        )

    best_err_for_level = np.array(mass_ordered[0][4], dtype=float)[:, 1][k]
    range_scale = max(best_err_for_level, center_MAD[k])

    if range_scale == 0:
        range_scale = max(abs(center[k]) * 1e-6, 1e-8)

    range_min = center[k] - 3 * range_scale
    range_max = center[k] + 3 * range_scale

    plt.xlim(t0_min - 1, t0_max + 1)
    plt.ylim(range_min, range_max)

    plt.ylabel("E", rotation=90, fontsize=34)
    plt.xlabel("$t_0$", fontsize=34)

    plt.yticks(fontsize=18)
    plt.xticks(fontsize=18)

    plt.savefig("plots/base_comp_level_{}.pdf".format(k))


##------------------------------------------------------------------------------------------------------------------------------
## Print best candidates
##------------------------------------------------------------------------------------------------------------------------------

def find_order(input_list, t0, base):
    for i in range(len(input_list)):
        if input_list[i][0] == t0 and input_list[i][1] == base:
            return input_list[i][3]

    return None


a = os.getcwd().split("/")[-1].split("_")

try:
    vol = os.getcwd().split("/")[-5].split("_")[1]
except Exception:
    vol = "VOL"

path = os.getcwd()

for i in range(n_best - 1, -1, -1):
    best_t = mass_ordered[i][0]
    best_base = mass_ordered[i][1]

    mass_err_best = []

    for nlevel in range(level_max):
        log_path = "{}/{}out/t0_{}/prin_corrs/ord{}/log".format(
            path, abase[best_base], best_t, mass_ordered[i][3][nlevel]
        )

        with open(log_path) as f:
            lines = f.read().splitlines()
            last_line = lines[-1].split(" m=")[1].split("+/-")[1].split("(")[0]
            mass_err_best.append(last_line)

    print("============================================================================\n")
    print("Printing params for {} basis ({})\n".format(i, color_best[i % len(color_best)]))
    print("============================================================================\n")

    for nlevel in range(level_max):
        print(
            "{} {} {} {} ./data/{}_{}_{}_n{}.jack [[{}]] {{{{}}}} || {}/{}out/t0_{}/prin_corrs/ord{}".format(
                vol,
                a[0] if len(a) > 0 else "A0",
                a[1] if len(a) > 1 else "A1",
                nlevel,
                vol,
                a[0] if len(a) > 0 else "A0",
                a[1] if len(a) > 1 else "A1",
                nlevel,
                mass_err_best[nlevel],
                path,
                abase[best_base],
                best_t,
                mass_ordered[i][3][nlevel],
            )
        )

    dist_to_MAD = (
        np.abs(np.array(mass_ordered[i][4], dtype=float)[:, 0] - center)
        / center_MAD_den
    )

    print(mass_ordered[i][3])
    print("Recon chisq is ={}".format(mass_ordered[i][2]))
    print(" Stat-weighted distance is ={}".format(d_list_ordered[i]))
    print(" Ordered masses are ={}".format(np.array(mass_ordered[i][4], dtype=float)[:, 0]))
    print(" Distances to MAD are ={}".format(dist_to_MAD))
    print(" Max MAD ={}".format(max(dist_to_MAD)))
    print("\n")


print(d_list_ordered)
print("\n")
print(d_MAD)
print("\n\n")

print("Bases order\n\n")
print(",".join(abase))
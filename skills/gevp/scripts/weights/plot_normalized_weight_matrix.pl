#!/usr/bin/env perl

use strict;
use warnings;
use Getopt::Long qw(GetOptions);
use File::Path qw(make_path);
use File::Spec;
use Cwd qw(abs_path);

our $NUM;

my $term       = 'pdf';
my $output;
my $tmin;
my $tmax;
my $diag_range = '0:1.6';
my $off_range  = '-0.3:0.3';
my $open_plot  = 0;
my $help       = 0;

GetOptions(
    'term=s'       => \$term,
    'output=s'     => \$output,
    'tmin=i'       => \$tmin,
    'tmax=i'       => \$tmax,
    'diag-range=s' => \$diag_range,
    'off-range=s'  => \$off_range,
    'open!'        => \$open_plot,
    'help|h'       => \$help,
) or usage(1);

usage(0) if $help;
usage(1) unless @ARGV == 3;

my ($t0, $tZ, $nstates) = @ARGV;
die "t0, tZ, and num_states must be non-negative integers\n"
    unless $t0 =~ /^\d+$/ && $tZ =~ /^\d+$/ && $nstates =~ /^\d+$/ && $nstates > 0;
die "--term must be pdf or qt\n" unless $term eq 'pdf' || $term eq 'qt';

my ($diag_lo, $diag_hi) = parse_range($diag_range, '--diag-range');
my ($off_lo,  $off_hi)  = parse_range($off_range,  '--off-range');

my $weights_root = 'weights';
die "No weights/ directory in " . abs_path('.') . "\nRun this program from the TWOPT fit directory (for example, manual/).\n"
    unless -d $weights_root;

my (@overlap, @overlap_err, @blocks);
my @missing;

for my $i (0 .. $nstates - 1) {
    my $dir = File::Spec->catdir($weights_root, "ord${i}_t0${t0}_tZ${tZ}");
    my $wfile = File::Spec->catfile($dir, 'weights.dat');
    my $ofile = File::Spec->catfile($dir, 'orthog.dat');
    unless (-f $wfile && -f $ofile) {
        push @missing, $dir;
        next;
    }
    ($overlap[$i], $overlap_err[$i]) = read_corrected_overlap($wfile, $i);
    die "Non-positive corrected_overlap=$overlap[$i] in $wfile\n"
        unless $overlap[$i] > 0;
    $blocks[$i] = read_orthog($ofile, $i);
}

if (@missing) {
    print STDERR "Missing get_weights output for the requested complete ${nstates}x${nstates} matrix:\n";
    print STDERR "  $_/{weights.dat,orthog.dat}\n" for @missing;
    print STDERR "\nFrom this fit directory, first run something like:\n";
    print STDERR "  \$TWOPT/get_weights $nstates $t0 $t0 <Lt_fit>\n";
    print STDERR "Then choose the produced tZ and rerun this program.\n";
    exit 2;
}

my $outdir = File::Spec->catdir($weights_root, "normalized_matrix_t0${t0}_tZ${tZ}");
make_path($outdir);

my @data_files;
for my $i (0 .. $nstates - 1) {
    for my $j (0 .. $nstates - 1) {
        my $rows = $blocks[$i]{$j};
        die "No '#state= $i state2= $j' block in weights/ord${i}_t0${t0}_tZ${tZ}/orthog.dat\n"
            unless $rows && @$rows;

        my $file = File::Spec->catfile($outdir, "Cnorm_${i}_${j}.dat");
        open my $fh, '>', $file or die "Cannot write $file: $!\n";
        print {$fh} "# C_hat_${i}${j}(t) = R_${i}${j}(t) / sqrt(c_${i} c_${j})\n";
        print {$fh} "# c_$i = $overlap[$i] +/- $overlap_err[$i]; c_$j = $overlap[$j] +/- $overlap_err[$j]\n";
        print {$fh} "# columns: t normalized_value stat_error normalization_error naive_total_error raw_value raw_error\n";

        my $scale = 1.0 / sqrt($overlap[$i] * $overlap[$j]);
        for my $r (@$rows) {
            my ($t, $raw, $raw_err) = @$r;
            my $value = $raw * $scale;
            my $stat_err = $raw_err * $scale;
            my $norm_rel = 0.5 * sqrt(
                ($overlap_err[$i] / $overlap[$i])**2
              + ($overlap_err[$j] / $overlap[$j])**2
            );
            my $norm_err = abs($value) * $norm_rel;
            my $total_err = sqrt($stat_err**2 + $norm_err**2);
            printf {$fh} "%d %.12g %.12g %.12g %.12g %.12g %.12g\n",
                $t, $value, $stat_err, $norm_err, $total_err, $raw, $raw_err;
        }
        close $fh;
        $data_files[$i][$j] = $file;
    }
}

my $gnu = File::Spec->catfile($outdir, 'normalized_matrix.gnu');
$output //= File::Spec->catfile($outdir, 'normalized_matrix.pdf');
write_gnuplot($gnu, \@data_files, $nstates, $term, $output,
              $tmin, $tmax, $diag_lo, $diag_hi, $off_lo, $off_hi, $t0, $tZ);

system('gnuplot', $gnu) == 0 or die "gnuplot failed; script retained at $gnu\n";

print "Wrote normalized matrix data to $outdir/\n";
if ($term eq 'pdf') {
    print "Wrote plot to $output\n";
    if ($open_plot) {
        system('xdg-open', $output);
    }
}
print "Interpretation: diagonal elements should approach 1; off-diagonal elements should approach 0.\n";
print "The plotted total error treats fit-normalization and orthog.dat errors as independent; use it as a diagnostic, not a covariance-exact error.\n";

sub read_corrected_overlap {
    my ($file, $state) = @_;
    open my $fh, '<', $file or die "Cannot read $file: $!\n";
    while (my $line = <$fh>) {
        if ($line =~ /corrected_overlap=\s*($NUM)\s+($NUM)/o) {
            close $fh;
            return (0.0 + $1, 0.0 + $2);
        }
    }
    close $fh;
    die "No corrected_overlap found in $file for state $state\n";
}

sub read_orthog {
    my ($file, $expected_state) = @_;
    open my $fh, '<', $file or die "Cannot read $file: $!\n";
    my (%out, $state, $state2);
    while (my $line = <$fh>) {
        if ($line =~ /^#state=\s*(\d+)\s+state2=\s*(\d+)/) {
            ($state, $state2) = ($1, $2);
            die "Unexpected row state $state in $file; expected $expected_state\n"
                unless $state == $expected_state;
            next;
        }
        next if $line =~ /^\s*(?:#|$)/;
        next unless defined $state2;
        if ($line =~ /^\s*(\d+)\s+($NUM)\s+($NUM)\s*$/o) {
            push @{$out{$state2}}, [0 + $1, 0.0 + $2, 0.0 + $3];
        }
    }
    close $fh;
    return \%out;
}

sub write_gnuplot {
    my ($file, $df, $n, $plot_term, $plot_output, $xmin, $xmax,
        $dlo, $dhi, $olo, $ohi, $gt0, $gtZ) = @_;
    open my $g, '>', $file or die "Cannot write $file: $!\n";
    if ($plot_term eq 'pdf') {
        print {$g} "set term pdfcairo enhanced color size 10in,7in font 'Helvetica,12'\n";
        print {$g} "set output " . gp_quote($plot_output) . "\n";
    } else {
        print {$g} "set term qt persist enhanced size 1100,800 title 'normalized projected matrix t0=$gt0 tZ=$gtZ'\n";
    }
    print {$g} "set grid ytics lc rgb '#dddddd'\n";
    print {$g} "set key outside right center\n";
    print {$g} "set xlabel 't'\n";
    if (defined $xmin || defined $xmax) {
        my $lo = defined $xmin ? $xmin : '*';
        my $hi = defined $xmax ? $xmax : '*';
        print {$g} "set xrange [$lo:$hi]\n";
    }

    if ($n == 1) {
        print {$g} "set title 'Normalized projected correlator (t0=$gt0, tZ=$gtZ)'\n";
        print {$g} "set ylabel 'C-hat_00(t)'\n";
        print {$g} "set yrange [$dlo:$dhi]\n";
        print {$g} "plot 1 lc rgb '#333333' dt 2 title 'ideal = 1', \\\n";
        print {$g} "     " . gp_quote($df->[0][0]) . " using 1:2:5 with yerrorlines lw 1.5 pt 7 ps 0.45 title 'C-hat_00'\n";
    } else {
        print {$g} "set multiplot layout 2,1 title 'Normalized projected correlation matrix: t0=$gt0, tZ=$gtZ'\n";
        print {$g} "set title 'Diagonal elements'\nset ylabel 'C-hat_ii(t)'\nset yrange [$dlo:$dhi]\n";
        my @diag = ("1 lc rgb '#333333' dt 2 title 'ideal = 1'");
        for my $i (0 .. $n - 1) {
            push @diag, gp_quote($df->[$i][$i]) . " using 1:2:5 with yerrorlines lw 1.4 pt " . (5 + $i) . " ps 0.4 title 'C-hat_${i}${i}'";
        }
        print {$g} "plot " . join(", \\\n     ", @diag) . "\n";

        print {$g} "set title 'Off-diagonal elements'\nset ylabel 'C-hat_ij(t), i != j'\nset yrange [$olo:$ohi]\n";
        my @off = ("0 lc rgb '#333333' dt 2 title 'ideal = 0'");
        for my $i (0 .. $n - 1) {
            for my $j (0 .. $n - 1) {
                next if $i == $j;
                push @off, gp_quote($df->[$i][$j]) . " using 1:2:5 with yerrorlines lw 1.2 pt " . (5 + (($i*$n+$j) % 8)) . " ps 0.35 title 'C-hat_${i}${j}'";
            }
        }
        print {$g} "plot " . join(", \\\n     ", @off) . "\n";
        print {$g} "unset multiplot\n";
    }
    close $g;
}

sub parse_range {
    my ($text, $name) = @_;
    die "$name must have the form LOW:HIGH\n" unless $text =~ /^($NUM):($NUM)$/o;
    die "$name LOW must be smaller than HIGH\n" unless $1 < $2;
    return (0.0 + $1, 0.0 + $2);
}

sub gp_quote {
    my ($s) = @_;
    $s =~ s/'/''/g;
    return "'$s'";
}

sub usage {
    my ($status) = @_;
    print STDERR <<'USAGE';
Usage:
  plot_normalized_weight_matrix.pl [options] t0 tZ num_states

Run from a completed TWOPT fit directory containing weights/, for example manual/.

The program reads:
  weights/ordN_t0<t0>_tZ<tZ>/{orthog.dat,weights.dat}

and computes:
  C_hat_ij(t) = R_ij(t) / sqrt(corrected_overlap_i * corrected_overlap_j)

An ideal projected basis has C_hat_ii(t)=1 and C_hat_ij(t)=0 for i!=j.

Options:
  --term pdf|qt          Output terminal (default: pdf)
  --output FILE          PDF output path
  --tmin N --tmax N      Restrict displayed time range
  --diag-range L:H       Diagonal y range (default: 0:1.6)
  --off-range L:H        Off-diagonal y range (default: -0.3:0.3)
  --open                 Open the generated PDF with xdg-open
  --help                 Show this help

Examples:
  $GEVP_TOOLS/weights/plot_normalized_weight_matrix.pl 12 13 2
  $GEVP_TOOLS/weights/plot_normalized_weight_matrix.pl --tmin 5 --tmax 30 --open 12 13 2
  $GEVP_TOOLS/weights/plot_normalized_weight_matrix.pl --term qt 12 13 2
USAGE
    exit $status;
}

BEGIN {
    $NUM = qr/[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?/;
}

#!/usr/bin/env perl

use strict;
use warnings;
use Getopt::Long qw(GetOptions);
use File::Basename qw(basename dirname);
use File::Path qw(make_path remove_tree);
use File::Spec;
use Cwd qw(abs_path);

our $NUM;

my $weights_dir = 'weights';
my $ord_filter;
my $t0_filter;
my $tz_filter;
my $tmin;
my $tmax;
my $yrange = '-0.25:1.25';
my $output;
my $open_plot = 0;
my $keep_pages = 0;
my $help = 0;

GetOptions(
    'weights-dir=s' => \$weights_dir,
    'ord=s'         => \$ord_filter,
    't0=s'          => \$t0_filter,
    'tz=s'          => \$tz_filter,
    'tmin=i'        => \$tmin,
    'tmax=i'        => \$tmax,
    'yrange=s'      => \$yrange,
    'output=s'      => \$output,
    'open!'         => \$open_plot,
    'keep-pages!'   => \$keep_pages,
    'help|h'        => \$help,
) or usage(1);

usage(0) if $help;
usage(1) if @ARGV;
die "No $weights_dir/ directory in " . abs_path('.') . "\nRun from the TWOPT fit directory above weights/.\n"
    unless -d $weights_dir;

my $ord_ok = make_filter($ord_filter, '--ord');
my $t0_ok  = make_filter($t0_filter,  '--t0');
my $tz_ok  = make_filter($tz_filter,  '--tz');
my ($ylo, $yhi) = parse_range($yrange, '--yrange');

my @entries;
opendir my $wdh, $weights_dir or die "Cannot read $weights_dir: $!\n";
while (my $name = readdir $wdh) {
    next unless $name =~ /^ord(\d+)_t0(\d+)_tZ(\d+)$/;
    my ($ord, $t0, $tz) = (0 + $1, 0 + $2, 0 + $3);
    next unless $ord_ok->($ord) && $t0_ok->($t0) && $tz_ok->($tz);
    my $dir = File::Spec->catdir($weights_dir, $name);
    next unless -f File::Spec->catfile($dir, 'orthog.dat');
    next unless -f File::Spec->catfile($dir, 'weights.dat');
    push @entries, { ord => $ord, t0 => $t0, tz => $tz, dir => $dir, name => $name };
}
closedir $wdh;

@entries = sort {
       $a->{t0}  <=> $b->{t0}
    || $a->{tz}  <=> $b->{tz}
    || $a->{ord} <=> $b->{ord}
} @entries;

die "No matching weights/ordA_t0B_tZC directories were found.\n" unless @entries;

$output //= File::Spec->catfile($weights_dir, 'normalized_orthogonality_scan.pdf');
my $artifact_dir = File::Spec->catdir($weights_dir, 'normalized_orthogonality_scan');
my $data_dir = File::Spec->catdir($artifact_dir, 'data');
my $page_dir = File::Spec->catdir($artifact_dir, 'pages');
make_path($data_dir, $page_dir);

# Gather corrected overlaps for symmetric normalization whenever both row and
# column states were requested from get_weights at the same (t0,tZ).
my %corr_overlap;
for my $e (@entries) {
    my ($c, $dc) = read_corrected_overlap(File::Spec->catfile($e->{dir}, 'weights.dat'));
    die "Non-positive corrected_overlap=$c in $e->{dir}/weights.dat\n" unless $c > 0;
    $e->{c} = $c;
    $e->{dc} = $dc;
    $corr_overlap{join(':', $e->{t0}, $e->{tz}, $e->{ord})} = [$c, $dc];
}

my @page_pdfs;
my $page_number = 0;
for my $e (@entries) {
    ++$page_number;
    my $blocks = read_orthog(File::Spec->catfile($e->{dir}, 'orthog.dat'), $e->{ord});
    my @states = sort { $a <=> $b } keys %$blocks;
    die "No data blocks found in $e->{dir}/orthog.dat\n" unless @states;

    my $page_base = sprintf('%03d_%s', $page_number, $e->{name});
    my $page_data = File::Spec->catfile($data_dir, "$page_base.dat");
    my $page_gnu  = File::Spec->catfile($data_dir, "$page_base.gnu");
    my $page_pdf  = File::Spec->catfile($page_dir, "$page_base.pdf");

    open my $dfh, '>', $page_data or die "Cannot write $page_data: $!\n";
    my @normalization_notes;
    for my $j (@states) {
        my ($scale, $norm_kind, $norm_rel);
        if ($j == $e->{ord}) {
            # The same optimized weight appears on source and sink.
            $scale = 1.0 / $e->{c};
            $norm_rel = $e->{dc} / $e->{c};
            $norm_kind = 'two-sided diagonal';
        } else {
            my $other = $corr_overlap{join(':', $e->{t0}, $e->{tz}, $j)};
            if ($other && $other->[0] > 0) {
                # Both optimized operators have fitted normalization factors.
                $scale = 1.0 / sqrt($e->{c} * $other->[0]);
                $norm_rel = 0.5 * sqrt(
                    ($e->{dc} / $e->{c})**2 + ($other->[1] / $other->[0])**2
                );
                $norm_kind = 'symmetric';
            } else {
                # Typical ground-state-only get_weights run: ordA was requested,
                # while ordj is available only as an unnormalized comparison.
                # Scaling one side is the projection produced by the final ordA
                # weight.  Zero remains the exact orthogonality target.
                $scale = 1.0 / sqrt($e->{c});
                $norm_rel = 0.5 * $e->{dc} / $e->{c};
                $norm_kind = 'one-sided';
            }
        }
        push @normalization_notes, "ord$e->{ord},ord$j:$norm_kind";
        print {$dfh} "# state=$e->{ord} state2=$j normalization=$norm_kind scale=$scale\n";
        print {$dfh} "# columns: t normalized_value stat_error normalization_error naive_total_error raw_value raw_error\n";
        for my $r (@{$blocks->{$j}}) {
            my ($t, $raw, $raw_err) = @$r;
            my $value = $raw * $scale;
            my $stat_err = $raw_err * $scale;
            my $norm_err = abs($value) * $norm_rel;
            my $total_err = sqrt($stat_err**2 + $norm_err**2);
            printf {$dfh} "%d %.12g %.12g %.12g %.12g %.12g %.12g\n",
                $t, $value, $stat_err, $norm_err, $total_err, $raw, $raw_err;
        }
        print {$dfh} "\n\n";
    }
    close $dfh;

    write_page_gnu($page_gnu, $page_data, $page_pdf, $e, \@states,
                   $tmin, $tmax, $ylo, $yhi);
    system('gnuplot', $page_gnu) == 0
        or die "gnuplot failed for $e->{name}; retained $page_gnu\n";
    push @page_pdfs, $page_pdf;
}

my @gs = (
    'gs', '-q', '-dNOPAUSE', '-dBATCH', '-dAutoRotatePages=/None',
    '-sDEVICE=pdfwrite', "-sOutputFile=$output", @page_pdfs
);
system(@gs) == 0 or die "Ghostscript failed while merging pages into $output\n";

unless ($keep_pages) {
    unlink @page_pdfs;
    rmdir $page_dir;
}

print "Wrote " . scalar(@entries) . " pages to $output\n";
print "Normalized numerical data and gnuplot files are in $data_dir/\n";
print "Each page fixes one (ord,t0,tZ), with all available ord-ordj curves.\n";
print "Target: the diagonal curve is 1 and all off-diagonal curves are 0.\n";
print "Off-diagonal curves are symmetrically normalized when ordj weights exist; otherwise they are one-sided normalized (zero is unchanged).\n";
if ($open_plot) {
    system('xdg-open', $output);
}

sub read_corrected_overlap {
    my ($file) = @_;
    open my $fh, '<', $file or die "Cannot read $file: $!\n";
    while (my $line = <$fh>) {
        if ($line =~ /corrected_overlap=\s*($NUM)\s+($NUM)/o) {
            close $fh;
            return (0.0 + $1, 0.0 + $2);
        }
    }
    close $fh;
    die "No corrected_overlap found in $file\n";
}

sub read_orthog {
    my ($file, $expected_state) = @_;
    open my $fh, '<', $file or die "Cannot read $file: $!\n";
    my (%out, $state2);
    while (my $line = <$fh>) {
        if ($line =~ /^#state=\s*(\d+)\s+state2=\s*(\d+)/) {
            die "Unexpected row state $1 in $file; directory says ord$expected_state\n"
                unless $1 == $expected_state;
            $state2 = 0 + $2;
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

sub write_page_gnu {
    my ($file, $data, $pdf, $e, $states, $xmin, $xmax, $lo, $hi) = @_;
    open my $g, '>', $file or die "Cannot write $file: $!\n";
    # Match the restrained serif styling and categorical palette used by the
    # reference plot.  Nimbus Roman is the installed
    # Times-compatible font on this machine.
    print {$g} "set term pdfcairo enhanced color size 12.5in,8in font 'Nimbus Roman,14'\n";
    print {$g} "set output " . gp_quote($pdf) . "\n";
    print {$g} "unset title\n";
    print {$g} "set label 1 'ord$e->{ord} : t0=$e->{t0},  tZ=$e->{tz}' at graph 0.015,0.77 front font 'Nimbus Roman Bold,18' textcolor rgb '#333333'\n";
    print {$g} "set xlabel 't' font 'Nimbus Roman,21' textcolor rgb '#666666' offset 0,0.25\n";
    print {$g} "set ylabel 'normalized projected matrix element' font 'Nimbus Roman,20' textcolor rgb '#666666' offset 1.0,0\n";
    print {$g} "set border 3 lw 1.6 lc rgb '#333333'\n";
    print {$g} "set xtics nomirror font 'Nimbus Roman,15' textcolor rgb '#555555'\n";
    print {$g} "set ytics nomirror font 'Nimbus Roman,15' textcolor rgb '#555555'\n";
    print {$g} "unset grid\n";
    print {$g} "set bars small 0.9\n";
    print {$g} "set key outside top center horizontal maxcols 6 maxrows 2 box opaque samplen 2.2 spacing 1.25 font 'Nimbus Roman,15'\n";
    print {$g} "set lmargin 12.5\nset rmargin 4.0\nset bmargin 5.0\nset tmargin 8.2\n";
    print {$g} "set yrange [$lo:$hi]\n";
    if (defined $xmin || defined $xmax) {
        my $xlo = defined $xmin ? $xmin : '*';
        my $xhi = defined $xmax ? $xmax : '*';
        print {$g} "set xrange [$xlo:$xhi]\n";
    }
    print {$g} "set xzeroaxis lc rgb '#222222' lw 1.5\n";

    my @palette = (
        '#1a1a1a', # diagonal: black
        '#e66101', # orange
        '#5ab4ac', # blue-green
        '#4d9221', # green
        '#762a83', # purple
        '#dfc27d', # sand
        '#0571b0', # blue
        '#ca0020', # red
        '#f46d43', # coral-orange
        '#3288bd', # teal-blue
        '#66a61e', # yellow-green
        '#7b3294', # violet
    );
    my @plots;
    for my $index (0 .. $#$states) {
        my $j = $states->[$index];
        my $color = $j == $e->{ord}
            ? $palette[0]
            : $palette[1 + (($index - ($states->[0] == $e->{ord} ? 1 : 0)) % (@palette - 1))];
        push @plots,
            gp_quote($data) . " index $index using 1:2:5 with yerrorbars "
          . "lw 2.1 pt 5 ps 0.56 lc rgb '$color' title 'ord$e->{ord},ord$j'";
    }
    push @plots, "1 lc rgb '#b7b7b7' lw 3.0 notitle";
    push @plots, "0 lc rgb '#222222' lw 1.5 notitle";
    print {$g} "plot " . join(", \\\n     ", @plots) . "\n";
    close $g;
}

sub make_filter {
    my ($spec, $name) = @_;
    return sub { 1 } unless defined $spec;
    if ($spec =~ /^\d+$/) {
        my $want = 0 + $spec;
        return sub { $_[0] == $want };
    }
    if ($spec =~ /^(\d+):(\d+)$/) {
        my ($lo, $hi) = (0 + $1, 0 + $2);
        die "$name lower bound must not exceed upper bound\n" if $lo > $hi;
        return sub { $_[0] >= $lo && $_[0] <= $hi };
    }
    die "$name must be one integer or an inclusive LOW:HIGH range\n";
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
  plot_weight_orthogonality_scan.pl [options]

Run from a completed TWOPT fit directory containing weights/.  The program
discovers weights/ordA_t0B_tZC directories, makes one page for every selected
(ordA,t0,tZ), and merges the pages into one long PDF.

Each page contains all ordA-ordj curves from orthog.dat.  Its diagonal is
normalized to 1 using corrected_overlap; every off-diagonal target is 0.

Options:
  --weights-dir DIR       Input directory (default: weights)
  --ord N|LOW:HIGH        Select row state(s), e.g. --ord 0
  --t0 N|LOW:HIGH         Select t0 values, e.g. --t0 10:16
  --tz N|LOW:HIGH         Select tZ values
  --tmin N --tmax N       Displayed time range
  --yrange LOW:HIGH       Common y range (default: -0.25:1.25)
  --output FILE           Merged PDF (default: weights/normalized_orthogonality_scan.pdf)
  --keep-pages            Retain individual page PDFs
  --open                  Open merged PDF with xdg-open
  --help                  Show this help

Examples:
  cd /path/to/basis
  $GEVP_TOOLS/weights/plot_weight_orthogonality_scan.pl --ord 0 --t0 10:16 --tmin 2 --tmax 39 --open

  # One particular page only:
  $GEVP_TOOLS/weights/plot_weight_orthogonality_scan.pl --ord 0 --t0 12 --tz 13
USAGE
    exit $status;
}

BEGIN {
    $NUM = qr/[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?/;
}

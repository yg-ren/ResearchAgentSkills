#!/usr/bin/perl

use strict;
use warnings;
use File::Spec;

die "usage: plot_prin_corr_common_ylim.pl <state> <t0> [t0 ...]\n"
  unless @ARGV >= 2;

my $state = shift @ARGV;
my @t0s = @ARGV;
my ($global_min, $global_max);
my %scripts;

for my $t0 (@t0s) {
  my $dir = "out/t0_${t0}/prin_corrs/ord${state}";
  my $path = File::Spec->catfile($dir, "summary.ini.gnu");
  open(my $fh, '<', $path) or die "cannot read $path: $!\n";
  local $/;
  my $text = <$fh>;
  close($fh);

  # The first yrange belongs to the DATA panel.  Later yranges belong to the
  # correlation and parameter panels and must remain untouched.
  $text =~ /set\s+yrange\[\s*([-+0-9.eE]+)\s*:\s*([-+0-9.eE]+)\s*\]/
    or die "cannot find DATA yrange in $path\n";
  my ($lo, $hi) = ($1 + 0.0, $2 + 0.0);
  $global_min = $lo if !defined($global_min) || $lo < $global_min;
  $global_max = $hi if !defined($global_max) || $hi > $global_max;
  $scripts{$t0} = [$dir, $text, $lo, $hi];
}

die "invalid common range\n" unless defined($global_min) && $global_max > $global_min;

# Add a small common margin so error bars do not touch the frame.
my $pad = 0.025 * ($global_max - $global_min);
$global_min -= $pad;
$global_max += $pad;

print "Common DATA yrange for state $state: [$global_min:$global_max]\n";

for my $t0 (@t0s) {
  my ($dir, $text, $old_lo, $old_hi) = @{$scripts{$t0}};
  $text =~ s/set\s+out\s+"summary\.pdf"/set out "summary.common_ylim.pdf"/;
  my $replacement = "set yrange[$global_min:$global_max]";
  $text =~ s/set\s+yrange\[\s*[-+0-9.eE]+\s*:\s*[-+0-9.eE]+\s*\]/$replacement/;

  my $gnu = File::Spec->catfile($dir, "summary.common_ylim.gnu");
  open(my $out, '>', $gnu) or die "cannot write $gnu: $!\n";
  print {$out} $text;
  close($out);

  print "t0=$t0 old=[$old_lo:$old_hi] -> common; writing $dir/summary.common_ylim.pdf\n";
  my $status = system('sh', '-c', 'cd "$1" && gnuplot summary.common_ylim.gnu', 'sh', $dir);
  die "gnuplot failed for t0=$t0\n" if $status != 0;
}

#!/usr/bin/perl
use strict;

die "extract_all_v_coeffs_xml_twopt.pl <version> <t0> <tZ> <state> <opslistfile> <opname> <output_xml> [ <opsxmlfile> ] \n" unless (($#ARGV == 6) || ($#ARGV == 7));

my $proj_ops_version = $ARGV[0];
my $t0 = $ARGV[1];
my $tZ = $ARGV[2];
my $state = $ARGV[3];
my $opslistfile = $ARGV[4];
my $opname = $ARGV[5];
my $output_xml = $ARGV[6];
my $use_ops_xml = 0;
my $opsxmlfile = "";
if ($#ARGV == 7)
{
  $opsxmlfile = $ARGV[7];
  $use_ops_xml = 1;
}

use File::Basename;
my $basedir = dirname($0);

die "Only versions 1, 2 and 3 are supported\n" unless ($proj_ops_version >= 1 && $proj_ops_version <= 3);


my %opsmap = ();
if ($use_ops_xml)
{
  open(my $opsxml_fh, "<", $opsxmlfile) || die("Could not open ${opsxmlfile}\n");
  local $/;
  my $opsxml = <$opsxml_fh>;
  close($opsxml_fh);
  while ($opsxml =~ m{<name>\s*([^<]+)\s*</name>}g)
  {
    my $op_name = $1;
    $op_name =~ s/\s+$//;
    $op_name =~ s/^\s+//;
    $opsmap{$op_name} = 1;
  }
}



# Extract the mom_type from the key. Expect a projected op name.
my @oo = split('_', $opname);
my $momm = $oo[2];

die "Not a valid mom_type = $momm\n" unless ($momm =~ /^p.../);

# Now turn it into an array
my $mom_type = substr($momm, 1);
my $px = substr($mom_type, 0, 1);
$mom_type = substr($mom_type, 1);
my $py = substr($mom_type, 0, 1);
$mom_type = substr($mom_type, 1);
my $pz = substr($mom_type, 0, 1);
$mom_type = substr($mom_type, 1);
$mom_type = "$px $py $pz";



open(OUTPUTXML, ">", $output_xml) || die("Could not open ${output_xml}\n");
printf OUTPUTXML <<EOF;
<?xml version="1.0"?>
<ProjectedOpWeights>

  <version>${proj_ops_version}</version>

  <ProjectedOps>
EOF
if (($proj_ops_version == 1) || ($proj_ops_version == 2))
{
print OUTPUTXML <<EOF;
    <elem>
      <Key>
        <name>$opname</name>
        <smear/>
        <mom_type>$mom_type</mom_type>
	<annotation>t0=${t0}, tz=${tZ}, state=${state}</annotation>
      </Key>
      <Val>
EOF
}
else
{
print OUTPUTXML <<EOF;
    <elem>
      <Key>
        <name>$opname</name>
        <mom_type>$mom_type</mom_type>
	<annotation>t0=${t0}, tz=${tZ}, state=${state}</annotation>
      </Key>
      <Val>
EOF
}


my $ii = 0;
open(OPSLIST, "<", $opslistfile) || die("Could not open ${opslistfile}\n");
while(my $subopnameline = <OPSLIST>)
{
  chomp $subopnameline;
  my @subopnameline_split = split(/ /, "${subopnameline}");
  my $subopname = $subopnameline_split[0];
  my $subopname_final=substr($subopname, 0, -5);

  my $file = "weights/ord${state}_t0${t0}_tZ${tZ}/weights.dat";
  open my $fh, '<', $file or die "$file: $!\n";

#  while(my $string = <$fh>)
#    {
#    my @o_s = split(' ', $string);
#    my $test = $o_s[0];
#    if($subopname =~ $test)
#    {
#   	printf $string;
#    }
#    }

  if ($use_ops_xml == 1)
  {
    die "Can't find op ${subopname} in source xml\n" unless ($opsmap{$subopname});
  }

  if (($proj_ops_version == 1) || ($proj_ops_version == 2))
  {
print OUTPUTXML <<EOF;
        <elem>
          <Key>
            <Operators>
              <elem>
                <name>$subopname_final</name>
                <smear/>
                 <mom_type>$mom_type</mom_type>
              </elem>
            </Operators>
            <CGs/>
          </Key>
EOF

    while(my $string = <$fh>)
    {
        my @o_s = split(' ', $string);
        my $test = $o_s[0];
        if($subopname =~ $test)
        {
         my $val = $o_s[1];
print OUTPUTXML <<EOF;
          <Val>$val</Val>
EOF
        }
    }

print OUTPUTXML <<EOF;
        </elem>
EOF
  }
  else
  {
print OUTPUTXML <<EOF;
        <elem>
          <Key>
            <Operators>
              <elem>
                <name>$subopname_final</name>
                <mom_type>$mom_type</mom_type>
              </elem>
            </Operators>
            <CGs/>
          </Key>
EOF
    while(my $string = <$fh>)
    {
        my @o_s = split(' ', $string);
        my $test = $o_s[0];
#        printf $test;
       if($subopname =~ $test)
        {
         my $val = $o_s[1];
print OUTPUTXML <<EOF;
           <Val>$val</Val>
EOF
        }
    }

print OUTPUTXML <<EOF;
        </elem>
EOF
  }

  close($fh);

  $ii++;
}
close(OPSLIST);


print OUTPUTXML <<EOF;
      </Val>
    </elem>
  </ProjectedOps>
</ProjectedOpWeights>
EOF
close(OUTPUTXML);


exit(0);

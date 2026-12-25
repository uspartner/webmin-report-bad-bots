#!/usr/bin/perl
# save.cgi - Report Bad Bots: saves the settings and the time of the daily task
require './report-bad-bots-lib.pl';
&ReadParse();
&error_setup("Could not save the settings");

my %c;
$in{'mode'} =~ /^(send|test|off)$/ || &error("Choose send, test or off");
$c{'mode'} = $in{'mode'};
foreach my $f (@fields) {
	my $v = $in{$f->[0]};
	$v =~ s/[\r\n#]//g; $v =~ s/^\s+|\s+$//g;
	$c{$f->[0]} = $v;
	}
$c{'server_ip'} =~ /^\d+\.\d+\.\d+\.\d+$/ || &error("The address of this server must look like 203.0.113.10");
$c{'from_address'} =~ /^[^@\s]+@[^@\s]+\.[a-z]{2,}$/i || &error("The sending address is not an email address");
$c{'summary_to'} eq '' || $c{'summary_to'} =~ /^[^@\s]+@[^@\s]+\.[a-z]{2,}$/i || &error("The summary address is not an email address");
$c{'keep_copies_days'} = '168' if ($c{'keep_copies_days'} eq '');
$c{'xarf_version'} = '4' if ($c{'xarf_version'} eq '');
$c{'xarf_version'} =~ /^[34]$/ || &error("The X-ARF version must be 4 or 3");
foreach my $n ('max_reports', 'report_again_days', 'followup_after_days', 'keep_copies_days') {
	$c{$n} =~ /^\d+$/ || &error("$n must be a number");
	}
$c{'maildir'} eq '' || -d $c{'maildir'} || &error("The mailbox folder $c{'maildir'} does not exist");
$c{'tag'} =~ /^[A-Za-z0-9-]{1,10}$/ || &error("The short word may only have letters, numbers and -");
my @src;
push(@src, 'fail2ban') if ($in{'src_fail2ban'});
push(@src, 'firewall') if ($in{'src_firewall'});
push(@src, 'list') if ($in{'src_list'});
@src || &error("Choose at least one source of bad bots");
$c{'sources'} = join(", ", @src);
$in{'hh'} =~ /^\d{1,2}$/ && $in{'hh'} < 24 || &error("The hour must be 0 to 23");
$in{'mm'} =~ /^\d{1,2}$/ && $in{'mm'} < 60 || &error("The minutes must be 0 to 59");

&save_rbb_conf(\%c);
&save_cron_time($in{'hh'}, $in{'mm'});
&webmin_log("save", undef, undef, \%c);
&redirect("");

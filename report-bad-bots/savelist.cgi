#!/usr/bin/perl
# savelist.cgi - Report Bad Bots: saves your own list of addresses to report
require './report-bad-bots-lib.pl';
&ReadParse();
&error_setup("Could not save the list");

my $c = &read_rbb_conf();
my $file = $c->{'list_file'} || '/etc/report-bad-bots.list';
my @out;
my $n = 0;
foreach my $l (split(/\r?\n/, $in{'list'})) {
	$l =~ s/^\s+|\s+$//g;
	next if ($l eq '');
	if ($l =~ /^#/) { push(@out, $l); next; }
	my ($ip, $note) = split(/\s+/, $l, 2);
	&check_ipaddress($ip) || &error("Line ".&html_escape($l).": the first word must be an address like 198.51.100.7");
	$note =~ s/[\x00-\x1f]//g;
	push(@out, $note ne '' ? "$ip $note" : $ip);
	$n++;
	}
&open_lock_tempfile(LIST, ">$file");
&print_tempfile(LIST, map { "$_\n" } @out);
&close_tempfile(LIST);
&webmin_log("savelist", undef, $n);
&redirect("");

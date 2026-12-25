# report-bad-bots-lib.pl - Report Bad Bots for Webmin, by USPartner.ca
BEGIN { push(@INC, ".."); };
use WebminCore;
use JSON::PP;
&init_config();

our $conf_file = "/etc/report-bad-bots.conf";
our $prog      = "/usr/local/sbin/report-bad-bots";
our $cron_file = "/etc/cron.d/report-bad-bots";

# The settings, in the order they are shown, with a short help line
our @fields = (
 [ 'site_name',          'Name of your site, written in the reports' ],
 [ 'server_ip',          'Address (IP) of this server' ],
 [ 'also_hosting',       'Other sites on this server (optional)' ],
 [ 'from_name',          'Signature of the reports' ],
 [ 'from_address',       'Address that sends the reports and receives the answers' ],
 [ 'summary_to',         'Who receives the daily summary (empty = nobody)' ],
 [ 'own_networks',       'Your own addresses, never reported (commas)' ],
 [ 'maildir',            'Mailbox folder of the sending address, to read the answers' ],
 [ 'max_reports',        'Most reports in one day' ],
 [ 'report_again_days',  'Days before the same address can be reported again' ],
 [ 'followup_after_days','Days without an answer before one follow-up' ],
 [ 'jails',              'Only these fail2ban jails (empty = all known)' ],
 [ 'tag',                'Short word in front of each report number' ],
 [ 'xarf_domains',       'Providers that want the X-ARF format (commas)' ],
 [ 'xarf_version',       'X-ARF version: 4 (new, recommended) or 3 (old)' ],
 [ 'keep_copies_days',   'Days to keep a copy of each report sent (168 = 24 weeks, 0 = no copies)' ],
);

# The folder with the copies of the reports sent (TAG.eml)
sub copies_dir {
	my $c = &read_rbb_conf();
	return ($c->{'state_dir'} || '/var/lib/report-bad-bots').'/sent';
}

sub read_rbb_conf {
	my %c;
	my $lref = &read_file_lines($conf_file, 1);
	foreach my $l (@$lref) {
		my $x = $l; $x =~ s/#.*$//;
		if ($x =~ /^\s*([a-z_0-9]+)\s*=\s*(.*?)\s*$/) { $c{$1} = $2; }
		}
	return \%c;
}

# Writes one setting: changes its line, or adds it at the end
sub save_rbb_conf {
	my ($c) = @_;
	&lock_file($conf_file);
	my $lref = &read_file_lines($conf_file);
	foreach my $k (keys %$c) {
		my $done = 0;
		for (my $i = 0; $i < @$lref; $i++) {
			if ($lref->[$i] =~ /^\s*\Q$k\E\s*=/) { $lref->[$i] = "$k = $c->{$k}"; $done = 1; last; }
			}
		push(@$lref, "$k = $c->{$k}") if (!$done);
		}
	&flush_file_lines($conf_file);
	&unlock_file($conf_file);
}

sub read_rbb_state {
	my $c = &read_rbb_conf();
	my $f = ($c->{'state_dir'} || '/var/lib/report-bad-bots').'/state.json';
	my $txt = &read_file_contents($f);
	return { 'reports' => [], 'replies' => [], 'ips' => {} } if (!$txt);
	my $s = eval { JSON::PP->new->decode($txt) };
	return $s || { 'reports' => [], 'replies' => [], 'ips' => {} };
}

sub cron_time {
	my $t = &read_file_contents($cron_file);
	return $t =~ /^\s*(\d+)\s+(\d+)\s/m ? sprintf("%02d:%02d", $2, $1) : '';
}

sub save_cron_time {
	my ($hh, $mm) = @_;
	&open_lock_tempfile(CRON, ">$cron_file");
	&print_tempfile(CRON, "# Report Bad Bots: the daily task (what it does is the \"mode\" setting)\n");
	&print_tempfile(CRON, int($mm)." ".int($hh)." * * * root $prog --cron >/dev/null 2>&1\n");
	&close_tempfile(CRON);
	&set_ownership_permissions(0, 0, 0644, $cron_file);
}

1;

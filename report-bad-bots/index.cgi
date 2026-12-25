#!/usr/bin/perl
# index.cgi - Report Bad Bots: the main page
require './report-bad-bots-lib.pl';
&ReadParse();
&ui_print_header("Tells the providers of the machines that attack this server", "Report Bad Bots", "", undef, 1, 1);

if (!-x $prog) {
	print "<p><b>The program $prog is missing.</b> Install it first (see the guide).</p>\n";
	&ui_print_footer("/", "Webmin index");
	exit;
	}
my $c = &read_rbb_conf();
my $s = &read_rbb_state();
my @rep = @{$s->{'reports'} || []};
my @ans = @{$s->{'replies'} || []};
my $answered = scalar(grep { $_->{'answered'} } @rep);
my %modetxt = ('send' => '<b style="color:#2e7d32">Sending every day</b>',
	       'test' => '<b style="color:#b26a00">Test only (nothing is sent)</b>',
	       'off'  => '<b style="color:#999">Off</b>');

# 1. Where we are
print &ui_table_start("Where we are", "width=100%", 2);
print &ui_table_row("Daily task", ($modetxt{$c->{'mode'}} || $modetxt{'test'}).
	(&cron_time() ? " at ".&cron_time() : " (no time set)"));
print &ui_table_row("Reports sent since the start", scalar(@rep));
print &ui_table_row("Answered by the provider", $answered);
print &ui_table_row("Sources of bad bots", &html_escape($c->{'sources'} || 'fail2ban, firewall, list'));
print &ui_table_end();

# 2. Buttons
print &ui_buttons_start();
print &ui_buttons_row("run.cgi", "Test now", "Shows what would be sent today. Nothing is sent.", &ui_hidden("mode", "test"));
print &ui_buttons_row("run.cgi", "Send now", "Sends the reports of today now, then reads the answers.", &ui_hidden("mode", "send"));
print &ui_buttons_end();

# 3. Your own list
my $list = &read_file_contents($c->{'list_file'} || '/etc/report-bad-bots.list');
print &ui_form_start("savelist.cgi", "post");
print &ui_table_start("Addresses you want to report (your own list)", "width=100%", 2);
print &ui_table_row(undef, "One address per line, then what it did (optional). Example:<br><tt>198.51.100.7 tried to log in to our mail 300 times</tt><br>".
	"The program adds the lines of your logs as proof. An address is reported once.<br>".
	&ui_textarea("list", $list, 8, 90), 2);
print &ui_table_end();
print &ui_form_end([ [ "save", "Save the list" ] ]);

# 4. Settings
print &ui_form_start("save.cgi", "post");
print &ui_table_start("Settings", "width=100%", 2);
print &ui_table_row("Daily task", &ui_select("mode", $c->{'mode'} || 'test',
	[ [ 'send', 'Send the reports' ], [ 'test', 'Test only (send nothing)' ], [ 'off', 'Off' ] ]));
my $ct = &cron_time() || '07:20';
my ($hh, $mm) = split(/:/, $ct);
print &ui_table_row("At what time", &ui_textbox("hh", $hh, 2)." : ".&ui_textbox("mm", $mm, 2)." (24 hours)");
foreach my $f (@fields) {
	print &ui_table_row(&html_escape($f->[1]), &ui_textbox($f->[0], $c->{$f->[0]}, 60));
	}
print &ui_table_row("Sources of bad bots",
	&ui_checkbox("src_fail2ban", 1, "fail2ban (machines it blocked)", $c->{'sources'} =~ /fail2ban/)."<br>".
	&ui_checkbox("src_firewall", 1, "firewall (addresses blocked by hand, with fresh proof in the web logs)", $c->{'sources'} =~ /firewall/)."<br>".
	&ui_checkbox("src_list", 1, "your own list (above)", $c->{'sources'} =~ /list/));
print &ui_table_end();
print &ui_form_end([ [ "save", "Save the settings" ] ]);

# 5. Reports sent
my @rr = reverse(@rep);
print "<h3>Reports sent</h3>\n";
my $cd = &copies_dir();
print "<p>Click a number in blue to read the report exactly as it was sent (copies are kept ".&html_escape($c->{'keep_copies_days'} || '168')." days).</p>\n";
print &ui_columns_start([ "Date", "Number", "Sent to", "Addresses", "Answer" ], 100);
foreach my $r (@rr[0 .. ($#rr < 49 ? $#rr : 49)]) {
	next if (!$r);
	my $num = &html_escape($r->{'tag'});
	$num = "<a href='view.cgi?tag=".&urlize($r->{'tag'})."'>$num</a>" if ($r->{'tag'} =~ /^[A-Za-z0-9_.-]+$/ && -r "$cd/$r->{'tag'}.eml");
	print &ui_columns_row([ &make_date($r->{'date'}, 1), "<span style='white-space:nowrap'>$num</span>".($r->{'followup'} ? " (follow-up)" : ""),
		&html_escape(join(", ", @{$r->{'to'} || []})), &html_escape(join(" ", @{$r->{'ips'} || []})),
		$r->{'answered'} ? "yes" : "not yet" ]);
	}
print &ui_columns_end();
print "<p>Showing the last ".($#rr < 49 ? scalar(@rr) : 50)." reports.</p>\n";

# 6. Answers
my @aa = reverse(@ans);
print "<h3>Answers received</h3>\n";
print &ui_columns_start([ "Date", "Number", "From", "Subject" ], 100);
foreach my $a (@aa[0 .. ($#aa < 49 ? $#aa : 49)]) {
	next if (!$a);
	my $ad = $a->{'date'}; $ad =~ s/^\w+,\s*//; $ad =~ s/:\d\d\s+[-+]\d{4}.*$//;
	print &ui_columns_row([ "<span style='white-space:nowrap'>".&html_escape($ad)."</span>",
		"<span style='white-space:nowrap'>".&html_escape($a->{'tag'})."</span>",
		&html_escape(($a->{'bounce'} ? "NOT DELIVERED: " : "").$a->{'from'}), &html_escape($a->{'subject'}) ]);
	}
print &ui_columns_end();
print "<p>".(@aa ? "Showing the last ".($#aa < 49 ? scalar(@aa) : 50)." answers." : "No answer yet.")."</p>\n";

# 7. The log
my $lf = $c->{'log_file'} || '/var/log/report-bad-bots.log';
my $out = &backquote_command("tail -n 30 ".quotemeta($lf)." 2>/dev/null");
print "<h3>The diary (last 30 lines of $lf)</h3><pre>".&html_escape($out || "(empty)")."</pre>\n";

&ui_print_footer("/", "Webmin index");

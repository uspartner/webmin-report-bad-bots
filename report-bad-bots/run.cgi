#!/usr/bin/perl
# run.cgi - Report Bad Bots: test now (sends nothing) or send now
require './report-bad-bots-lib.pl';
&ReadParse();
&error_setup("Could not run the program");
my $mode = $in{'mode'} eq 'send' ? '--send' : '--test';

&ui_print_header(undef, $mode eq '--send' ? "Send now" : "Test now (nothing is sent)", "");
print "<p>Please wait: the program asks the public register for each address. It can take a minute.</p>\n";
my $out = &backquote_logged("$prog $mode 2>&1");
print "<pre>".&html_escape($out)."</pre>\n";
&webmin_log($mode eq '--send' ? "send" : "test");
&ui_print_footer("", "Report Bad Bots");

#!/usr/bin/perl
# view.cgi - Report Bad Bots: shows one report exactly as it was sent
require './report-bad-bots-lib.pl';
use MIME::QuotedPrint;
use MIME::Base64;
&ReadParse();
&error_setup("Could not show the report");
$in{'tag'} =~ /^[A-Za-z0-9_.-]+$/ || &error("Wrong report number");
my $f = &copies_dir()."/$in{'tag'}.eml";
-r $f || &error("There is no copy of this report (it is older than the days kept, or it was sent before copies were made)");
my $raw = &read_file_contents($f);
&ui_print_header("The report exactly as it was sent", "Report $in{'tag'}", "");
my ($head, $body) = split(/\r?\n\r?\n/, $raw, 2);
my %h;
foreach my $k ('From', 'To', 'Subject', 'Date') { $h{$k} = $1 if ($head =~ /^\Q$k\E:\s*(.*)$/mi); }
print &ui_table_start("The mail", "width=100%", 2);
foreach my $k ('Date', 'From', 'To', 'Subject') { print &ui_table_row($k, &html_escape($h{$k})); }
print &ui_table_end();
# The letter: the first text part (readable text), and the X-ARF file if there is one
my $letter = $body; my $xarf = '';
if ($head =~ /boundary="?([^";\s]+)"?/i) {
	my $b = $1;
	my @parts = split(/^--\Q$b\E(?:--)?\s*$/m, $body);
	$letter = '';
	foreach my $p (@parts) {
		my ($ph, $pb) = split(/\r?\n\r?\n/, $p, 2);
		next if (!defined($pb));
		if ($ph =~ /text\/plain/i && $letter eq '') { $letter = $ph =~ /quoted-printable/i ? decode_qp($pb) : $pb; }
		elsif ($ph =~ /xarf\.json/i) { $xarf = $ph =~ /base64/i ? decode_base64($pb) : $pb; }
		}
	}
elsif ($head =~ /quoted-printable/i) { $letter = decode_qp($body); }
print "<h3>The letter</h3><pre style='white-space:pre-wrap'>".&html_escape($letter)."</pre>\n";
print "<h3>The attached file xarf.json (X-ARF, read by machines)</h3><pre>".&html_escape($xarf)."</pre>\n" if ($xarf ne '');
&ui_print_footer("", "Report Bad Bots");

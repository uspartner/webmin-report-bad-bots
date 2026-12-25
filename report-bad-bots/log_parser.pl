# log_parser.pl - what the Webmin actions log says for Report Bad Bots
do 'report-bad-bots-lib.pl';

sub parse_webmin_log {
	my ($user, $script, $action, $type, $object, $p) = @_;
	return "Saved the settings" if ($action eq 'save');
	return "Saved the list of addresses ($object)" if ($action eq 'savelist');
	return "Sent the reports now" if ($action eq 'send');
	return "Ran a test" if ($action eq 'test');
	return undef;
}
1;

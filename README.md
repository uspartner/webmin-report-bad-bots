# Report Bad Bots for Webmin

**In short:** when fail2ban or your firewall blocks an attacking machine, this program writes one polite letter, with the proof, to the company that owns that address (its "abuse" desk). It reads their answers, and sends you a short summary every day. A Webmin page lets you see and change everything. Your own addresses are never reported.

> **Made with the help of an AI assistant (Claude), then tested by us on our own servers.** Please look it over before you use it on an important server.

Full guide with pictures, every setting explained: https://uspartner.ca/guides:badbots:start

## Screenshots

![The Report Bad Bots page in Webmin (example data)](screenshots/badbots-webmin-page.png)

![One report letter, with the log lines as proof](screenshots/badbots-letter.png)

## What it does

1. **Finds the bad bots:** from fail2ban, from your firewall, and from your own list.
2. **Finds who to tell:** `whois` gives the abuse address of the owner of each address.
3. **Writes one letter per address,** with the log lines as proof (X-ARF format for the providers that want it).
4. **Reads the answers** in your mailbox, and writes a daily summary for you.
5. **Starts in test mode:** it only writes what it *would* send, until you switch `mode = send`.

## What you need

- A Linux server (we use Debian 13) with **Webmin**, as **root**.
- `python3` and `whois`: `apt install python3 whois`
- fail2ban is a plus (`apt install fail2ban`), but the program also works with your own list only.
- A mail server that can send mail (Postfix, for example).

## Install, step by step

1. Download the files of this page (green **Code** button, then **Download ZIP**), and copy them to `/root/report-bad-bots/` on your server.
2. On the server, as root:
   ```
   cd /root/report-bad-bots/program
   install -m 755 report-bad-bots /usr/local/sbin/report-bad-bots
   cp report-bad-bots.conf /etc/report-bad-bots.conf
   cp report-bad-bots.list /etc/report-bad-bots.list
   ```
3. Open `/etc/report-bad-bots.conf` and change every `example.com` and `203.0.113.x` to your own. Put **your own addresses** in `own_networks`.
4. Try it, nothing is sent: `report-bad-bots --test`
5. The Webmin page: download `report-bad-bots.wbm.gz` from **Releases** (on the right of this page), then in Webmin: **Webmin Configuration**, **Webmin Modules**, **From uploaded file**, **Install Module**. Or in the terminal:
   ```
   /usr/share/webmin/install-module.pl --acl root report-bad-bots.wbm.gz /etc/webmin
   ```
6. The daily task (7:20 every morning):
   ```
   printf '# Report Bad Bots: the daily task
20 7 * * * root /usr/local/sbin/report-bad-bots --cron >/dev/null 2>&1
' > /etc/cron.d/report-bad-bots
   ```

**To update later:** do only the `install` line of step 2. The `cp` lines would erase your own settings.

## Remove it

```
rm -f /etc/cron.d/report-bad-bots /usr/local/sbin/report-bad-bots
```
Then in Webmin: **Webmin Modules**, tab **Delete**, pick **Report Bad Bots**.

## Files

- `program/`: the program (`report-bad-bots`), its settings and your own list.
- `report-bad-bots/`: the Webmin page (the same files as in `report-bad-bots.wbm.gz`).

## Questions

Ask on https://uspartner.ca or write to support@uspartner.ca.

Made with care by [USPartner.ca](https://uspartner.ca), free guides and tools for people who run their own websites and servers.

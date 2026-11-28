"""
Simulated Linux terminal for the Offensive lab ("TryHackMe OS").

Nothing is executed on the server: every command is parsed here and returns
pre-defined, realistic output. Running ``dirb http://fakebank.thm`` records
the ``dirb_scan`` event that unlocks the Task 3 answer.
"""
import shlex
from datetime import datetime, timezone
from urllib.parse import urlparse

from . import state

HOST = "fakebank.thm"
HOST_IP = "10.10.84.12"
HOME = "/home/user"

FILES = {
    "notes.txt": (
        "Engagement notes\n"
        "----------------\n"
        "Target : http://fakebank.thm\n"
        "Scope  : web application only (authorised test)\n"
        "TODO   : look for pages that are not linked from the home page."
    ),
}
DIRS = ["Desktop", "Documents", "Downloads"]

HELP = """Available commands:
  dirb <url> [wordlist]   scan a web server for hidden pages
  ping <host>             check if a host is reachable
  curl <url>              fetch a page
  nmap <host>             scan open ports
  ls, pwd, cd, cat        files and folders
  whoami, id, hostname, uname, date, echo
  history, clear, exit"""

DIRB_BANNER = [
    "",
    "-----------------",
    "DIRB v2.22    ",
    "By The Dark Raver",
    "-----------------",
    "",
]
DIRB_USAGE = DIRB_BANNER + [
    "./dirb <url_base> [<wordlist_file(s)>] [options]",
    "",
    "========================= NOTES =========================",
    " <url_base> : Base URL to scan. (Use -resume for session resuming)",
    " <wordlist_file(s)> : List of wordfiles. (wordfile1,wordfile2,wordfile3...)",
    "",
    "======================== EXAMPLES =======================",
    " ./dirb http://url/directory/ (Simple Test)",
    " ./dirb http://url/ -X .html (Test files with '.html' extension)",
    " ./dirb http://url/ /usr/share/dirb/wordlists/vulns/apache.txt (Test with apache.txt wordlist)",
]
WORDLIST = "/usr/share/dirb/wordlists/common.txt"
GENERATED = 4612


def L(text="", cls="", delay=0):
    return {"t": text, "c": cls, "d": delay}


def run(progress, raw):
    """Return a dict: {"lines": [...], "action": optional client action}."""
    raw = (raw or "").strip()
    if not raw:
        return {"lines": []}
    try:
        argv = shlex.split(raw)
    except ValueError:
        return {"lines": [L("bash: syntax error: unexpected end of file", "err")]}
    cmd, args = argv[0], argv[1:]
    handler = COMMANDS.get(cmd)
    if handler is None:
        return {"lines": [L(f"Command '{cmd}' not found, did you mean 'dirb'? Type 'help' for a list of commands.", "err")]}
    return handler(progress, args)


# ---------------------------------------------------------------- commands
def c_help(progress, args):
    return {"lines": [L(line) for line in HELP.splitlines()]}


def c_ls(progress, args):
    show_all = any(a.startswith("-") and "a" in a for a in args)
    names = ([".", ".."] if show_all else []) + DIRS + list(FILES)
    if show_all:
        names.insert(2, ".bashrc")
    return {"lines": [L("  ".join(names), "accent")]}


def c_pwd(progress, args):
    return {"lines": [L(HOME)]}


def c_cd(progress, args):
    target = args[0] if args else "~"
    if target in ("~", HOME, ".", "..", "/") or target.rstrip("/") in DIRS:
        return {"lines": []}
    return {"lines": [L(f"bash: cd: {target}: No such file or directory", "err")]}


def c_cat(progress, args):
    if not args:
        return {"lines": []}
    out = []
    for name in args:
        if name in FILES:
            out += [L(line) for line in FILES[name].splitlines()]
        elif name.rstrip("/") in DIRS:
            out.append(L(f"cat: {name}: Is a directory", "err"))
        else:
            out.append(L(f"cat: {name}: No such file or directory", "err"))
    return {"lines": out}


def c_whoami(progress, args):
    return {"lines": [L("user")]}


def c_id(progress, args):
    return {"lines": [L("uid=1000(user) gid=1000(user) groups=1000(user)")]}


def c_hostname(progress, args):
    return {"lines": [L("thm")]}


def c_uname(progress, args):
    if args and args[0] in ("-a", "--all"):
        return {"lines": [L("Linux thm 6.8.0-1017-x86_64 #18-TryHackMe SMP x86_64 GNU/Linux")]}
    return {"lines": [L("Linux")]}


def c_date(progress, args):
    return {"lines": [L(datetime.now(timezone.utc).strftime("%a %b %d %H:%M:%S UTC %Y"))]}


def c_echo(progress, args):
    return {"lines": [L(" ".join(args))]}


def c_sudo(progress, args):
    return {"lines": [L("[sudo] password for user: ", "", 300),
                      L("Sorry, user is not allowed to run sudo on thm.", "err", 600)]}


def c_exit(progress, args):
    return {"lines": [L("logout")], "action": "close"}


def c_ping(progress, args):
    hosts = [a for a in args if not a.startswith("-")]
    if not hosts:
        return {"lines": [L("ping: usage error: Destination address required", "err")]}
    host = hosts[0]
    if host not in (HOST, HOST_IP):
        return {"lines": [L(f"ping: {host}: Temporary failure in name resolution", "err")]}
    out = [L(f"PING {HOST} ({HOST_IP}) 56(84) bytes of data.")]
    for i, ms in enumerate(["0.412", "0.398", "0.455", "0.401"], start=1):
        out.append(L(f"64 bytes from {HOST} ({HOST_IP}): icmp_seq={i} ttl=64 time={ms} ms", "", 700))
    out += [L(""), L(f"--- {HOST} ping statistics ---"),
            L("4 packets transmitted, 4 received, 0% packet loss, time 3004ms"),
            L("rtt min/avg/max/mdev = 0.398/0.416/0.455/0.022 ms")]
    return {"lines": out}


def c_nmap(progress, args):
    hosts = [a for a in args if not a.startswith("-")]
    if not hosts:
        return {"lines": [L("Nmap 7.94 ( https://nmap.org )"), L("Usage: nmap [Scan Type(s)] [Options] {target specification}")]}
    if hosts[0] not in (HOST, HOST_IP):
        return {"lines": [L(f"Failed to resolve \"{hosts[0]}\".", "err"),
                          L("WARNING: No targets were specified, so 0 hosts scanned.")]}
    return {"lines": [
        L("Starting Nmap 7.94 ( https://nmap.org )"),
        L(f"Nmap scan report for {HOST} ({HOST_IP})", "", 1200),
        L("Host is up (0.00041s latency)."),
        L("Not shown: 998 closed tcp ports (reset)"),
        L("PORT   STATE SERVICE"),
        L("22/tcp open  ssh", "ok"),
        L("80/tcp open  http", "ok"),
        L(""),
        L("Nmap done: 1 IP address (1 host up) scanned in 1.34 seconds"),
    ]}


def _parse_url(raw):
    url = urlparse(raw)
    if url.scheme not in ("http", "https") or not url.netloc:
        return None
    return url


def c_curl(progress, args):
    urls = [a for a in args if not a.startswith("-")]
    if not urls:
        return {"lines": [L("curl: try 'curl --help' or 'curl --manual' for more information", "err")]}
    raw = urls[0] if "://" in urls[0] else "http://" + urls[0]
    url = _parse_url(raw)
    if not url or url.hostname != HOST:
        return {"lines": [L(f"curl: (6) Could not resolve host: {urls[0].split('://')[-1].split('/')[0]}", "err")]}
    path = url.path.rstrip("/") or "/"
    if path == "/":
        body = ["<!DOCTYPE html>", "<html>", "<head><title>Fake Bank</title></head>",
                "<body>", "  <header>FAKE BANK</header>",
                f"  <p>Bank Account Number: {state.ACCOUNT_NUMBER}</p>",
                "  ...", "</body>", "</html>"]
    elif path == "/bank-transfer":
        body = ["<!DOCTYPE html>", "<html>", "<head><title>FakeBank Admin - Bank Transfer</title></head>",
                "<body>", "  <form method=\"post\"> ... deposit money ... </form>", "</body>", "</html>"]
    elif path == "/images":
        body = ["<html>", "<head><title>301 Moved Permanently</title></head>",
                "<body><center><h1>301 Moved Permanently</h1></center></body>", "</html>"]
    else:
        body = ["<html>", "<head><title>404 Not Found</title></head>",
                "<body><center><h1>404 Not Found</h1></center><hr><center>nginx</center></body>", "</html>"]
    return {"lines": [L(b) for b in body]}


def c_dirb(progress, args):
    if not args:
        return {"lines": [L(x) for x in DIRB_USAGE]}
    target = args[0]
    wordlist = next((a for a in args[1:] if not a.startswith("-")), WORDLIST)
    now = datetime.now(timezone.utc).strftime("%a %b %d %H:%M:%S %Y")
    url = _parse_url(target)
    if url is None:
        return {"lines": [L(x) for x in DIRB_BANNER] + [
            L(f"(!) FATAL: Invalid URL format: {target}/", "err"),
            L('    (Use: "http://host/" or "https://host/" for SSL)', "err"),
        ]}

    base = target if target.endswith("/") else target + "/"
    head = [L(x) for x in DIRB_BANNER] + [
        L(f"START_TIME: {now}"),
        L(f"URL_BASE: {base}"),
        L(f"WORDLIST_FILES: {wordlist}"),
        L(""),
        L("-----------------"),
        L(""),
    ]
    if url.hostname != HOST or url.scheme == "https":
        return {"lines": head + [
            L(f"GENERATED WORDS: {GENERATED}", "", 400),
            L(""),
            L(f"---- Scanning URL: {base} ----"),
            L(f"(!) FATAL: Too many errors connecting to host", "err", 1500),
            L(f"    (Possible cause: COULDNT CONNECT)", "err"),
            L(""),
            L("-----------------"),
            L(f"END_TIME: {now}"),
            L("DOWNLOADED: 0 - FOUND: 0"),
        ]}

    path = url.path.rstrip("/")
    found = []
    if path == "":
        found = [
            L(f"+ http://{HOST}/bank-transfer (CODE:200|SIZE:4663)", "ok", 1400),
            L(f"+ http://{HOST}/images (CODE:301|SIZE:179)", "ok", 1100),
        ]
        progress.add_event(state.EVENT_DIRB_SCAN)

    return {"lines": head + [
        L(f"GENERATED WORDS: {GENERATED}", "", 400),
        L(""),
        L(f"---- Scanning URL: {base} ----", "accent", 300),
        *found,
        L("", "", 900),
        L("-----------------"),
        L(f"END_TIME: {now}"),
        L(f"DOWNLOADED: {GENERATED} - FOUND: {len(found)}"),
    ]}


COMMANDS = {
    "help": c_help, "ls": c_ls, "ll": c_ls, "pwd": c_pwd, "cd": c_cd, "cat": c_cat,
    "whoami": c_whoami, "id": c_id, "hostname": c_hostname, "uname": c_uname,
    "date": c_date, "echo": c_echo, "sudo": c_sudo, "exit": c_exit,
    "ping": c_ping, "nmap": c_nmap, "curl": c_curl, "dirb": c_dirb,
}

"""Fail if source code references a URL host outside the allowlist.

The recipes send the API key only to api.firmable.com. A new host in code
needs a maintainer to look at why it is there.
"""

import re
import subprocess
import sys

ALLOWED_HOSTS = {
    "api.firmable.com",
    "app.firmable.com",
    "docs.firmable.com",
    "platform.firmable.com",
    "www.w3.org",  # SVG and XHTML namespaces in report templates
    "127.0.0.1",
    "localhost",
}
# Reserved for documentation and tests by RFC 2606, so they never resolve.
ALLOWED_SUFFIXES = (".example", ".test", ".invalid")

CODE_GLOBS = ["*.py", "*.ts", "*.js", "*.mjs", "*.cjs", "*.sh"]
# Tests run offline in CI with no API key, and use dummy URLs with single-letter hosts.
TEST_PATHS = [":!:**/tests/**", ":!:**/*.test.ts", ":!:**/*.spec.ts"]
URL = re.compile(r"https?://([A-Za-z0-9.\-]+)")


def tracked_files():
    out = subprocess.run(
        ["git", "ls-files", "--", *CODE_GLOBS, *TEST_PATHS], check=True, capture_output=True, text=True
    ).stdout
    return [line for line in out.splitlines() if line]


def allowed(host):
    host = host.lower().rstrip(".")
    return host in ALLOWED_HOSTS or host.endswith(ALLOWED_SUFFIXES)


def main():
    failures = 0
    for path in tracked_files():
        with open(path, encoding="utf-8", errors="replace") as f:
            for lineno, line in enumerate(f, 1):
                for host in URL.findall(line):
                    if not allowed(host):
                        failures += 1
                        print(f"::error file={path},line={lineno}::Host not on allowlist: {host}")
    if failures:
        print(f"{failures} reference(s) to hosts outside the allowlist.")
        print("If a host is needed, add it to ALLOWED_HOSTS in .github/scripts/check_hosts.py.")
        return 1
    print("All hosts in code are on the allowlist.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

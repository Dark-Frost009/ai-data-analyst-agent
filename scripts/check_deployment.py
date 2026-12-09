"""Small, unauthenticated availability probe; never submits data or spends tokens.

Streamlit Community Cloud puts an app to sleep after a period without visitors.
A sleeping app does not answer its health endpoint; Community Cloud answers
instead, with a redirect away from the app or a 4xx response, and only a
visitor clicking the wake button brings it back. That is expected for a free
demo, so it is reported as a warning rather than a failed run. Server errors,
timeouts and connection failures still fail the run.
"""
import http.cookiejar
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

APP_HOST = "groq-data-analyst.streamlit.app"
URL = f"https://{APP_HOST}/~/+/_stcore/health"


def _annotate(level, message):
    """Print a GitHub Actions annotation, or a plain line elsewhere."""
    if os.environ.get("GITHUB_ACTIONS") == "true":
        print(f"::{level}::{message}")
    else:
        print(f"{level.upper()}: {message}")


def probe(url=URL, timeout=20):
    """Return ("ok" | "asleep" | "down", detail)."""
    request = urllib.request.Request(url, headers={"User-Agent": "AI-Analyst-Healthcheck/1"})
    # Community Cloud redirects may establish a routing cookie first.
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    try:
        with opener.open(request, timeout=timeout) as response:
            final_host = urllib.parse.urlsplit(response.geturl()).hostname
            body = response.read(1024).decode("utf-8", "replace").strip().lower()
            if response.status == 200 and body == "ok" and final_host == APP_HOST:
                return "ok", "HTTP 200 ok"
            return "asleep", f"HTTP {response.status} from {final_host} (not the app's health response)"
    except urllib.error.HTTPError as exc:
        final_host = urllib.parse.urlsplit(exc.geturl() or url).hostname
        if 400 <= exc.code < 500:
            return "asleep", f"HTTP {exc.code} from {final_host}"
        return "down", f"HTTP {exc.code} from {final_host}"
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return "down", f"{type(exc).__name__}: {exc}"


def main():
    state, detail = probe()
    if state == "ok":
        print("Deployment health: OK (server availability only; authenticated analysis requires a separate smoke test)")
        return 0
    if state == "asleep":
        _annotate(
            "warning",
            f"App did not answer its health check ({detail}). It is most likely asleep after "
            f"inactivity; open https://{APP_HOST}/ and click the wake button. If it does not wake, "
            "check the app's logs on share.streamlit.io.",
        )
        return 0
    _annotate("error", f"Deployment health check failed: {detail}")
    return 1


if __name__ == "__main__":
    sys.exit(main())

"""Pre project generation hook."""

import sys
import urllib.error
import urllib.request

EXIT_SUCCESS = 0
_PYPI_JSON_URL = "https://pypi.org/pypi/{package_name}/json"
_TIMEOUT_SECONDS = 3.0
_HTTP_OK = 200
_HTTP_NOT_FOUND = 404


def is_name_taken_on_pypi(
    package_name: str,
    timeout: float = _TIMEOUT_SECONDS,
) -> bool | None:
    """
    Check whether a package name is already registered on PyPI.

    Args:
        package_name: The package name to look up.
        timeout: How long to wait for a response, in seconds.

    Returns:
        True if a project with this name exists on PyPI, False if the
        name looks available, or None if this could not be determined
        (for example, there is no internet connection).

    """
    url = _PYPI_JSON_URL.format(package_name=package_name)
    try:
        with urllib.request.urlopen(url, timeout=timeout) as response:  # noqa: S310
            return response.status == _HTTP_OK
    except urllib.error.HTTPError as error:
        if error.code == _HTTP_NOT_FOUND:
            return False
        return None
    except (urllib.error.URLError, TimeoutError, OSError):
        return None


def main(package_name: str) -> int:
    """
    Warn if the chosen package name is already taken on PyPI.

    Args:
        package_name: The package name chosen for the new project.

    Returns:
        Always exit success: this check is advisory only and must never
        block project generation, since PyPI may be unreachable, or the
        name may be intentionally reused (for example, regenerating an
        existing project).

    """
    taken = is_name_taken_on_pypi(package_name)
    if taken:
        print(
            f"\nWarning: a package named '{package_name}' already exists "
            f"on PyPI (https://pypi.org/project/{package_name}/).\n"
            "You can still continue, but you may want to choose a "
            "different package_name before publishing.\n",
        )
    elif taken is None:
        print(
            f"\nCould not check PyPI for '{package_name}' (no internet "
            "connection?). Skipping the package name availability "
            "check.\n",
        )
    return EXIT_SUCCESS


if __name__ == "__main__":
    sys.exit(main("{{ cookiecutter.package_name }}"))
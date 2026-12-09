import base64
import hashlib
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import unquote

_API_ROOT = Path(__file__).resolve().parent.parent
_SWAGGER_UI_PATH = _API_ROOT / "static" / "api-docs" / "swagger-ui"
_IMAGES_DIRECTORY_NAME = "images"
_COPIED_FILE_NAMES = (
    "swagger-ui-bundle.js",
    "swagger-ui-bundle.js.LICENSE.txt",
    "favicon-32x32.png",
    "LICENSE",
    "NOTICE",
)
_STYLESHEET_FILE_NAME = "swagger-ui.css"
_DATA_URL_PATTERN = re.compile(r'url\("(data:(?:[^"\\]|\\.)*)"\)|url\((data:[^)"]*)\)')
_DATA_URL_PARTS_PATTERN = re.compile(r"^data:image/([a-z+]+)(;[^,]*)?,(.*)$", re.S)
_CSS_ESCAPE_PATTERN = re.compile(r"\\(.)", re.S)
_BASE64_MARKER = ";base64"
_SVG_MEDIA_SUBTYPE = "svg+xml"
_SVG_EXTENSION = "svg"
_JPEG_MEDIA_SUBTYPE = "jpeg"
_JPEG_EXTENSION = "jpg"
_IMAGE_NAME_HASH_LENGTH = 16
_EXPECTED_ARGUMENT_COUNT = 2


def _get_image_extension(media_subtype: str) -> str:
    if media_subtype == _SVG_MEDIA_SUBTYPE:
        return _SVG_EXTENSION
    if media_subtype == _JPEG_MEDIA_SUBTYPE:
        return _JPEG_EXTENSION
    return media_subtype


def _get_image_bytes(parameters: str, payload: str) -> bytes:
    if parameters.endswith(_BASE64_MARKER):
        return base64.b64decode(payload)
    return unquote(_CSS_ESCAPE_PATTERN.sub(r"\1", payload)).encode()


def _write_image_and_get_url(data_url: str, images_path: Path) -> str:
    data_url_parts = _DATA_URL_PARTS_PATTERN.match(data_url)
    if data_url_parts is None:
        raise ValueError(data_url[:80])
    media_subtype, parameters, payload = data_url_parts.groups()
    image_bytes = _get_image_bytes(parameters or "", payload)
    image_name = (
        f"{hashlib.sha256(image_bytes).hexdigest()[:_IMAGE_NAME_HASH_LENGTH]}"
        f".{_get_image_extension(media_subtype)}"
    )
    (images_path / image_name).write_bytes(image_bytes)
    return f'url("{_IMAGES_DIRECTORY_NAME}/{image_name}")'


# NOTE: the site's CSP has no img-src, so default-src 'self' blocks the stylesheet's data: images; each becomes a file beside it and the look stays the same
def _write_stylesheet_with_image_files(package_path: Path) -> None:
    images_path = _SWAGGER_UI_PATH / _IMAGES_DIRECTORY_NAME
    images_path.mkdir(parents=True, exist_ok=True)
    stylesheet = (package_path / _STYLESHEET_FILE_NAME).read_text()
    (_SWAGGER_UI_PATH / _STYLESHEET_FILE_NAME).write_text(
        _DATA_URL_PATTERN.sub(
            lambda match: _write_image_and_get_url(
                match.group(1) or match.group(2), images_path
            ),
            stylesheet,
        )
    )


def main() -> int:
    if len(sys.argv) != _EXPECTED_ARGUMENT_COUNT:
        sys.stderr.write("usage: vendor_swagger_ui.py <extracted npm package path>\n")
        return 1
    package_path = Path(sys.argv[1])
    shutil.rmtree(_SWAGGER_UI_PATH, ignore_errors=True)
    _SWAGGER_UI_PATH.mkdir(parents=True)
    for file_name in _COPIED_FILE_NAMES:
        shutil.copyfile(package_path / file_name, _SWAGGER_UI_PATH / file_name)
    _write_stylesheet_with_image_files(package_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())

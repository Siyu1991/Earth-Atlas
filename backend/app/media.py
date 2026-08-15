from collections.abc import Iterable

from fastapi import Request


RESOURCE_PIC_URL_PREFIX = "/resource_pic/"


def public_image_urls(
    request: Request, image_urls: Iterable[str] | None
) -> list[str] | None:
    if not image_urls:
        return None
    result: list[str] = []
    for value in image_urls:
        url = str(value)
        if url.startswith(RESOURCE_PIC_URL_PREFIX):
            path = url.removeprefix(RESOURCE_PIC_URL_PREFIX)
            result.append(str(request.url_for("resource_pic", path=path)))
        else:
            result.append(url)
    return result

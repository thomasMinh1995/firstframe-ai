"""Bounded HTTP framing for synchronous Writer workers. One event loop per call."""
import asyncio
import json
import re
import typing
from collections.abc import Generator
from contextlib import aclosing, asynccontextmanager

import httpx

from app.application.ai_provider import (
    ProviderRequestError,
    ProviderTimeoutError,
    StructuredRequest,
)
from app.application.stream_control import cancellation_point

# Includes escaped structured output, reasoning and per-token protocol metadata.
WIRE_LIMIT = 16 * 1024 * 1024


def writer_request(request: StructuredRequest) -> bool:
    # Loading API schemas at import time would re-enter the provider factory.
    from app.api.schemas.screenplays import BlockRevisionResult, SceneWritingResult

    return (request.stage == "screenplay_generation"
            and request.response_model in (SceneWritingResult, BlockRevisionResult))


def json_object(text: str) -> dict:
    def unique(pairs):
        obj = dict(pairs)
        if len(obj) != len(pairs):
            raise ValueError("Duplicate field")
        return obj

    def invalid(value):
        raise ValueError("Not JSON")

    value = json.loads(text, object_pairs_hook=unique, parse_constant=invalid)
    if not isinstance(value, dict):
        raise TypeError("Expected object")
    return value


@asynccontextmanager
async def _post(url, body, timeout, headers):
    # The high-level HTTP client logs the full Vertex project URL at INFO.
    # A direct transport also avoids redirects, retries and environment proxies.
    async with httpx.AsyncHTTPTransport(trust_env=False, retries=0) as transport:
        request = httpx.Request(
            "POST", url, json=body, headers={"Accept-Encoding": "identity", **headers},
            extensions={"timeout": httpx.Timeout(timeout).as_dict()},
        )
        async with aclosing(await transport.handle_async_request(request)) as response:
            yield request, response


async def _lines(url, body, timeout, headers, sse):
    async with _post(url, body, timeout, headers) as (request, response):
        if response.headers.get("content-encoding", "identity").lower() != "identity":
            raise ProviderRequestError("Unexpected stream encoding")
        if response.status_code != 200:
            error = bytearray()
            if response.status_code in (429, 503):
                async for data in response.aiter_bytes():
                    if len(error) + len(data) > 65536:
                        raise ProviderRequestError("Oversized provider rejection")
                    error.extend(data)
            raise httpx.HTTPStatusError("Stream refused", request=request,
                                        response=httpx.Response(response.status_code, content=bytes(error)))
        line, remaining = bytearray(), WIRE_LIMIT
        after_cr = False
        async for data in response.aiter_bytes():
            remaining -= len(data)
            if remaining < 0:
                raise ValueError("Stream too large")
            if after_cr:
                data = data.removeprefix(b"\n")
            after_cr = sse and data.endswith(b"\r")
            start = 0
            for end in re.finditer(rb"\r\n?|\n" if sse else rb"\n", data):
                line.extend(data[start:end.start()])
                yield line.decode("utf-8")
                line.clear()
                start = end.end()
            line.extend(data[start:])
        if line:
            raise ValueError("Missing line ending")


def post_lines(url: str, body: dict, timeout: float, *, headers=None, sse=False) -> Generator[str, None, None]:
    return iter_stream(_lines(url, body, timeout, headers or {}, sse), timeout)


_Event = typing.TypeVar("_Event")


def iter_stream(events: typing.AsyncGenerator[_Event, None], timeout: float) -> Generator[_Event, None, None]:
    """Cancel the actual pending read, even before headers or between SDK events."""
    async def read():
        pending = asyncio.create_task(anext(events))
        try:
            while True:
                left = deadline - loop.time()
                if left <= 0:
                    raise ProviderTimeoutError("Stream deadline elapsed")
                if (await asyncio.wait({pending}, timeout=min(left, 0.1)))[0]:
                    result = pending.result()
                    if loop.time() >= deadline:
                        raise ProviderTimeoutError("Stream deadline elapsed")
                    return result
                cancellation_point()
        finally:
            if not pending.done():
                pending.cancel()
                await asyncio.gather(pending, return_exceptions=True)

    with asyncio.Runner() as runner:
        loop = runner.get_loop()
        deadline = loop.time() + timeout
        check_at = 0.0
        try:
            while True:
                try:
                    event = runner.run(read())
                except StopAsyncIteration:
                    return
                # Even a busy provider may send only heartbeats or reasoning.
                if loop.time() >= check_at:
                    cancellation_point()
                    check_at = loop.time() + 0.1
                yield event
        except httpx.TimeoutException:
            raise ProviderTimeoutError("Stream timed out") from None
        finally:
            runner.run(events.aclose())

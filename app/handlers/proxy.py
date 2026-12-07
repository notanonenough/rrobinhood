import logging
from urllib.parse import urlsplit, urlunsplit

import aiohttp
from aiohttp import web

from app.context import AppContext

logger = logging.getLogger(__name__)


class ProxyHandler:
    def __init__(self, ctx: AppContext):
        self.ctx = ctx

    async def handle(self, request: web.Request) -> web.Response:
        upstream = urlsplit(self.ctx.balancer.select_host().name)
        path = f"{upstream.path.rstrip('/')}/{request.rel_url.raw_path.lstrip('/')}"
        target_url = urlunsplit((upstream.scheme, upstream.netloc, path, request.rel_url.raw_query_string, ''))
        data = await request.read()

        try:
            async with aiohttp.ClientSession(auto_decompress=False) as session:
                async with session.request(
                    request.method,
                    target_url,
                    headers=request.headers,
                    data=data,
                    allow_redirects=False,
                ) as response:
                    body = await response.read()
                    headers = response.headers.copy()
                    headers.popall('Transfer-Encoding', None)
                    status = response.status
        except TimeoutError:
            logger.warning('Upstream request timed out')
            raise web.HTTPGatewayTimeout() from None
        except aiohttp.ClientError:
            logger.warning('Upstream request failed')
            raise web.HTTPBadGateway() from None

        logger.info('Upstream returned HTTP %d', status)
        return web.Response(body=body, status=status, headers=headers)

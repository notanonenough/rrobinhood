import argparse
import logging

from aiohttp import web

from app.context import AppContext
from app.routes import setup_routes
from balance.factories import BalancerFactory

async def create_app(args):
    app = web.Application()
    ctx = AppContext(args.config_path, BalancerFactory.arg_to_balancer(args.balancer))

    app.on_startup.append(ctx.on_startup)
    app.on_shutdown.append(ctx.on_shutdown)

    setup_routes(app, ctx)

    return app


def parse_args():
    parser = argparse.ArgumentParser(description='An asynchronous HTTP load balancer')
    parser.add_argument('--host', default='127.0.0.1', help='Address to listen on (default: 127.0.0.1)')
    parser.add_argument('--port', '-p', type=int, default=8000)
    parser.add_argument('--config-path', '-c', type=str, default="rrhood.yml")
    parser.add_argument('--balancer', '-b', choices=('rr', 'rr+'), default='rr')
    return parser.parse_args()


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO, format='%(levelname)s %(message)s')
    args = parse_args()
    web.run_app(create_app(args), host=args.host, port=args.port, access_log=None)

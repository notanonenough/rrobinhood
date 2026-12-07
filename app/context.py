import logging
import typing as tp
from app.yaml_reader import YamlReader
from balance.abstract import AbstractBalancer
from balance.mixins import HealthCheckMixin

logger = logging.getLogger(__name__)


class AppContext:
    def __init__(self, config_path: str, balancer: tp.Type[AbstractBalancer]):
        self.yaml: YamlReader = YamlReader(config_path)
        self.balancer_class = balancer
        self.balancer: tp.Optional[AbstractBalancer] = None

    async def on_startup(self, app=None):
        config = self.yaml.parse()
        self.balancer = self.balancer_class(config["hosts"])
        logger.info('Configured %d upstream servers', len(config['hosts']))

    async def on_shutdown(self, app=None):
        if issubclass(self.balancer_class, HealthCheckMixin):
            self.balancer.running = False

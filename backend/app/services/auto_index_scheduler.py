
import logging
import os

from apscheduler.schedulers.background import (
    BackgroundScheduler
)

from backend.app.services.auto_index_service import (
    auto_index_service
)


logger = logging.getLogger("memora.index_scheduler")


class AutoIndexScheduler:

    def __init__(self):

        self.scheduler = BackgroundScheduler(
            timezone="UTC"
        )

    def process_indexing(self):

        try:

            auto_index_service.process()

        except Exception as error:

            logger.error(

                "Indexing scheduler failed | error=%s",

                type(error).__name__
            )

    def start(self):

        if not auto_index_service.is_enabled():

            logger.info(
                "Automatic semantic indexing disabled"
            )

            return

        if not auto_index_service.allowed_users():

            logger.warning(
                "Automatic indexing has no authorized users"
            )

            return

        if self.scheduler.running:

            return

        interval = max(

            30,

            int(os.getenv(
                "AUTO_INDEX_INTERVAL_SECONDS",
                "60"
            ))
        )

        self.scheduler.add_job(

            self.process_indexing,

            trigger="interval",

            seconds=interval,

            id="automatic_semantic_indexing",

            replace_existing=True,

            max_instances=1,

            coalesce=True,

            misfire_grace_time=60
        )

        self.scheduler.start()

        logger.info(

            "Automatic semantic indexing started | "
            "interval=%ss",

            interval
        )

    def stop(self):

        if self.scheduler.running:

            self.scheduler.shutdown(wait=True)

            logger.info(
                "Automatic semantic indexing stopped"
            )


auto_index_scheduler = AutoIndexScheduler()


import os
import logging
import threading

import pystray

from PIL import Image, ImageDraw

from companion.config import config

from companion.notification_service import (
    notification_service,
)


logger = logging.getLogger("memora.companion.tray")


class TrayService:

    def __init__(self):

        self.paused = threading.Event()

        self.stop_requested = threading.Event()

        self.icon = None

    def create_icon(self):

        image = Image.new(
            "RGBA",
            (64, 64),
            (0, 0, 0, 0),
        )

        draw = ImageDraw.Draw(image)

        draw.rounded_rectangle(
            (2, 2, 62, 62),
            radius=14,
            fill="#111827",
        )

        draw.line(
            [
                (14, 47),
                (14, 18),
                (32, 36),
                (50, 18),
                (50, 47),
            ],
            fill="#FFFFFF",
            width=6,
            joint="curve",
        )

        return image

    def get_status(self, item):

        if self.paused.is_set():

            return "Status: Paused"

        return "Status: Monitoring"

    def toggle_monitoring(self, icon, item):

        if self.paused.is_set():

            self.paused.clear()

            icon.title = "MEMORA - Monitoring"

            notification_service.monitoring_resumed()

            logger.info("Monitoring resumed")

        else:

            self.paused.set()

            icon.title = "MEMORA - Paused"

            notification_service.monitoring_paused()

            logger.info("Monitoring paused")

        icon.update_menu()

    def toggle_label(self, item):

        if self.paused.is_set():

            return "Resume monitoring"

        return "Pause monitoring"

    def open_folder(self, icon, item):

        try:

            os.startfile(
                str(config.WATCH_DIRECTORY)
            )

        except OSError:

            logger.warning(
                "Could not open monitored folder"
            )

    def exit_application(self, icon, item):

        self.stop_requested.set()

        icon.stop()

    def start(self):

        menu = pystray.Menu(

            pystray.MenuItem(
                self.get_status,
                None,
                enabled=False,
            ),

            pystray.Menu.SEPARATOR,

            pystray.MenuItem(
                self.toggle_label,
                self.toggle_monitoring,
            ),

            pystray.MenuItem(
                "Open MEMORA Inbox",
                self.open_folder,
            ),

            pystray.Menu.SEPARATOR,

            pystray.MenuItem(
                "Exit MEMORA",
                self.exit_application,
            ),
        )

        self.icon = pystray.Icon(
            "MEMORA",
            self.create_icon(),
            "MEMORA - Monitoring",
            menu,
        )

        self.icon.run_detached()

    def stop(self):

        self.stop_requested.set()

        if self.icon is not None:

            self.icon.stop()


tray_service = TrayService()

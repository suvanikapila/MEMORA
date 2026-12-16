from logging.config import fileConfig

from alembic import context

from backend.app.database import Base, engine

from backend.app.models.reminder import Reminder
from backend.app.models.user import User
from backend.app.models.information import Information
from backend.app.models.memory_chunk import MemoryChunk
from backend.app.models.connected_account import ConnectedAccount
from backend.app.models.oauth_state import OAuthState
from backend.app.models.agent_action import AgentAction
from backend.app.models.indexing_state import IndexingState

from backend.app.models.conversation import Conversation
from backend.app.models.conversation_message import ConversationMessage


config = context.config


if config.config_file_name is not None:

    fileConfig(config.config_file_name)


target_metadata = Base.metadata


def run_migrations_offline():

    context.configure(
        url=engine.url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"}
    )

    with context.begin_transaction():

        context.run_migrations()


def run_migrations_online():

    with engine.connect() as connection:

        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True
        )

        with context.begin_transaction():

            context.run_migrations()


if context.is_offline_mode():

    run_migrations_offline()

else:

    run_migrations_online()
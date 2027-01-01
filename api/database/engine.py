from asyncio import Semaphore, timeout
from collections.abc import AsyncGenerator, Generator
from contextlib import asynccontextmanager

from fastapi import Depends
from sqlalchemy.exc import TimeoutError as ConnectionTimeoutError
from sqlmodel import Session, create_engine

from settings import settings

_READ_ONLY_OPTION = "-c default_transaction_read_only=on"
_STATEMENT_TIMEOUT_MILLISECONDS = 30_000
_CONNECTION_OPTIONS = (
    f"{_READ_ONLY_OPTION} -c statement_timeout={_STATEMENT_TIMEOUT_MILLISECONDS}"
)
_SEARCH_STATEMENT_TIMEOUT_MILLISECONDS = 10_000
# NOTE: off, so a capped count's sequential scan of speech always starts at block 0; on, it starts where the last LIMIT-cut scan stopped, so each run reads pages no earlier run cached
_UNSYNCHRONIZED_SEQUENTIAL_SCANS_OPTION = "-c synchronize_seqscans=off"
# NOTE: no parallel workers, because the database has one shared vCPU, where workers take turns with their leader, and every search plan that chose them ran faster without them even on eight cores
_NO_PARALLEL_WORKERS_OPTION = "-c max_parallel_workers_per_gather=0"
# NOTE: 8MB of work_mem, because rum sorts every match of a common word before it returns the first, and at the server's 2MB that sort spills to disk; 8MB took most of the gain, and the worst case is 3 running searches at 8MB each
_SEARCH_WORK_MEM_OPTION = "-c work_mem=8MB"
# NOTE: no JIT, because on the 3 December restore JIT changed no search's plan and made none faster, and the statements it compiled, report matches with a question part, ran up to about 0.5 s slower for the compile
_NO_JIT_OPTION = "-c jit=off"
# NOTE: 64 pages asked from the disk at once in a bitmap scan, where the server asks for 4, because a first search waits mostly for paragraphs that are not in memory; on the live database a page took about 0.14 ms at 64 and 0.21 ms at 4; the setting changes how a plan reads and never which plan is chosen
_READ_AHEAD_OPTION = "-c effective_io_concurrency=64"
_SEARCH_CONNECTION_OPTIONS = (
    f"{_READ_ONLY_OPTION} -c statement_timeout={_SEARCH_STATEMENT_TIMEOUT_MILLISECONDS}"
    f" {_UNSYNCHRONIZED_SEQUENTIAL_SCANS_OPTION} {_NO_PARALLEL_WORKERS_OPTION}"
    f" {_SEARCH_WORK_MEM_OPTION} {_NO_JIT_OPTION} {_READ_AHEAD_OPTION}"
)
_POOL_SIZE = 5
_MAX_OVERFLOW = 5
_SEARCH_POOL_SIZE = 3
_SEARCH_MAX_OVERFLOW = 2
# NOTE: two below the pool's 10, because the coverage page and the cache fill each hold one connection while they ask for a second, so with 10 slots every connection could be held by a request waiting for another
_CONNECTION_SLOT_COUNT = 8
_CONNECTION_SLOT_TIMEOUT_SECONDS = 30
_NO_CONNECTION_SLOT_MESSAGE = (
    f"no connection slot came free in {_CONNECTION_SLOT_TIMEOUT_SECONDS} seconds"
)

engine = create_engine(
    settings.database_url,
    connect_args={"options": _CONNECTION_OPTIONS},
    pool_size=_POOL_SIZE,
    max_overflow=_MAX_OVERFLOW,
    pool_pre_ping=True,
)

search_engine = create_engine(
    settings.database_url,
    connect_args={"options": _SEARCH_CONNECTION_OPTIONS},
    pool_size=_SEARCH_POOL_SIZE,
    max_overflow=_SEARCH_MAX_OVERFLOW,
    pool_pre_ping=True,
)


_connection_slots = Semaphore(_CONNECTION_SLOT_COUNT)


# NOTE: a request waits here on the event loop, before it takes a worker thread. A request needs a second thread to write its answer before it gives its connection back, so when about 50 came at once the ones waiting for a connection held all 40 threads and every page hung (1 January 2027)
async def get_connection_slot() -> AsyncGenerator[None, None]:
    try:
        async with timeout(_CONNECTION_SLOT_TIMEOUT_SECONDS):
            await _connection_slots.acquire()
    except TimeoutError:
        raise ConnectionTimeoutError(_NO_CONNECTION_SLOT_MESSAGE)
    try:
        yield
    finally:
        _connection_slots.release()


hold_connection_slot = asynccontextmanager(get_connection_slot)


def get_session(
    _: None = Depends(get_connection_slot),
) -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session


def get_search_session() -> Generator[Session, None, None]:
    with Session(search_engine) as session:
        yield session

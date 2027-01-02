#!/usr/bin/env python3
"""Actual local asyncio, thread and file barriers; no external services."""
import asyncio
import hashlib
import json
from pathlib import Path
import platform
import tempfile
import threading
import asyncio.taskgroups
import asyncio.tasks
import asyncio.timeouts
import asyncio.threads
import concurrent.futures._base
import concurrent.futures.thread


async def gather_example():
    started=asyncio.Event(); gate=asyncio.Event(); events=[]; lock=asyncio.Lock()
    async def slow():
        started.set(); await gate.wait()
        events.append(['write',lock.locked()]); return 'finished'
    async def fail():
        await started.wait(); raise ValueError('deliberate')
    async with lock:
        s=asyncio.create_task(slow())
        aggregate=asyncio.gather(s,fail())
        try: await aggregate
        except ValueError: events.append(['first_error',s.done()]); cancelled=aggregate.cancel()
    events.append(['owner_released',lock.locked()])
    gate.set(); await asyncio.gather(s,return_exceptions=True)
    assert events==[['first_error',False],['owner_released',False],['write',False]] and not cancelled
    return {'events':events,'aggregate_cancel_after_exception':cancelled}


async def taskgroup_example():
    started=asyncio.Event(); never=asyncio.Event(); cleanup_started=asyncio.Event(); cleanup_gate=asyncio.Event(); events=[]; lock=asyncio.Lock()
    async def slow():
        started.set()
        try:
            await never.wait(); events.append(['write',lock.locked()])
        except asyncio.CancelledError:
            events.append(['cancel_requested',lock.locked()]); cleanup_started.set()
            await cleanup_gate.wait(); events.append(['cleanup_done',lock.locked()]); raise
    async def fail():
        await started.wait(); raise ValueError('deliberate')
    async def owner():
        async with lock:
            try:
                async with asyncio.TaskGroup() as group:
                    group.create_task(slow()); group.create_task(fail())
            except* ValueError as exc:
                events.append(['group_error_after_drain',len(exc.exceptions),lock.locked()])
        events.append(['owner_released',lock.locked()])
    parent=asyncio.create_task(owner())
    await cleanup_started.wait()
    observation={'parent_done':parent.done(),'owner_lock':lock.locked()}
    cleanup_gate.set(); await parent
    assert observation=={'parent_done':False,'owner_lock':True}
    assert events==[['cancel_requested',True],['cleanup_done',True],['group_error_after_drain',1,True],['owner_released',False]]
    return {'while_cleanup_pending':observation,'events':events}


async def thread_example(path,cooperate):
    loop=asyncio.get_running_loop(); started=asyncio.Event(); finished=asyncio.Event(); gate=threading.Event(); stop=threading.Event(); events=[]; lock=asyncio.Lock()
    # The thread is an underlying producer outside the cancellation semantics of an awaiter.
    def producer():
        loop.call_soon_threadsafe(started.set)
        gate.wait()
        if not stop.is_set():
            path.write_text('late-example-body\n',encoding='utf-8')
        loop.call_soon_threadsafe(finished.set)
    async def wrap():
        try: await asyncio.to_thread(producer)
        except asyncio.CancelledError:
            events.append(['awaiter_cancelled',finished.is_set(),lock.locked()])
            if cooperate:
                stop.set(); gate.set(); await finished.wait()
                events.append(['producer_end_marker',finished.is_set(),lock.locked()])
            raise
    async def fail():
        await started.wait();raise ValueError('deliberate')
    async with lock:
        try:
            async with asyncio.TaskGroup() as group:
                group.create_task(wrap());group.create_task(fail())
        except* ValueError:
            events.append(['group_error_after_coroutine_drain',finished.is_set(),lock.locked()])
    events.append(['owner_released',lock.locked()])
    at_release={'producer_end_marker':finished.is_set(),'file_exists':path.exists()}
    # Uncooperative thread remains live even after owner and TaskGroup finished; release its gate and wait for its declared last side-effect boundary.
    gate.set();await finished.wait()
    after={'producer_end_marker':finished.is_set(),'file_exists':path.exists(),
           'body':path.read_text(encoding='utf-8') if path.exists() else None}
    if cooperate:
        assert at_release=={'producer_end_marker':True,'file_exists':False} and not after['file_exists']
    else:
        assert at_release=={'producer_end_marker':False,'file_exists':False} and after['file_exists']
    return {'cooperative':cooperate,'events':events,'at_release':at_release,'after_producer_end_marker':after}


async def shield_timeout_example():
    started=asyncio.Event(); gate=asyncio.Event(); completed=asyncio.Event()
    async def producer():
        started.set();await gate.wait();completed.set();return 'done'
    p=asyncio.create_task(producer());await started.wait()
    try:
        async with asyncio.timeout(None) as deadline:
            # Controlled immediate deadline; no assumption about wall-clock scheduling duration.
            deadline.reschedule(asyncio.get_running_loop().time())
            await asyncio.shield(p)
    except TimeoutError:
        at_timeout={'task_done':p.done(),'producer_done':completed.is_set(),'cancelled':p.cancelled()}
    gate.set();r=await p
    assert at_timeout=={'task_done':False,'producer_done':False,'cancelled':False} and r=='done'
    return {'caller_timeout':at_timeout,'later_producer_result':r}


async def main():
    with tempfile.TemporaryDirectory() as d:
        root=Path(d)
        r={'python':platform.python_version(),'source_sha256':{m.__name__:hashlib.sha256(Path(m.__file__).read_bytes()).hexdigest()
                    for m in (asyncio.taskgroups,asyncio.tasks,asyncio.timeouts,asyncio.threads,concurrent.futures._base,concurrent.futures.thread)},
           'gather_first_error':await gather_example(), 'taskgroup_join':await taskgroup_example(),
           'thread_uncooperative':await thread_example(root/'late-write.txt',False),
           'thread_cooperative_join':await thread_example(root/'stopped.txt',True),
           'shield_timeout':await shield_timeout_example()}
        print(json.dumps(r,ensure_ascii=False,indent=2))
if __name__=='__main__':asyncio.run(main())

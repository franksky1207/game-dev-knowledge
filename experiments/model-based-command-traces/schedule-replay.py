#!/usr/bin/env python3
"""Controlled asyncio yield points, isolated two-writer model; no real database."""
import asyncio
import itertools
import json
import platform
import random


async def exercise(order=None, seed=None, check_at_commit=True, noise=False, strict_trace=None, noise_label='AA.unrelated'):
    waiting = {}
    trace = []
    state = {'generation': 1, 'balance': 100, 'audit': [], 'seen': []}
    result = {}
    tasks = []
    rng = random.Random(seed)

    async def point(name):
        assert name not in waiting
        permit = asyncio.get_running_loop().create_future()
        waiting[name] = permit
        await permit

    async def first_writer():
        await point('A.check')
        valid = state['generation'] == 1
        await point('A.commit')
        if valid and (not check_at_commit or state['generation'] == 1):
            # In this model, no await occurs during the authority check+commit.
            state['balance'] -= 20
            state['audit'].append(('A', 1, state['generation']))
            result['A'] = 'accepted'
        else:
            result['A'] = 'rejected'

    async def new_writer():
        await point('B.takeover')
        state['generation'] = 2
        await point('B.commit')
        state['balance'] -= 30
        state['audit'].append(('B', 2, state['generation']))
        result['B'] = 'accepted'

    async def telemetry():
        await point(noise_label)
        state['seen'].append('telemetry')

    funcs = [first_writer, new_writer] + ([telemetry] if noise else [])
    tasks = [asyncio.create_task(f()) for f in funcs]
    await asyncio.sleep(0)  # only explicit yield-point tasks are tested
    try:
        i = 0
        while waiting:
            ready = sorted(waiting)
            if strict_trace is not None:
                if i >= len(strict_trace) or ready != strict_trace[i]['ready']:
                    return {'replay': 'diverged', 'step': i, 'ready': ready,
                            'expected': strict_trace[i]['ready'] if i < len(strict_trace) else None}
                name = strict_trace[i]['choice']
            elif order is not None:
                name = order[i]
            else:
                name = rng.choice(ready)
            assert name in waiting, (name, ready)
            trace.append({'ready': ready, 'choice': name})
            waiting.pop(name).set_result(None)
            await asyncio.sleep(0)
            i += 1
        await asyncio.gather(*tasks)
        if strict_trace is not None and i != len(strict_trace):
            return {'replay': 'diverged', 'step': i, 'reason': 'trace remaining'}
        if order is not None:
            assert i == len(order)
        # Independent policy oracle: A's write is legal iff A.commit precedes B.takeover.
        chosen = [entry['choice'] for entry in trace]
        expected_a = chosen.index('A.commit') < chosen.index('B.takeover')
        expected_balance = 70 - 20 * expected_a
        no_stale_commit = all(issued == authority for _, issued, authority in state['audit'])
        passed = ((result['A'] == 'accepted') == expected_a and result['B'] == 'accepted'
                  and state['balance'] == expected_balance and no_stale_commit)
        return {'passed': passed, 'state': state, 'result': result, 'expected_balance': expected_balance,
                'trace': trace}
    finally:
        for task in tasks:
            if not task.done():
                task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)


def schedules(noise):
    labels = ['A.check', 'A.commit', 'B.takeover', 'B.commit'] + (['AA.unrelated'] if noise else [])
    return [p for p in itertools.permutations(labels)
            if p.index('A.check') < p.index('A.commit') and p.index('B.takeover') < p.index('B.commit')]


async def main():
    by_mode = {}
    for noise in [False, True]:
        legal = schedules(noise)
        good = [await exercise(order=list(seq), noise=noise) for seq in legal]
        broken = [await exercise(order=list(seq), noise=noise, check_at_commit=False) for seq in legal]
        assert all(r['passed'] for r in good)
        assert len(good) == (30 if noise else 6)
        assert sum(not r['passed'] for r in broken) == (10 if noise else 2)
        by_mode[str(noise).lower()] = {'total': len(legal), 'valid': sum(r['passed'] for r in good),
                                      'fault_detected': sum(not r['passed'] for r in broken)}
    # Find same seed that produces distinct business ordering after adding unrelated telemetry.
    mismatch = None
    end_sorted_equal = 0
    for seed in range(30):
        base = await exercise(seed=seed, check_at_commit=False)
        extra = await exercise(seed=seed, noise=True, check_at_commit=False, noise_label='Z.unrelated')
        p = [r['choice'] for r in base['trace']]
        q = [r['choice'] for r in extra['trace'] if r['choice'] != 'Z.unrelated']
        end_sorted_equal += p == q
    for seed in range(30):
        base = await exercise(seed=seed, check_at_commit=False)
        extra = await exercise(seed=seed, noise=True, check_at_commit=False)
        q = [r['choice'] for r in extra['trace'] if r['choice'] != 'AA.unrelated']
        p = [r['choice'] for r in base['trace']]
        if p != q and base['passed'] != extra['passed']:
            replay = await exercise(strict_trace=base['trace'], check_at_commit=False)
            changed = await exercise(strict_trace=base['trace'], noise=True, check_at_commit=False)
            assert replay == base and changed['replay'] == 'diverged'
            mismatch = {'seed': seed, 'original': base, 'with_noise': extra, 'strict_replay_match': True,
                        'strict_trace_changed_program': changed}
            break
    assert mismatch is not None
    print(json.dumps({'python': platform.python_version(), 'test': 'explicit asyncio yield points',
                      'exhaustive': by_mode, 'end_sorted_noise_same_business_order_of_30': end_sorted_equal,
                      'same_seed_counterexample': mismatch}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    asyncio.run(main())

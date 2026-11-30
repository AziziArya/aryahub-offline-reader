import numpy as np

from app.audio.player import PlayerCore


def core_with(n_chunks=3, size=1000):
    c = PlayerCore(); c.reset(1)
    for i in range(n_chunks):
        c.enqueue(1, i, np.full(size, 0.5, dtype=np.float32))
    c.end_input(1)
    return c


def test_play_to_finish():
    c = core_with()
    total = sum(float(np.count_nonzero(c.render(512))) for _ in range(8))
    assert total == 3000
    kinds = [e[0] for e in c.events]
    assert kinds.count("chunk") == 3 and kinds[-1] == "finished"


def test_pause_resume():
    c = core_with()
    c.render(500); c.set_paused(True)
    assert not c.render(500).any()
    c.set_paused(False)
    assert c.render(500).any()


def test_stop_clears():
    c = core_with(); c.render(100); c.stop()
    assert not c.render(256).any() and c.is_idle()


def test_skip_next():
    c = core_with(); c.render(100); c.skip_next()
    c.render(10)
    assert [e for e in c.events if e[0] == "chunk"][-1] == ("chunk", 1)


def test_stale_session_ignored():
    c = core_with(); c.enqueue(99, 7, np.ones(10, np.float32))
    assert c.queued_chunks() == 3


def test_volume_and_clipping():
    c = core_with(); c.set_gain(4.0)
    assert float(c.render(100).max()) == 1.0


def test_hold_is_silent_until_released_or_input_done():
    c = PlayerCore(); c.reset(1)
    c.enqueue(1, 0, np.full(500, 0.5, dtype=np.float32)); c.set_hold(True)
    assert not c.render(256).any()
    c.set_hold(False)
    assert c.render(256).any()
    c.set_hold(True); c.end_input(1)       # end of input releases the hold
    assert c.render(256).any()

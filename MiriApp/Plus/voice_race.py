"""A staggered backup for explicitly enabled live voice routes.

Only the coordinator can publish text. A worker can never write to the
browser. A provider that has already received a request can still count it.
"""

import re
from queue import Empty, Queue
from threading import Event, Thread
from time import monotonic

DELAY = 0.48


def backup_delay(elapsed_ms, limited):
    """Spend less time waiting for the primary if recognition was slow."""
    normal = 0.24 if limited else DELAY
    if type(elapsed_ms) not in (float, int) or not 0 <= elapsed_ms <= 30000:
        return normal
    # Leave roughly 1.1s for a backup and 0.2s for synthesis.
    return min(normal, max(0.06, 0.7 - elapsed_ms / 1000))


def adjust_delay(delay, elapsed_ms, observed, penalty):
    """Overlap only already-permitted routes when a clean opening is at risk."""
    if type(elapsed_ms) not in (float, int) or not 0 <= elapsed_ms <= 30000:
        return delay
    # Reserve 300ms for the local speaker. Never extend the existing stagger.
    room = 1.7 - elapsed_ms / 1000
    if penalty or room <= 0.9 or (observed is not None and observed >= room):
        return 0
    return min(delay, max(0, room - 1.0))


def ready(part):
    """A cumulative token prefix without a speech boundary cannot win."""
    text = part.get("spoken", "").strip()
    if not text:
        return False
    if part.get("introComplete"):
        return True
    return bool(
        re.search(
            r"[.!?]\s+\S|^.{14,}?[,:;]\s+\S|^.{14,64}?\s+(?:because|but|since|so that)\s+\S",
            text,
            re.IGNORECASE,
        )
    )


def race(models, call, emit, deadline, delay=DELAY, selection_deadline=None):
    mailbox = Queue()
    stops = [Event(), Event()]
    attempted = []
    pending = set()
    winner = None
    checked = ""
    partial = False

    def start(i):
        attempted.append(models[i])
        pending.add(i)

        def work():
            def progress(event):
                if stops[i].is_set():
                    return False
                mailbox.put((i, event, None))
                return True

            try:
                answer = call(models[i], progress, stops[i])
            except Exception as error:  # noqa: BLE001 - report a failed worker so the other route can continue
                print("Voice worker stopped", type(error).__name__, flush=True)
                answer = {"problem": "The voice route stopped unexpectedly."}
            mailbox.put((i, None, answer))

        Thread(target=work, daemon=True).start()

    start(0)
    due = monotonic() + delay
    try:
        while pending or len(attempted) < 2:
            now = monotonic()
            # Reserve time for another route only until speech has started.
            end = min(selection_deadline, deadline) if winner is None and selection_deadline else deadline
            if now >= end:
                break
            if winner is None and len(attempted) == 1 and (now >= due or not pending):
                start(1)
            wake = min(due, end) if len(attempted) == 1 and winner is None else end
            try:
                i, event, answer = mailbox.get(timeout=max(0, wake - monotonic()))
            except Empty:
                continue
            if winner is not None and winner != i:
                continue
            if event is not None:
                part = event.get("partial", {})
                spoken = part.get("spoken", "").strip()
                # Structured partials are cumulative. A stray initial
                # character must not lock out a complete answer.
                if not spoken or (winner is None and not ready(part)):
                    continue
                winner = i
                stops[1 - i].set()
                if event.get("checkedOpening"):
                    checked = spoken
                partial = True
                emit(models[i], event)
                continue
            pending.discard(i)
            if answer.get("spoken") and not answer.get("problem"):
                return answer, attempted
            if winner is not None:
                break
        if checked:
            return {
                "spoken": checked,
                "details": "",
                "model": models[winner],
                "face": "Gentle",
                "shortened": True,
            }, attempted
        if partial:
            return {"problem": "The voice stream ended early.", "partialSent": True}, attempted
        return None, attempted
    finally:
        for stop in stops:
            stop.set()

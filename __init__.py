from aqt import mw, gui_hooks
from aqt.qt import QShortcut, QKeySequence
from aqt.reviewer import Reviewer

# Zoom step (10% per press)
ZOOM_STEP = 0.1
MIN_ZOOM = 0.3
MAX_ZOOM = 3.0


def get_web():
    """Return the currently active web view (reviewer, deck browser, etc.)."""
    state = mw.state
    if state == "review":
        return mw.reviewer.web
    elif state == "deckBrowser":
        return mw.deckBrowser.web
    elif state == "overview":
        return mw.overview.web
    return None


def zoom_in():
    web = get_web()
    if web is None:
        return
    current = web.zoomFactor()
    new_zoom = min(current + ZOOM_STEP, MAX_ZOOM)
    web.setZoomFactor(new_zoom)
    mw.pm.profile["zoom_factor"] = new_zoom


def zoom_out():
    web = get_web()
    if web is None:
        return
    current = web.zoomFactor()
    new_zoom = max(current - ZOOM_STEP, MIN_ZOOM)
    web.setZoomFactor(new_zoom)
    mw.pm.profile["zoom_factor"] = new_zoom


def zoom_reset():
    web = get_web()
    if web is None:
        return
    web.setZoomFactor(1.0)
    mw.pm.profile["zoom_factor"] = 1.0


def apply_saved_zoom():
    """Apply saved zoom level when a new view loads."""
    web = get_web()
    if web is None:
        return
    saved = mw.pm.profile.get("zoom_factor", 1.0)
    web.setZoomFactor(saved)


def setup_shortcuts():
    # Cmd + = (which is Cmd and the + key without shift on most layouts)
    sc_in_eq = QShortcut(QKeySequence("Ctrl++"), mw)
    sc_in_eq.activated.connect(zoom_in)

    # Cmd + Shift + = (the actual + symbol)
    sc_in_plus = QShortcut(QKeySequence("Ctrl+="), mw)
    sc_in_plus.activated.connect(zoom_in)

    # Cmd + -
    sc_out = QShortcut(QKeySequence("Ctrl+-"), mw)
    sc_out.activated.connect(zoom_out)

    # Cmd + 0 to reset zoom (bonus)
    sc_reset = QShortcut(QKeySequence("Ctrl+0"), mw)
    sc_reset.activated.connect(zoom_reset)


# Note: On macOS, Qt automatically maps "Ctrl" in QKeySequence to the Cmd key.
# So "Ctrl++" actually means "Cmd +" on Mac.

gui_hooks.main_window_did_init.append(setup_shortcuts)
gui_hooks.reviewer_did_show_question.append(lambda card: apply_saved_zoom())
gui_hooks.reviewer_did_show_answer.append(lambda card: apply_saved_zoom())
gui_hooks.state_did_change.append(lambda new, old: apply_saved_zoom())

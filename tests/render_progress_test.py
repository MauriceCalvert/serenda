"""Composer job logs supply progress and retain their diagnostic text."""
from publisher.render_progress import render_progress_line, split_render_progress


def check_progress_is_read_without_polluting_messages() -> None:
    log = "\n".join((
        render_progress_line(stage="preparing"),
        "Preparing local samples.",
        render_progress_line(stage="certifying"),
        render_progress_line(stage="rendering"),
        render_progress_line(stage="rendering", percent=45),
        "",
    ))
    assert split_render_progress(log) == ("Preparing local samples.\n", {"stage": "rendering", "percent": 45})


def check_invalid_or_partial_updates_cannot_replace_the_previous_percentage() -> None:
    log = "[render-progress] rendering 99\r\n[render-progress] rendering 101\r\n[render-progress] finalising"
    assert split_render_progress(log) == ("", {"stage": "rendering", "percent": 99})
    assert split_render_progress(log + "\r\n") == ("", {"stage": "finalising"})


def check_publish_stages_clear_the_audio_percentage() -> None:
    log = ""
    for stage in ("composing", "engraving", "video", "bundling"):
        log += render_progress_line(stage="rendering", percent=100) + "\n"
        log += render_progress_line(stage=stage) + "\n"
        assert split_render_progress(log) == ("", {"stage": stage})

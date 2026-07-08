"""Serenda publisher -- turn a brief into a published bundle.

``publish/NNN_Title_Key_Mode/`` holds one piece: its ``.note``, ``.mid``,
``.human.mid``, ``.humanise.json``, ``.trace`` (the generator output), the
resolved ``.brief``, a Werckmeister-III / A4=415 ``.flac`` render, the engraved
compressed ``.mxl``, and a LilyPond ``.pdf`` (the ``.ly`` is compiled but not kept).

This is an EDGE tool (A006/A008): it composes through the engine's pure
``driver.compose`` and does all the file/render/encode IO here. It imports the
engine but the engine never imports it. Filesystem anchors and the src
bootstrap live in ``publisher._paths`` (L018 keeps this init empty).
"""

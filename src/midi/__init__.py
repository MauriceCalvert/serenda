"""MIDI / subject serialisation infrastructure.

Home of the ``subject_writer*`` modules (MIDI, .note, .yaml and stats
serialisation) relocated from ``subject_generator`` (retirement Phase 3): they are
load-bearing shared output infra, not part of the retired subject generator, so
they live beside the render edge and outlive the generator's deletion.

Also home of ``midi_played``: the reader predicates for the performance MIDI Serenda
writes, which tell a keyswitch arm (velocity ``KEYSWITCH_VELOCITY``, reserved by the
writer) from a played note. They apply to Serenda's own ``.mid`` / ``.human.mid`` only;
readers of foreign MIDI keep ``velocity > 0``.
"""

"""MIDI / subject serialisation infrastructure.

Home of the ``subject_writer*`` modules (MIDI, .note, .yaml and stats
serialisation) relocated from ``subject_generator`` (retirement Phase 3): they are
load-bearing shared output infra, not part of the retired subject generator, so
they live beside the render edge and outlive the generator's deletion.
"""

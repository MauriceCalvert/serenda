"""`common.testing` -- DTO fixture builders for component isolation tests.

A test fakes behaviour, not data (component_interfaces.md Part 1): the frozen
value contracts are CONSTRUCTED, never mocked. Every builder supplies obvious
defaults and accepts keyword overrides; the DTO `__post_init__` asserts stay the
falsifier. Import the `a_*` builders from the submodules (L018 keeps this
`__init__` empty):

    from common.testing.dto_builders import a_note, a_grid, a_skeleton
    from common.testing.service_builders import a_solver_config, a_figure
"""

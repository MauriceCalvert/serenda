"""Hand frame subjects to Stage 2 in deterministic ownership order."""
from collections import deque
from dataclasses import dataclass, field

from counterpoint.subject_search_meterless import UnmeteredSubject
from subject_generator.subject_dcp_brief import sweep_key
from subject_generator.subject_dcp_mapping import Frame, mapped_subjects, shared_subjects
from subject_generator.subject_dcp_filters import subject_select
from subject_generator.subject_dcp_pool import MappedUnit, SweepUnit
from subject_generator.subject_dcp_stage_one import StageOneCache, StageOneFailure, StageOneKey

FrameUnit = tuple[int, SweepUnit]
MappedJob = tuple[int, MappedUnit]


def stage_one_key(job: FrameUnit) -> StageOneKey:
    seed, (mode, opening, _) = job
    return sweep_key(mode), opening, seed


def _domain(job: FrameUnit) -> tuple[str, int]:
    key, opening, _ = stage_one_key(job)
    return key, opening


@dataclass(frozen=True)
class FrameOrder:
    """Only units with the same key and opening can claim the same subject."""

    cache: StageOneCache
    metre: tuple[int, int]
    bars: int
    limit: int
    develop_phrasing: bool
    tonal: bool
    filters: dict[str, int] = field(default_factory=dict)   # the sweep's requirements: the subject screens read them
    groups: list[deque[FrameUnit]] = field(default_factory=list)
    seen: set[UnmeteredSubject] = field(default_factory=set)
    ready: deque[MappedJob] = field(default_factory=deque)
    # The other frames this sweep certifies (subject_dcp_mapping.shared_subjects): a line is certified in every frame it
    # is valid in. Empty (a one-frame sweep) takes only this frame's own picks.
    peers: tuple[Frame, ...] = ()
    peer_seen: dict[Frame, set[UnmeteredSubject]] = field(default_factory=dict)

    def add_jobs(self, jobs: list[FrameUnit]) -> None:
        # Groups are normally contiguous. Group by domain even if the input order changes.
        by_domain: dict[tuple[str, int], deque[FrameUnit]] = {}
        for job in jobs:
            by_domain.setdefault(_domain(job), deque()).append(job)
        self.groups.extend(by_domain.values())

    def release_ready(self) -> None:
        for group in self.groups:
            while group:
                result = self.cache.get(stage_one_key(group[0]))
                if result is None or isinstance(result, StageOneFailure):
                    break
                seed, (mode, opening, skeleton) = group.popleft()
                select = subject_select({**self.filters, "tonal": int(self.tonal)})
                subjects = (mapped_subjects(result, metre=self.metre, bars=self.bars, limit=self.limit,
                                            seen=self.seen, develop_phrasing=self.develop_phrasing, select=select)
                            if not self.peers else
                            shared_subjects(result, metre=self.metre, bars=self.bars, peers=self.peers,
                                            limit=self.limit, seen=self.peer_seen,
                                            develop_phrasing=self.develop_phrasing, select=select))
                self.ready.append((seed, (mode, opening, skeleton, subjects)))

    def blocked(self) -> list[tuple[str, int, int]]:
        return [(mode, opening, seed) for group in self.groups for seed, (mode, opening, _) in group]

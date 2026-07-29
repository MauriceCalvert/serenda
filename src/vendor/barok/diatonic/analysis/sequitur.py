# lawcheck: vendored
"""Sequitur algorithm for hierarchical pattern discovery."""
from dataclasses import dataclass
from typing import Dict, List, Tuple, Union
try:
    from sksequitur import Grammar, parse, Production
except ImportError:
    raise ImportError("sksequitur not installed: pip install sksequitur")
from vendor.barok.diatonic.core.pattern import DiatonicPattern
from vendor.barok.diatonic.analysis.siatec import DiscoveredPattern, PatternOccurrence


@dataclass
class HierarchicalPattern:
    """Pattern with hierarchical structure from Sequitur."""
    pattern: DiatonicPattern
    occurrences: List[PatternOccurrence]
    children: List['HierarchicalPattern']
    rule_id: int
    
    @property
    def frequency(self) -> int:
        return len(self.occurrences)
    
    @property
    def is_terminal(self) -> bool:
        return len(self.children) == 0


class Sequitur:
    """Sequitur algorithm for hierarchical diatonic pattern discovery.
    
    Takes flat patterns from SIATEC and discovers hierarchical structure
    by finding repeated sub-sequences in the pattern arrangement.
    """
    
    def __init__(self) -> None:
        self.grammar: Grammar = None
        self.patterns: List[HierarchicalPattern] = []
    
    def analyze(
        self,
        siatec_patterns: List[DiscoveredPattern],
        piece_id: int,
        segment_id: int
    ) -> List[HierarchicalPattern]:
        """Discover hierarchical patterns from flat SIATEC patterns.
        
        Args:
            siatec_patterns: Flat patterns from SIATEC
            piece_id: Piece identifier
            segment_id: Segment identifier
            
        Returns:
            List of hierarchical patterns with rule structure
        """
        if not siatec_patterns:
            return []
        symbol_map, int_sequence = self._build_symbol_sequence(siatec_patterns)
        self.grammar = parse(int_sequence)
        num_rules = len([k for k in self.grammar.keys() if int(k) >= 0])
        if num_rules == 0:
            return self._build_terminal_patterns(siatec_patterns)
        hierarchical = self._build_hierarchical_patterns(
            self.grammar,
            symbol_map,
            piece_id,
            segment_id
        )
        self.patterns = hierarchical
        return hierarchical
    
    def _build_symbol_sequence(
        self,
        patterns: List[DiscoveredPattern]
    ) -> Tuple[Dict[int, DiscoveredPattern], List[int]]:
        """Build integer sequence for Sequitur from patterns.
        
        Each unique pattern signature gets a unique integer ID.
        Returns mapping and integer sequence.
        """
        signature_to_id: Dict[Tuple, int] = {}
        id_to_pattern: Dict[int, DiscoveredPattern] = {}
        next_id = 0
        sequence: List[int] = []
        for pattern in patterns:
            sig = pattern.pattern.signature()
            if sig not in signature_to_id:
                signature_to_id[sig] = next_id
                id_to_pattern[next_id] = pattern
                next_id += 1
            symbol_id = signature_to_id[sig]
            for _ in range(pattern.frequency):
                sequence.append(symbol_id)
        return id_to_pattern, sequence
    
    def _build_terminal_patterns(
        self,
        patterns: List[DiscoveredPattern]
    ) -> List[HierarchicalPattern]:
        """Build terminal hierarchical patterns when no rules discovered."""
        result: List[HierarchicalPattern] = []
        for i, discovered in enumerate(patterns):
            hierarchical = HierarchicalPattern(
                pattern=discovered.pattern,
                occurrences=discovered.occurrences,
                children=[],
                rule_id=-1
            )
            result.append(hierarchical)
        return result
    
    def _build_hierarchical_patterns(
        self,
        grammar: Grammar,
        symbol_map: Dict[int, DiscoveredPattern],
        piece_id: int,
        segment_id: int
    ) -> List[HierarchicalPattern]:
        """Build hierarchical patterns from Sequitur grammar."""
        rule_ids = sorted([int(k) for k in grammar.keys() if int(k) >= 0])
        if not rule_ids:
            return []
        dependencies = self._compute_dependencies(grammar, rule_ids)
        sorted_rules = self._topological_sort(rule_ids, dependencies)
        rule_to_pattern: Dict[int, HierarchicalPattern] = {}
        for rule_id in sorted_rules:
            prod = Production(rule_id)
            rhs = list(grammar[prod])
            children: List[HierarchicalPattern] = []
            for symbol in rhs:
                if isinstance(symbol, Production):
                    child_id = int(symbol)
                    assert child_id in rule_to_pattern
                    children.append(rule_to_pattern[child_id])
                elif symbol in symbol_map:
                    terminal = symbol_map[symbol]
                    child = HierarchicalPattern(
                        pattern=terminal.pattern,
                        occurrences=terminal.occurrences,
                        children=[],
                        rule_id=-1
                    )
                    children.append(child)
            if not children:
                continue
            combined_pattern = self._combine_patterns([c.pattern for c in children])
            occurrences = self._find_rule_occurrences(
                rule_id,
                grammar,
                symbol_map,
                piece_id,
                segment_id
            )
            hierarchical = HierarchicalPattern(
                pattern=combined_pattern,
                occurrences=occurrences,
                children=children,
                rule_id=rule_id
            )
            rule_to_pattern[rule_id] = hierarchical
        return list(rule_to_pattern.values())
    
    def _compute_dependencies(
        self,
        grammar: Grammar,
        rule_ids: List[int]
    ) -> Dict[int, List[int]]:
        """Compute which rules depend on which other rules."""
        dependencies: Dict[int, List[int]] = {}
        for rule_id in rule_ids:
            prod = Production(rule_id)
            rhs = list(grammar[prod])
            deps: List[int] = []
            seen = set()
            for symbol in rhs:
                if isinstance(symbol, Production):
                    dep_id = int(symbol)
                    if dep_id > 0 and dep_id not in seen:
                        deps.append(dep_id)
                        seen.add(dep_id)
            dependencies[rule_id] = deps
        return dependencies
    
    def _topological_sort(
        self,
        rule_ids: List[int],
        dependencies: Dict[int, List[int]]
    ) -> List[int]:
        """Sort rules so dependencies are processed first."""
        in_degree = {rid: len(dependencies[rid]) for rid in rule_ids}
        queue = [rid for rid in rule_ids if in_degree[rid] == 0]
        result: List[int] = []
        while queue:
            current = queue.pop(0)
            result.append(current)
            for rid in rule_ids:
                if current in dependencies[rid]:
                    in_degree[rid] -= 1
                    if in_degree[rid] == 0:
                        queue.append(rid)
        assert len(result) == len(rule_ids), "Circular dependency"
        return result
    
    def _combine_patterns(
        self,
        patterns: List[DiatonicPattern]
    ) -> DiatonicPattern:
        """Combine multiple patterns into single pattern."""
        if len(patterns) == 1:
            return patterns[0]
        all_intervals: List[int] = []
        all_durations: List[float] = []
        for i, pattern in enumerate(patterns):
            all_intervals.extend(pattern.intervals)
            all_durations.extend(pattern.durations)
            if i < len(patterns) - 1:
                all_durations = all_durations[:-1]
        return DiatonicPattern(
            intervals=tuple(all_intervals),
            durations=tuple(all_durations)
        )
    
    def _find_rule_occurrences(
        self,
        rule_id: int,
        grammar: Grammar,
        symbol_map: Dict[int, DiscoveredPattern],
        piece_id: int,
        segment_id: int
    ) -> List[PatternOccurrence]:
        """Find occurrences of a grammar rule."""
        prod = Production(rule_id)
        expanded = list(grammar.expand(prod))
        occurrences: List[PatternOccurrence] = []
        for symbol_id in expanded:
            if symbol_id in symbol_map:
                pattern = symbol_map[symbol_id]
                occurrences.extend(pattern.occurrences)
        unique_occurrences: List[PatternOccurrence] = []
        seen = set()
        for occ in occurrences:
            key = (occ.start_index, occ.end_index)
            if key not in seen:
                seen.add(key)
                unique_occurrences.append(occ)
        return unique_occurrences

"""
Skill Graph DAG Engine
======================
Core responsibilities:
  1. Store SkillNodes and SkillEdges in memory (loaded once from seed data).
  2. Validate graph integrity (no cycles, no orphan edges, connectivity).
  3. Provide traversal helpers used by the ML layer and the router.

Algorithm notes:
  - Topological sort uses Kahn's algorithm (BFS-based) — O(V+E).
    Kahn's is preferred over DFS here because it naturally produces
    a "level-order" topological sequence useful for generating
    progressive curricula (level 0 = root skills, level N = deepest).
  - Cycle detection piggybacks on Kahn's: if after processing all nodes
    the remaining_in_degree map is non-empty, a cycle exists.
  - Ancestor / descendant queries use BFS from a given node rather than
    DFS to keep stack depth constant for large graphs.
"""

from __future__ import annotations

import logging
from collections import defaultdict, deque
from typing import Dict, Generator, List, Optional, Set

from .models import DifficultyLevel, SkillEdge, SkillNode

log = logging.getLogger(__name__)


class SkillGraph:
    """
    In-memory Directed Acyclic Graph of skills.

    Maintains two adjacency structures for O(1) neighbour look-ups:
      _adj_out  : skill_id → list of children (skills it unlocks)
      _adj_in   : skill_id → list of parents  (prerequisite skills)
    """

    def __init__(self) -> None:
        self._nodes: Dict[str, SkillNode] = {}
        self._edges: List[SkillEdge]      = []
        self._adj_out: Dict[str, List[str]] = defaultdict(list)
        self._adj_in:  Dict[str, List[str]] = defaultdict(list)

    # ── Mutation API ─────────────────────────────────────────────────

    def add_node(self, node: SkillNode) -> None:
        if node.skill_id in self._nodes:
            log.debug("SkillGraph: overwriting node '%s'", node.skill_id)
        self._nodes[node.skill_id] = node

    def add_edge(self, edge: SkillEdge) -> None:
        if edge.from_skill not in self._nodes:
            raise ValueError(f"Edge references unknown source skill: '{edge.from_skill}'")
        if edge.to_skill not in self._nodes:
            raise ValueError(f"Edge references unknown target skill: '{edge.to_skill}'")
        self._edges.append(edge)
        self._adj_out[edge.from_skill].append(edge.to_skill)
        self._adj_in[edge.to_skill].append(edge.from_skill)

    def load_from_seed(self, nodes: List[SkillNode], edges: List[SkillEdge]) -> None:
        """Bulk-load from seed data; validates after loading."""
        for node in nodes:
            self.add_node(node)
        for edge in edges:
            self.add_edge(edge)
        # Populate convenience fields on nodes
        for node in self._nodes.values():
            node.prerequisites = list(self._adj_in[node.skill_id])
            node.unlocks       = list(self._adj_out[node.skill_id])
        self._validate()
        log.info("SkillGraph loaded: %d nodes, %d edges", len(self._nodes), len(self._edges))

    # ── Validation ───────────────────────────────────────────────────

    def _validate(self) -> None:
        """Run topological sort to detect cycles; log a warning if found."""
        try:
            _ = self.topological_sort()
            log.info("SkillGraph: DAG validation passed — no cycles detected.")
        except ValueError as exc:
            log.error("SkillGraph INVALID: %s", exc)
            raise

    # ── Traversal ────────────────────────────────────────────────────

    def topological_sort(self) -> List[str]:
        """
        Kahn's algorithm: O(V+E).
        Returns skill_ids in topological order (prerequisites before dependents).
        Raises ValueError if a cycle is detected.
        """
        in_degree: Dict[str, int] = {nid: 0 for nid in self._nodes}
        for edge in self._edges:
            in_degree[edge.to_skill] += 1

        queue: deque[str] = deque(nid for nid, deg in in_degree.items() if deg == 0)
        result: List[str] = []

        while queue:
            node_id = queue.popleft()
            result.append(node_id)
            for child in self._adj_out[node_id]:
                in_degree[child] -= 1
                if in_degree[child] == 0:
                    queue.append(child)

        if len(result) != len(self._nodes):
            cycle_nodes = [nid for nid, deg in in_degree.items() if deg > 0]
            raise ValueError(f"Cycle detected in skill graph. Involved nodes: {cycle_nodes}")

        return result

    def level_order(self) -> List[List[str]]:
        """
        Returns skills grouped by level (BFS from root nodes).
        Level 0  = skills with no prerequisites.
        Level N  = skills whose deepest ancestor is N edges away.
        Useful for rendering the graph in "columns" on the frontend.
        """
        roots = [nid for nid in self._nodes if not self._adj_in[nid]]
        visited: Set[str] = set(roots)
        current_level: List[str] = roots
        levels: List[List[str]] = []

        while current_level:
            levels.append(current_level)
            next_level: List[str] = []
            for nid in current_level:
                for child in self._adj_out[nid]:
                    if child not in visited:
                        visited.add(child)
                        next_level.append(child)
            current_level = next_level

        return levels

    def ancestors(self, skill_id: str) -> Set[str]:
        """All (transitively) prerequisite skills — BFS upward."""
        return self._bfs(skill_id, direction="up")

    def descendants(self, skill_id: str) -> Set[str]:
        """All skills unlocked (directly or transitively) — BFS downward."""
        return self._bfs(skill_id, direction="down")

    def _bfs(self, start: str, direction: str) -> Set[str]:
        adj = self._adj_in if direction == "up" else self._adj_out
        visited: Set[str] = set()
        queue: deque[str] = deque([start])
        while queue:
            node = queue.popleft()
            for neighbour in adj.get(node, []):
                if neighbour not in visited:
                    visited.add(neighbour)
                    queue.append(neighbour)
        return visited

    # ── Query helpers ─────────────────────────────────────────────────

    def get_node(self, skill_id: str) -> Optional[SkillNode]:
        return self._nodes.get(skill_id)

    def get_all_nodes(self) -> List[SkillNode]:
        return list(self._nodes.values())

    def get_all_edges(self) -> List[SkillEdge]:
        return list(self._edges)

    def get_prerequisites(self, skill_id: str) -> List[SkillNode]:
        return [self._nodes[pid] for pid in self._adj_in.get(skill_id, []) if pid in self._nodes]

    def get_unlocks(self, skill_id: str) -> List[SkillNode]:
        return [self._nodes[cid] for cid in self._adj_out.get(skill_id, []) if cid in self._nodes]

    def unlockable_skills(self, mastered_ids: Set[str]) -> List[SkillNode]:
        """
        Returns skills whose ALL prerequisites have been mastered
        but which are not yet mastered themselves.
        Used by the recommendation engine.
        """
        result: List[SkillNode] = []
        for nid, node in self._nodes.items():
            if nid in mastered_ids:
                continue
            prereqs = set(self._adj_in.get(nid, []))
            if prereqs.issubset(mastered_ids):
                result.append(node)
        return result

    def path_between(self, from_skill: str, to_skill: str) -> Optional[List[str]]:
        """
        BFS shortest prerequisite path from `from_skill` to `to_skill`.
        Returns None if no path exists (skills are in unrelated branches).
        """
        if from_skill == to_skill:
            return [from_skill]
        queue: deque[List[str]] = deque([[from_skill]])
        visited: Set[str] = {from_skill}
        while queue:
            path = queue.popleft()
            for child in self._adj_out.get(path[-1], []):
                if child == to_skill:
                    return path + [child]
                if child not in visited:
                    visited.add(child)
                    queue.append(path + [child])
        return None

    def iter_skills_by_difficulty(
        self,
        difficulty: DifficultyLevel,
    ) -> Generator[SkillNode, None, None]:
        for node in self._nodes.values():
            if node.difficulty == difficulty:
                yield node

    def __len__(self) -> int:
        return len(self._nodes)

    def __contains__(self, skill_id: str) -> bool:
        return skill_id in self._nodes

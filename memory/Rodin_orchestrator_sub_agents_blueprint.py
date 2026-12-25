# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Loop agent implementation."""

from __future__ import annotations

import logging
from typing import AsyncGenerator
from typing import ClassVar
from typing import Optional
import warnings

from contextlib import asynccontextmanager
from dataclasses import dataclass, field
from typing import Any
from typing_extensions import deprecated
from typing_extensions import override

try:
  from google.adk.events.event import Event  # type: ignore
  from google.adk.features import experimental, FeatureName  # type: ignore
  from google.adk.utils.context_utils import Aclosing  # type: ignore
  from google.adk.agents.base_agent import BaseAgent, BaseAgentState  # type: ignore
  from google.adk.agents.base_agent_config import BaseAgentConfig  # type: ignore
  from google.adk.agents.invocation_context import InvocationContext  # type: ignore
  from google.adk.agents.loop_agent_config import LoopAgentConfig  # type: ignore
except ImportError:
  class FeatureName:
    AGENT_STATE = "AGENT_STATE"

  def experimental(_feature: Any):
    def _decorator(cls_or_fn: Any) -> Any:
      return cls_or_fn
    return _decorator

  @dataclass
  class _EventActions:
    escalate: bool = False

  @dataclass
  class Event:
    author: str = "rodin_loop_agent"
    actions: _EventActions = field(default_factory=_EventActions)
    payload: dict[str, Any] = field(default_factory=dict)

  @asynccontextmanager
  async def Aclosing(agen: Any):
    try:
      yield agen
    finally:
      if hasattr(agen, "aclose"):
        await agen.aclose()

  class BaseAgentState:
    def __init__(self, **kwargs: Any) -> None:
      for k, v in kwargs.items():
        setattr(self, k, v)

  class BaseAgentConfig:
    pass

  class LoopAgentConfig(BaseAgentConfig):
    pass

  @dataclass
  class InvocationContext:
    is_resumable: bool = False
    agent_states: dict[str, Any] = field(default_factory=dict)

    def set_agent_state(self, name: str, agent_state: Any = None, end_of_agent: bool = False) -> None:
      self.agent_states[name] = {"state": agent_state, "end_of_agent": end_of_agent}

    def should_pause_invocation(self, _event: Event) -> bool:
      return False

    def reset_sub_agent_states(self, _name: str) -> None:
      pass

  class BaseAgent:
    def __init__(self, name: str = "rodin_loop_agent", sub_agents: Optional[list[Any]] = None, max_iterations: Optional[int] = 3):
      self.name = name
      self.sub_agents = sub_agents or []
      self.max_iterations = max_iterations

    def _load_agent_state(self, ctx: InvocationContext, _cls: Any) -> Any:
      entry = ctx.agent_states.get(self.name)
      return entry.get("state") if isinstance(entry, dict) else None

    def _create_agent_state_event(self, _ctx: InvocationContext) -> Event:
      return Event(author=self.name)

logger = logging.getLogger('google_adk.' + __name__)


@experimental(FeatureName.AGENT_STATE)
class LoopAgentState(BaseAgentState):
  """State for LoopAgent."""

  current_sub_agent: str = ''
  """The name of the current sub-agent to run in the loop."""

  times_looped: int = 0
  """The number of times the loop agent has looped."""


class RodinSubAgentLoopBlueprint(BaseAgent):
  """Bounded Pineal-Gland sub-agent loop blueprint for RodinSupervisor.

  Executes its sub-agents in a bounded loop, halting on sub-agent escalation
  or once `max_iterations` is reached. Distinct from `ShivaActionSuite`
  (Layer 6 analytical scalpel) via explicit `ORCHESTRATOR_IDENTITY` and
  `ORCHESTRATOR_DOMAIN` guards.
  """

  ORCHESTRATOR_IDENTITY: ClassVar[str] = 'RODIN_PINEAL_SUPERVISOR_SUBAGENT_LOOP'
  ORCHESTRATOR_TITLE: ClassVar[str] = (
      'Rodin Sub-Agent Loop Blueprint (Pineal Gland Conductor)'
  )
  ORCHESTRATOR_DOMAIN: ClassVar[str] = 'PINEAL_MANIFOLD_ROUTING_AND_GATE_III'
  PROHIBITED_DOMAINS: ClassVar[tuple[str, ...]] = (
      'ANALYTICAL_DECONSTRUCTION_ONLY',
      'SHIVA_LAYER6_ANALYTICAL_SCALPEL',
  )
  DEFAULT_MAX_ITERATIONS: ClassVar[int] = 3
  MAX_ALLOWED_ITERATIONS: ClassVar[int] = 12

  config_type: ClassVar[type[BaseAgentConfig]] = LoopAgentConfig
  """The config type for this agent."""

  max_iterations: Optional[int] = 3
  """The maximum number of iterations to run the sub-agent loop.

  Defaults to 3 (bounded finite execution). Passing `None` normalizes to
  `DEFAULT_MAX_ITERATIONS` (3); values exceeding `MAX_ALLOWED_ITERATIONS`
  (12) raise `ValueError`. A value of zero or less runs sub-agents zero times.
  """

  def __init__(self, *args: Any, **kwargs: Any) -> None:
    if 'max_iterations' not in kwargs or kwargs['max_iterations'] is None:
      kwargs['max_iterations'] = self.DEFAULT_MAX_ITERATIONS
    else:
      coerced = int(kwargs['max_iterations'])
      if coerced > self.MAX_ALLOWED_ITERATIONS:
        raise ValueError(
            f'max_iterations={coerced} exceeds MAX_ALLOWED_ITERATIONS='
            f'{self.MAX_ALLOWED_ITERATIONS}.'
        )
      kwargs['max_iterations'] = coerced
    super().__init__(*args, **kwargs)

  @classmethod
  def assert_non_overlapping_identity(cls, other: Any) -> dict[str, Any]:
    """Runtime disambiguation guard ensuring Rodin loop never collides with Shiva."""
    other_cls = other if isinstance(other, type) else type(other)
    other_identity = getattr(other_cls, 'ORCHESTRATOR_IDENTITY', None) or getattr(
        other, 'ORCHESTRATOR_IDENTITY', None
    )
    other_domain = getattr(other_cls, 'ORCHESTRATOR_DOMAIN', None) or getattr(
        other, 'ORCHESTRATOR_DOMAIN', None
    )
    other_title = getattr(other_cls, 'ORCHESTRATOR_TITLE', None) or getattr(
        other, 'ORCHESTRATOR_TITLE', None
    )

    if other_identity == cls.ORCHESTRATOR_IDENTITY:
      raise ValueError(
          f'Orchestrator identity collision: {other_cls.__name__} shares '
          f'{cls.ORCHESTRATOR_IDENTITY}'
      )
    if other_domain == cls.ORCHESTRATOR_DOMAIN:
      raise ValueError(
          f'Orchestrator domain collision: {other_cls.__name__} shares '
          f'{cls.ORCHESTRATOR_DOMAIN}'
      )
    if other_title and other_title == cls.ORCHESTRATOR_TITLE:
      raise ValueError(
          f'Orchestrator title collision: {other_cls.__name__} shares '
          f'{cls.ORCHESTRATOR_TITLE}'
      )

    return {
        'disambiguated': True,
        'rodin_loop_identity': cls.ORCHESTRATOR_IDENTITY,
        'rodin_loop_domain': cls.ORCHESTRATOR_DOMAIN,
        'other_class': other_cls.__name__,
        'other_identity': other_identity,
        'other_domain': other_domain,
    }

  @override
  async def _run_async_impl(
      self, ctx: InvocationContext
  ) -> AsyncGenerator[Event, None]:
    if not self.sub_agents:
      return

    agent_state = self._load_agent_state(ctx, LoopAgentState)
    is_resuming_at_current_agent = agent_state is not None
    times_looped, start_index = self._get_start_state(agent_state)
    effective_max = (
        self.DEFAULT_MAX_ITERATIONS
        if self.max_iterations is None
        else min(int(self.max_iterations), self.MAX_ALLOWED_ITERATIONS)
    )

    should_exit = False
    pause_invocation = False
    while times_looped < effective_max and not (should_exit or pause_invocation):
      for i in range(start_index, len(self.sub_agents)):
        sub_agent = self.sub_agents[i]

        if ctx.is_resumable and not is_resuming_at_current_agent:
          # If we are resuming from the current event, it means the same event
          # has already been logged, so we should avoid yielding it again.
          agent_state = LoopAgentState(
              current_sub_agent=sub_agent.name,
              times_looped=times_looped,
          )
          ctx.set_agent_state(self.name, agent_state=agent_state)
          yield self._create_agent_state_event(ctx)

        is_resuming_at_current_agent = False

        async with Aclosing(sub_agent.run_async(ctx)) as agen:
          async for event in agen:
            yield event
            if event.actions.escalate:
              should_exit = True
            if ctx.should_pause_invocation(event):
              pause_invocation = True

        if should_exit or pause_invocation:
          break  # break inner for loop

      if not pause_invocation:
        # Restart from the beginning of the loop.
        start_index = 0
        times_looped += 1
        # Reset the state of all sub-agents in the loop.
        ctx.reset_sub_agent_states(self.name)

    # If the invocation is paused, we should not yield the end of agent event.
    if pause_invocation:
      return

    if ctx.is_resumable:
      ctx.set_agent_state(self.name, end_of_agent=True)
      yield self._create_agent_state_event(ctx)

  def _get_start_state(
      self,
      agent_state: Optional[LoopAgentState],
  ) -> tuple[int, int]:
    """Computes the start state of the loop agent from the agent state."""
    if not agent_state:
      return 0, 0

    times_looped = agent_state.times_looped
    start_index = 0
    if agent_state.current_sub_agent:
      try:
        sub_agent_names = [sub_agent.name for sub_agent in self.sub_agents]
        start_index = sub_agent_names.index(agent_state.current_sub_agent)
      except ValueError:
        # A sub-agent was removed so the agent name is not found.
        # For now, we restart from the beginning.
        logger.warning(
            'Sub-agent %s was not found. Restarting from the beginning.',
            agent_state.current_sub_agent,
        )
    return times_looped, start_index

  @override
  async def _run_live_impl(
      self, ctx: InvocationContext
  ) -> AsyncGenerator[Event, None]:
    raise NotImplementedError('This is not supported yet for RodinSubAgentLoopBlueprint.')
    yield  # AsyncGenerator requires having at least one yield statement


@deprecated(
    'LoopAgent is deprecated in favor of RodinSubAgentLoopBlueprint / Workflow '
    'and will be removed in a future version.'
)
class LoopAgent(RodinSubAgentLoopBlueprint):
  """Backward-compatible deprecated alias for `RodinSubAgentLoopBlueprint`."""


def verify_shiva_rodin_disambiguation() -> dict[str, Any]:
  """
  Cross-verifies symmetric identity/domain separation between
  `ShivaActionSuite` (Layer 6 analytical scalpel) and
  `RodinSubAgentLoopBlueprint` (Pineal Gland sub-agent conductor).
  """
  from evolution.shiva_action.orchestrator import ShivaActionSuite

  shiva_check = ShivaActionSuite.assert_non_overlapping_identity(
      RodinSubAgentLoopBlueprint
  )
  rodin_check = RodinSubAgentLoopBlueprint.assert_non_overlapping_identity(
      ShivaActionSuite
  )
  return {
      'disambiguated': bool(
          shiva_check.get('disambiguated') and rodin_check.get('disambiguated')
      ),
      'shiva_identity': ShivaActionSuite.ORCHESTRATOR_IDENTITY,
      'shiva_domain': ShivaActionSuite.ORCHESTRATOR_DOMAIN,
      'rodin_loop_identity': RodinSubAgentLoopBlueprint.ORCHESTRATOR_IDENTITY,
      'rodin_loop_domain': RodinSubAgentLoopBlueprint.ORCHESTRATOR_DOMAIN,
      'default_max_iterations': RodinSubAgentLoopBlueprint.DEFAULT_MAX_ITERATIONS,
      'max_allowed_iterations': RodinSubAgentLoopBlueprint.MAX_ALLOWED_ITERATIONS,
  }

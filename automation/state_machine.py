"""State machine for lead processing in LeadForge AI.

Manages lead processing states and transitions for the automation pipeline.
"""

from __future__ import annotations

from typing import Optional

from automation.models import LeadProcessingState


class LeadStateMachine:
    """State machine for managing lead processing states.

    Defines valid state transitions and provides methods to
    check if transitions are allowed.
    """

    # Valid state transitions
    TRANSITIONS: dict[LeadProcessingState, set[LeadProcessingState]] = {
        LeadProcessingState.DISCOVERED: {
            LeadProcessingState.VERIFIED,
            LeadProcessingState.FAILED,
        },
        LeadProcessingState.VERIFIED: {
            LeadProcessingState.AUDITED,
            LeadProcessingState.FAILED,
        },
        LeadProcessingState.AUDITED: {
            LeadProcessingState.QUALIFIED,
            LeadProcessingState.FAILED,
        },
        LeadProcessingState.QUALIFIED: {
            LeadProcessingState.REPORT_GENERATED,
            LeadProcessingState.FAILED,
        },
        LeadProcessingState.REPORT_GENERATED: {
            LeadProcessingState.OUTREACH_READY,
            LeadProcessingState.FAILED,
        },
        LeadProcessingState.OUTREACH_READY: {
            LeadProcessingState.COMPLETED,
            LeadProcessingState.FAILED,
        },
        LeadProcessingState.COMPLETED: set(),
        LeadProcessingState.FAILED: {
            LeadProcessingState.DISCOVERED,
            LeadProcessingState.VERIFIED,
            LeadProcessingState.AUDITED,
            LeadProcessingState.QUALIFIED,
            LeadProcessingState.REPORT_GENERATED,
            LeadProcessingState.OUTREACH_READY,
        },
    }

    # Terminal states (no outgoing transitions)
    TERMINAL_STATES: set[LeadProcessingState] = {
        LeadProcessingState.COMPLETED,
    }

    def __init__(self) -> None:
        """Initialize state machine."""
        pass

    def can_transition(
        self, from_state: LeadProcessingState, to_state: LeadProcessingState
    ) -> bool:
        """Check if a state transition is valid.

        Args:
            from_state: Current state.
            to_state: Target state.

        Returns:
            True if transition is allowed, False otherwise.
        """
        allowed = self.TRANSITIONS.get(from_state, set())
        return to_state in allowed

    def get_allowed_transitions(
        self, current_state: LeadProcessingState
    ) -> set[LeadProcessingState]:
        """Get all allowed transitions from current state.

        Args:
            current_state: Current state.

        Returns:
            Set of allowed target states.
        """
        return self.TRANSITIONS.get(current_state, set()).copy()

    def is_terminal(self, state: LeadProcessingState) -> bool:
        """Check if state is terminal (no outgoing transitions).

        Args:
            state: State to check.

        Returns:
            True if state is terminal, False otherwise.
        """
        return state in self.TERMINAL_STATES

    def is_failed(self, state: LeadProcessingState) -> bool:
        """Check if state represents a failure.

        Args:
            state: State to check.

        Returns:
            True if state is failed, False otherwise.
        """
        return state == LeadProcessingState.FAILED

    def get_retry_state(
        self, current_state: LeadProcessingState
    ) -> Optional[LeadProcessingState]:
        """Get the state to retry from when in a failed state.

        Args:
            current_state: Current failed state.

        Returns:
            State to retry from, or None if cannot retry.
        """
        if current_state != LeadProcessingState.FAILED:
            return None

        # Failed state allows retry from any previous state
        # Default to DISCOVERED for safety
        return LeadProcessingState.DISCOVERED

    def get_next_step(
        self, current_state: LeadProcessingState
    ) -> Optional[LeadProcessingState]:
        """Get the next logical step in the pipeline.

        Args:
            current_state: Current state.

        Returns:
            Next state in the pipeline, or None if at end.
        """
        state_order = [
            LeadProcessingState.DISCOVERED,
            LeadProcessingState.VERIFIED,
            LeadProcessingState.AUDITED,
            LeadProcessingState.QUALIFIED,
            LeadProcessingState.REPORT_GENERATED,
            LeadProcessingState.OUTREACH_READY,
            LeadProcessingState.COMPLETED,
        ]

        try:
            current_index = state_order.index(current_state)
            if current_index < len(state_order) - 1:
                return state_order[current_index + 1]
        except ValueError:
            pass

        return None

    def get_state_progress(self, state: LeadProcessingState) -> float:
        """Get progress percentage for a state.

        Args:
            state: Current state.

        Returns:
            Progress as float between 0.0 and 1.0.
        """
        if state == LeadProcessingState.FAILED:
            return 0.75

        state_order = [
            LeadProcessingState.DISCOVERED,
            LeadProcessingState.VERIFIED,
            LeadProcessingState.AUDITED,
            LeadProcessingState.QUALIFIED,
            LeadProcessingState.REPORT_GENERATED,
            LeadProcessingState.OUTREACH_READY,
            LeadProcessingState.COMPLETED,
        ]

        try:
            index = state_order.index(state)
            return index / (len(state_order) - 1)
        except ValueError:
            return 0.0

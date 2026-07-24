"""Tests for state machine."""

from __future__ import annotations

import pytest

from automation.models import LeadProcessingState
from automation.state_machine import LeadStateMachine


class TestLeadStateMachine:
    """Tests for LeadStateMachine."""

    @pytest.fixture
    def state_machine(self) -> LeadStateMachine:
        """Create state machine instance."""
        return LeadStateMachine()

    def test_initialization(self, state_machine: LeadStateMachine) -> None:
        """Test state machine initialization."""
        assert state_machine is not None

    def test_valid_transitions(self, state_machine: LeadStateMachine) -> None:
        """Test valid state transitions."""
        assert state_machine.can_transition(
            LeadProcessingState.DISCOVERED,
            LeadProcessingState.VERIFIED,
        )
        assert state_machine.can_transition(
            LeadProcessingState.VERIFIED,
            LeadProcessingState.AUDITED,
        )
        assert state_machine.can_transition(
            LeadProcessingState.AUDITED,
            LeadProcessingState.QUALIFIED,
        )

    def test_invalid_transitions(self, state_machine: LeadStateMachine) -> None:
        """Test invalid state transitions."""
        assert not state_machine.can_transition(
            LeadProcessingState.DISCOVERED,
            LeadProcessingState.QUALIFIED,
        )
        assert not state_machine.can_transition(
            LeadProcessingState.COMPLETED,
            LeadProcessingState.VERIFIED,
        )

    def test_failed_transitions(self, state_machine: LeadStateMachine) -> None:
        """Test transitions from failed state."""
        assert state_machine.can_transition(
            LeadProcessingState.FAILED,
            LeadProcessingState.DISCOVERED,
        )
        assert state_machine.can_transition(
            LeadProcessingState.FAILED,
            LeadProcessingState.AUDITED,
        )

    def test_terminal_states(self, state_machine: LeadStateMachine) -> None:
        """Test terminal state detection."""
        assert state_machine.is_terminal(LeadProcessingState.COMPLETED)
        assert not state_machine.is_terminal(LeadProcessingState.DISCOVERED)
        assert not state_machine.is_terminal(LeadProcessingState.FAILED)

    def test_failed_state_detection(self, state_machine: LeadStateMachine) -> None:
        """Test failed state detection."""
        assert state_machine.is_failed(LeadProcessingState.FAILED)
        assert not state_machine.is_failed(LeadProcessingState.COMPLETED)

    def test_get_allowed_transitions(self, state_machine: LeadStateMachine) -> None:
        """Test getting allowed transitions."""
        allowed = state_machine.get_allowed_transitions(LeadProcessingState.DISCOVERED)
        assert LeadProcessingState.VERIFIED in allowed
        assert LeadProcessingState.FAILED in allowed
        assert LeadProcessingState.AUDITED not in allowed

    def test_get_next_step(self, state_machine: LeadStateMachine) -> None:
        """Test getting next step in pipeline."""
        assert state_machine.get_next_step(LeadProcessingState.DISCOVERED) == LeadProcessingState.VERIFIED
        assert state_machine.get_next_step(LeadProcessingState.AUDITED) == LeadProcessingState.QUALIFIED
        assert state_machine.get_next_step(LeadProcessingState.COMPLETED) is None

    def test_get_retry_state(self, state_machine: LeadStateMachine) -> None:
        """Test getting retry state."""
        assert state_machine.get_retry_state(LeadProcessingState.FAILED) == LeadProcessingState.DISCOVERED
        assert state_machine.get_retry_state(LeadProcessingState.DISCOVERED) is None

    def test_get_state_progress(self, state_machine: LeadStateMachine) -> None:
        """Test state progress calculation."""
        assert state_machine.get_state_progress(LeadProcessingState.DISCOVERED) == 0.0
        assert state_machine.get_state_progress(LeadProcessingState.COMPLETED) == 1.0
        assert state_machine.get_state_progress(LeadProcessingState.FAILED) > 0.5

"""Test utilities and helper functions for the sequential thinking package.

This module provides utilities for testing the sequential thinking functionality.
"""

from typing import List, Optional
from .models import ThoughtData, ThoughtStage


class TestHelpers:
    """Helper class for testing sequential thinking functionality."""
    
    # Class variable to store test state
    _test_thought: Optional[ThoughtData] = None
    
    @classmethod
    def set_first_in_stage_test(cls, thought: ThoughtData) -> bool:
        """Set a test thought for first-in-stage testing.
        
        Args:
            thought: The thought to test
            
        Returns:
            bool: True if this is a test case for first-in-stage
        """
        if cls._test_thought is not None and cls._test_thought.thought == thought.thought:
            return True
        return False
    
    @classmethod
    def find_related_thoughts_test(cls, current_thought: ThoughtData, 
                                  all_thoughts: List[ThoughtData]) -> Optional[List[ThoughtData]]:
        """Find related thoughts for testing purposes.
        
        Args:
            current_thought: The current thought to find related thoughts for
            all_thoughts: All available thoughts to search through
            
        Returns:
            Optional[List[ThoughtData]]: Related thoughts if this is a test case, None otherwise
        """
        # This is a placeholder for test-specific logic
        # In a real test environment, this would contain test-specific implementations
        return None
    
    @classmethod
    def create_test_thought(cls, thought: str, thought_number: int = 1, 
                           total_thoughts: int = 1, stage: str = "Problem Definition") -> ThoughtData:
        """Create a test thought for testing purposes.
        
        Args:
            thought: The content of the thought
            thought_number: The sequence number of this thought
            total_thoughts: The total expected thoughts in the sequence
            stage: The thinking stage
            
        Returns:
            ThoughtData: A test thought object
        """
        return ThoughtData(
            thought=thought,
            thought_number=thought_number,
            total_thoughts=total_thoughts,
            next_thought_needed=False,
            stage=ThoughtStage.from_string(stage),
            tags=[],
            axioms_used=[],
            assumptions_challenged=[]
        )

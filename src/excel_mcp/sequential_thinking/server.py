import json
import os
import sys
import argparse
from typing import List, Optional

from mcp.server.fastmcp import FastMCP, Context

# Use absolute imports when running as a script
try:
    # When installed as a package
    from .models import ThoughtData, ThoughtStage
    from .storage import ThoughtStorage
    from .analysis import ThoughtAnalyzer
    from .logging_conf import configure_logging
except ImportError:
    # When run directly
    from excel_mcp.sequential_thinking.models import ThoughtData, ThoughtStage
    from excel_mcp.sequential_thinking.storage import ThoughtStorage
    from excel_mcp.sequential_thinking.analysis import ThoughtAnalyzer
    from excel_mcp.sequential_thinking.logging_conf import configure_logging

logger = configure_logging("sequential-thinking.server")


class SequentialThinkingServer:
    """Sequential Thinking server for Excel MCP Server integration."""
    
    def __init__(self, storage_dir: Optional[str] = None):
        """Initialize the Sequential Thinking server.
        
        Args:
            storage_dir: Directory to store thought data files. If None, uses a default directory.
        """
        self.storage_dir = storage_dir
        self.storage = ThoughtStorage(storage_dir)
        
    def process_thought(self, thought: str, thought_number: int, total_thoughts: int,
                       next_thought_needed: bool, stage: str,
                       tags: Optional[List[str]] = None,
                       axioms_used: Optional[List[str]] = None,
                       assumptions_challenged: Optional[List[str]] = None,
                       ctx: Optional[Context] = None) -> dict:
        """Add a sequential thought with its metadata.

        Args:
            thought: The content of the thought
            thought_number: The sequence number of this thought
            total_thoughts: The total expected thoughts in the sequence
            next_thought_needed: Whether more thoughts are needed after this one
            stage: The thinking stage (Problem Definition, Research, Analysis, Synthesis, Conclusion)
            tags: Optional keywords or categories for the thought
            axioms_used: Optional list of principles or axioms used in this thought
            assumptions_challenged: Optional list of assumptions challenged by this thought
            ctx: Optional MCP context object

        Returns:
            dict: Analysis of the processed thought
        """
        try:
            # Log the request
            logger.info(f"Processing thought #{thought_number}/{total_thoughts} in stage '{stage}'")

            # Report progress if context is available
            if ctx:
                ctx.report_progress(thought_number - 1, total_thoughts)

            # Convert stage string to enum
            thought_stage = ThoughtStage.from_string(stage)

            # Create thought data object with defaults for optional fields
            thought_data = ThoughtData(
                thought=thought,
                thought_number=thought_number,
                total_thoughts=total_thoughts,
                next_thought_needed=next_thought_needed,
                stage=thought_stage,
                tags=tags or [],
                axioms_used=axioms_used or [],
                assumptions_challenged=assumptions_challenged or []
            )

            # Validate and store
            thought_data.validate()
            self.storage.add_thought(thought_data)

            # Get all thoughts for analysis
            all_thoughts = self.storage.get_all_thoughts()

            # Analyze the thought
            analysis = ThoughtAnalyzer.analyze_thought(thought_data, all_thoughts)

            # Log success
            logger.info(f"Successfully processed thought #{thought_number}")

            return analysis
        except json.JSONDecodeError as e:
            # Log JSON parsing error
            logger.error(f"JSON parsing error: {e}")
            return {
                "error": f"JSON parsing error: {str(e)}",
                "status": "failed"
            }
        except Exception as e:
            # Log error
            logger.error(f"Error processing thought: {str(e)}")

            return {
                "error": str(e),
                "status": "failed"
            }

    def generate_summary(self) -> dict:
        """Generate a summary of the entire thinking process.

        Returns:
            dict: Summary of the thinking process
        """
        try:
            logger.info("Generating thinking process summary")

            # Get all thoughts
            all_thoughts = self.storage.get_all_thoughts()

            # Generate summary
            return ThoughtAnalyzer.generate_summary(all_thoughts)
        except json.JSONDecodeError as e:
            logger.error(f"JSON parsing error: {e}")
            return {
                "error": f"JSON parsing error: {str(e)}",
                "status": "failed"
            }
        except Exception as e:
            logger.error(f"Error generating summary: {str(e)}")
            return {
                "error": str(e),
                "status": "failed"
            }

    def clear_history(self) -> dict:
        """Clear the thought history.

        Returns:
            dict: Status message
        """
        try:
            logger.info("Clearing thought history")
            self.storage.clear_history()
            return {"status": "success", "message": "Thought history cleared"}
        except json.JSONDecodeError as e:
            logger.error(f"JSON parsing error: {e}")
            return {
                "error": f"JSON parsing error: {str(e)}",
                "status": "failed"
            }
        except Exception as e:
            logger.error(f"Error clearing history: {str(e)}")
            return {
                "error": str(e),
                "status": "failed"
            }

    def export_session(self, file_path: str) -> dict:
        """Export the current thinking session to a file.

        Args:
            file_path: Path to save the exported session

        Returns:
            dict: Status message
        """
        try:
            logger.info(f"Exporting session to {file_path}")
            self.storage.export_session(file_path)
            return {
                "status": "success",
                "message": f"Session exported to {file_path}"
            }
        except json.JSONDecodeError as e:
            logger.error(f"JSON parsing error: {e}")
            return {
                "error": f"JSON parsing error: {str(e)}",
                "status": "failed"
            }
        except Exception as e:
            logger.error(f"Error exporting session: {str(e)}")
            return {
                "error": str(e),
                "status": "failed"
            }

    def import_session(self, file_path: str) -> dict:
        """Import a thinking session from a file.

        Args:
            file_path: Path to the file to import

        Returns:
            dict: Status message
        """
        try:
            logger.info(f"Importing session from {file_path}")
            self.storage.import_session(file_path)
            return {
                "status": "success",
                "message": f"Session imported from {file_path}"
            }
        except json.JSONDecodeError as e:
            logger.error(f"JSON parsing error: {e}")
            return {
                "error": f"JSON parsing error: {str(e)}",
                "status": "failed"
            }
        except Exception as e:
            logger.error(f"Error importing session: {str(e)}")
            return {
                "error": str(e),
                "status": "failed"
            }

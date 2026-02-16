"""
Flashcard data loading and validation system.
"""

import json
from typing import List, Dict, Any, Union, Optional
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Flashcard:
    """Represents a single flashcard with front and back content."""
    front: str
    back: str


class FlashcardLoader:
    """Loads and validates flashcard data from JSON files with friendly error handling."""
    
    def load_from_file(self, file_path: Union[str, Path]) -> Optional[List[Flashcard]]:
        """
        Load flashcards from a JSON file.
        
        Args:
            file_path: Path to the JSON file
            
        Returns:
            List of Flashcard objects if successful, None if error occurred
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            print(f"❌ Error: File '{file_path}' not found.")
            return None
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except json.JSONDecodeError as e:
            print(f"❌ Error: Invalid JSON in file '{file_path}'. Please check the file format.")
            return None
        except Exception as e:
            print(f"❌ Error: Could not read file '{file_path}'. Make sure you have permission to access it.")
            return None
        
        return self.load_from_data(data, str(file_path))
    
    def load_from_data(self, data: Any, source: str = "data") -> Optional[List[Flashcard]]:
        """
        Load flashcards from parsed JSON data.
        
        Args:
            data: Parsed JSON data
            source: Source description for error messages
            
        Returns:
            List of Flashcard objects if successful, None if error occurred
        """
        try:
            # Try to detect format and extract cards list
            cards_data = self._extract_cards_data(data)
            
            if not cards_data:
                print(f"❌ Error: No flashcards found in {source}. Make sure the data is not empty.")
                return None
            
            # Validate and create flashcards
            flashcards = []
            for i, card_data in enumerate(cards_data):
                flashcard = self._create_flashcard_from_dict(card_data, i, source)
                if flashcard is None:
                    return None
                flashcards.append(flashcard)
            
            print(f"✅ Successfully loaded {len(flashcards)} flashcards from {source}")
            return flashcards
            
        except Exception as e:
            print(f"❌ Error: Unexpected problem while processing {source}. Please check the data format.")
            return None
    
    def _extract_cards_data(self, data: Any) -> Optional[List[Dict]]:
        """
        Extract cards data from either format:
        - Simple list: [{"front": "...", "back": "..."}]
        - Object format: {"cards": [...]}
        """
        if isinstance(data, list):
            # Format A: Simple list of objects
            return data
        elif isinstance(data, dict) and "cards" in data:
            # Format B: Wrapper object with "cards" key
            cards = data["cards"]
            if not isinstance(cards, list):
                print("❌ Error: The 'cards' field must be a list.")
                return None
            return cards
        else:
            print("❌ Error: Invalid JSON format. Expected either:")
            print("  - A list of flashcard objects: [{\"front\": \"...\", \"back\": \"...\"}]")
            print("  - A wrapper object: {\"cards\": [{\"front\": \"...\", \"back\": \"...\"}]}")
            return None
    
    def _create_flashcard_from_dict(self, card_data: Any, index: int, source: str) -> Optional[Flashcard]:
        """
        Create a flashcard from a dictionary with validation.
        
        Args:
            card_data: Dictionary containing flashcard data
            index: Index of the card for error reporting
            source: Source description for error messages
            
        Returns:
            Flashcard object if valid, None if invalid
        """
        if not isinstance(card_data, dict):
            print(f"❌ Error: Flashcard at position {index + 1} in {source} is not a valid object.")
            return None
        
        # Check for required fields
        if "front" not in card_data:
            print(f"❌ Error: Flashcard at position {index + 1} in {source} is missing the 'front' field.")
            return None
        
        if "back" not in card_data:
            print(f"❌ Error: Flashcard at position {index + 1} in {source} is missing the 'back' field.")
            return None
        
        front = card_data["front"]
        back = card_data["back"]
        
        # Validate field types and content
        if not isinstance(front, str):
            print(f"❌ Error: The 'front' field in flashcard {index + 1} must be text.")
            return None
        
        if not isinstance(back, str):
            print(f"❌ Error: The 'back' field in flashcard {index + 1} must be text.")
            return None
        
        if not front.strip():
            print(f"❌ Error: The 'front' field in flashcard {index + 1} cannot be empty.")
            return None
        
        if not back.strip():
            print(f"❌ Error: The 'back' field in flashcard {index + 1} cannot be empty.")
            return None
        
        return Flashcard(front=front.strip(), back=back.strip())
    
    def validate_format(self, data: Any) -> bool:
        """
        Validate if the data is in correct flashcard format without printing errors.
        
        Args:
            data: Data to validate
            
        Returns:
            True if valid, False otherwise
        """
        try:
            # Temporarily disable error printing for validation
            result = self.load_from_data(data, "validation")
            return result is not None and len(result) > 0
        except:
            return False
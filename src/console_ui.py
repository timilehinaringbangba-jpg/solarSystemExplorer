"""
Console User Interface Module - Interactive command-line interface

This module provides a comprehensive console-based interface for the Solar System Explorer
with input validation, menu system, and user-friendly interaction patterns.
"""

import sys
import os
from typing import Optional, List
from pathlib import Path

from solar_system import SolarSystem, SolarSystemDataError
from query_engine import QueryEngine, QueryResult, QueryType


class InputValidator:
    """
    Comprehensive input validation utilities.
    
    This class provides various validation methods for user input
    with appropriate error messages and feedback.
    """
    
    @staticmethod
    def validate_menu_choice(choice: str, valid_choices: List[str]) -> Optional[str]:
        """
        Validate menu choice input.
        
        Args:
            choice (str): User's menu choice
            valid_choices (List[str]): List of valid choices
            
        Returns:
            Optional[str]: Validated choice or None if invalid
        """
        if not choice or not choice.strip():
            return None
        
        choice = choice.strip().lower()
        
        # Check exact matches first
        if choice in [c.lower() for c in valid_choices]:
            return choice
        
        # Check partial matches for user convenience
        matches = [c for c in valid_choices if c.lower().startswith(choice)]
        if len(matches) == 1:
            return matches[0].lower()
        
        return None
    
    @staticmethod
    def validate_yes_no(response: str) -> Optional[bool]:
        """
        Validate yes/no responses.
        
        Args:
            response (str): User's yes/no response
            
        Returns:
            Optional[bool]: True for yes, False for no, None for invalid
        """
        if not response or not response.strip():
            return None
        
        response = response.strip().lower()
        
        yes_responses = ['y', 'yes', 'true', '1', 'ok', 'sure']
        no_responses = ['n', 'no', 'false', '0', 'nope']
        
        if response in yes_responses:
            return True
        elif response in no_responses:
            return False
        
        return None
    
    @staticmethod
    def validate_non_empty_string(text: str, min_length: int = 1) -> bool:
        """
        Validate that a string is not empty and meets minimum length.
        
        Args:
            text (str): Text to validate
            min_length (int): Minimum required length
            
        Returns:
            bool: True if valid, False otherwise
        """
        return text and text.strip() and len(text.strip()) >= min_length
    
    @staticmethod
    def sanitize_query(query: str) -> str:
        """
        Sanitize user query input.
        
        Args:
            query (str): Raw user query
            
        Returns:
            str: Sanitized query
        """
        if not query:
            return ""
        
        # Basic sanitization - remove extra whitespace
        sanitized = ' '.join(query.strip().split())
        
        # Ensure it ends with appropriate punctuation for questions
        if sanitized and not sanitized.endswith(('?', '.', '!')):
            # Add question mark if it seems like a question
            question_words = ['what', 'how', 'why', 'where', 'when', 'which', 'who', 'is', 'does', 'do', 'are']
            first_word = sanitized.split()[0].lower() if sanitized.split() else ""
            if first_word in question_words:
                sanitized += "?"
        
        return sanitized


class ConsoleInterface:
    """
    Main console interface for the Solar System Explorer.
    
    This class provides an interactive command-line interface with menu navigation,
    input validation, and comprehensive error handling.
    """
    
    def __init__(self):
        """Initialize the console interface."""
        self.solar_system = None
        self.query_engine = None
        self.validator = InputValidator()
        self.running = False
        
        # Interface configuration
        self.width = 80
        self.title = "Solar System Explorer"
    
    def _print_header(self) -> None:
        """Print the application header."""
        print("=" * self.width)
        print(f"{self.title:^{self.width}}")
        print(f"{'Interactive Planetary Information System':^{self.width}}")
        print("=" * self.width)
    
    def _print_separator(self, char: str = "-") -> None:
        """Print a separator line."""
        print(char * self.width)
    
    def _print_error(self, message: str) -> None:
        """Print an error message in a formatted way."""
        print(f"\n❌ Error: {message}\n")
    
    def _print_success(self, message: str) -> None:
        """Print a success message in a formatted way."""
        print(f"\n✅ {message}\n")
    
    def _print_info(self, message: str) -> None:
        """Print an info message in a formatted way."""
        print(f"\n💡 {message}\n")
    
    def _print_warning(self, message: str) -> None:
        """Print a warning message in a formatted way."""
        print(f"\n⚠️  Warning: {message}\n")
    
    def _get_input(self, prompt: str, required: bool = True, validator=None) -> Optional[str]:
        """
        Get user input with validation.
        
        Args:
            prompt (str): Input prompt to display
            required (bool): Whether input is required
            validator: Optional validation function
            
        Returns:
            Optional[str]: User input if valid, None if cancelled
        """
        while True:
            try:
                user_input = input(f"{prompt} ").strip()
                
                # Handle empty input
                if not user_input:
                    if required:
                        self._print_warning("Input cannot be empty. Please try again.")
                        continue
                    return None
                
                # Handle quit/exit commands
                if user_input.lower() in ['quit', 'exit', 'q']:
                    return None
                
                # Apply validator if provided
                if validator:
                    if not validator(user_input):
                        self._print_warning("Invalid input format. Please try again.")
                        continue
                
                return user_input
                
            except KeyboardInterrupt:
                print("\n\n👋 Goodbye!")
                return None
            except EOFError:
                print("\n\n👋 Goodbye!")
                return None
    
    def _initialize_system(self) -> bool:
        """
        Initialize the solar system and query engine.
        
        Returns:
            bool: True if initialization successful, False otherwise
        """
        try:
            print("🚀 Initializing Solar System Explorer...")
            
            # Try to initialize with default data path
            self.solar_system = SolarSystem()
            self.solar_system.load_data()
            
            # Initialize query engine
            self.query_engine = QueryEngine(self.solar_system)
            
            # Print loading summary
            planet_count = self.solar_system.get_planet_count(include_dwarf=False)
            dwarf_count = self.solar_system.get_planet_count(include_dwarf=True) - planet_count
            
            self._print_success(f"Successfully loaded {planet_count} planets and {dwarf_count} dwarf planets!")
            
            return True
            
        except SolarSystemDataError as e:
            self._print_error(f"Failed to load planetary data: {e}")
            return False
        except Exception as e:
            self._print_error(f"Unexpected error during initialization: {e}")
            return False
    
    def _show_main_menu(self) -> None:
        """Display the main menu options."""
        print("\n📋 Main Menu:")
        print("  1. Ask a question about planets")
        print("  2. List all planets")
        print("  3. Browse planet information")
        print("  4. Show help and examples")
        print("  5. About this program")
        print("  6. Quit")
    
    def _handle_question_mode(self) -> None:
        """Handle interactive question mode."""
        print("\n🔍 Question Mode")
        print("Ask me anything about planets! (Type 'quit' to return to main menu)")
        self._print_separator()
        
        while True:
            query = self._get_input("❓ Your question:", required=False)
            
            if query is None:  # User wants to quit
                break
            
            # Sanitize the query
            sanitized_query = self.validator.sanitize_query(query)
            
            if not sanitized_query:
                self._print_warning("Please ask a question about planets.")
                continue
            
            # Process the query
            try:
                result = self.query_engine.process_query(sanitized_query)
                
                if result.success:
                    print(f"\n✨ {result.message}\n")
                else:
                    self._print_warning(result.message)
                    
            except Exception as e:
                self._print_error(f"Error processing your question: {e}")
    
    def _handle_list_planets(self) -> None:
        """Handle planet listing functionality."""
        print("\n🪐 All Planets in Our Solar System")
        self._print_separator()
        
        try:
            planets = self.solar_system.get_all_planets(include_dwarf=False)
            dwarf_planets = [p for p in self.solar_system.get_all_planets(include_dwarf=True) if p.type == "dwarf planet"]
            
            print("Regular Planets:")
            for i, planet in enumerate(planets, 1):
                print(f"  {i}. {planet}")
            
            if dwarf_planets:
                print("\nDwarf Planets:")
                for i, planet in enumerate(dwarf_planets, 1):
                    print(f"  {i}. {planet}")
            
            print(f"\nTotal: {len(planets)} planets, {len(dwarf_planets)} dwarf planets")
            
        except Exception as e:
            self._print_error(f"Error retrieving planet list: {e}")
        
        input("\nPress Enter to continue...")
    
    def _handle_browse_planets(self) -> None:
        """Handle planet browsing functionality."""
        print("\n🌍 Browse Planet Information")
        self._print_separator()
        
        try:
            planet_names = self.solar_system.get_planet_names(include_dwarf=True)
            
            print("Available planets:")
            for i, name in enumerate(planet_names, 1):
                print(f"  {i}. {name}")
            
            while True:
                choice = self._get_input("\nEnter planet name or number (or 'quit' to return):", required=False)
                
                if choice is None:
                    break
                
                planet = None
                
                # Try to parse as number first
                try:
                    index = int(choice) - 1
                    if 0 <= index < len(planet_names):
                        planet = self.solar_system.get_planet(planet_names[index])
                except ValueError:
                    # Not a number, try as planet name
                    planet = self.solar_system.get_planet(choice)
                
                if planet:
                    print(f"\n{'='*60}")
                    print(planet.detailed_info())
                    print('='*60)
                    
                    # Ask if user wants to see another planet
                    another = self._get_input("View another planet? (y/n):", required=False)
                    if not self.validator.validate_yes_no(another or "n"):
                        break
                else:
                    self._print_warning(f"Planet '{choice}' not found. Please try again.")
                    
        except Exception as e:
            self._print_error(f"Error browsing planets: {e}")
    
    def _show_help(self) -> None:
        """Display help information and examples."""
        print("\n📚 Help & Examples")
        self._print_separator()
        
        print(self.query_engine.get_help_text())
        
        print("\n🎯 Quick Tips:")
        print("• Questions are case-insensitive")
        print("• You can use planet names like 'Mars', 'Jupiter', etc.")
        print("• Try variations like 'Saturn' or 'saturn' - both work!")
        print("• Type 'quit' or 'exit' at any prompt to go back")
        
        input("\nPress Enter to continue...")
    
    def _show_about(self) -> None:
        """Display information about the program."""
        print("\n📖 About Solar System Explorer")
        self._print_separator()
        
        print("Solar System Explorer v1.0")
        print("An interactive planetary information system")
        print("")
        print("Features:")
        print("• Comprehensive planetary data from Wikipedia")
        print("• Natural language query processing")
        print("• Detailed information about planets and moons")
        print("• Interactive console interface")
        print("• Input validation and error handling")
        print("")
        print("Developed for an MSc Python Assessment")
        print("Built with Python using object-oriented principles")
        
        input("\nPress Enter to continue...")
    
    def _handle_menu_choice(self, choice: str) -> bool:
        """
        Handle a menu choice.
        
        Args:
            choice (str): Menu choice
            
        Returns:
            bool: True to continue, False to quit
        """
        if choice == '1':
            self._handle_question_mode()
        elif choice == '2':
            self._handle_list_planets()
        elif choice == '3':
            self._handle_browse_planets()
        elif choice == '4':
            self._show_help()
        elif choice == '5':
            self._show_about()
        elif choice == '6':
            return False
        else:
            self._print_warning("Invalid menu choice. Please select 1-6.")
        
        return True
    
    def run(self) -> None:
        """Run the main interface loop."""
        # Clear screen and show header
        os.system('clear' if os.name == 'posix' else 'cls')
        self._print_header()
        
        # Initialize the system
        if not self._initialize_system():
            self._print_error("Cannot start without valid planetary data. Exiting.")
            return
        
        self.running = True
        
        # Main loop
        while self.running:
            try:
                self._show_main_menu()
                
                choice = self._get_input("Select an option (1-6):")
                
                if choice is None:  # User wants to quit
                    break
                
                # Validate menu choice
                validated_choice = self.validator.validate_menu_choice(
                    choice, ['1', '2', '3', '4', '5', '6']
                )
                
                if validated_choice:
                    if not self._handle_menu_choice(validated_choice):
                        break
                else:
                    self._print_warning("Please enter a valid menu option (1-6).")
                
            except KeyboardInterrupt:
                print("\n\n👋 Goodbye!")
                break
            except Exception as e:
                self._print_error(f"Unexpected error: {e}")
                continue
        
        print("\nThank you for using Solar System Explorer! 🚀")


def main():
    """Main entry point for the console application."""
    interface = ConsoleInterface()
    interface.run()


if __name__ == "__main__":
    main()
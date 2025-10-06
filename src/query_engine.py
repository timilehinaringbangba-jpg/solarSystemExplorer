"""
Query Engine Module - Natural language query processing for planetary information

This module provides intelligent parsing of user questions and retrieves
appropriate planetary data based on natural language queries.
"""

import re
from typing import Dict, List, Optional, Tuple, Any
from enum import Enum

from solar_system import SolarSystem
from planet import Planet


class QueryType(Enum):
    """Enumeration of different query types the system can handle."""
    GENERAL_INFO = "general_info"
    MASS_INFO = "mass_info"
    MOON_COUNT = "moon_count"
    MOON_LIST = "moon_list"
    DISTANCE_INFO = "distance_info"
    PLANET_EXISTS = "planet_exists"
    PLANET_TYPE = "planet_type"
    COMPARE_PLANETS = "compare_planets"
    LIST_ALL = "list_all"
    ORBITAL_PERIOD = "orbital_period"
    RADIUS_INFO = "radius_info"
    UNKNOWN = "unknown"


class QueryResult:
    """
    Container for query results with structured information.
    
    Attributes:
        query_type (QueryType): The type of query that was processed
        success (bool): Whether the query was successfully processed
        message (str): Human-readable response message
        data (Any): Additional structured data (planets, numbers, etc.)
        planet_name (str): Name of the primary planet in the query
    """
    
    def __init__(self, query_type: QueryType, success: bool, message: str, 
                 data: Any = None, planet_name: str = None):
        self.query_type = query_type
        self.success = success
        self.message = message
        self.data = data
        self.planet_name = planet_name
    
    def __str__(self) -> str:
        return self.message
    
    def __repr__(self) -> str:
        return f"QueryResult(type={self.query_type}, success={self.success}, planet={self.planet_name})"


class QueryEngine:
    """
    Natural language query processing engine for planetary information.
    
    This class uses pattern matching and natural language processing techniques
    to understand user questions and provide appropriate responses.
    """
    
    def __init__(self, solar_system: SolarSystem):
        """
        Initialize the query engine.
        
        Args:
            solar_system (SolarSystem): The solar system data source
        """
        self.solar_system = solar_system
        self._compile_patterns()
    
    def _compile_patterns(self) -> None:
        """Compile regex patterns for different query types."""
        
        # Pattern for general information queries
        self.general_info_patterns = [
            re.compile(r'tell me (everything about|about|all about)\s+(\w+)', re.IGNORECASE),
            re.compile(r'what (is|are|can you tell me about)\s+(\w+)', re.IGNORECASE),
            re.compile(r'information about\s+(\w+)', re.IGNORECASE),
            re.compile(r'describe\s+(\w+)', re.IGNORECASE),
            re.compile(r'facts about\s+(\w+)', re.IGNORECASE)
        ]
        
        # Pattern for mass queries
        self.mass_patterns = [
            re.compile(r'how (heavy|massive) is\s+(\w+)', re.IGNORECASE),
            re.compile(r'what is the mass of\s+(\w+)', re.IGNORECASE),
            re.compile(r'(\w+)\'?s?\s+mass', re.IGNORECASE),
            re.compile(r'mass of\s+(\w+)', re.IGNORECASE),
            re.compile(r'weight of\s+(\w+)', re.IGNORECASE)
        ]
        
        # Pattern for moon count queries
        self.moon_count_patterns = [
            re.compile(r'how many moons does\s+(\w+)\s+have', re.IGNORECASE),
            re.compile(r'number of moons (of|on|for)\s+(\w+)', re.IGNORECASE),
            re.compile(r'(\w+)\'?s?\s+moon count', re.IGNORECASE),
            re.compile(r'(\w+)\s+moons?', re.IGNORECASE),
            re.compile(r'does\s+(\w+)\s+have moons?', re.IGNORECASE)
        ]
        
        # Pattern for moon list queries
        self.moon_list_patterns = [
            re.compile(r'what (are|are the names of)\s+(\w+)\'?s?\s+moons?', re.IGNORECASE),
            re.compile(r'list (of\s+)?(\w+)\'?s?\s+moons?', re.IGNORECASE),
            re.compile(r'name.* moons? (of|on)\s+(\w+)', re.IGNORECASE),
            re.compile(r'(\w+)\s+moon names?', re.IGNORECASE)
        ]
        
        # Pattern for distance queries
        self.distance_patterns = [
            re.compile(r'how far is\s+(\w+)\s+from (the )?sun', re.IGNORECASE),
            re.compile(r'distance (of\s+)?(\w+)\s+from (the )?sun', re.IGNORECASE),
            re.compile(r'(\w+)\'?s?\s+distance from (the )?sun', re.IGNORECASE),
            re.compile(r'orbital distance (of\s+)?(\w+)', re.IGNORECASE)
        ]
        
        # Pattern for planet existence queries
        self.existence_patterns = [
            re.compile(r'is\s+(\w+)\s+(?:a\s+|in\s+the\s+)?(?:planet|list\s+of\s+planets)', re.IGNORECASE),
            re.compile(r'does\s+(\w+)\s+exist', re.IGNORECASE),
            re.compile(r'do you (know|have)\s+(\w+)', re.IGNORECASE),
            re.compile(r'(\w+)\s+(?:a\s+)?planet\??', re.IGNORECASE)
        ]
        
        # Pattern for listing all planets
        self.list_all_patterns = [
            re.compile(r'list all planets', re.IGNORECASE),
            re.compile(r'what planets (do you have|are there)', re.IGNORECASE),
            re.compile(r'show me all planets', re.IGNORECASE),
            re.compile(r'all planets', re.IGNORECASE),
            re.compile(r'planet list', re.IGNORECASE)
        ]
        
        # Pattern for orbital period queries
        self.orbital_period_patterns = [
            re.compile(r'orbital period (of\s+)?(\w+)', re.IGNORECASE),
            re.compile(r'how long does (\w+) take to orbit', re.IGNORECASE),
            re.compile(r'(\w+)\'?s?\s+(year|orbital period)', re.IGNORECASE)
        ]
        
        # Pattern for radius/size queries
        self.radius_patterns = [
            re.compile(r'how big is\s+(\w+)', re.IGNORECASE),
            re.compile(r'size of\s+(\w+)', re.IGNORECASE),
            re.compile(r'radius of\s+(\w+)', re.IGNORECASE),
            re.compile(r'(\w+)\'?s?\s+(size|radius)', re.IGNORECASE)
        ]
    
    def _extract_planet_name(self, patterns: List[re.Pattern], text: str) -> Optional[str]:
        """
        Extract planet name from text using provided patterns.
        
        Args:
            patterns (List[re.Pattern]): Compiled regex patterns to try
            text (str): Input text to search
            
        Returns:
            Optional[str]: Planet name if found, None otherwise
        """
        # Common words to skip when looking for planet names
        skip_words = {
            'the', 'a', 'an', 'is', 'are', 'of', 'on', 'for', 'about', 'everything', 
            'all', 'me', 'you', 'can', 'tell', 'what', 'how', 'many', 'does', 
            'have', 'massive', 'heavy', 'from', 'sun', 'far', 'big', 'size',
            'planet', 'planets', 'list', 'in', 'exist', 'know'
        }
        
        for pattern in patterns:
            match = pattern.search(text)
            if match:
                # Find the group that contains the planet name
                # Look for the last group that's not a skip word
                planet_candidates = []
                for group in match.groups():
                    if group and group.lower() not in skip_words:
                        planet_candidates.append(group.strip())
                
                # Return the last valid candidate (usually the planet name)
                if planet_candidates:
                    return planet_candidates[-1]
        return None
    
    def _classify_query(self, query: str) -> Tuple[QueryType, Optional[str]]:
        """
        Classify the query type and extract the planet name.
        
        Args:
            query (str): User query string
            
        Returns:
            Tuple[QueryType, Optional[str]]: Query type and planet name (if applicable)
        """
        query = query.strip()
        
        # Check for list all queries first (no planet name needed)
        for pattern in self.list_all_patterns:
            if pattern.search(query):
                return QueryType.LIST_ALL, None
        
        # Check for general information queries
        planet_name = self._extract_planet_name(self.general_info_patterns, query)
        if planet_name:
            return QueryType.GENERAL_INFO, planet_name
        
        # Check for mass queries
        planet_name = self._extract_planet_name(self.mass_patterns, query)
        if planet_name:
            return QueryType.MASS_INFO, planet_name
        
        # Check for moon count queries
        planet_name = self._extract_planet_name(self.moon_count_patterns, query)
        if planet_name:
            return QueryType.MOON_COUNT, planet_name
        
        # Check for moon list queries
        planet_name = self._extract_planet_name(self.moon_list_patterns, query)
        if planet_name:
            return QueryType.MOON_LIST, planet_name
        
        # Check for distance queries
        planet_name = self._extract_planet_name(self.distance_patterns, query)
        if planet_name:
            return QueryType.DISTANCE_INFO, planet_name
        
        # Check for existence queries
        planet_name = self._extract_planet_name(self.existence_patterns, query)
        if planet_name:
            return QueryType.PLANET_EXISTS, planet_name
        
        # Check for orbital period queries
        planet_name = self._extract_planet_name(self.orbital_period_patterns, query)
        if planet_name:
            return QueryType.ORBITAL_PERIOD, planet_name
        
        # Check for radius queries
        planet_name = self._extract_planet_name(self.radius_patterns, query)
        if planet_name:
            return QueryType.RADIUS_INFO, planet_name
        
        return QueryType.UNKNOWN, None
    
    def _handle_general_info(self, planet_name: str) -> QueryResult:
        """Handle general information queries about a planet."""
        planet = self.solar_system.get_planet(planet_name)
        
        if not planet:
            return QueryResult(
                QueryType.GENERAL_INFO, 
                False, 
                f"I don't have information about '{planet_name}'. "
                f"Available planets: {', '.join(self.solar_system.get_planet_names())}",
                planet_name=planet_name
            )
        
        return QueryResult(
            QueryType.GENERAL_INFO,
            True,
            planet.detailed_info(),
            data=planet,
            planet_name=planet.name
        )
    
    def _handle_mass_info(self, planet_name: str) -> QueryResult:
        """Handle mass information queries."""
        planet = self.solar_system.get_planet(planet_name)
        
        if not planet:
            return QueryResult(
                QueryType.MASS_INFO,
                False,
                f"I don't have information about '{planet_name}'.",
                planet_name=planet_name
            )
        
        message = (f"{planet.name} has a mass of {planet.mass_kg:.3e} kg, "
                  f"which is {planet.mass_earth_masses:.3f} Earth masses.")
        
        return QueryResult(
            QueryType.MASS_INFO,
            True,
            message,
            data={'mass_kg': planet.mass_kg, 'mass_earth_masses': planet.mass_earth_masses},
            planet_name=planet.name
        )
    
    def _handle_moon_count(self, planet_name: str) -> QueryResult:
        """Handle moon count queries."""
        planet = self.solar_system.get_planet(planet_name)
        
        if not planet:
            return QueryResult(
                QueryType.MOON_COUNT,
                False,
                f"I don't have information about '{planet_name}'.",
                planet_name=planet_name
            )
        
        count = planet.moon_count
        moon_word = "moon" if count == 1 else "moons"
        message = f"{planet.name} has {count} {moon_word}."
        
        return QueryResult(
            QueryType.MOON_COUNT,
            True,
            message,
            data=count,
            planet_name=planet.name
        )
    
    def _handle_moon_list(self, planet_name: str) -> QueryResult:
        """Handle moon list queries."""
        planet = self.solar_system.get_planet(planet_name)
        
        if not planet:
            return QueryResult(
                QueryType.MOON_LIST,
                False,
                f"I don't have information about '{planet_name}'.",
                planet_name=planet_name
            )
        
        if not planet.moons:
            message = f"{planet.name} has no moons."
        else:
            moon_names = planet.moon_names
            if len(moon_names) == 1:
                message = f"{planet.name} has one moon: {moon_names[0]}."
            else:
                message = f"{planet.name} has {len(moon_names)} moons: {', '.join(moon_names)}."
        
        return QueryResult(
            QueryType.MOON_LIST,
            True,
            message,
            data=planet.moon_names,
            planet_name=planet.name
        )
    
    def _handle_distance_info(self, planet_name: str) -> QueryResult:
        """Handle distance information queries."""
        planet = self.solar_system.get_planet(planet_name)
        
        if not planet:
            return QueryResult(
                QueryType.DISTANCE_INFO,
                False,
                f"I don't have information about '{planet_name}'.",
                planet_name=planet_name
            )
        
        message = (f"{planet.name} is {planet.distance_from_sun_au} AU from the Sun, "
                  f"which is approximately {planet.distance_from_sun_km:,.0f} kilometers.")
        
        return QueryResult(
            QueryType.DISTANCE_INFO,
            True,
            message,
            data={'au': planet.distance_from_sun_au, 'km': planet.distance_from_sun_km},
            planet_name=planet.name
        )
    
    def _handle_planet_exists(self, planet_name: str) -> QueryResult:
        """Handle planet existence queries."""
        # Check if it's a regular planet
        planet = self.solar_system.get_planet(planet_name, include_dwarf=False)
        if planet:
            message = f"Yes, {planet.name} is a planet in our solar system."
            return QueryResult(
                QueryType.PLANET_EXISTS,
                True,
                message,
                data=True,
                planet_name=planet.name
            )
        
        # Check if it's a dwarf planet
        dwarf_planet = self.solar_system.get_planet(planet_name, include_dwarf=True)
        if dwarf_planet and dwarf_planet.type == "dwarf planet":
            message = f"{dwarf_planet.name} is not considered a full planet - it's classified as a dwarf planet."
            return QueryResult(
                QueryType.PLANET_EXISTS,
                True,
                message,
                data=False,
                planet_name=dwarf_planet.name
            )
        
        # Not found
        message = f"No, '{planet_name}' is not in the list of planets in our solar system."
        return QueryResult(
            QueryType.PLANET_EXISTS,
            True,
            message,
            data=False,
            planet_name=planet_name
        )
    
    def _handle_list_all(self) -> QueryResult:
        """Handle queries requesting all planets."""
        planets = self.solar_system.get_all_planets(include_dwarf=False)
        dwarf_planets = self.solar_system.get_all_planets(include_dwarf=True)
        dwarf_planets = [p for p in dwarf_planets if p.type == "dwarf planet"]
        
        planet_names = [p.name for p in planets]
        dwarf_names = [p.name for p in dwarf_planets]
        
        message_parts = [f"Our solar system has {len(planet_names)} planets: {', '.join(planet_names)}."]
        
        if dwarf_names:
            message_parts.append(f"There are also {len(dwarf_names)} dwarf planets: {', '.join(dwarf_names)}.")
        
        return QueryResult(
            QueryType.LIST_ALL,
            True,
            " ".join(message_parts),
            data={'planets': planet_names, 'dwarf_planets': dwarf_names}
        )
    
    def _handle_orbital_period(self, planet_name: str) -> QueryResult:
        """Handle orbital period queries."""
        planet = self.solar_system.get_planet(planet_name)
        
        if not planet:
            return QueryResult(
                QueryType.ORBITAL_PERIOD,
                False,
                f"I don't have information about '{planet_name}'.",
                planet_name=planet_name
            )
        
        if not planet.orbital_period_days:
            message = f"I don't have orbital period information for {planet.name}."
            return QueryResult(
                QueryType.ORBITAL_PERIOD,
                False,
                message,
                planet_name=planet.name
            )
        
        years = planet.orbital_period_days / 365.25
        message = (f"{planet.name} takes {planet.orbital_period_days:.1f} days "
                  f"({years:.2f} Earth years) to orbit the Sun.")
        
        return QueryResult(
            QueryType.ORBITAL_PERIOD,
            True,
            message,
            data={'days': planet.orbital_period_days, 'years': years},
            planet_name=planet.name
        )
    
    def _handle_radius_info(self, planet_name: str) -> QueryResult:
        """Handle radius/size queries."""
        planet = self.solar_system.get_planet(planet_name)
        
        if not planet:
            return QueryResult(
                QueryType.RADIUS_INFO,
                False,
                f"I don't have information about '{planet_name}'.",
                planet_name=planet_name
            )
        
        if not planet.radius_km:
            message = f"I don't have radius information for {planet.name}."
            return QueryResult(
                QueryType.RADIUS_INFO,
                False,
                message,
                planet_name=planet.name
            )
        
        message = f"{planet.name} has a radius of {planet.radius_km:,.0f} kilometers."
        
        return QueryResult(
            QueryType.RADIUS_INFO,
            True,
            message,
            data=planet.radius_km,
            planet_name=planet.name
        )
    
    def process_query(self, query: str) -> QueryResult:
        """
        Process a natural language query and return results.
        
        Args:
            query (str): User's question or query
            
        Returns:
            QueryResult: Structured result containing answer and data
        """
        if not query or not query.strip():
            return QueryResult(
                QueryType.UNKNOWN,
                False,
                "Please ask a question about planets in our solar system."
            )
        
        query_type, planet_name = self._classify_query(query)
        
        # Route to appropriate handler
        if query_type == QueryType.GENERAL_INFO:
            return self._handle_general_info(planet_name)
        elif query_type == QueryType.MASS_INFO:
            return self._handle_mass_info(planet_name)
        elif query_type == QueryType.MOON_COUNT:
            return self._handle_moon_count(planet_name)
        elif query_type == QueryType.MOON_LIST:
            return self._handle_moon_list(planet_name)
        elif query_type == QueryType.DISTANCE_INFO:
            return self._handle_distance_info(planet_name)
        elif query_type == QueryType.PLANET_EXISTS:
            return self._handle_planet_exists(planet_name)
        elif query_type == QueryType.LIST_ALL:
            return self._handle_list_all()
        elif query_type == QueryType.ORBITAL_PERIOD:
            return self._handle_orbital_period(planet_name)
        elif query_type == QueryType.RADIUS_INFO:
            return self._handle_radius_info(planet_name)
        else:
            return QueryResult(
                QueryType.UNKNOWN,
                False,
                f"I don't understand that question. Try asking things like:\n"
                f"- 'Tell me about Saturn'\n"
                f"- 'How massive is Neptune?'\n"
                f"- 'How many moons does Earth have?'\n"
                f"- 'Is Pluto in the list of planets?'\n"
                f"- 'List all planets'"
            )
    
    def get_help_text(self) -> str:
        """
        Get help text showing available query types.
        
        Returns:
            str: Help text with example queries
        """
        return """
Available query types:

• General Information:
  - "Tell me about Saturn"
  - "What is Mars?"
  - "Information about Jupiter"

• Mass and Size:
  - "How massive is Neptune?"
  - "What is Earth's mass?"
  - "How big is Uranus?"

• Moons:
  - "How many moons does Jupiter have?"
  - "What are Saturn's moons?"
  - "Does Venus have moons?"

• Distance and Orbit:
  - "How far is Mars from the sun?"
  - "What is Earth's orbital period?"

• Planet Lists:
  - "List all planets"
  - "Is Pluto a planet?"

Ask your question naturally - I'll do my best to understand!
        """.strip()
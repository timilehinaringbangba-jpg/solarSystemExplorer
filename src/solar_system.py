"""
Solar System Module - Data loading and management system

This module handles loading planetary data from JSON files and provides
a comprehensive system for managing and querying solar system information.
"""

import json
import os
from typing import Dict, List, Optional, Union
from decimal import Decimal, InvalidOperation
from pathlib import Path

from planet import Planet, Moon


class SolarSystemDataError(Exception):
    """Custom exception for solar system data errors."""
    pass


class SolarSystemLoader:
    """
    Loads and validates solar system data from JSON files.
    
    This class handles the complex task of loading planetary data from JSON format,
    validating the data integrity, and converting it into proper Planet objects.
    """
    
    def __init__(self, data_file_path: str):
        """
        Initialize the loader with a data file path.
        
        Args:
            data_file_path (str): Path to the JSON data file
            
        Raises:
            SolarSystemDataError: If the file doesn't exist or path is invalid
        """
        self.data_file_path = Path(data_file_path)
        
        if not self.data_file_path.exists():
            raise SolarSystemDataError(f"Data file not found: {data_file_path}")
        
        if not self.data_file_path.is_file():
            raise SolarSystemDataError(f"Path is not a file: {data_file_path}")
        
        self.raw_data = None
    
    def load_raw_data(self) -> Dict:
        """
        Load raw JSON data from file.
        
        Returns:
            Dict: Raw JSON data
            
        Raises:
            SolarSystemDataError: If file cannot be read or JSON is invalid
        """
        try:
            with open(self.data_file_path, 'r', encoding='utf-8') as file:
                self.raw_data = json.load(file)
            return self.raw_data
        except json.JSONDecodeError as e:
            raise SolarSystemDataError(f"Invalid JSON in data file: {e}")
        except IOError as e:
            raise SolarSystemDataError(f"Cannot read data file: {e}")
    
    def _validate_planet_data(self, planet_data: Dict) -> None:
        """
        Validate individual planet data structure.
        
        Args:
            planet_data (Dict): Raw planet data dictionary
            
        Raises:
            SolarSystemDataError: If data is invalid or missing required fields
        """
        required_fields = ['name', 'mass_kg', 'distance_from_sun_au', 'type']
        
        for field in required_fields:
            if field not in planet_data:
                raise SolarSystemDataError(f"Missing required field '{field}' in planet data")
        
        # Validate name
        if not planet_data['name'] or not isinstance(planet_data['name'], str):
            raise SolarSystemDataError("Planet name must be a non-empty string")
        
        # Validate mass (should be convertible to Decimal)
        try:
            mass = Decimal(str(planet_data['mass_kg']))
            if mass <= 0:
                raise SolarSystemDataError(f"Planet mass must be positive: {planet_data['name']}")
        except (InvalidOperation, ValueError, TypeError):
            raise SolarSystemDataError(f"Invalid mass format for {planet_data['name']}: {planet_data['mass_kg']}")
        
        # Validate distance
        try:
            distance = Decimal(str(planet_data['distance_from_sun_au']))
            if distance <= 0:
                raise SolarSystemDataError(f"Distance must be positive: {planet_data['name']}")
        except (InvalidOperation, ValueError, TypeError):
            raise SolarSystemDataError(f"Invalid distance format for {planet_data['name']}: {planet_data['distance_from_sun_au']}")
        
        # Validate type
        valid_types = ['terrestrial', 'gas giant', 'ice giant', 'dwarf planet']
        if planet_data['type'] not in valid_types:
            raise SolarSystemDataError(f"Invalid planet type '{planet_data['type']}' for {planet_data['name']}. Must be one of: {valid_types}")
    
    def _create_moon(self, moon_data: Dict) -> Moon:
        """
        Create a Moon object from raw data.
        
        Args:
            moon_data (Dict): Raw moon data
            
        Returns:
            Moon: Validated Moon object
            
        Raises:
            SolarSystemDataError: If moon data is invalid
        """
        if 'name' not in moon_data or not moon_data['name']:
            raise SolarSystemDataError("Moon must have a name")
        
        try:
            return Moon(
                name=moon_data['name'],
                diameter_km=moon_data.get('diameter_km'),
                discovery_year=moon_data.get('discovery_year')
            )
        except Exception as e:
            raise SolarSystemDataError(f"Failed to create moon {moon_data.get('name', 'unknown')}: {e}")
    
    def _create_planet(self, planet_data: Dict) -> Planet:
        """
        Create a Planet object from raw data.
        
        Args:
            planet_data (Dict): Raw planet data
            
        Returns:
            Planet: Validated Planet object
            
        Raises:
            SolarSystemDataError: If planet data is invalid
        """
        self._validate_planet_data(planet_data)
        
        # Create moons
        moons = []
        if 'moons' in planet_data and isinstance(planet_data['moons'], list):
            for moon_data in planet_data['moons']:
                try:
                    moon = self._create_moon(moon_data)
                    moons.append(moon)
                except Exception as e:
                    raise SolarSystemDataError(f"Failed to create moon for {planet_data['name']}: {e}")
        
        try:
            return Planet(
                name=planet_data['name'],
                mass_kg=Decimal(str(planet_data['mass_kg'])),
                distance_from_sun_au=Decimal(str(planet_data['distance_from_sun_au'])),
                moons=moons,
                orbital_period_days=planet_data.get('orbital_period_days'),
                radius_km=planet_data.get('radius_km'),
                type=planet_data['type']
            )
        except Exception as e:
            raise SolarSystemDataError(f"Failed to create planet {planet_data['name']}: {e}")


class SolarSystem:
    """
    Main solar system class that manages all planetary data and queries.
    
    This class provides a comprehensive interface for loading, storing, and
    querying information about planets and dwarf planets in our solar system.
    """
    
    def __init__(self, data_file_path: str = None):
        """
        Initialize the solar system.
        
        Args:
            data_file_path (str, optional): Path to data file. If None, uses default.
        """
        if data_file_path is None:
            # Default to data/planets.json relative to this file
            current_dir = Path(__file__).parent
            data_file_path = current_dir.parent / 'data' / 'planets.json'
        
        self.loader = SolarSystemLoader(str(data_file_path))
        self.planets: Dict[str, Planet] = {}
        self.dwarf_planets: Dict[str, Planet] = {}
        self._is_loaded = False
    
    def load_data(self) -> None:
        """
        Load all planetary data from the data file.
        
        Raises:
            SolarSystemDataError: If data cannot be loaded or is invalid
        """
        raw_data = self.loader.load_raw_data()
        
        # Load planets
        if 'planets' not in raw_data:
            raise SolarSystemDataError("Data file must contain 'planets' section")
        
        for planet_data in raw_data['planets']:
            try:
                planet = self.loader._create_planet(planet_data)
                self.planets[planet.name.lower()] = planet
            except Exception as e:
                raise SolarSystemDataError(f"Failed to load planet data: {e}")
        
        # Load dwarf planets (optional)
        if 'dwarf_planets' in raw_data:
            for planet_data in raw_data['dwarf_planets']:
                try:
                    planet = self.loader._create_planet(planet_data)
                    self.dwarf_planets[planet.name.lower()] = planet
                except Exception as e:
                    raise SolarSystemDataError(f"Failed to load dwarf planet data: {e}")
        
        self._is_loaded = True
    
    def get_planet(self, name: str, include_dwarf: bool = True) -> Optional[Planet]:
        """
        Get a planet by name.
        
        Args:
            name (str): Planet name (case-insensitive)
            include_dwarf (bool): Whether to include dwarf planets in search
            
        Returns:
            Optional[Planet]: The planet if found, None otherwise
        """
        if not self._is_loaded:
            self.load_data()
        
        name_lower = name.lower()
        
        # Check regular planets first
        if name_lower in self.planets:
            return self.planets[name_lower]
        
        # Check dwarf planets if requested
        if include_dwarf and name_lower in self.dwarf_planets:
            return self.dwarf_planets[name_lower]
        
        return None
    
    def get_all_planets(self, include_dwarf: bool = True) -> List[Planet]:
        """
        Get all planets.
        
        Args:
            include_dwarf (bool): Whether to include dwarf planets
            
        Returns:
            List[Planet]: List of all planets
        """
        if not self._is_loaded:
            self.load_data()
        
        planets = list(self.planets.values())
        if include_dwarf:
            planets.extend(self.dwarf_planets.values())
        
        return planets
    
    def get_planet_names(self, include_dwarf: bool = True) -> List[str]:
        """
        Get names of all planets.
        
        Args:
            include_dwarf (bool): Whether to include dwarf planets
            
        Returns:
            List[str]: List of planet names
        """
        if not self._is_loaded:
            self.load_data()
        
        names = [planet.name for planet in self.planets.values()]
        if include_dwarf:
            names.extend([planet.name for planet in self.dwarf_planets.values()])
        
        return names
    
    def is_planet(self, name: str, include_dwarf: bool = True) -> bool:
        """
        Check if a celestial body is a planet in our system.
        
        Args:
            name (str): Name to check
            include_dwarf (bool): Whether to include dwarf planets
            
        Returns:
            bool: True if it's a planet, False otherwise
        """
        return self.get_planet(name, include_dwarf) is not None
    
    def get_planets_by_type(self, planet_type: str) -> List[Planet]:
        """
        Get planets of a specific type.
        
        Args:
            planet_type (str): Type of planet (terrestrial, gas giant, ice giant, dwarf planet)
            
        Returns:
            List[Planet]: List of planets of the specified type
        """
        if not self._is_loaded:
            self.load_data()
        
        all_planets = self.get_all_planets(include_dwarf=True)
        return [planet for planet in all_planets if planet.type.lower() == planet_type.lower()]
    
    def get_planet_count(self, include_dwarf: bool = True) -> int:
        """
        Get the total number of planets.
        
        Args:
            include_dwarf (bool): Whether to include dwarf planets
            
        Returns:
            int: Number of planets
        """
        if not self._is_loaded:
            self.load_data()
        
        count = len(self.planets)
        if include_dwarf:
            count += len(self.dwarf_planets)
        
        return count
    
    def __str__(self) -> str:
        """Return string representation of the solar system."""
        if not self._is_loaded:
            self.load_data()
        
        return f"Solar System: {len(self.planets)} planets, {len(self.dwarf_planets)} dwarf planets"
    
    def __repr__(self) -> str:
        """Return detailed representation for debugging."""
        return f"SolarSystem(planets={len(self.planets)}, dwarf_planets={len(self.dwarf_planets)}, loaded={self._is_loaded})"
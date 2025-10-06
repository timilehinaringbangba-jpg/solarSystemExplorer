"""
Planet Module - Core data structure for planetary information

This module defines the Planet class which represents a planet in our solar system
with all relevant astronomical data including moons, mass, and distance from the sun.
"""

from typing import List, Optional, Union
from dataclasses import dataclass, field
from decimal import Decimal


@dataclass
class Moon:
    """
    Represents a moon with its essential properties.
    
    Attributes:
        name (str): The name of the moon
        diameter_km (Optional[float]): Diameter in kilometers
        discovery_year (Optional[int]): Year of discovery
    """
    name: str
    diameter_km: Optional[float] = None
    discovery_year: Optional[int] = None
    
    def __str__(self) -> str:
        """Return a string representation of the moon."""
        return self.name
    
    def __repr__(self) -> str:
        """Return a detailed representation of the moon."""
        return f"Moon(name='{self.name}', diameter_km={self.diameter_km}, discovery_year={self.discovery_year})"


@dataclass
class Planet:
    """
    Represents a planet in our solar system with comprehensive astronomical data.
    
    This class stores all relevant information about a planet including its physical
    properties, orbital characteristics, and associated moons.
    
    Attributes:
        name (str): The planet's name
        mass_kg (Decimal): Mass in kilograms (using Decimal for precision)
        distance_from_sun_au (Decimal): Average distance from sun in Astronomical Units
        moons (List[Moon]): List of the planet's moons
        orbital_period_days (Optional[float]): Orbital period in Earth days
        radius_km (Optional[float]): Radius in kilometers
        type (str): Planet type (terrestrial, gas giant, ice giant)
    """
    name: str
    mass_kg: Decimal
    distance_from_sun_au: Decimal
    moons: List[Moon] = field(default_factory=list)
    orbital_period_days: Optional[float] = None
    radius_km: Optional[float] = None
    type: str = "unknown"
    
    def __post_init__(self):
        """Validate planet data after initialization."""
        if not self.name or not self.name.strip():
            raise ValueError("Planet name cannot be empty")
        
        if self.mass_kg <= 0:
            raise ValueError("Planet mass must be positive")
        
        if self.distance_from_sun_au <= 0:
            raise ValueError("Distance from sun must be positive")
        
        # Ensure moons is a list of Moon objects
        if not isinstance(self.moons, list):
            raise TypeError("Moons must be a list")
        
        for moon in self.moons:
            if not isinstance(moon, Moon):
                raise TypeError("All moon entries must be Moon objects")
    
    @property
    def moon_count(self) -> int:
        """Return the number of moons."""
        return len(self.moons)
    
    @property
    def moon_names(self) -> List[str]:
        """Return a list of moon names."""
        return [moon.name for moon in self.moons]
    
    @property
    def mass_earth_masses(self) -> Decimal:
        """Return mass in Earth masses (1 Earth mass = 5.972 × 10^24 kg)."""
        earth_mass_kg = Decimal('5.972e24')
        return self.mass_kg / earth_mass_kg
    
    @property
    def distance_from_sun_km(self) -> Decimal:
        """Return distance from sun in kilometers (1 AU = 149,597,870.7 km)."""
        au_to_km = Decimal('149597870.7')
        return self.distance_from_sun_au * au_to_km
    
    def add_moon(self, moon: Moon) -> None:
        """
        Add a moon to this planet.
        
        Args:
            moon (Moon): The moon to add
            
        Raises:
            TypeError: If moon is not a Moon object
        """
        if not isinstance(moon, Moon):
            raise TypeError("Moon must be a Moon object")
        
        # Check for duplicate moon names
        if moon.name in self.moon_names:
            raise ValueError(f"Moon '{moon.name}' already exists for {self.name}")
        
        self.moons.append(moon)
    
    def remove_moon(self, moon_name: str) -> bool:
        """
        Remove a moon by name.
        
        Args:
            moon_name (str): Name of the moon to remove
            
        Returns:
            bool: True if moon was removed, False if not found
        """
        for i, moon in enumerate(self.moons):
            if moon.name.lower() == moon_name.lower():
                del self.moons[i]
                return True
        return False
    
    def has_moon(self, moon_name: str) -> bool:
        """
        Check if planet has a specific moon.
        
        Args:
            moon_name (str): Name of the moon to check
            
        Returns:
            bool: True if moon exists, False otherwise
        """
        return moon_name.lower() in [moon.name.lower() for moon in self.moons]
    
    def get_moon(self, moon_name: str) -> Optional[Moon]:
        """
        Get a moon by name.
        
        Args:
            moon_name (str): Name of the moon to retrieve
            
        Returns:
            Optional[Moon]: The moon object if found, None otherwise
        """
        for moon in self.moons:
            if moon.name.lower() == moon_name.lower():
                return moon
        return None
    
    def __str__(self) -> str:
        """Return a human-readable string representation."""
        moon_str = f"{self.moon_count} moon{'s' if self.moon_count != 1 else ''}"
        return f"{self.name} ({self.type}) - {moon_str}, {self.mass_earth_masses:.3f} Earth masses"
    
    def __repr__(self) -> str:
        """Return a detailed representation for debugging."""
        return (f"Planet(name='{self.name}', mass_kg={self.mass_kg}, "
                f"distance_from_sun_au={self.distance_from_sun_au}, "
                f"moon_count={self.moon_count})")
    
    def detailed_info(self) -> str:
        """
        Return detailed information about the planet.
        
        Returns:
            str: Comprehensive planet information
        """
        info = [
            f"Planet: {self.name}",
            f"Type: {self.type.title()}",
            f"Mass: {self.mass_kg:.3e} kg ({self.mass_earth_masses:.3f} Earth masses)",
            f"Distance from Sun: {self.distance_from_sun_au} AU ({self.distance_from_sun_km:,.0f} km)",
        ]
        
        if self.radius_km:
            info.append(f"Radius: {self.radius_km:,.0f} km")
        
        if self.orbital_period_days:
            info.append(f"Orbital Period: {self.orbital_period_days:.1f} days")
        
        info.append(f"Number of Moons: {self.moon_count}")
        
        if self.moons:
            info.append("Moons:")
            for moon in self.moons:
                moon_info = f"  - {moon.name}"
                if moon.diameter_km:
                    moon_info += f" (diameter: {moon.diameter_km} km)"
                if moon.discovery_year:
                    moon_info += f" (discovered: {moon.discovery_year})"
                info.append(moon_info)
        
        return "\n".join(info)
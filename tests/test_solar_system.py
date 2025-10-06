"""
Unit Tests for Solar System Explorer

This test suite provides comprehensive testing for all major components
of the Solar System Explorer application.
"""

import unittest
import sys
import os
import tempfile
import json
from pathlib import Path
from decimal import Decimal

# Add src directory to path for importing modules
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root / 'src'))

from planet import Planet, Moon
from solar_system import SolarSystem, SolarSystemLoader, SolarSystemDataError
from query_engine import QueryEngine, QueryType, QueryResult
from console_ui import InputValidator


class TestMoon(unittest.TestCase):
    """Test cases for the Moon class."""
    
    def test_moon_creation_basic(self):
        """Test basic moon creation."""
        moon = Moon("Luna")
        self.assertEqual(moon.name, "Luna")
        self.assertIsNone(moon.diameter_km)
        self.assertIsNone(moon.discovery_year)
    
    def test_moon_creation_full(self):
        """Test moon creation with all parameters."""
        moon = Moon("Europa", diameter_km=3121.6, discovery_year=1610)
        self.assertEqual(moon.name, "Europa")
        self.assertEqual(moon.diameter_km, 3121.6)
        self.assertEqual(moon.discovery_year, 1610)
    
    def test_moon_string_representation(self):
        """Test moon string representations."""
        moon = Moon("Titan", diameter_km=5149, discovery_year=1655)
        self.assertEqual(str(moon), "Titan")
        self.assertIn("Titan", repr(moon))
        self.assertIn("5149", repr(moon))


class TestPlanet(unittest.TestCase):
    """Test cases for the Planet class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.earth_moon = Moon("Moon", diameter_km=3474.8)
        self.earth = Planet(
            name="Earth",
            mass_kg=Decimal('5.972e24'),
            distance_from_sun_au=Decimal('1.0'),
            moons=[self.earth_moon],
            orbital_period_days=365.25,
            radius_km=6371.0,
            type="terrestrial"
        )
    
    def test_planet_creation_valid(self):
        """Test valid planet creation."""
        self.assertEqual(self.earth.name, "Earth")
        self.assertEqual(self.earth.mass_kg, Decimal('5.972e24'))
        self.assertEqual(self.earth.distance_from_sun_au, Decimal('1.0'))
        self.assertEqual(len(self.earth.moons), 1)
        self.assertEqual(self.earth.moons[0].name, "Moon")
        self.assertEqual(self.earth.type, "terrestrial")
    
    def test_planet_validation_empty_name(self):
        """Test that empty planet name raises ValueError."""
        with self.assertRaises(ValueError):
            Planet("", Decimal('1e24'), Decimal('1.0'))
    
    def test_planet_validation_negative_mass(self):
        """Test that negative mass raises ValueError."""
        with self.assertRaises(ValueError):
            Planet("TestPlanet", Decimal('-1e24'), Decimal('1.0'))
    
    def test_planet_validation_negative_distance(self):
        """Test that negative distance raises ValueError."""
        with self.assertRaises(ValueError):
            Planet("TestPlanet", Decimal('1e24'), Decimal('-1.0'))
    
    def test_planet_properties(self):
        """Test planet calculated properties."""
        # Test moon count
        self.assertEqual(self.earth.moon_count, 1)
        
        # Test moon names
        self.assertEqual(self.earth.moon_names, ["Moon"])
        
        # Test mass in Earth masses (should be approximately 1.0)
        self.assertAlmostEqual(float(self.earth.mass_earth_masses), 1.0, places=3)
        
        # Test distance in kilometers
        expected_km = Decimal('1.0') * Decimal('149597870.7')
        self.assertEqual(self.earth.distance_from_sun_km, expected_km)
    
    def test_moon_management(self):
        """Test moon addition and removal."""
        # Create a planet without moons
        mars = Planet("Mars", Decimal('6.4171e23'), Decimal('1.524'))
        self.assertEqual(mars.moon_count, 0)
        
        # Add a moon
        phobos = Moon("Phobos", diameter_km=22.2, discovery_year=1877)
        mars.add_moon(phobos)
        self.assertEqual(mars.moon_count, 1)
        self.assertTrue(mars.has_moon("Phobos"))
        
        # Try to add duplicate moon
        with self.assertRaises(ValueError):
            mars.add_moon(Moon("Phobos"))
        
        # Remove moon
        self.assertTrue(mars.remove_moon("Phobos"))
        self.assertEqual(mars.moon_count, 0)
        self.assertFalse(mars.has_moon("Phobos"))
        
        # Try to remove non-existent moon
        self.assertFalse(mars.remove_moon("NonExistent"))
    
    def test_get_moon(self):
        """Test getting moon by name."""
        moon = self.earth.get_moon("Moon")
        self.assertIsNotNone(moon)
        self.assertEqual(moon.name, "Moon")
        
        # Test case insensitivity
        moon_lower = self.earth.get_moon("moon")
        self.assertIsNotNone(moon_lower)
        
        # Test non-existent moon
        self.assertIsNone(self.earth.get_moon("NonExistent"))
    
    def test_detailed_info(self):
        """Test detailed info generation."""
        info = self.earth.detailed_info()
        self.assertIn("Earth", info)
        self.assertIn("terrestrial", info.lower())
        self.assertIn("5.972e+24", info)
        self.assertIn("Moon", info)


class TestSolarSystemLoader(unittest.TestCase):
    """Test cases for the SolarSystemLoader class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.test_data = {
            "planets": [
                {
                    "name": "TestPlanet",
                    "mass_kg": "1e24",
                    "distance_from_sun_au": "1.0",
                    "type": "terrestrial",
                    "moons": [
                        {
                            "name": "TestMoon",
                            "diameter_km": 100
                        }
                    ]
                }
            ]
        }
        
        # Create temporary file
        self.temp_file = tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False)
        json.dump(self.test_data, self.temp_file)
        self.temp_file.close()
        
        self.loader = SolarSystemLoader(self.temp_file.name)
    
    def tearDown(self):
        """Clean up test fixtures."""
        os.unlink(self.temp_file.name)
    
    def test_loader_initialization_valid_file(self):
        """Test loader initialization with valid file."""
        self.assertIsInstance(self.loader, SolarSystemLoader)
    
    def test_loader_initialization_invalid_file(self):
        """Test loader initialization with invalid file."""
        with self.assertRaises(SolarSystemDataError):
            SolarSystemLoader("nonexistent_file.json")
    
    def test_load_raw_data(self):
        """Test loading raw data from JSON file."""
        data = self.loader.load_raw_data()
        self.assertEqual(data["planets"][0]["name"], "TestPlanet")
    
    def test_create_planet(self):
        """Test planet creation from raw data."""
        planet_data = self.test_data["planets"][0]
        planet = self.loader._create_planet(planet_data)
        
        self.assertEqual(planet.name, "TestPlanet")
        self.assertEqual(planet.mass_kg, Decimal('1e24'))
        self.assertEqual(planet.type, "terrestrial")
        self.assertEqual(planet.moon_count, 1)
        self.assertEqual(planet.moons[0].name, "TestMoon")


class TestSolarSystem(unittest.TestCase):
    """Test cases for the SolarSystem class."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Use the actual data file
        project_root = Path(__file__).parent.parent
        data_file = project_root / 'data' / 'planets.json'
        self.solar_system = SolarSystem(str(data_file))
    
    def test_solar_system_initialization(self):
        """Test solar system initialization."""
        self.assertIsInstance(self.solar_system, SolarSystem)
        self.assertFalse(self.solar_system._is_loaded)
    
    def test_data_loading(self):
        """Test loading planet data."""
        self.solar_system.load_data()
        self.assertTrue(self.solar_system._is_loaded)
        self.assertGreater(len(self.solar_system.planets), 0)
    
    def test_get_planet(self):
        """Test getting planets by name."""
        self.solar_system.load_data()
        
        # Test getting existing planet
        earth = self.solar_system.get_planet("Earth")
        self.assertIsNotNone(earth)
        self.assertEqual(earth.name, "Earth")
        
        # Test case insensitivity
        mars = self.solar_system.get_planet("mars")
        self.assertIsNotNone(mars)
        self.assertEqual(mars.name, "Mars")
        
        # Test non-existent planet
        self.assertIsNone(self.solar_system.get_planet("NonExistent"))
        
        # Test dwarf planet
        pluto = self.solar_system.get_planet("Pluto", include_dwarf=True)
        self.assertIsNotNone(pluto)
        
        # Test excluding dwarf planets
        pluto_excluded = self.solar_system.get_planet("Pluto", include_dwarf=False)
        self.assertIsNone(pluto_excluded)
    
    def test_get_all_planets(self):
        """Test getting all planets."""
        self.solar_system.load_data()
        
        planets = self.solar_system.get_all_planets(include_dwarf=False)
        self.assertEqual(len(planets), 8)  # 8 regular planets
        
        all_planets = self.solar_system.get_all_planets(include_dwarf=True)
        self.assertGreater(len(all_planets), 8)  # Including dwarf planets
    
    def test_is_planet(self):
        """Test planet existence checking."""
        self.solar_system.load_data()
        
        self.assertTrue(self.solar_system.is_planet("Earth"))
        self.assertTrue(self.solar_system.is_planet("Mars"))
        self.assertFalse(self.solar_system.is_planet("NonExistent"))
        
        # Test dwarf planet handling
        self.assertTrue(self.solar_system.is_planet("Pluto", include_dwarf=True))
        self.assertFalse(self.solar_system.is_planet("Pluto", include_dwarf=False))


class TestQueryEngine(unittest.TestCase):
    """Test cases for the QueryEngine class."""
    
    def setUp(self):
        """Set up test fixtures."""
        project_root = Path(__file__).parent.parent
        data_file = project_root / 'data' / 'planets.json'
        self.solar_system = SolarSystem(str(data_file))
        self.solar_system.load_data()
        self.query_engine = QueryEngine(self.solar_system)
    
    def test_query_classification(self):
        """Test query classification."""
        # Test general info query
        query_type, planet = self.query_engine._classify_query("Tell me about Mars")
        self.assertEqual(query_type, QueryType.GENERAL_INFO)
        self.assertEqual(planet.lower(), "mars")
        
        # Test mass query
        query_type, planet = self.query_engine._classify_query("How massive is Jupiter")
        self.assertEqual(query_type, QueryType.MASS_INFO)
        self.assertEqual(planet.lower(), "jupiter")
        
        # Test moon count query
        query_type, planet = self.query_engine._classify_query("How many moons does Saturn have")
        self.assertEqual(query_type, QueryType.MOON_COUNT)
        self.assertEqual(planet.lower(), "saturn")
        
        # Test list all query
        query_type, planet = self.query_engine._classify_query("List all planets")
        self.assertEqual(query_type, QueryType.LIST_ALL)
        self.assertIsNone(planet)
    
    def test_general_info_query(self):
        """Test general information queries."""
        result = self.query_engine.process_query("Tell me about Earth")
        self.assertTrue(result.success)
        self.assertEqual(result.query_type, QueryType.GENERAL_INFO)
        self.assertIn("Earth", result.message)
        self.assertIn("terrestrial", result.message)
    
    def test_mass_query(self):
        """Test mass information queries."""
        result = self.query_engine.process_query("How massive is Earth")
        self.assertTrue(result.success)
        self.assertEqual(result.query_type, QueryType.MASS_INFO)
        self.assertIn("5.972e+24", result.message)
        self.assertIn("Earth masses", result.message)
    
    def test_moon_count_query(self):
        """Test moon count queries."""
        result = self.query_engine.process_query("How many moons does Earth have")
        self.assertTrue(result.success)
        self.assertEqual(result.query_type, QueryType.MOON_COUNT)
        self.assertIn("1 moon", result.message)
    
    def test_planet_existence_query(self):
        """Test planet existence queries."""
        # Test existing planet
        result = self.query_engine.process_query("Is Mars a planet")
        self.assertTrue(result.success)
        self.assertEqual(result.query_type, QueryType.PLANET_EXISTS)
        self.assertIn("Yes", result.message)
        
        # Test Pluto (dwarf planet)
        result = self.query_engine.process_query("Is Pluto a planet")
        self.assertTrue(result.success)
        self.assertIn("dwarf planet", result.message)
        
        # Test non-existent planet
        result = self.query_engine.process_query("Is Krypton a planet")
        self.assertTrue(result.success)
        self.assertIn("No", result.message)
    
    def test_list_all_query(self):
        """Test list all planets query."""
        result = self.query_engine.process_query("List all planets")
        self.assertTrue(result.success)
        self.assertEqual(result.query_type, QueryType.LIST_ALL)
        self.assertIn("Mercury", result.message)
        self.assertIn("Neptune", result.message)
    
    def test_invalid_query(self):
        """Test handling of invalid queries."""
        result = self.query_engine.process_query("This is not a valid query")
        self.assertFalse(result.success)
        self.assertEqual(result.query_type, QueryType.UNKNOWN)
    
    def test_empty_query(self):
        """Test handling of empty queries."""
        result = self.query_engine.process_query("")
        self.assertFalse(result.success)
        self.assertEqual(result.query_type, QueryType.UNKNOWN)


class TestInputValidator(unittest.TestCase):
    """Test cases for the InputValidator class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.validator = InputValidator()
    
    def test_validate_menu_choice(self):
        """Test menu choice validation."""
        valid_choices = ['1', '2', '3', '4', '5', '6']
        
        # Test valid choices
        self.assertEqual(self.validator.validate_menu_choice('1', valid_choices), '1')
        self.assertEqual(self.validator.validate_menu_choice('6', valid_choices), '6')
        
        # Test invalid choices
        self.assertIsNone(self.validator.validate_menu_choice('7', valid_choices))
        self.assertIsNone(self.validator.validate_menu_choice('', valid_choices))
        self.assertIsNone(self.validator.validate_menu_choice('abc', valid_choices))
    
    def test_validate_yes_no(self):
        """Test yes/no validation."""
        # Test yes responses
        self.assertTrue(self.validator.validate_yes_no('yes'))
        self.assertTrue(self.validator.validate_yes_no('y'))
        self.assertTrue(self.validator.validate_yes_no('Y'))
        self.assertTrue(self.validator.validate_yes_no('true'))
        
        # Test no responses
        self.assertFalse(self.validator.validate_yes_no('no'))
        self.assertFalse(self.validator.validate_yes_no('n'))
        self.assertFalse(self.validator.validate_yes_no('N'))
        self.assertFalse(self.validator.validate_yes_no('false'))
        
        # Test invalid responses
        self.assertIsNone(self.validator.validate_yes_no('maybe'))
        self.assertIsNone(self.validator.validate_yes_no(''))
    
    def test_validate_non_empty_string(self):
        """Test non-empty string validation."""
        self.assertTrue(self.validator.validate_non_empty_string('hello'))
        self.assertTrue(self.validator.validate_non_empty_string('  hello  '))
        self.assertFalse(self.validator.validate_non_empty_string(''))
        self.assertFalse(self.validator.validate_non_empty_string('   '))
        
        # Test minimum length
        self.assertTrue(self.validator.validate_non_empty_string('hello', 3))
        self.assertFalse(self.validator.validate_non_empty_string('hi', 3))
    
    def test_sanitize_query(self):
        """Test query sanitization."""
        # Test basic sanitization
        result = self.validator.sanitize_query('  hello   world  ')
        self.assertEqual(result, 'hello world')
        
        # Test question mark addition
        result = self.validator.sanitize_query('what is mars')
        self.assertEqual(result, 'what is mars?')
        
        # Test no question mark for statements
        result = self.validator.sanitize_query('mars is red')
        self.assertEqual(result, 'mars is red')
        
        # Test empty query
        result = self.validator.sanitize_query('')
        self.assertEqual(result, '')


if __name__ == '__main__':
    # Run all tests
    unittest.main(verbosity=2)
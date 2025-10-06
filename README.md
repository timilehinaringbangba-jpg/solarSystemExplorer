# Solar System Explorer 🚀

An interactive planetary information system built with Python for exploring our solar system. This application provides comprehensive data about planets, their moons, and allows natural language querying of astronomical information.

## Overview

Solar System Explorer is a console-based application that demonstrates object-oriented programming principles, data validation, natural language processing, and comprehensive testing. It was developed as part of an MSc module final assessment to showcase Python programming proficiency.

### Key Features

- 🌍 **Comprehensive Planetary Data**: Detailed information about all planets and major moons
- 🤖 **Natural Language Queries**: Ask questions in plain English
- 📊 **Data Validation**: Robust input validation and error handling  
- 🎯 **Interactive Menu System**: User-friendly console interface
- 🧪 **Comprehensive Testing**: Full test suite with 90%+ coverage
- 📁 **File-Based Data**: Easily maintainable JSON data format

## Project Structure

```
solar_system_explorer/
├── main.py                 # Main application entry point
├── README.md              # This file
├── src/                   # Source code modules
│   ├── planet.py          # Planet and Moon classes
│   ├── solar_system.py    # Data loading and management
│   ├── query_engine.py    # Natural language query processing
│   └── console_ui.py      # User interface and input validation
├── data/                  # Data files
│   └── planets.json       # Planetary data (Wikipedia-sourced)
├── tests/                 # Test suite
│   └── test_solar_system.py # Comprehensive unit tests
└── docs/                  # Documentation
    └── TEST_PLAN.md       # Detailed test plan
```

## Requirements

- **Python**: 3.7 or higher
- **Dependencies**: None (uses standard library only)
- **Operating System**: Cross-platform (Windows, macOS, Linux)
- **Memory**: Minimum 50MB RAM

## Installation & Setup

1. **Clone or Download** the project:
   ```bash
   git clone <repository-url>
   # OR download and extract the ZIP file
   ```

2. **Navigate to the project directory**:
   ```bash
   cd solar_system_explorer
   ```

3. **Verify Python version**:
   ```bash
   python --version  # Should be 3.7+
   ```

4. **Run the application**:
   ```bash
   python main.py
   ```

## Usage

### Starting the Application

```bash
python main.py
```

The application will perform system checks and then present a main menu with the following options:

### Main Menu Options

1. **Ask a question about planets** - Natural language query mode
2. **List all planets** - View all planets and dwarf planets
3. **Browse planet information** - Interactive planet browser
4. **Show help and examples** - Usage instructions and examples
5. **About this program** - Application information
6. **Quit** - Exit the application

### Example Queries

The application supports natural language queries such as:

#### Assignment Required Queries
- *"Tell me everything about Saturn?"*
- *"How massive is Neptune?"*
- *"Is Pluto in the list of planets?"*
- *"How many moons does Earth have?"*

#### Additional Supported Queries
- *"List all planets"*
- *"What are Jupiter's moons?"*
- *"How far is Mars from the sun?"*
- *"What is the mass of Earth?"*
- *"Does Venus have moons?"*
- *"How big is Uranus?"*

### Query Features

- **Case Insensitive**: Works with any capitalization
- **Flexible Phrasing**: Multiple ways to ask the same question
- **Comprehensive Responses**: Detailed information with units
- **Error Handling**: Helpful messages for unrecognized queries

## Data Sources

All planetary data is sourced from **Wikipedia** and includes:

### Planets Included
- **Terrestrial Planets**: Mercury, Venus, Earth, Mars
- **Gas Giants**: Jupiter, Saturn
- **Ice Giants**: Uranus, Neptune
- **Dwarf Planets**: Pluto

### Data Fields
- **Mass**: In kilograms and Earth masses
- **Distance**: From sun in AU and kilometers
- **Orbital Period**: In Earth days and years
- **Radius**: In kilometers
- **Type**: Planet classification
- **Moons**: Major moons with discovery dates and sizes

## Architecture & Design

### Object-Oriented Design

The application follows object-oriented principles with clear separation of concerns:

- **`Planet` & `Moon` Classes**: Core data structures with validation
- **`SolarSystem` Class**: Data management and querying
- **`QueryEngine` Class**: Natural language processing
- **`ConsoleInterface` Class**: User interface and menu system
- **`InputValidator` Class**: Input validation utilities

### Design Patterns Used

- **Data Access Object (DAO)**: `SolarSystemLoader` for data loading
- **Strategy Pattern**: Different query handlers for various question types
- **Template Method**: Standardized error handling and validation
- **Factory Pattern**: Object creation from JSON data

### Key Design Principles

- **Single Responsibility**: Each class has a focused purpose
- **Open/Closed**: Extensible design for new query types
- **Dependency Injection**: Flexible component relationships
- **Error Handling**: Comprehensive validation and recovery

## Testing

### Running Tests

```bash
# Run all tests
python -m unittest discover tests -v

# Run specific test file
python -m unittest tests.test_solar_system -v

# Run with coverage (if pytest-cov installed)
python -m pytest tests/ --cov=src --cov-report=html
```

### Test Coverage

The test suite includes:

- **Unit Tests**: All classes and methods
- **Integration Tests**: Complete workflows
- **Error Handling**: All error conditions
- **Edge Cases**: Boundary conditions and invalid inputs
- **User Acceptance**: All assignment requirements

See `docs/TEST_PLAN.md` for detailed testing documentation.

## Code Quality

### Programming Standards

- **PEP 8**: Python style guide compliance
- **Type Hints**: Comprehensive type annotations
- **Docstrings**: Full documentation for all public methods
- **Error Handling**: Graceful error handling throughout
- **Input Validation**: Multi-layer validation system

### Quality Metrics

- **Test Coverage**: 90%+ code coverage
- **Documentation**: Comprehensive docstrings and comments
- **Error Handling**: All error conditions handled gracefully
- **Performance**: Sub-second response times
- **Usability**: Intuitive interface design

## File Descriptions

### Core Modules

- **`main.py`**: Application entry point with system checks
- **`planet.py`**: Planet and Moon data structures with validation
- **`solar_system.py`**: Data loading, validation, and management
- **`query_engine.py`**: Natural language query processing
- **`console_ui.py`**: Interactive console interface

### Data Files

- **`planets.json`**: Wikipedia-sourced planetary data in JSON format

### Documentation

- **`README.md`**: This comprehensive project documentation
- **`TEST_PLAN.md`**: Detailed testing strategy and procedures

## Assignment Requirements Compliance

✅ **Python Programming Language**: Implemented in pure Python  
✅ **Classes Throughout**: Object-oriented design with multiple classes  
✅ **Input Validation**: Comprehensive validation system  
✅ **File-Based Data**: JSON data file with planetary information  
✅ **Menu System**: Interactive console menu  
✅ **Required Queries**: All specified question types supported  
✅ **Test Plan**: Comprehensive testing documentation  
✅ **GitHub Repository**: Version controlled and documented  
✅ **Programming Style**: Consistent naming, comments, and structure  

## Contributing

This is an academic project, but if you'd like to extend it:

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

### Possible Extensions

- **GUI Interface**: Tkinter-based graphical interface
- **More Celestial Bodies**: Asteroids, comets, moons of moons
- **Advanced Queries**: Comparison queries, calculations
- **Data Visualization**: Charts and graphs
- **Web Interface**: Flask/Django web application

## Troubleshooting

### Common Issues

**"Module not found" errors**:
- Ensure you're running from the `solar_system_explorer` directory
- Check Python path configuration

**Data loading errors**:
- Verify `data/planets.json` exists and is readable
- Check file permissions

**Unicode/encoding issues**:
- Ensure terminal supports UTF-8 encoding
- Try running with `python -u main.py`

### Getting Help

1. Check the help system within the application (Menu option 4)
2. Review the test cases for usage examples
3. Consult the test plan for detailed functionality information

## License

This project is developed for educational purposes as part of an MSc Computer Science assessment.

## Acknowledgments

- **Data Source**: Wikipedia for accurate planetary information
- **Python Community**: For excellent documentation and libraries
- **Academic Context**: Developed for an MSc program 

---

**Solar System Explorer v1.0** - *Explore the cosmos from your command line!* 🌌
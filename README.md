# ISRO Hackathon: Advanced Change Detection System

An AI-powered system for automated change detection using multi-temporal satellite imagery from Bhoonidhi API.

## Features

- **Seamless Integration**: Direct access to Bhoonidhi's satellite imagery through STAC API
- **Advanced Processing**: Cloud masking, image registration, and radiometric correction
- **Deep Learning Models**: State-of-the-art change detection algorithms
- **Scalable Architecture**: Cloud-native design for large-scale processing
- **Interactive Visualization**: Web-based interface for result exploration

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/isro-change-detection.git
   cd isro-change-detection
   ```

2. Create a virtual environment and activate it:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set up environment variables:
   ```bash
   cp .env.example .env
   # Edit .env with your Bhoonidhi credentials
   ```

## Usage

### Command Line Interface
```bash
python -m src.cli --help
```

### Web Interface
```bash
streamlit run app/main.py
```

### API Server
```bash
uvicorn src.api.main:app --reload
```

## Project Structure

```
isro-change-detection/
├── app/                    # Streamlit web interface
├── data/                   # Local data storage
├── docs/                   # Documentation
├── models/                 # Trained models
├── notebooks/              # Jupyter notebooks for exploration
├── src/
│   ├── api/               # FastAPI application
│   ├── cli/               # Command line interface
│   ├── core/              # Core functionality
│   │   ├── bhoonidhi.py   # Bhoonidhi API client
│   │   ├── preprocessing/ # Image processing utilities
│   │   └── models/        # ML models
│   └── utils/             # Utility functions
├── tests/                 # Unit and integration tests
├── .env.example           # Example environment variables
├── .gitignore
├── Dockerfile
├── pyproject.toml
└── README.md
```

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- ISRO for providing the Bhoonidhi API
- Open-source geospatial and machine learning communities

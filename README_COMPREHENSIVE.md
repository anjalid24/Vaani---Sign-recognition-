# VAANI - Voice for Voiceless

An intelligent Indian Sign Language (ISL) learning platform with AI-powered recognition capabilities.

## 🌟 Overview

VAANI is a comprehensive web application designed to promote Indian Sign Language learning and accessibility for the deaf and hard-of-hearing community. The platform combines interactive learning with AI-powered sign recognition to provide an engaging educational experience.

## ✨ Features

- **Interactive Sign Dictionary**: Browse and learn 100+ Indian Sign Language signs with detailed descriptions
- **AI-Powered Recognition**: Real-time sign language recognition using webcam
- **Practice Mode**: Interactive practice sessions with instant feedback
- **NGO Partnership Network**: Connect with partner organizations promoting ISL
- **Event Management**: Discover workshops and educational events
- **User Authentication**: Support for NGOs, admins, and regular users
- **Responsive Design**: Works seamlessly on desktop and mobile devices

## 🏗️ Project Structure

```
Vaani/
├── backend/                          # Flask backend application
│   ├── app.py                       # Main application entry point
│   ├── config.py                    # Configuration settings
│   ├── extensions.py                # Flask extensions setup
│   ├── requirements.txt             # Python dependencies
│   ├── run_server.py                # Server startup script
│   ├── models/
│   │   ├── database_models.py       # SQLAlchemy database models
│   │   └── __init__.py
│   ├── utils/
│   │   ├── email_sender.py          # Email functionality
│   │   └── __init__.py
│   ├── templates/
│   │   ├── admin_requests.html      # Admin panel
│   │   └── frontend/                # Frontend templates
│   │       ├── index.html           # Homepage
│   │       ├── about.html
│   │       ├── contact.html
│   │       ├── dictionary.html
│   │       ├── events.html
│   │       ├── login.html
│   │       ├── ngo-partners.html
│   │       ├── loading.html
│   │       ├── style.css
│   │       ├── js/
│   │       │   ├── recognize.js
│   │       │   ├── dictionary.js
│   │       │   ├── events.js
│   │       │   ├── home.js
│   │       │   └── ngo.js
│   │       └── assets/              # Images and media
│   └── instance/                    # Instance-specific files
│
├── ai_service/                       # AI/ML sign detection service
│   ├── train_classifier.py          # Model training script
│   ├── inference_classifier.py      # Model inference
│   ├── create_dataset.py            # Dataset creation utility
│   ├── hand_landmarker.task         # Pre-trained hand detection model
│   ├── model.p                      # Trained classifier model
│   ├── requirements.txt             # Python dependencies
│   ├── sign_language_detector/
│   │   ├── detector.py              # Core detection logic
│   │   ├── ui_app.py                # Standalone UI application
│   │   └── __init__.py
│   └── data/                        # Training data
│       ├── hello/
│       ├── goodbye/
│       ├── help/
│       ├── yes/
│       ├── namaste/
│       ├── I_love_you/
│       └── space/
│
├── docs/                            # Documentation
│   ├── EMAIL_SETUP.md              # Email configuration guide
│   └── ISL_DICTIONARY_GUIDE.md     # Dictionary implementation guide
│
├── instance/                        # Instance-specific configuration
├── Procfile                        # Heroku deployment configuration
├── runtime.txt                     # Python version specification
├── server_log.txt                  # Server logs
└── README.md                       # This file
```

## 🚀 Getting Started

### Prerequisites

- Python 3.8+
- pip (Python package manager)
- Virtual environment (recommended)
- Modern web browser with webcam access

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/Vaani.git
   cd Vaani
   ```

2. **Create and activate virtual environment**
   ```bash
   python -m venv .venv
   
   # On Windows
   .venv\Scripts\activate
   
   # On macOS/Linux
   source .venv/bin/activate
   ```

3. **Install backend dependencies**
   ```bash
   cd backend
   pip install -r requirements.txt
   cd ..
   ```

4. **Install AI service dependencies**
   ```bash
   cd ai_service
   pip install -r requirements.txt
   cd ..
   ```

### Running the Application

1. **Start the Flask backend**
   ```bash
   cd backend
   python run_server.py
   ```
   The server will run on `http://localhost:5000`

2. **Access the web application**
   - Open your browser and navigate to `http://localhost:5000`
   - Explore the platform features

3. **Optional: Run AI Detector Standalone**
   ```bash
   cd ai_service/sign_language_detector
   python ui_app.py
   ```

## 📚 Key Features in Detail

### Sign Language Dictionary
- Browse comprehensive collection of ISL signs
- Search and filter functionality
- Detailed descriptions and usage contexts
- Visual demonstrations

### AI Recognition System
- **Hand Detection**: Uses MediaPipe hand landmarker for precise hand tracking
- **Sign Classification**: Machine learning model trained on ISL gestures
- **Real-time Processing**: Instant recognition feedback during practice
- **Accuracy Optimization**: Continuous model improvement with new training data

### User Management
- **NGO Registration**: Organizations can register and manage their presence
- **Admin Panel**: Administrative controls for content management
- **User Accounts**: Personalized learning experiences
- **Session Management**: Secure authentication and authorization

### Event Management
- Discover upcoming workshops and educational events
- Register for ISL learning programs
- Connect with community initiatives

## 🔧 Configuration

### Email Setup
For email notifications and password recovery, configure email settings in `backend/config.py`:
- See [Email Setup Guide](docs/EMAIL_SETUP.md) for detailed instructions

### Database
- Default SQLite setup for development
- Update `backend/config.py` for production databases

### API Endpoints
- `/api/practice/start` - Start sign recognition session
- `/api/dictionary` - Access sign dictionary
- `/api/events` - Manage events
- `/api/ngo` - NGO partnership endpoints

## 📖 Documentation

- [Email Configuration Guide](docs/EMAIL_SETUP.md) - Setup email services
- [ISL Dictionary Guide](docs/ISL_DICTIONARY_GUIDE.md) - Add new signs to dictionary

## 🔄 Workflow

1. **User Access**: User navigates to the homepage
2. **Authentication**: Optional login for personalized experience
3. **Feature Selection**: Choose between learning, practicing, or exploring
4. **AI Practice**: 
   - Click "Start Sign Recognition"
   - Grant camera permissions
   - Perform signs in front of camera
   - Receive instant recognition feedback
5. **Dictionary Exploration**: Browse and learn signs at own pace

## 💻 Technology Stack

**Frontend**
- HTML5, CSS3, JavaScript
- Bootstrap 5 for responsive design
- Font Awesome icons
- Real-time webcam integration

**Backend**
- Flask (Python web framework)
- SQLAlchemy (ORM)
- Flask-SQLAlchemy

**AI/ML**
- MediaPipe (hand detection)
- scikit-learn (classification)
- OpenCV (image processing)
- NumPy, Pandas (data processing)

**Deployment**
- Heroku (configured via Procfile)
- WSGI-compliant server

## 🎯 Training Data

The AI model is trained on the following ISL gestures:
- Hello
- Goodbye
- Help
- Yes
- Namaste
- I Love You
- Space (neutral position)

To add new signs:
1. Collect training data in `ai_service/data/[sign_name]/`
2. Run `create_dataset.py` to prepare data
3. Train the model using `train_classifier.py`
4. Deploy updated model

## 🤝 Contributing

Contributions are welcome! To contribute:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License & Contact

**Project**: VAANI - Voice for Voiceless

**Contact Information**:
- Email: contact@vaani.org
- Partnerships: partnerships@vaani.org
- Phone: +91 11 2345 6789
- Website: www.vaani.org

**Social Media**:
- Facebook
- Twitter
- YouTube
- Instagram

## ♿ Accessibility

This platform follows the accessibility guidelines of the Government of India and is designed to be inclusive for all users, with special focus on the deaf and hard-of-hearing community.

## 🙏 Acknowledgments

- MediaPipe for hand detection models
- Bootstrap team for responsive framework
- All contributors and NGO partners supporting ISL promotion

---

**Last Updated**: April 2026

For more information, visit [www.vaani.org](www.vaani.org) or contact us at contact@vaani.org

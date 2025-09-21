# 💕 Marriage Platform - Connect Hearts Across Borders

A modern web application that connects foreign women with Nepalese men for marriage, built with Next.js and Django.

![Marriage Platform](https://img.shields.io/badge/Platform-Marriage%20Matching-amber?style=for-the-badge)
![Next.js](https://img.shields.io/badge/Next.js-15.5.3-black?style=for-the-badge&logo=next.js)
![Django](https://img.shields.io/badge/Django-5.2.6-green?style=for-the-badge&logo=django)
![TypeScript](https://img.shields.io/badge/TypeScript-5.0-blue?style=for-the-badge&logo=typescript)
![Tailwind CSS](https://img.shields.io/badge/Tailwind%20CSS-3.0-38B2AC?style=for-the-badge&logo=tailwind-css)

## 🌟 Features

### 👥 User Management
- **Dual User Types**: Foreign Women & Nepalese Men
- **Secure Authentication**: Token-based authentication system
- **Profile Management**: Comprehensive profile creation and editing
- **Photo Gallery**: Multiple photo upload with primary photo selection
- **Profile Completion**: Progress tracking and completion percentage

### 💕 Matching System
- **Smart Discovery**: Browse profiles based on preferences
- **Advanced Filtering**: Filter by country, education, age, and more
- **Like System**: Express interest in potential matches
- **Match Notifications**: Get notified when someone likes you back

### 🔧 Settings & Preferences
- **Account Settings**: Email, username, profile visibility
- **Notification Controls**: Customize email and push notifications
- **Privacy Settings**: Control online status and profile visibility
- **App Preferences**: Theme, language, and timezone settings
- **Safety Features**: Content filtering and security controls

### 🎨 Modern UI/UX
- **Blonde Color Theme**: Warm, elegant color palette
- **Responsive Design**: Works perfectly on mobile and desktop
- **Intuitive Navigation**: Easy-to-use sidebar navigation
- **Real-time Updates**: Live profile completion tracking

## 🚀 Quick Start

### Prerequisites
- Node.js 18+ and npm
- Python 3.8+ and pip
- Git

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/Dimanjan/dating.git
   cd dating
   ```

2. **Backend Setup**
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   python manage.py migrate
   python manage.py createsuperuser
   python manage.py runserver
   ```

3. **Frontend Setup**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

4. **Access the Application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - Admin Panel: http://localhost:8000/admin

## 📱 User Flow

### For Foreign Women
1. **Register** with email and basic information
2. **Complete Profile** with photos, preferences, and details
3. **Discover** Nepalese men profiles
4. **Like** profiles you're interested in
5. **Match** when they like you back
6. **Message** your matches

### For Nepalese Men
1. **Register** with email and basic information
2. **Complete Profile** with photos, preferences, and details
3. **Discover** foreign women profiles
4. **Like** profiles you're interested in
5. **Match** when they like you back
6. **Message** your matches

## 🛠️ Technology Stack

### Frontend
- **Next.js 15.5.3** - React framework with App Router
- **TypeScript** - Type-safe JavaScript
- **Tailwind CSS** - Utility-first CSS framework
- **Lucide React** - Beautiful icons
- **Axios** - HTTP client for API calls
- **React Hook Form** - Form handling
- **Yup** - Schema validation

### Backend
- **Django 5.2.6** - Python web framework
- **Django REST Framework** - API development
- **Django CORS Headers** - Cross-origin resource sharing
- **Pillow** - Image processing
- **Python Decouple** - Environment variables

### Database
- **SQLite** - Development database
- **Django ORM** - Database abstraction

### Testing
- **Jest** - Frontend testing
- **React Testing Library** - Component testing
- **Pytest** - Backend testing
- **Factory Boy** - Test data generation

## 📊 Test Data

The platform includes **100+ test accounts** with diverse profiles:

- **57 Foreign Women** from various countries (USA, UK, Canada, Australia, Germany, France)
- **50 Nepalese Men** from different regions of Nepal
- **Complete profiles** with photos, preferences, and detailed information
- **Realistic data** for testing all features

### Quick Test Access
- **Foreign Woman**: `sarah.smith1@example.com` / `testpass123`
- **Nepalese Man**: `raj.sharma1@nepal.com` / `testpass123`
- **Admin**: `admin` / `admin123`

## 🔧 API Endpoints

### Authentication
- `POST /api/auth/register/` - User registration
- `POST /api/auth/login/` - User login
- `POST /api/auth/logout/` - User logout
- `GET /api/auth/me/` - Current user info

### Profiles
- `GET /api/profiles/` - List profiles with filtering
- `GET /api/profiles/me/` - Current user's profile
- `PATCH /api/profiles/me/` - Update profile
- `GET /api/profiles/stats/` - Profile completion stats
- `POST /api/profiles/photos/` - Upload photos
- `GET /api/profiles/preferences/` - Get preferences
- `PATCH /api/profiles/preferences/` - Update preferences

### Settings
- `GET /api/auth/settings/` - Get user settings
- `PATCH /api/auth/settings/` - Update settings

### Matching
- `POST /api/matching/likes/` - Like a profile
- `GET /api/matching/matches/` - Get matches
- `GET /api/matching/stats/` - Matching statistics

## 🎨 Design System

### Color Palette
- **Primary**: Amber/Yellow tones (#F59E0B, #D97706)
- **Secondary**: Purple accents (#8B5CF6, #7C3AED)
- **Neutral**: Gray scale (#F9FAFB, #6B7280, #111827)
- **Success**: Green (#10B981)
- **Error**: Red (#EF4444)

### Typography
- **Headings**: Inter font family
- **Body**: System font stack
- **Sizes**: Responsive typography scale

## 🧪 Testing

### Frontend Tests
```bash
cd frontend
npm test
```

### Backend Tests
```bash
cd backend
source venv/bin/activate
pytest
```

## 📁 Project Structure

```
dating/
├── frontend/                 # Next.js frontend
│   ├── src/
│   │   ├── app/             # App Router pages
│   │   ├── components/      # React components
│   │   ├── contexts/        # React contexts
│   │   ├── lib/            # Utilities and API client
│   │   ├── types/          # TypeScript type definitions
│   │   └── tests/          # Frontend tests
│   ├── public/             # Static assets
│   └── package.json
├── backend/                 # Django backend
│   ├── accounts/           # User management
│   ├── profiles/           # Profile management
│   ├── matching/           # Matching system
│   ├── marriage_platform/  # Django settings
│   └── manage.py
├── README.md
├── .gitignore
└── deploy.sh              # Deployment script
```

## 🚀 Deployment

### Local Development
```bash
# Start both servers
./deploy.sh
```

### Production Deployment
1. Set up production database (PostgreSQL recommended)
2. Configure environment variables
3. Set up static file serving
4. Deploy to your preferred platform (Heroku, AWS, etc.)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## �� License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Built with ❤️ for connecting hearts across borders
- Inspired by modern dating platforms
- Designed with user privacy and safety in mind

## 📞 Support

For support, email support@marriageplatform.com or create an issue in this repository.

---

**Made with 💕 for love that knows no borders**

# SpendWise

SpendWise is a Flutter personal-finance app designed to help people understand where their money goes, plan budgets and savings, and make better spending decisions.

The project is being built in stages. The first stage—the app introduction and Firebase email/password authentication—is working. The finance dashboard and money-management features are the next major part of the project.

## Current progress

The app currently includes:

- An animated splash screen
- Three onboarding screens explaining the product
- A locally saved onboarding-completed state
- Email/password account creation with Firebase Authentication
- Email/password sign-in
- Password-reset emails
- Automatic restoration of an existing login session
- Protected routing for signed-in users
- Sign-out
- Form validation and readable Firebase error messages
- Automated widget tests for the main first-run and authentication flows

After authentication, the user currently reaches a temporary protected screen. It confirms that authentication and route protection work; it is not the final finance dashboard.

## Project scope

The agreed scope is divided into five connected modules:

1. **Account and security** - registration, sign-in, sign-out, profile management, secure sessions, and separation of each user's data.
2. **Income and expense records** - create, edit, delete, categorize, search, and filter manually entered transactions.
3. **Budgets, savings, and alerts** - monthly and category budgets, savings goals, used and remaining amounts, and overspending warnings.
4. **Dashboard and reports** - income, expenses, savings, category summaries, charts, time-based reports, and later CSV or PDF export.
5. **Forecasting and spending advisor** - future-expense estimates, unusual-spending checks, and clear affordability guidance.

The first version is for individual users. Transactions will be entered manually; the app will not connect to bank accounts or process payments.

## What is planned next

The following features are part of the product direction but are not implemented yet:

- User profiles stored in PostgreSQL
- Income and expense records
- Categories and transaction history
- Budgets and savings goals
- Dashboard summaries, charts, and reports
- Spending warnings and notifications
- Affordability guidance
- Forecasting and unusual-spending detection
- Data export and production account controls

## How the system is designed

The architecture has been updated from the original FastAPI proposal. The Flutter app will use Firebase services, and it will never connect directly to PostgreSQL.

```text
Flutter app
    |
    | Firebase Authentication + authenticated callable requests
    v
Firebase Cloud Functions
    |
    | Validated server-side database operations
    v
PostgreSQL
```

- **Flutter** provides the screens, forms, navigation, and local user experience.
- **Firebase Authentication** creates accounts, checks credentials, and maintains sessions.
- **Firebase Cloud Functions** will be the trusted backend boundary for financial operations.
- **PostgreSQL** will store profile and finance data behind Cloud Functions only.

The Cloud Functions and App Check packages are already included for planned backend work, but no Cloud Function or PostgreSQL operation is called by the app yet.

## Tools and frameworks

This table combines the original project proposal with the revised architecture and the work completed so far.

| Tool or framework | Role in SpendWise | Status |
| --- | --- | --- |
| Flutter | Cross-platform mobile user interface | Used now |
| Dart | Mobile application programming language | Used now |
| Firebase Authentication | Registration, sign-in, password reset, and sessions | Used now |
| Firebase Cloud Functions | Secure server-side API boundary | Planned; Flutter package installed |
| Firebase App Check | Protection against unauthorized app traffic | Planned; package installed but not activated |
| PostgreSQL | Profiles, transactions, budgets, and prediction results | Planned; Cloud Functions access only |
| Riverpod | Dependency management and replaceable services | Used now |
| GoRouter | Navigation and authentication redirects | Used now |
| SharedPreferences | Stores only the onboarding-completed flag | Used now |
| Flutter Animate | Splash, onboarding, and authentication motion | Used now |
| Freezed and JSON Serializable | Typed models and Cloud Function payloads | Planned; packages installed |
| `fl_chart` | Dashboard charts and financial reports | Planned; package installed |
| `intl` | Currency, date, and number formatting | Planned; package installed |
| Scikit-learn | Forecasting and unusual-spending experiments | Planned from the proposal |
| Pandas and NumPy | Cleaning and preparing historical finance data | Planned from the proposal |
| Postman | Testing backend functions and request contracts | Planned from the proposal |
| Android Studio and Visual Studio Code | Development environments | Android Studio used for current development |
| Git and GitHub | Version control and collaboration | Used now |

The original proposal suggested Python FastAPI and SQLAlchemy. The current decision replaces that direct backend path with Firebase Cloud Functions. FastAPI and SQLAlchemy are therefore not part of the current mobile integration plan unless the architecture is changed again later.

## Forecasting and decision logic

The intelligence features will only be added after reliable transaction and budget data exist.

- **Forecasting:** begin with a moving average and Linear Regression. Compare results using MAE and RMSE. Random Forest Regression is optional and should only be kept if validation results improve.
- **Unusual spending:** start with understandable category thresholds. Isolation Forest can be tested later when enough historical data is available.
- **Spending advisor:** use explainable business rules rather than a chatbot.

```text
Free to spend = remaining budget - expected expenses - remaining savings goal
```

The advisor can then describe a purchase as safe to spend, spend with care, or better to wait. New users should receive budget-based guidance and a clear not-enough-data message instead of an unreliable prediction.

## Run the project locally

### 1. Prerequisites

Install the following before starting:

- [Flutter SDK](https://docs.flutter.dev/get-started/install) on the stable channel
- Android Studio with an Android SDK and emulator, or a connected Android device
- Git

The project currently uses Flutter `3.44.6` and Dart `3.12.2`.

Check your setup with:

```bash
flutter doctor
```

### 2. Clone the repository

```bash
git clone https://github.com/fatima-tehreem09/spend_wise.git
cd spend_wise
```

### 3. Install packages

```bash
flutter pub get
```

### 4. Check Firebase Authentication

Firebase configuration files for Android and iOS are already included in the repository. In the Firebase project, make sure **Authentication → Sign-in method → Email/Password** is enabled.

If you want to connect the app to a different Firebase project, install the Firebase and FlutterFire CLIs, sign in, and regenerate the configuration:

```bash
firebase login
dart pub global activate flutterfire_cli
flutterfire configure
```

Do not add PostgreSQL credentials or connection strings to the Flutter project. Database secrets belong in the future Cloud Functions environment.

### 5. Start an emulator or connect a device

List available devices:

```bash
flutter devices
```

### 6. Run the app

```bash
flutter run
```

To choose a particular device:

```bash
flutter run -d <device-id>
```

## Useful development commands

Run static analysis:

```bash
flutter analyze
```

Run the automated tests:

```bash
flutter test
```

Create an Android debug APK:

```bash
flutter build apk --debug
```

The APK will be created at:

```text
build/app/outputs/flutter-apk/app-debug.apk
```

## Project structure

```text
lib/
├── app/                 # Root app and routing
├── core/                # Theme, shared widgets, and local storage
├── features/
│   ├── splash/          # Animated startup screen
│   ├── onboarding/      # First-run introduction
│   ├── auth/            # Firebase authentication flows
│   └── home/            # Temporary protected destination
├── firebase_options.dart
└── main.dart

test/
├── fakes/               # Test authentication implementation
└── widget_test.dart      # First-run and authentication tests
```

## More project context

A plain-language guide covering the product, architecture, security decisions, current limitations, and recommended next work is available in [`docs/SpendWise_Project_and_Technical_Guide.docx`](docs/SpendWise_Project_and_Technical_Guide.docx).

## Important note

SpendWise is under active development and is not ready for production or app-store release. The current Android package ID and signing setup are development values and must be replaced before release.

# Flutter Frontend Design for Income Tracker

This document outlines the ideal UI/UX design for a Flutter mobile app based on the existing Django Income Tracker project. The design focuses on mobile-first principles, intuitive navigation, and a clean, modern interface using Material Design components.

## Design Principles

- **Mobile-First**: Optimize for small screens with touch interactions.
- **Intuitive Navigation**: Bottom navigation bar for main sections.
- **Visual Hierarchy**: Use cards, colors, and typography to guide attention.
- **Accessibility**: High contrast, readable fonts, and clear labels.
- **Consistency**: Match Django app features while adapting to mobile UX patterns.
- **Performance**: Lazy loading, efficient state management, and smooth animations.

## Color Scheme

- Primary: Blue (#007bff) for income and actions.
- Secondary: Red (#dc3545) for expenses.
- Success: Green (#28a745) for positive balances.
- Background: Light gray (#f8f9fa) for cards and sections.
- Text: Dark (#212529) for readability.

## Typography

- Headline: Roboto Bold, 24pt for screen titles.
- Body: Roboto Regular, 16pt for content.
- Caption: Roboto Light, 14pt for secondary text.

## App Structure

### Navigation

- **Bottom Navigation Bar** with 5 tabs:
  1. Dashboard (home icon)
  2. Income (trending up icon)
  3. Expense (trending down icon)
  4. Analyzer (pie chart icon)
  5. Profile/Settings (person icon)

- **Drawer Menu** for secondary features:
  - Balance Sheet
  - AI Insight
  - Logout

### Authentication Screens

#### Login Screen
- Clean form with username/password fields.
- "Forgot Password?" link (if implemented).
- "Register" button below.
- Social login options (optional).
- Auto-focus on username field.

#### Register Screen
- Form with username, email, password, confirm password.
- Validation feedback in real-time.
- Terms & conditions checkbox.
- "Already have an account? Login" link.

### Main Screens

#### Dashboard Screen
- **Top App Bar**: App title "Income Tracker" with user avatar.
- **Summary Cards** (horizontal scroll or grid):
  - Income: Green card with total amount.
  - Expense: Red card with total amount.
  - Balance: Blue card with net balance.
- **Recent Transactions**: List view with:
  - Type icon (up/down arrow).
  - Amount, category, date.
  - Swipe to delete/edit.
- **Expense Chart**: Bar chart showing top categories.
- **Floating Action Button (FAB)**: Plus icon, expands to:
  - Add Income
  - Add Expense

#### Income Screen
- **List of Income Records**: Sorted by date (newest first).
- **Add Button**: FAB or top-right icon.
- **Filter Options**: Date range, category dropdown.
- **Empty State**: Illustration with "Add your first income" message.

#### Expense Screen
- Similar to Income screen, but with expense-specific styling (red accents).
- **Category Breakdown**: Pie chart or bar chart at the top.

#### Analyzer Screen
- **Tab View**: Income vs Expense tabs.
- **Charts**: Pie charts for category breakdowns.
- **Filters**: Date picker for custom ranges.
- **Export Option**: Button to share/export data.

#### Balance Sheet Screen
- **Simple View**: Income total, Expense total, Net balance.
- **Detailed Breakdown**: Expandable sections for categories.
- **Date Range Selector**: Month/year picker.

#### AI Insight Screen
- **Query Input**: Text field for natural language questions.
- **Response Display**: Chat-like interface showing AI answers.
- **Generated Insights**: List of automated tips based on data.
- **Refresh Button**: To update insights.

#### Profile/Settings Screen
- **User Info**: Avatar, name, email.
- **Settings Options**:
  - Currency selection.
  - Notification preferences.
  - Data export/import.
  - Theme toggle (light/dark).
- **Logout Button**: Prominent at bottom.

### Add/Edit Record Screen (Modal/Dialog)
- **Form Fields**:
  - Type: Dropdown (Income/Expense).
  - Amount: Numeric input with currency symbol.
  - Category: Dropdown with common options + custom input.
  - Note: Text area.
  - Date: Date picker.
- **Validation**: Real-time feedback for required fields.
- **Save/Cancel Buttons**: Bottom-aligned.

### Transaction Detail Screen
- **Read-Only View**: All record fields displayed.
- **Edit/Delete Buttons**: At bottom.
- **Related Transactions**: Suggestions based on category.

## Interactions and Animations

- **Pull-to-Refresh**: On list screens to sync data.
- **Swipe Gestures**: Swipe left to delete, right to edit.
- **Loading States**: Shimmer effects or progress indicators.
- **Success Feedback**: Snackbars for actions like "Income added successfully".
- **Error Handling**: Dialogs for network errors or validation issues.
- **Transitions**: Smooth page transitions and FAB animations.

## Data Handling

- **Offline Support**: Cache data locally with SQLite or Hive.
- **Sync Mechanism**: Background sync when online.
- **Real-Time Updates**: WebSocket or polling for live data (if needed).

## Accessibility Features

- **Screen Reader Support**: Semantic labels for all elements.
- **High Contrast Mode**: Support system dark mode.
- **Font Scaling**: Respect system font size settings.
- **Touch Targets**: Minimum 44pt for buttons and links.

## Platform-Specific Considerations

- **iOS**: Use Cupertino widgets for native feel.
- **Android**: Material Design components.
- **Responsive**: Adapt layouts for tablets (larger screens).

## Wireframe Sketches (Text-Based)

### Dashboard Wireframe
```
[App Bar: Income Tracker | Avatar]

[Summary Cards Row]
[Income Card] [Expense Card] [Balance Card]

[Recent Transactions]
- ↑ $1500 Salary 2026-04-30
- ↓ $200 Groceries 2026-04-28
- ↑ $500 Freelance 2026-04-25

[Expense Chart: Bar Chart]

[FAB: + ]
  - Add Income
  - Add Expense

[Bottom Nav: Dashboard | Income | Expense | Analyzer | Profile]
```

### Add Record Dialog
```
[Dialog: Add Income]

Amount: [_______] KSh

Category: [Dropdown: Salary | Freelance | Other]

Note: [Multiline Text]

Date: [Date Picker]

[Cancel] [Save]
```

This design ensures the Flutter app mirrors the Django web app's functionality while providing a native mobile experience. The UI emphasizes simplicity, speed, and user engagement through intuitive interactions and visual feedback.</content>
<parameter name="filePath">c:\Users\ALEXBAHA\Desktop\income_tracker\flutter frontend.md